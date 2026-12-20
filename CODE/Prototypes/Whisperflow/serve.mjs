import http from 'node:http';
import {readFile} from 'node:fs/promises';
import {extname} from 'node:path';
const type={'.js':'text/javascript','.html':'text/html','.bin':'application/octet-stream','.jpg':'image/jpeg','.mp4':'video/mp4'};
http.createServer(async(req,res)=>{
 let path=req.url.split('?')[0].slice(1)||'index.html';
 try{
 if(!/^[\w./-]+$/.test(path)||path.includes('..')||!type[extname(path)]||path.startsWith('.'))throw Error();
 let content=await readFile(path);res.writeHead(200,{'content-type':type[extname(path)]});res.end(content);
 }catch{res.writeHead(404);res.end()}
}).listen(Number(process.argv[2]||4186),'127.0.0.1',()=>console.log('Whisperflow is running on the local loopback interface.'));
