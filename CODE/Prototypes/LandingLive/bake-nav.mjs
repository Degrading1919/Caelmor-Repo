// Derive collision from the reviewed visual modules offline, not from a player's browser.
// Run from LandingLive with Edge and npm dependencies installed. No server or port needed.
import { chromium } from 'playwright-core';
import { readFile, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';

const browser = await chromium.launch({channel:'msedge',args:['--enable-gpu']});
try {
  const page = await browser.newPage({viewport:{width:800,height:450}});
  page.on('pageerror', e=>console.error(e.message));
  const change=(source,needle,insertion)=>{
    if(!source.includes(needle)) throw new Error('Whisperflow changed. Inspect '+needle);
    return source.replace(needle,insertion);
  };
  await page.route('**/*', async route=>{
    const {origin,pathname}=new URL(route.request().url());
    const file=pathname.slice(1)||'index.html';
    if(origin!=='http://landing.test'||!/^([a-z]+\.(js|bin|html)|node_modules\/three\/[\w/.-]+\.js)$/.test(file)||file.includes('..'))
      return route.abort();
    const path=file.startsWith('node_modules/')?file:'../Whisperflow/'+file;
    if(file==='bend.bin')return route.fulfill({path,contentType:'application/octet-stream'});
    let body=await readFile(path,'utf8');
    if(file==='world.js'){
      body=change(body,'window.lab={','window.lab={blocks,H,seat,bank,');
    }
    // Collect post pairs and distant trunks that the first art build omitted from its local hit test.
    if(file==='yard.js') body=change(body,'last=[X,y,Z];','if(last)window.fences.push([last[0],last[2],X,Z]);last=[X,y,Z];');
    if(file==='grove.js')body=change(body,'block(x,z,r*1.15,r*1.15);','block(x,z,r*1.15,r*1.15);')
      .replace('if(detail){\n block(x,z,r*1.15,r*1.15);','block(x,z,r*1.15,r*1.15);\n if(detail){');
    await route.fulfill({body,contentType:file==='index.html'?'text/html':'text/javascript'});
  });
  await page.addInitScript(()=>{window.fences=[]});
  await page.goto('http://landing.test/?review');
  await page.waitForFunction(()=>window.ready,null,{timeout:45000});
  const {values,stats}=await page.evaluate(()=>{
    window.lab.freeze=true;
    const {seat,bank,blocks,district,poi}=window.lab;
    const w=521,h=336,scale=5,x0=-52,z0=-59,grid=new Uint8Array(w*h);
    const radius=.38+.025+Math.SQRT2/(2*scale); // PlayableHost radius + skin + cell corner
    if(window.fences.length<30 || blocks.length<220)throw Error('Missing rail or trunk blockers.');
    // Close the handrail over the chalk game, low stone walls and store apron gaps.
    const lines=[...window.fences,[-13,-4.62,-10.8,-4.64],[-10.8,-4.64,-8.7,-4.98]];
    const walls=[[-29,-12,-26,-23],[-10,-24,-6,-18],[26,-7,40,-10],[14,-24,25,-23],[-28,-23,-37,-28]];
    const team=district.actors.filter(o=>/^(cart|horse)_/.test(o.name)).map(o=>{
      const c=Math.cos(o.rotation.y),s=Math.sin(o.rotation.y),cart=o.name.startsWith('cart');
      return [o.position.x,o.position.z,c,s,cart?1.18:.59,cart?1.6:1.76];
    });
    if(team.length!==8)throw Error('Cart team changed');
    function intersects(lines,x,z,offset){
      for(const [a,b,c,d] of lines){
        const u=c-a,v=d-b,t=Math.max(0,Math.min(1,((x-a)*u+(z-b)*v)/(u*u+v*v)));
        if((x-a-u*t)**2+(z-b-v*t)**2 < (radius+offset)**2)return true;
      }
      return false;
    }
    let steep=0;
    function usable(x,z){
      const dock=Math.abs(x-4)<.32&&z<6.94&&z>=-1.5;
      if(!dock&&z>bank(x)-.48)return false;
      for(const [a,b,dx,dz] of blocks)
        if(Math.abs(x-a)<dx+radius&&Math.abs(z-b)<dz+radius)return false;
      for(const [a,b,c,s,dx,dz] of team)
        if(Math.abs((x-a)*c-(z-b)*s)<dx+radius&&Math.abs((x-a)*s+(z-b)*c)<dz+radius)return false;
      if(intersects(lines,x,z,.078)||intersects(walls,x,z,.29))return false;
      // The known ramp and dock are represented by seat(), not just by the soil underneath.
      // Reject abrupt terrain steps and deep water, leaving ordinary raised thresholds usable.
      const y=seat(x,z);
      if(y<.035)return false;
      for(const [u,v] of [[.2,0],[-.2,0],[0,.2],[0,-.2]])
        if(Math.abs(y-seat(x+u,z+v))>.255){steep++;return false}
      return true;
    }
    const id=(x,z)=>Math.round((z-z0)*scale)*w+Math.round((x-x0)*scale);
    for(let j=0;j<h;j++)for(let i=0;i<w;i++)grid[j*w+i]=+usable(x0+i/scale,z0+j/scale);
    // Keep the component reachable from the original walker's starting point.
    let queue=[id(-3.7,-2)];
    if(!grid[queue[0]])throw Error('Start invalid');
    grid[queue[0]]=2;
    for(let i=0;i<queue.length;i++){
      const k=queue[i];
      for(const l of [k-w,k+w,k-1,k+1])if(grid[l]===1&&Math.abs(k%w-l%w)<=1){grid[l]=2;queue.push(l)}
    }
    const bits=new Uint8Array(Math.ceil(w*h/8));
    for(let k=0;k<grid.length;k++)if(grid[k]===2)bits[k>>3]|=1<<(k&7);
    const arrivals=poi.map(([name,x,z])=>[name,grid[id(x,z)]===2]);
    return {values:[...bits],stats:{w,h,scale,x0,z0,proxies:blocks.length,rails:lines.length,steep,reachable:queue.length,arrivals}};
  });
  const bytes=Buffer.from(values);
  console.log({...stats,bytes:bytes.length,sha256:createHash('sha256').update(bytes).digest('hex')});
  await writeFile('walkable.bin',bytes);
} finally {await browser.close()}
