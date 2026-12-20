// Three scene uses Blender's local XYZ basis (east, north, up).
// Preserve authored n-gons alongside indexed buffers for Blender bevels.
import * as T from 'three';
import {writeFileSync} from 'node:fs';
export const scene=new T.Scene();
export const V=(a)=>new T.Vector3(...a);
export function rand(){return T.MathUtils.seededRandom()}
T.MathUtils.seededRandom(44);
const cache=new Map(),groups=new Map();
export const range=n=>Array.from({length:n},(_,i)=>i);
export function group(key){
 if(!groups.has(key)){let g=new T.Group();scene.add(g);g.name=key;groups.set(key,g)}
 return groups.get(key);
}
export function mesh(key,m,points,faces,w=0,axis=[1,0,0],roof=null){
 const g=new T.BufferGeometry().setFromPoints(points.map(V));
 g.setIndex(faces.flatMap(f=>range(f.length-2).flatMap(i=>[f[0],f[i+1],f[i+2]])));
 g.computeVertexNormals();
 if(!cache.has(m)){const mat=new T.MeshStandardMaterial();mat.name=m;cache.set(m,mat)}
 const o=new T.Mesh(g,cache.get(m));o.userData={faces,w,axis,roof};
 const owner=group(key);o.name=key+'_'+owner.children.length;owner.add(o);return o;
}
export function loft(key,m,a,b,e=0,axis,roof){
 const n=a.length;
 return mesh(key,m,[...a,...b],[range(n),range(n).map(i=>i+n),...range(n).map(i=>[i,(i+1)%n,(i+1)%n+n,i+n])],e,axis,roof);
}
export function plank(key,m,x,y,z,w,d,h,e=0){
 const g=new T.BoxGeometry(w,d,h);
 const p=g.attributes.position;
 const coords=range(p.count).map(i=>new T.Vector3().fromBufferAttribute(p,i).toArray());
 const unique=[...new Set(coords.map(pt=>pt.join(',')))];
 const quads=range(6).map(j=>[0,1,3,2].map(i=>unique.indexOf(coords[4*j+i].join(','))));
 let obj=mesh(key,m,unique.map(t=>t.split(',').map(Number)),quads,e,
   w>=d&&w>=h?[1,0,0]:d>=h?[0,1,0]:[0,0,1]);
 obj.position.set(x,y,z);return obj;
}
export function timber(key,m,a,b,w,h=w,e=.008){
 const A=V(a),B=V(b),axis=B.clone().sub(A).normalize();
 const u=V([0,0,1]).cross(axis);
 if(u.lengthSq()<.0001)u.set(1,0,0);
 u.normalize();
 const center=A.clone().lerp(B,.5),v=axis.clone().cross(u);
 const obj=plank(key,m,...center.toArray(),A.distanceTo(B),w,h,e);
 obj.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(axis,u,v));obj.userData.axis=[1,0,0];return obj;
}
export function cord(key,m,points,r,n=6,closed=false,steps=points.length-1){
 const path=new T.CatmullRomCurve3(points.map(V),closed);
 const buf=new T.TubeGeometry(path,steps,r,n,closed);
 const pos=buf.getAttribute('position'),count=closed?steps:steps+1;
 const pts=range(count).flatMap(i=>range(n).map(j=>new T.Vector3().fromBufferAttribute(pos,i*(n+1)+j).toArray()));
 const qs=range(steps).flatMap(i=>range(n).map(j=>[i*n+j,i*n+(j+1)%n,((i+1)%count)*n+(j+1)%n,((i+1)%count)*n+j]));
 if(!closed)qs.push(range(n),range(n).map(i=>i+n*steps));
 return mesh(key,m,pts,qs);
}
export function ring(key,m,x,y,z,w,h,r,flat=false){
 const pts=range(16).map(i=>{let a=i*Math.PI/8;return [x+w*Math.cos(a),y+(flat?h*Math.sin(a):0),z+(flat?0:h*Math.sin(a))]});
 return cord(key,m,pts,r,6,true,16);
}
export function stream(path){
 scene.updateMatrixWorld(true);
 const out=[];
 scene.traverse(o=>{
   if(!o.isMesh)return;
   const {faces,w,axis,roof}=o.userData;
   const p=o.geometry.getAttribute('position');
   const pts=range(p.count).map(i=>new T.Vector3().fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld).toArray());
   out.push([o.parent.name,o.material.name,pts,faces,V(axis).transformDirection(o.matrixWorld).toArray(),w,roof]);
 });
 const bounds=new T.Box3().setFromObject(scene);
 console.log('B geometry',out.length,bounds.min.toArray(),bounds.max.toArray());
 writeFileSync(path,JSON.stringify(out));
}
