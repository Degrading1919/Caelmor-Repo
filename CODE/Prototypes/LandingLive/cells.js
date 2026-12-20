import * as T from 'three';

// Keep global positions, original vertex attributes, material identities and shadow flags.
// Split just the non-indexed vegetation batches. The trial does not tile houses or river.
export function divide(plants,size=32){
 const begin=performance.now();let count=0,bytes=0,triangles=0;
 for(const o of Object.values(plants)){
  const g=o.geometry,p=g.attributes.position,groups=new Map();
  if(g.index||o.matrixWorld.elements[12]||o.matrixWorld.elements[14])throw Error('Expected untransformed triangle soup');
  for(let i=0;i<p.count;i+=3){
   const key=Math.floor(p.getX(i)/size)+':'+Math.floor(p.getZ(i)/size);
   if(!groups.has(key))groups.set(key,[]);
   groups.get(key).push(i)
  }
  const parent=o.parent;
  parent.remove(o);
  for(const ids of groups.values()){
   const cell=new T.BufferGeometry();
   for(const [key,a] of Object.entries(g.attributes)){
    const n=a.itemSize*3,data=new a.array.constructor(n*ids.length);
    for(let i=0;i<ids.length;i++){
     const j=ids[i]*a.itemSize;
     for(let k=0;k<n;k++)data[i*n+k]=a.array[j+k]
    }
    cell.setAttribute(key,new T.BufferAttribute(data,a.itemSize,a.normalized));bytes+=data.byteLength
   }
   cell.computeBoundingSphere();cell.boundingSphere.radius+=.6;
   const part=new T.Mesh(cell,o.material);part.castShadow=o.castShadow;part.receiveShadow=o.receiveShadow;
   parent.add(part);count++;triangles+=ids.length
  }
  g.dispose();o.geometry=null
 }
 return {count,bytes,triangles,ms:performance.now()-begin}
}
