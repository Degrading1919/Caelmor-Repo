//! Standalone loopback reader for the same launcher index as the Node control.
//! Independent file positions let several HTTP requests share open pack files.
use flate2::read::GzDecoder;
use serde::Deserialize;
use std::collections::HashMap;
use std::env;
use std::fs::{self, File};
use std::io::{self, Read};
use std::path::Path;
use std::sync::Arc;
use tiny_http::{Header, Method, Request, Response, Server};

type Error = Box<dyn std::error::Error + Send + Sync>;

#[derive(Deserialize)]
struct Manifest {
    format: u32,
    entries: HashMap<String, Entry>,
}

#[derive(Deserialize)]
struct Entry {
    blob: String,
    offset: u64,
    stored: u64,
    size: u64,
    encoding: String,
}

struct Archive {
    manifest: Manifest,
    files: HashMap<String, Arc<File>>,
}

impl Archive {
    fn open(path: &Path) -> Result<Self, Error> {
        let manifest: Manifest = serde_json::from_slice(&fs::read(path)?)?;
        if manifest.format != 1 {
            return Err("Unsupported installed archive index".into());
        }
        let root = path.parent().ok_or("Missing archive directory")?;
        let mut files: HashMap<String, Arc<File>> = HashMap::new();
        for entry in manifest.entries.values() {
            let hash = entry
                .blob
                .strip_prefix("content-")
                .and_then(|p| p.strip_suffix(".pak"));
            if !hash.is_some_and(|v| v.len() == 64 && v.bytes().all(|b| b.is_ascii_hexdigit())) {
                return Err("Invalid pack filename".into());
            }
            if !files.contains_key(&entry.blob) {
                files.insert(
                    entry.blob.clone(),
                    Arc::new(File::open(root.join(&entry.blob))?),
                );
            }
            let size = files[&entry.blob].metadata()?.len();
            if entry
                .offset
                .checked_add(entry.stored)
                .is_none_or(|end| end > size)
                || !matches!(entry.encoding.as_str(), "gzip" | "identity")
                || (entry.encoding == "identity" && entry.size != entry.stored)
            {
                return Err("Invalid pack entry bounds".into());
            }
        }
        Ok(Self { manifest, files })
    }
}

struct Positional {
    file: Arc<File>,
    offset: u64,
    left: u64,
}

impl Read for Positional {
    fn read(&mut self, output: &mut [u8]) -> io::Result<usize> {
        let size = self.left.min(output.len() as u64) as usize;
        if size == 0 {
            return Ok(0);
        }
        #[cfg(windows)]
        let n = std::os::windows::fs::FileExt::seek_read(
            &*self.file,
            &mut output[..size],
            self.offset,
        )?;
        #[cfg(unix)]
        let n = std::os::unix::fs::FileExt::read_at(&*self.file, &mut output[..size], self.offset)?;
        if n == 0 {
            return Err(io::Error::new(
                io::ErrorKind::UnexpectedEof,
                "Pack ended inside a declared entry",
            ));
        }
        self.offset += n as u64;
        self.left -= n as u64;
        Ok(n)
    }
}

fn header(key: &str, value: &str) -> Header {
    Header::from_bytes(key.as_bytes(), value.as_bytes()).unwrap()
}

fn mime(path: &str) -> &'static str {
    if path == "/" || path.ends_with(".html") {
        "text/html; charset=utf-8"
    } else if path.ends_with(".js") || path.ends_with(".mjs") {
        "text/javascript; charset=utf-8"
    } else if path.ends_with(".json") {
        "application/json"
    } else if path.ends_with(".glb") {
        "model/gltf-binary"
    } else {
        "application/octet-stream"
    }
}

fn request_header<'a>(req: &'a Request, field: &'static str) -> Option<&'a str> {
    req.headers()
        .iter()
        .find(|h| h.field.equiv(field))
        .map(|h| h.value.as_str())
}

fn range(value: &str, size: u64) -> Option<(u64, u64)> {
    let (start, end) = value.strip_prefix("bytes=")?.split_once('-')?;
    let start = start.parse::<u64>().ok()?;
    let upper = size.checked_sub(1)?;
    let end = if end.is_empty() {
        upper
    } else {
        end.parse::<u64>().ok()?.min(upper)
    };
    if end < start {
        None
    } else {
        Some((start, end - start + 1))
    }
}

fn serve(req: Request, pack: &Archive) -> Result<(), Error> {
    if req.method() != &Method::Get && req.method() != &Method::Head {
        return Ok(req.respond(Response::empty(405))?);
    }
    let key = req.url().split('?').next().unwrap_or("/");
    let Some(entry) = pack.manifest.entries.get(key) else {
        return Ok(req.respond(Response::empty(404))?);
    };
    let gzip = entry.encoding == "gzip";
    let accepts_gzip = request_header(&req, "accept-encoding")
        .is_some_and(|v| v.split(',').any(|p| p.trim() == "gzip"));
    let mut headers = vec![
        header("content-type", mime(key)),
        header("cache-control", "no-store"),
        header("x-lowmark-asset", "installed-native"),
    ];
    if !gzip {
        headers.push(header("accept-ranges", "bytes"));
    }
    if gzip && accepts_gzip {
        headers.push(header("content-encoding", "gzip"));
    }
    let mut status = 200;
    let (start, amount) = match request_header(&req, "range") {
        Some(field) => match (!gzip).then(|| range(field, entry.size)).flatten() {
            Some((start, n)) => {
                status = 206;
                headers.push(header(
                    "content-range",
                    &format!("bytes {}-{}/{}", start, start + n - 1, entry.size),
                ));
                (start, n)
            }
            None => {
                return Ok(req.respond(
                    Response::empty(416)
                        .with_header(header("content-range", &format!("bytes */{}", entry.size))),
                )?)
            }
        },
        None => (0, entry.stored),
    };
    let data = Positional {
        file: Arc::clone(&pack.files[&entry.blob]),
        offset: entry.offset + start,
        left: amount,
    };
    let (reader, length): (Box<dyn Read + Send>, _) = if gzip && !accepts_gzip {
        (Box::new(GzDecoder::new(data)), entry.size)
    } else {
        (Box::new(data), amount)
    };
    Ok(req.respond(Response::new(
        status.into(),
        headers,
        reader,
        Some(length.try_into()?),
        None,
    ))?)
}

fn main() -> Result<(), Error> {
    let args: Vec<String> = env::args().collect();
    let path = args
        .get(1)
        .ok_or("Usage: caelmor-installed-reader <index> [port]")?;
    let port = args.get(2).map(|p| p.parse()).transpose()?.unwrap_or(0);
    let archive = Arc::new(Archive::open(Path::new(path))?);
    let server = Arc::new(Server::http((std::net::Ipv4Addr::LOCALHOST, port))?);
    println!("http://{}", server.server_addr());
    let mut threads = Vec::new();
    for _ in 0..4 {
        let server = Arc::clone(&server);
        let archive = Arc::clone(&archive);
        threads.push(std::thread::spawn(move || {
            for req in server.incoming_requests() {
                let _ = serve(req, &archive);
            }
        }));
    }
    for thread in threads {
        thread.join().map_err(|_| "Archive worker stopped")?;
    }
    Ok(())
}
