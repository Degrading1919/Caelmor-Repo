// Off-line, local GLB smoke and paced orbit. No permanent server.
import fs from 'node:fs';
import {chromium} from 'playwright-core';
const browser=await chromium.launch({channel:'msedge',args:['--enable-gpu']});
const rows=['version,load_ms,median_ms,p95_ms,worst_ms,draws,triangles,texture_handles,renderer'];
try{
 for(const id of 'ABBA'){
  const page=await browser.newPage({viewport:{width:1280,height:720}});
  await page.route('**/*',r=>{
   const path=new URL(r.request().url()).pathname.slice(1);
   if(!path)return r.fulfill({contentType:'text/html',body:'<style>body{margin:0}</style><script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script>'});
   if(!/^(node_modules\/three\/[\w./-]+\.js|[AB]\/(Crew|Kettle)_[AB]\.glb)$/.test(path)||path.includes('..'))return r.abort();
   return r.fulfill({path,contentType:path.endsWith('.js')?'text/javascript':'model/gltf-binary'});
  });
  await page.goto('http://localhost/');
  const row=await page.evaluate(async id=>{
    const T=await import('three'),{GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
    const scene=new T.Scene(),c=new T.PerspectiveCamera(58,16/9,.1,160);
    const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
    r.setSize(1280,720);document.body.appendChild(r.domElement);
    const gl=r.getContext(),ext=gl.getExtension('WEBGL_debug_renderer_info');
    const device=ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):'unknown';
    let sun=new T.DirectionalLight(0xffdeb0,2.52);sun.position.set(-7,9,11);
    scene.background=new T.Color(0xbac4cb);scene.add(sun,new T.HemisphereLight(0xfffefa,0xc7b19a,1.7));
    const loader=new GLTFLoader();const start=performance.now();
    const [s,k]=await Promise.all(['Crew','Kettle'].map(name=>loader.loadAsync(id+'/'+name+'_'+id+'.glb')));
    scene.add(s.scene,k.scene);k.scene.position.set(2,0,5);
    const parse=performance.now()-start;
    const aim=new T.Vector3(-1.65,1.17,5.6);
    function draw(yaw){
     c.position.copy(aim).add(new T.Vector3(.848*Math.sin(yaw),.53,.848*Math.cos(yaw)).multiplyScalar(7.5));
     c.lookAt(aim);r.render(scene,c);
    }
    let t=0,samples=[];
    for(let i=-25;i<120;i++){
     await new Promise(f=>requestAnimationFrame(f));
     draw(.28+.14*Math.sin(i/19));let now=performance.now();
     if(i>=0)samples.push(now-t);t=now;
    }
    draw(.28);samples.sort((a,b)=>a-b);
    return [id,parse,samples[60],samples[114],samples[119],r.info.render.calls,r.info.render.triangles,r.info.memory.textures,device.replaceAll(',',' ')];
  },id);
  console.log(row);rows.push(row.join(','));
  await page.screenshot({path:'.work/'+id+'_browser.png'});await page.close();
 }
 fs.writeFileSync('Browser.csv',rows.join('\n')+'\n');
}finally{await browser.close()}
