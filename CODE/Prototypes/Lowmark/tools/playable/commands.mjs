// Lowmark WebGL2 command encoder. Keep the existing residency and VAO
// ownership. Bind the full lit pipeline at run boundaries, then only the
// per-object matrices. Simple shadow casters use a separate depth pipeline.
function depthProgram(gl) {
 const program=gl.createProgram();
 function attach(kind,source) {
  const shader=gl.createShader(kind);
  gl.shaderSource(shader,'#version 300 es\n'+source);
  gl.compileShader(shader);
  gl.attachShader(program,shader);
  gl.deleteShader(shader);
 }
 attach(gl.VERTEX_SHADER,`
 layout(location=0) in vec3 position;
 uniform mat4 projectionMatrix, modelViewMatrix;
 void main(){
  vec4 mvPosition=modelViewMatrix*vec4(position,1.);
  gl_Position=projectionMatrix*mvPosition;
 }`);
 attach(gl.FRAGMENT_SHADER,'precision highp float;out vec4 color;void main(){color=vec4(1.); }');
 gl.linkProgram(program);
 if (!gl.getProgramParameter(program,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
 const layout={position:{location:0,locationSize:1,type:gl.FLOAT_VEC3}};
 return {id:-7,program,getAttributes:()=>layout,projection:gl.getUniformLocation(program,'projectionMatrix'),
  modelView:gl.getUniformLocation(program,'modelViewMatrix')};
}

export function commands(T,r,mode) {
 const gl=r.getContext(),stats=r.rangePass.stats;
 const depth=depthProgram(gl);
 Object.assign(stats,{directDepth:0,directLit:0,slow:0});
 let prior;
 function reset(){prior=null}
 function issue(camera,scene,g,m,o,group,state,bindings,attributes,properties,info) {
  const last=prior;
  reset();
  const p=g.attributes.position;
  if(!r.rangePass.active || !p || group || !o.isMesh || o.isSkinnedMesh || o.isBatchedMesh ||
    o.isInstancedMesh || g.isInstancedBufferGeometry || o.morphTargetInfluences ||
    g.drawRange.start!==0 || g.drawRange.count!==Infinity || m.wireframe ||
    m.displacementMap || m.clipShadows || m.transparent || m.alphaTest || m.alphaHash) return false;
  const index=g.index;
  const count=index?index.count:p.count;
  if(mode.includes('range') && count>=3072)return false;
  const flip=o.matrixWorld.determinantAffine()<0;
  let pipeline;
  if(scene===null && camera.isOrthographicCamera && m.isMeshDepthMaterial && !o.customDepthMaterial) {
   pipeline=depth;
   state.useProgram(depth.program);
   gl.uniformMatrix4fv(depth.projection,false,camera.projectionMatrix.elements);
   gl.uniformMatrix4fv(depth.modelView,false,o.modelViewMatrix.elements);
   stats.directDepth++;
  } else if(scene && m.isMeshStandardMaterial && !m.isMeshPhysicalMaterial &&
     !m.clippingPlanes && !m.flatShading && !m.envMap && !m.normalMap &&
     m.onBeforeRender===T.Material.prototype.onBeforeRender &&
     o.onBeforeRender===T.Object3D.prototype.onBeforeRender &&
     (m.onBeforeCompile===T.Material.prototype.onBeforeCompile || (m.userData.cut && m.name.startsWith('Kit / ')))) {
   const signature=(g.attributes.color?.itemSize||0)+8*Number(!!g.attributes.tangent)+16*Number(!!g.attributes.uv1)+32*Number(!!g.attributes.uv2);
   prior={m,camera,scene,signature,version:m.version,receive:o.receiveShadow};
   if(!last || last.m!==m || last.camera!==camera || last.scene!==scene || last.signature!==signature ||
       last.version!==m.version || last.receive!==o.receiveShadow) {stats.slow++;return false}
   pipeline=properties.get(m).currentProgram;
   if(!pipeline)return false;
   state.useProgram(pipeline.program);
   const u=pipeline.getUniforms();
   u.setValue(gl,'modelViewMatrix',o.modelViewMatrix);
   u.setValue(gl,'normalMatrix',o.normalMatrix);
   u.setValue(gl,'modelMatrix',o.matrixWorld);
   stats.directLit++;
  } else return false;
  state.setMaterial(m,flip);
  bindings.setup(o,m,pipeline,g,index);
  if(index)gl.drawElements(gl.TRIANGLES,count,attributes.get(index).type,0);
  else gl.drawArrays(gl.TRIANGLES,0,count);
  info.update(count,gl.TRIANGLES,1);
  return true;
 }
 r.domElement.addEventListener('webglcontextlost',()=>{r.direct=null},{once:true});
 return {issue,reset};
}
