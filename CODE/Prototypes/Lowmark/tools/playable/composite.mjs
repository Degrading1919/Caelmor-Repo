// Experimental WebGPU presentation. The GL canvas is the transfer surface.
// Depth is carried in RGB24. Both copies are GPU API operations.
const code = `
@group(0) @binding(0) var image: texture_2d<f32>;
@group(0) @binding(1) var depth: texture_2d<f32>;
@group(0) @binding(2) var linear: sampler;
@vertex fn vs(@builtin(vertex_index) i:u32)->@builtin(position) vec4f {
 let p=array(vec2f(-1,-1),vec2f(3,-1),vec2f(-1,3));
 return vec4f(p[i],0,1);
}
fn z(uv:vec2f)->f32 {
 let s=vec2i(textureDimensions(depth));
 let p=clamp(vec2i(uv*vec2f(s)),vec2i(0),s-1);
 let t=textureLoad(depth,p,0).rgb;
 let d=dot(t,vec3f(65536,256,1))*(255./16777215.);
 return .082/(1.-d*.99971528);
}
@fragment fn fs(@builtin(position) p:vec4f)->@location(0) vec4f {
 let res=vec2f(textureDimensions(image));
 let uv=vec2f(p.x,res.y-p.y)/res;
 let d=z(uv);
 var a=0.;
 var v=vec2f(.8,.6);
 for(var i=0;i<9;i++){
  v=mat2x2f(.737,-.675,.675,.737)*v;
  let delta=v*clamp(res.y*(.06+.047*f32(i))/d,1.,28.)/res;
  let l=d-z(uv+delta);
  let h=d-z(uv-delta);
  let radius=.35+.067*f32(i);
  a+=clamp((l+h-.023)*6.,0.,1.)*(1.-smoothstep(radius,2.*radius,max(abs(l),abs(h))));
 }
 var c=textureSample(image,linear,uv).rgb;
 var halo=vec3f(0.);
 for(var j=0;j<6;j++){
  v=mat2x2f(.5,-.866,.866,.5)*v;
  halo+=max(vec3f(0.),textureSample(image,linear,uv+v*5./res).rgb-.59);
 }
 c=c*(1.-.078*a)+halo*.074;
 c=mix(vec3f(dot(c,vec3f(.24,.66,.1))),c,1.08);
 c=pow(max(vec3f(0.),c),vec3f(1.065,1.077,1.09))*1.17+vec3f(.006,.007,.012);
 c*=1.-.26*smoothstep(.14,.74,length(uv-.5));
 let srgb=select(pow(c,vec3f(.41666))*1.055-.055,c*12.92,c<=vec3f(.0031308));
 return vec4f(srgb,1.);
}`;

export async function presenter(T,r) {
 const adapter=await navigator.gpu?.requestAdapter({powerPreference:'high-performance'});
 if (!adapter) throw Error('WebGPU adapter unavailable');
 const device=await adapter.requestDevice();
 const canvas=document.createElement('canvas');
 canvas.style.cssText='position:absolute;inset:0;width:100%;height:100%;pointer-events:none;display:none';
 r.domElement.after(canvas);
 const ctx=canvas.getContext('webgpu');
 const format='rgba8unorm';
 ctx.configure({device,format,usage:GPUTextureUsage.RENDER_ATTACHMENT|GPUTextureUsage.COPY_SRC});
 const module=device.createShaderModule({code});
 const pipeline=await device.createRenderPipelineAsync({layout:'auto',vertex:{module,entryPoint:'vs'},
  fragment:{module,entryPoint:'fs',targets:[{format}]}});
 const sampler=device.createSampler({minFilter:'linear',magFilter:'linear'});
 const transfer=new T.Scene(), eye=new T.OrthographicCamera(-1,1,1,-1,0,1);
 const uniforms={source:{value:null},packing:{value:false}};
 const material=new T.ShaderMaterial({uniforms,depthTest:false,depthWrite:false,
  vertexShader:'void main(){gl_Position=vec4(position.xy,0.,1.);}',
  fragmentShader:`uniform sampler2D source;uniform bool packing;
  void main(){
   vec3 c=texelFetch(source,ivec2(gl_FragCoord.xy),0).rgb;
   if(packing){
    uint d=uint(round(c.r*16777215.));
    c=vec3(d>>16u,(d>>8u)&255u,d&255u)/255.;
   }
   gl_FragColor=vec4(c,1.);
  }`});
 transfer.add(new T.Mesh(new T.PlaneGeometry(2,2),material));
 let textures=[],bind;
 const stats=r.rangePass.stats;
 stats.adapter=[adapter.info.vendor,adapter.info.architecture,adapter.info.description];
 stats.presented=0;
 device.addEventListener('uncapturederror',e=>console.error(e.error.message));
 return image=>{
  const {width,height}=image;
  canvas.style.display=r.rangePass.active?'block':'none';
  if(!r.rangePass.active) return false;
  if(!bind || canvas.width!==width || canvas.height!==height) {
   canvas.width=width;canvas.height=height;
   for(const t of textures)t.destroy();
   textures=[0,1].map(()=>device.createTexture({size:[width,height],format,
    usage:GPUTextureUsage.COPY_DST|GPUTextureUsage.TEXTURE_BINDING|GPUTextureUsage.RENDER_ATTACHMENT}));
   bind=device.createBindGroup({layout:pipeline.getBindGroupLayout(0),entries:[
    {binding:0,resource:textures[0].createView()},{binding:1,resource:textures[1].createView()},{binding:2,resource:sampler}]});
  }
  for(const i of [0,1]){
   uniforms.source.value=i?image.depthTexture:image.texture;
   uniforms.packing.value=!!i;
   r.render(transfer,eye);
   device.queue.copyExternalImageToTexture({source:r.domElement,flipY:true},{texture:textures[i]},[width,height]);
  }
  const encoder=device.createCommandEncoder(), target=ctx.getCurrentTexture();
  const pass=encoder.beginRenderPass({colorAttachments:[{view:target.createView(),loadOp:'clear',storeOp:'store'}]});
  pass.setPipeline(pipeline);pass.setBindGroup(0,bind);pass.draw(3);pass.end();
  if(r.rangePass.capture) {
   const stride=Math.ceil(width/64)*256;
   const buffer=device.createBuffer({size:stride*height,usage:GPUBufferUsage.MAP_READ|GPUBufferUsage.COPY_DST});
   encoder.copyTextureToBuffer({texture:target},{buffer,bytesPerRow:stride},[width,height]);
   r.rangePass.read=async()=>{
    await buffer.mapAsync(GPUMapMode.READ);
    const bytes=new Uint8Array(width*height*4), src=new Uint8Array(buffer.getMappedRange());
    for(let y=0;y<height;y++)bytes.set(src.subarray(y*stride,y*stride+width*4),(height-1-y)*width*4);
    buffer.destroy();
    return bytes;
   };
   r.rangePass.capture=false;
  }
  device.queue.submit([encoder.finish()]);
  stats.presented++;
  return true;
 };
}
