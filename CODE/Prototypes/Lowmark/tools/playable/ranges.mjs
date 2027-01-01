// Compile contiguous triangle runs in local coordinates. Keep source order,
// including for equal-depth fragments. Each geometry owns its cache lifetime.
export function createRanges(T, mode) {
 const cache = new WeakMap();
 const matrix = new T.Matrix4(), frustum = new T.Frustum();
 const block = 3 * (mode.includes('fine') ? 64 : 256);
 const stats = {built:0, buildMs:0, eligible:0, omitted:0, ranges:0, calls:0, bytes:0};
 function compile(g, pos, index, count) {
  const start = performance.now();
  const n = Math.ceil(count / block);
  const bounds = new Float32Array(n * 6);
  const starts = new Int32Array(n), counts = new Int32Array(n);
  for (let base=0, k=0; base<count; base+=block,k+=6) {
   let x0=Infinity,y0=Infinity,z0=Infinity,x1=-Infinity,y1=-Infinity,z1=-Infinity;
   const end = Math.min(count,base+block);
   for(let i=base;i<end;i++) {
    const j=index ? index.array[i] : i;
    const x=pos.getX(j), y=pos.getY(j), z=pos.getZ(j);
    x0=Math.min(x0,x);y0=Math.min(y0,y);z0=Math.min(z0,z);
    x1=Math.max(x1,x);y1=Math.max(y1,y);z1=Math.max(z1,z);
   }
   bounds.set([x0,y0,z0,x1,y1,z1],k);
  }
  const packet={bounds,starts,counts,pos,index,pv:pos.version,iv:index?.version};
  cache.set(g,packet);
  stats.built++;
  stats.bytes+=bounds.byteLength+starts.byteLength+counts.byteLength;
  stats.buildMs+=performance.now()-start;
  return packet;
 }
 function submit(renderer,object,g,m,camera,first,count,ext) {
  if (!api.active || !mode.includes('range') || count<3072 || first!==0 || !object.isMesh ||
      object.isSkinnedMesh || object.isInstancedMesh || object.isBatchedMesh || object.morphTargetInfluences ||
      g.isInstancedBufferGeometry || m.wireframe || !(m.isMeshStandardMaterial || m.isMeshDepthMaterial) ||
      (m.onBeforeCompile!==T.Material.prototype.onBeforeCompile && !(m.userData.cut && m.name.startsWith('Kit / '))) || !ext.get('WEBGL_multi_draw')) return false;
  const pos=g.attributes.position,index=g.index;
  if (pos.isInterleavedBufferAttribute || count!==(index || pos).count) return false;
  let packet=cache.get(g);
  if (!packet || packet.pos!==pos || packet.index!==index || packet.pv!==pos.version || packet.iv!==index?.version)
   packet=compile(g,pos,index,count);
  const {bounds,starts,counts}=packet;
  matrix.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse).multiply(object.matrixWorld);
  frustum.setFromProjectionMatrix(matrix);
  const stride=index ? index.array.BYTES_PER_ELEMENT : 1;
  let runs=0, retained=0, adjacent=false;
  blocks: for(let k=0, base=0;k<bounds.length;k+=6,base+=block) {
   for(const plane of frustum.planes) {
    const {x,y,z}=plane.normal;
    if (x*bounds[k+(x>0?3:0)]+y*bounds[k+(y>0?4:1)]+z*bounds[k+(z>0?5:2)]+plane.constant < -.02) {
     adjacent=false;
     continue blocks;
    }
   }
   const length=Math.min(count-base,block);
   if (adjacent) counts[runs-1]+=length;
   else {starts[runs]=base*stride;counts[runs++]=length}
   adjacent=true;
   retained+=length;
  }
  stats.eligible+=count/3;
  stats.omitted+=(count-retained)/3;
  stats.ranges+=runs;
  stats.calls++;
  if (retained===count) return false;
  if (runs===1) renderer.render(starts[0]/stride,counts[0]);
  else if (runs) renderer.renderMultiDraw(starts,counts,runs);
  return true;
 }
 const sort = mode.includes('depth') && ((a,b) =>
  a.groupOrder-b.groupOrder || a.renderOrder-b.renderOrder || a.z-b.z || a.id-b.id);
 const sphere=new T.Sphere(new T.Vector3(),4);
 stats.culled=0;
 stats.rigChecks=0;
 // Only test imported character roots during perspective color projection.
 // Shadows, attachments on the parent, pose updates and picking stay live.
 function reject(object,planes,camera) {
  if(!api.active || !object.userData.paletteCount || !camera.isPerspectiveCamera || camera.isArrayCamera)return false;
  stats.rigChecks++;
  sphere.center.set(0,1,0).applyMatrix4(object.matrixWorld);
  if(planes.intersectsSphere(sphere))return false;
  stats.culled++;
  return true;
 }
 const api={active:true,submit,stats,sort,reject};
 return api;
}
