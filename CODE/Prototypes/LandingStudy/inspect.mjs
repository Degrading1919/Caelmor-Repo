import fs from 'node:fs';
import {validateBytes} from 'gltf-validator';
import {createHash} from 'node:crypto';
for(const file of fs.readdirSync('.work').filter(n=>n.endsWith('.glb'))){
 const bytes=fs.readFileSync('.work/'+file);
 const v=await validateBytes(new Uint8Array(bytes));
 const g=JSON.parse(bytes.subarray(20,20+bytes.readUInt32LE(12)).toString());
 const primitives=g.meshes.flatMap(m=>m.primitives);
 const count=k=>primitives.reduce((a,p)=>a+g.accessors[k?p.attributes[k]:p.indices].count,0);
 const t=primitives.reduce((a,p)=>a+g.accessors[p.indices??p.attributes.POSITION].count/3,0);
 const gpu=g.images?.length*256*256*4*4/3;
 console.log([file,bytes.length,createHash('sha256').update(bytes).digest('hex').slice(0,16),
   count('POSITION'),t,g.materials?.length||0,g.images?.length||0,primitives.length,
   primitives.filter(p=>p.attributes.TEXCOORD_0==null).length,v.issues.numErrors,v.issues.numWarnings,
   [...new Set(v.issues.messages.map(m=>m.code))].join('/')].join(','));
}
