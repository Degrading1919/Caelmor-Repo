import * as T from 'three';
// Contact darkening in screen space. All distances reconstructed with the review camera's near/far.
export function finish(r){
 let size=r.getDrawingBufferSize(new T.Vector2());
 let image=new T.WebGLRenderTarget(size.x,size.y,{samples:2,depthTexture:new T.DepthTexture(size.x,size.y)});
 let screen=new T.Scene(),camera=new T.OrthographicCamera(-1,1,1,-1,0,1);
 const fx=new T.ShaderMaterial({uniforms:{image:{value:image.texture},depth:{value:image.depthTexture},resolution:{value:size}},
 vertexShader:`varying vec2 coord;void main(){coord=uv;gl_Position=vec4(position.xy,0.,1.);}`,
 fragmentShader:`uniform sampler2D image,depth;uniform vec2 resolution;varying vec2 coord;
 float z(vec2 uv){return .082/(1.-texture2D(depth,uv).x*.99971528);}
 void main(){
 vec2 uv=coord;float d=z(uv);float a=0.;
 vec2 v=vec2(.8,.6);
 for(int i=0;i<9;i++){
 v=mat2(.737,-.675,.675,.737)*v;
 vec2 delta=v*clamp(resolution.y*(.06+.047*float(i))/d,1.,28.)/resolution;
 float l=d-z(uv+delta),h=d-z(uv-delta);
 float radius=.35+.067*float(i);
 a+=clamp((l+h-.023)*6.,0.,1.)*(1.-smoothstep(radius,2.*radius,max(abs(l),abs(h))));
 }
 vec3 c=texture2D(image,uv).rgb;
 vec3 halo=vec3(0.);
 for(int j=0;j<6;j++){v=mat2(.5,-.866,.866,.5)*v;halo+=max(vec3(0.),texture2D(image,uv+v*5./resolution).rgb-.59);}
 c=c*(1.-.078*a)+halo*.074;
 c=mix(vec3(dot(c,vec3(.24,.66,.1))),c,1.08);
 c=pow(max(vec3(0.),c),vec3(1.065,1.077,1.09))*1.17+vec3(.006,.007,.012);
 c*=1.-.26*smoothstep(.14,.74,length(uv-.5));
 gl_FragColor=vec4(c,1.);
 #include <colorspace_fragment>
 }`});
 screen.add(new T.Mesh(new T.PlaneGeometry(2,2),fx));
 return (scene,cam)=>{
 const s=r.getDrawingBufferSize(new T.Vector2());if(!s.equals(size)){size.copy(s);image.setSize(s.x,s.y)}
 r.setRenderTarget(image);r.render(scene,cam);r.setRenderTarget(null);r.render(screen,camera)
 }
}
