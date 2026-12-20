import {validateBytes} from 'gltf-validator';
import fs from 'node:fs';
import {createHash} from 'node:crypto';
const rows=[];
const imgHashes=new Set();
for(let id of ['A','B'])for(let prefix of ['Crew','Kettle'])for(let kind of ['', '.collision']){
 const file=id+'/'+prefix+'_'+id+kind+'.glb';
 const b=fs.readFileSync(file),size=b.readUInt32LE(12),data=b.subarray(28+size);
 const g=JSON.parse(b.subarray(20,20+size).toString());
 const v=await validateBytes(new Uint8Array(b));
 const primitives=g.meshes.flatMap(m=>m.primitives);
 let mem=0,tex=0;
 for(let img of g.images??[]){
   const view=g.bufferViews[img.bufferView],off=view.byteOffset??0;
   const png=data.subarray(off,off+view.byteLength);
   if(img.mimeType!=='image/png'||!png.toString('ascii',1,4).startsWith('PNG'))throw Error(img.name);
   imgHashes.add(createHash('sha256').update(png).digest('hex'));
   tex+=png.length;mem+=png.readUInt32BE(16)*png.readUInt32BE(20)*4*4/3;
 }
 const tris=primitives.reduce((a,p)=>a+g.accessors[p.indices].count/3,0);
 const verts=primitives.reduce((a,p)=>a+g.accessors[p.attributes.POSITION].count,0);
 const row=[file,primitives.length,tris,verts,g.materials?.length??0,g.images?.length??0,
   b.length,tex,Math.round(mem),v.issues.numErrors,v.issues.numWarnings];
 rows.push(row);console.log(row.join(','));
 console.log([...new Set(v.issues.messages.map(m=>m.code))].join(','));
 if(v.issues.numErrors>0)process.exitCode=1;
}
console.log('unique maps',imgHashes.size);
fs.writeFileSync('Metrics.csv','file,primitives,triangles,vertices,materials,images,file_bytes,packed_png_bytes,estimated_rgba8_mip_bytes,errors,warnings\n'+rows.map(r=>r.join(',')).join('\n')+'\n');
