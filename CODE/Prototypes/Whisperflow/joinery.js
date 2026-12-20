// Joinery for the five riverside buildings. Metres in local Y-up coordinates, village side +Z.
// All geometry, lettering, wood grain and dyes are generated here.
import * as T from 'three';
const {sin,cos,PI,hypot,abs,pow}=Math;
const V=p=>new T.Vector3(...p);
const paints=new Map(),families=new Map();
function seeded(n) {
  return ()=>((n=Math.imul(1664525,n)+1013904223>>>0)/4294967296);
}
function surface(name,color,detail) {
  const c=document.createElement('canvas'); c.width=512;c.height=512;
  const g=c.getContext('2d');g.fillStyle=color;g.fillRect(0,0,512,512);
  detail(g,seeded(135));
  const map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace;
  map.wrapS=map.wrapT=T.RepeatWrapping;map.anisotropy=4;map.name=name;
  return map;
}
function palette() {
  if(paints.size)return;
  function paint(name,map,color,roughness=.92){
    let m=new T.MeshStandardMaterial({map,color,roughness,side:T.DoubleSide});
    m.name='Landing_'+name;paints.set(name,m);
  }
  const wood=surface('Cleft grain','#d1bba1',(g,r)=>{
    // Run fibers vertically past knots, then cut the surface with split checks.
    for(let i=0;i<1650;i++){
      let x=r()*512,y=r()*512;
      g.strokeStyle=i%3?'#331309':'#fffce0';
      g.globalAlpha=.025+r()*.17;g.lineWidth=.35+r()**4*7;
      g.beginPath();
      for(let j=0,n=2+r()*32;j<n;j++){
        let h=y+j*5;
        let q=x+sin(h*.018+x*.03)*2+sin(h*.009+x*.05)*3;
        for(let [a,b] of [[90,70],[376,327],[212,214]]){
          const dx=x-a,dy=h-b;q+=Math.sign(dx)*10*Math.exp(-dx*dx/700-dy*dy/2600);
        }
        g.lineTo(q,h);
      }
      g.stroke();
    }
    for(let [a,b] of [[90,70],[376,327],[212,214]]){
      g.fillStyle='#371f12';g.globalAlpha=.4;g.beginPath();g.ellipse(a,b,5,10,.18,0,2*PI);g.fill();
    }
    for(let i=0;i<65;i++){
      const x=r()*512,y=r()*512;
      g.fillStyle=i%3?'#412616':'#ffffcf';g.globalAlpha=.18*r();
      g.fillRect(x,y,.7+r()*4,20+r()*148);
    }
    for(let i=0;i<1800;i++){
      g.fillStyle=i%2?'#3e2018':'#fff4dd';g.globalAlpha=.12*r();
      g.fillRect(r()*512,r()*512,.4+r()*2,r()*20);
    }
  });
  const cloud=surface('Lime and silt','#eddfc2',(g,r)=>{
    for(let i=0;i<19000;i++){
      g.fillStyle=i%3?'#574939':'#fffff3';g.globalAlpha=.015+.16*r()**3;
      g.beginPath();g.arc(r()*512,r()*512,i<1200?3+r()*15:.35+1.6*r(),0,2*PI);g.fill();
    }
  });
  const fiber=surface('Spun rush','#dfcaa0',(g,r)=>{
    for(let n=0;n<13000;n++){
      g.fillStyle=n%2?'#573a1b':'#ffe6c2';g.globalAlpha=.14+r()*.16;
      g.fillRect(r()*512,r()*512,.7+2*r(),r()*19);
    }
  });
  for(let [k,t] of Object.entries({post:0x937e75,tar:0x574c4b,board:0xc4aa92,
    worn:0xb6a299,cork:0xddbd88,dye:0x995249,cedar:0x978479,peat:0x7d706b,
    bark:0x736662,ash:0xb3a79f,grey:0x918c86,leaf:0x7e8058,reed:0xe2c87b})){
    paint(k,wood,t);
  }
  const shake=surface('Weathered shakes','#948673',(g,r)=>{
    for(let i=0;i<3500;i++){
      g.strokeStyle=i%2?'#ffebc7':'#272829';g.globalAlpha=.06+.18*r();g.lineWidth=1+r()*6;
      const x=r()*512,y=r()*512;
      g.beginPath();g.moveTo(x,y);g.lineTo(x+r()*10,y+r()**4*350);g.stroke();
    }
    const shadow=g.createLinearGradient(0,0,0,512);
    shadow.addColorStop(0,'#130e0bc9');shadow.addColorStop(.42,'#31232414');
    shadow.addColorStop(.82,'#dbdbd000');shadow.addColorStop(1,'#fff4d25a');
    g.fillStyle=shadow;g.globalAlpha=1;g.fillRect(0,0,512,512);
    for(let j=0;j<5;j++){
      const x=r()*512,y=r()*512;
      for(let i=0;i<130;i++){
        g.fillStyle=i%3?'#a6a68b':'#3d4423';g.globalAlpha=r()*.42;
        g.beginPath();g.arc(x+(r()-.5)*164,y+(r()-.5)*230,r()*12,0,2*PI);g.fill();
      }
    }
    for(let j=0;j<5;j++){
      let x=r()*510;
      g.strokeStyle='#140e09';g.globalAlpha=.48;g.lineWidth=4;g.beginPath();g.moveTo(x,512);g.lineTo(x-6,440);g.lineTo(x-4,325+r()*110);g.stroke();
    }
  });
  for(let [k,t] of Object.entries({wet:0x9baec5,slateGrey:0xc6d0dd,lichen:0xa2a576,moss:0xc1c384,
    straw:0xf4ddbb,weather:0xd5cabd,boot:0x8c96a4}))paint(k,shake,t);
  paint('glow',null,0xffcc76);paints.get('glow').emissive.setHex(0xff8e23);paints.get('glow').emissiveIntensity=2.7;
  for(let [k,t] of Object.entries({stone:0xa2a096,lime:0xeee1c6,
    smoke:0x69645b,iron:0x413f40,brass:0xd9a25d,red:0xbc5b31})){
    paint(k,cloud,t,k==='brass'?.5:.91);
  }
  for(let [k,t] of Object.entries({hemp:0xdabf8e,woad:0x579baf,flax:0xfff3d3,
    rust:0xce6040,wheat:0xf1c062})){paint(k,fiber,t);}
  const slate=surface('Crossing slate','#232d31',(g,r)=>{
    for(let j=0;j<280;j++){
      g.fillStyle='#b8cfc1';g.globalAlpha=.035*r();
      g.fillRect(0,r()*512,r()*512,r()*26);
    }
    g.globalAlpha=1;g.textAlign='center';g.fillStyle='#f8ecd3';
    g.font='bold 76px Georgia';
    function chalk(word,cx,y,spacing){
      for(let i=0;i<word.length;i++){
        g.save();
        g.translate(cx+(i-(word.length-1)/2)*spacing,y+(r()-.5)*9);
        g.rotate((r()-.5)*.118);
        g.fillText(word[i],0,0,spacing-1);g.restore();
      }
    }
    chalk('CROSSING',256,117,55);
    g.font='bold 108px Georgia';chalk('SHUT',256,234,86);
    g.font='bold 34px Georgia';g.fillText('— BY THE RIVER',256,297);
    for(let n=0;n<2;n++){
      g.strokeStyle='#d7cfc2';g.lineWidth=2;g.beginPath();
      for(let i=0;i<400;i++)g.lineTo(56+i,382+n*17+9*sin(i*.064));g.stroke();
    }
    for(let j=0;j<10500;j++){g.globalAlpha=r()*.74;g.fillStyle='#242f31';g.fillRect(r()*512,r()*512,r()*6,r()*4);}
  });paint('slate',slate,0xffffff);
  const writ=surface('Emergency writ','#ffedc7',g=>{
    g.textAlign='center';g.strokeStyle='#9a512c';g.lineWidth=5;g.strokeRect(20,20,472,472);
    g.fillStyle='#482f20';g.font='bold 130px Georgia';g.fillText('OPEN',255,173);
    g.font='bold 44px Georgia';g.fillText('UNDER EMERGENCY',255,251,430);
    g.fillText('PROVISION',255,317);
    g.beginPath();g.fillStyle='#942d18';g.arc(258,395,44,0,2*PI);g.fill();
    g.fillStyle='#fae8b1';g.font='bold 40px Georgia';g.fillText('W',258,410);
  });paint('writ',writ,0xffffff);
}
export function build(kind){
  palette();
  const root=new T.Group();root.name='Landing_'+kind;
  const rnd=seeded({toll:832,crew:340,grain:517,boat:277,hut:577}[kind]),j=d=>(rnd()-.5)*2*d;
  const pick=a=>a[Math.floor(rnd()*a.length)],S=[-1,1];
  const planks=['board','worn','worn','ash','post'];
  function put(m,geo,x=0,y=0,z=0){
    const o=new T.Mesh(geo,paints.get(m));
    o.name=kind+'_'+m;o.position.set(x,y,z);o.castShadow=true;o.receiveShadow=true;
    root.add(o);return o;
  }
  function box(m,x,y,z,w,h,d){
    const o=put(m,new T.BoxGeometry(w,h,d),x,y,z);
    return o;
  }
  function ring(m,x,y,z,r,t,level=false){
    const o=put(m,new T.TorusGeometry(r,t,5,18),x,y,z);if(level)o.rotation.x=PI/2;return o;
  }
  function cyl(m,x,y,z,r,h,rt=r,n=10){
    return put(m,new T.CylinderGeometry(rt,r,h,n),x,y,z);
  }
  function rope(m,r,...p){
    put(m,new T.TubeGeometry(new T.CatmullRomCurve3(p.map(V)),p.length*3,r,5,false));
  }
  // V follows the grain and the cut begins in a different part of the board.
  function beam(m,a,b,w,d=w){
    const dir=V(b).sub(V(a)),h=dir.length();
    const o=put(m,new T.BoxGeometry(w,h,d));
    const uv=o.geometry.attributes.uv;
    const u0=abs(sin(a[0]*4+a[2]*2.83+a[1]*7.07)),v0=abs(sin(b[2]*6.82+b[1]*3.164+b[0]*11));
    for(let k=0;k<uv.count;k++)uv.setXY(k,uv.getX(k)*w*.91+u0,uv.getY(k)*h*.45+v0);
    const up=dir.normalize();
    let right=abs(up.z)>.95?new T.Vector3(1,0,0):up.clone().cross(new T.Vector3(0,0,1)).normalize();
    const back=right.clone().cross(up).normalize();
    right.crossVectors(up,back);
    o.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(right,up,back));
    o.position.copy(V(a).lerp(V(b),.5));return o;
  }
  function sheet(m,p,uv=[0,0,1,0,1,1,0,1]){
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute(p.flat(),3));
    g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
    g.setIndex([0,1,2,2,3,0]);g.computeVertexNormals();return put(m,g);
  }
  function foot(x,z,h){
    for(let i=0;i<3;i++)box(i===0?'smoke':'stone',x,j(.015)-.16+i*.18,z,.55-i*.04,.195,.51-i*.046).rotation.y=j(.13);
    beam('post',[x,.22,z],[x,h,z],.246);
    box('tar',x,.43,z,.278,.286,.28);
    for(let y of [.53,h-.195])box('iron',x,y,z,.289,.053,.292);
    for(let y of [.53,h-.195,h-.55])cyl('iron',x,y,z+.148,.032,.038,.033,7).rotation.x=PI/2;
  }
  function floor(w,d,mid,gate){
    for(let i=0,n=Math.ceil(d/.275);i<n;i++){
      let z=-d*.5+d*(i+.5)/n;
      beam(pick(planks),[-w*.5,.133,z],[w*.5,.133+j(.005),z],.11,d/n-.009);
    }
    for(let x=-w*.49;x<w*.55;x+=w/6)beam('tar',[x,.014,-d*.5],[x,.014,d*.5],.17,.16);
    beam('post',[-w*.5,.054,d*.5],[w*.5,.054,d*.5],.19,.179);
    for(let i=0;i<8;i++){
      let z=d/2+.083+i*.172,y=.138-i*.027;
      beam(pick(planks),[mid-gate/2+j(.025),y,z],[mid+gate/2+j(.025),y,z],.095,.18).rotateY(.148);
    }
    for(let s of S){
      let x=mid+s*gate*.38;beam('tar',[x,.049,d/2],[x,-.157,d/2+1.38],.142,.096);
    }
  }
  function infill(x1,x2,z,y1,y2,dark=false){
    const n=Math.ceil((x2-x1)/.232);
    for(let i=0;i<n;i++){
      box(dark?pick(['bark','post','tar']):pick(planks),x1+(i+.5)*(x2-x1)/n,(y1+y2)*.5+j(.012),z,(x2-x1)/n-.007,y2-y1,.076);
    }
    for(let y of [y1,y2])beam('post',[x1,y,z],[x2,y,z],.145,.164);
  }

  // A stack of individual shakes covers a dark boarding field. Each butt has a visible
  // lip, narrow end-grain, a little twist and separate UVs for the lap weathering.
  function roof(x,z,w,d,top,rise,turned=false,lean=false){
    const loc=(a,y,b)=>turned?[x+b,y,z+a]:[x+a,y,z+b];
    const e=top-rise;
    const L=lean?w:w*.5;
    const count=Math.round(hypot(L,rise)/.385);
    const sag=(a,b)=>-.093*(1-(b*2/d)**2)-.087*sin(PI*a/L);
    const field=kind==='crew'?['weather','boot','slateGrey','weather','wet','straw','weather']:
      ['wet','boot','slateGrey','slateGrey','weather','weather','wet','weather','straw'];
    for(let s of lean?[1]:S){
      function at(a,b,h=0){return loc(a*s,top-rise*a/L+sag(a,b)+h,b);}
      for(let i=0;i<9;i++){
        const b=d*(i/9-.5),t=b+d/9;
        for(let q=0;q<4;q++){
          let a=L*q/4,c=L*(q+1)/4;
          sheet('tar',[at(a,b,-.023),at(c,b,-.023),at(c,t,-.023),at(a,t,-.023)]);
        }
        beam('tar',at(L-.057,b,-.053),at(L-.057,t,-.053),.135,.165);
      }
      for(let j=0;j<7;j++){
        let b=d*(j/6-.5);
        beam('post',at(0,b,-.199),at(L+.14,b,-.16),.158,.171);
        if(j===0||j===6){
          for(let q=0;q<4;q++){
            const a=q*L/4,c=(q+1)*L/4;
            sheet('post',[at(a,b,-.209),at(c,b,-.209),at(c,b,.044),at(a,b,.044)]);
          }
          beam('board',at(-.16,b,.05),at(L+.16,b,.029),.125,.11);
          for(let u of [.15,.52,.88]){
            const p=at(u*L,b+Math.sign(b)*.092,-.064);
            box('iron',...p,.047,.047,.045);
          }
        }
      }
      for(let row=0;row<count;row++){
        const arm=L*row/count,bottom=L*(row+1)/count;
        const base=-d/2;
        for(let b=base;b<d/2-.008;){
          let t=Math.min(b+(b===base&&row%2?.21:.328)+j(.063),d/2);
          if(t>d/2-.132)t=d/2;
          let n=bottom+.056+j(.038),r=.086+j(.022),blend=sin(row*.66+b*1.48)+sin(b*1.49-row*.37)+j(.25);
          let m=blend>1.19?pick(['lichen','moss','lichen','weather']):pick(field);
          const p=at(n,b,r),q=at(n+j(.031),t-.007,r+j(.02)),u=at(arm,b,.031),v=at(arm,t-.007,.032);
          sheet(m,[p,q,v,u]);
          sheet('bark',[p,q,[q[0],q[1]-.046,q[2]],[p[0],p[1]-.046,p[2]]]);
          b=t;
        }
      }
    }
    if(!lean){
      for(let j=0;j<7;j++){
        const b=d*(j/7-.5),t=b+d/7;
        beam('grey',loc(0,top+sag(0,b)+.08,b-.035),loc(0,top+sag(0,t)+.08,t+.03),.207,.176);
      }
      for(let s of S){
        const b=s*d*.5;
        beam('post',loc(-w*.47,e+.159,b),loc(w*.47,e+.159,b),.202,.192);
        beam('post',loc(0,e+.11,b),loc(0,top-.058,b),.158);
        if(kind!=='boat'&&kind!=='grain'){
          const half=w*.5-.26;
          for(let i=0;i<21;i++){
            const a=half*((i+.5)/10.5-1),h=rise*(1-abs(a)/L)-.09;
            if(h>.11){
              const p=loc(a,e+.11+h*.5,b-s*.098);
              box(pick(planks),...p,turned?.089:half/10.5-.006,h,turned?half/10.5-.006:.089);
            }
          }
        }
        for(let k of S)beam('post',loc(k*.03,e+.133,b),loc(k*w*.238,e+rise*.47,b),.103,.112);
      }
    }
  }
  function lantern(x,y,z){
    beam('post',[x,y+.46,z-.855],[x,y+.48,z+.086],.087);
    ring('iron',x,y+.338,z,.111,.019);
    cyl('iron',x,y+.204,z,.246,.143,.078,6);
    cyl('glow',x,y-.044,z,.142,.35,.173,6);
    cyl('iron',x,y-.242,z,.126,.077,.194,6);
    for(let i=0;i<6;i++){
      let a=i*PI/3;
      beam('iron',[x+.15*sin(a),y-.24,z+.15*cos(a)],[x+.183*sin(a),y+.135,z+.183*cos(a)],.021);
    }
  }
  function barrel(x,z,y=.019){
    cyl('post',x,y+.207,z,.268,.416,.322,14);
    cyl('board',x,y+.618,z,.322,.407,.268,14);
    for(let h of [.066,.29,.556,.76]){
      let r=.277+.054*(1-abs(h-.41)/.41);
      cyl('iron',x,y+h,z,r,.049,r,14);
    }
    for(let i=0;i<14;i++){
      let a=i*2*PI/14;
      beam('tar',[x+.268*sin(a),y,z+.268*cos(a)],[x+.322*sin(a),y+.41,z+.322*cos(a)],.009);
      beam('tar',[x+.322*sin(a),y+.41,z+.322*cos(a)],[x+.266*sin(a),y+.821,z+.266*cos(a)],.009);
    }
  }
  function stack(x,z,y,w){
    for(let j=0;j<4;j++){
      let n=w-(j>1?1:0);
      for(let i=0;i<n;i++){
        const r=.11+rnd()*.02,t=.67+rnd()*.2,cx=x+(i-n/2+.5)*.253,cy=y+.124+j*.229;
        cyl('tar',cx,cy,z,r,t,r*.97,8).rotation.x=PI*.5;
        cyl('cork',cx,cy,z+t/2,r*.81,.014,r*.81,8).rotation.x=PI*.5;
      }
    }
  }
  function frame(x,w,d,h,closed=true){
    for(let s of S){
      const a=x+s*w*.5;
      for(let b of [-d/2,0,d/2]){
        foot(a,b,h);
        for(let k of S){
          if(b*k<=0)beam('post',[a,h-.91,b],[a,h-.109,b+k*.88],.152);
        }
        beam('post',[a,h-1.02,b],[a-s*.94,h-.146,b],.15,.184);
      }
      beam('post',[a,h,-d/2-.47],[a,h,d/2+.47],.211,.21);
      beam('post',[x-w*.5-.24,h-.094,d*s*.5],[x+w*.5+.24,h-.094,d*s*.5],.213,.211);
      if(closed && !(kind==='crew'&&s===1)){
        box('lime',a,h*.5,0,.141,h-.13,d);
        for(let i of [-1,1])beam('post',[a+s*.081,.52,i*d*.476],[a+s*.081,h-.066,0],.117);
        for(let y of [.34,.568])box('post',a,y,0,.201,.216,d);
      }
    }
    if(closed)infill(x-w/2,x+w/2,-d/2,.216,h-.185);
  }
  function toll(){
    const h=2.71;
    for(let z of [-1.76,1.76]){
      for(let x of [-2.87,0,2.87]){
        foot(x,z,h);
        for(let s of S)if(x*s<=0)beam('post',[x,1.845,z],[x+.727*s,2.64,z],.156);
      }
      beam('post',[-3.459,h,z],[3.459,h,z],.212,.188);
    }
    for(let x of [-2.87,2.87]){
      for(let i=0;i<15;i++) box(pick(planks),x,1.388,(i-7)*.237,.14,2.36,.23);
      for(let y of [.28,2.491])box('post',x,y,0,.198,.186,3.61);
      beam('board',[x+Math.sign(x)*.089,.503,-1.69],[x+Math.sign(x)*.089,2.381,1.63],.158);
    }
    infill(-2.9,2.9,-1.72,.12,h-.2,true);
    infill(-2.86,2.86,1.72,.083,1.005);
    for(let x of [-1.92,-1.1,-.206]){
      box('board',x,1.239,-.022,.784,.164,.878);
      for(let dx of [-.276,.276])box('tar',x+dx,.57,0,.128,1.14,.487);
    }
    box('worn',-1.44,1.045,1.891,3.03,.118,.492);
    for(let x of [-2.616,-.221]){
      beam('post',[x,.727,1.754],[x,1.037,2.054],.117);
      beam('tar',[x,1.855,1.771],[x+(x<-1?.464:-.464),2.315,1.771],.114,.124);
    }
    for(let i=0;i<5;i++){
      const x=-1.081+i*.128;
      box(pick(['dye','woad','cork']),x,1.489,.21,.119,.327,.277);
      for(let y of [1.372,1.581])box('brass',x,y,.351,.113,.013,.016);
    }
    for(let i=0;i<4;i++){
      const x=-1.711+j(.029),y=1.12+.024*i;
      box(i===0?'dye':'flax',x,y,1.922,.497,.021,.273).rotation.y=j(.17);
    }
    cyl('iron',-1.251,1.168,1.894,.081,.132,.047,8);
    beam('cork',[-1.246,1.186,1.893],[-1.135,1.488,1.842],.014);
    sheet('flax',[[-1.188,1.345,1.862],[-1.199,1.433,1.843],[-1.091,1.544,1.861],[-1.117,1.435,1.871]]);
    ring('brass',-.642,1.113,1.977,.083,.016,true);
    infill(-2.84,.055,1.73,2.23,2.54,true);
    box('smoke',1.432,1.61,1.803,2.71,1.791,.182);
    for(let i=0;i<4;i++)box(pick(planks),1.43,.886+i*.496,1.918,2.72,.477,.083);
    box('tar',1.42,1.625,2.008,1.588,1.517,.111);
    sheet('slate',[[.69,.932,2.071],[2.15,.932,2.071],[2.15,2.32,2.071],[.69,2.32,2.071]]);
    sheet('writ',[[1.63,.914,2.095],[2.524,.823,2.099],[2.602,1.68,2.091],[1.71,1.773,2.09]]);
    box('brass',2.1,1.68,2.096,.051,.051,.047);
    for(let x of [.727,2.105]){
      cyl('iron',x,2.28,2.077,.024,.032,.022,7).rotation.x=PI/2;
    }
    for(let x of [-2.67,-1.75,-.68]){
      box('worn',x,.501,-.432,.12,1.18,.915);
      beam('tar',[x,.234,-.406],[x,1.154,.315],.094);
    }
    for(let a of [-1,1]){
      let x=a*2.91;
      for(let i=0;i<5;i++){
        const z=-1.454+i*.738;
        box('stone',x,.095,z,.258,.258,.728).rotation.y=j(.034);
      }
      // Damp lower boards protect the door end from cart ruts and splash.
      for(let y of [.294,.473])box('tar',a*2.966,y,0,.096,.174,3.553);
    }
    box('flax',.424,1.631,2.011,.402,.789,.016).rotation.z=.08;
    for(let i=0;i<10;i++)box('smoke',.42,1.388+i*.049,2.028,.18+rnd()*.12,.011,.012).rotation.z=.07;
    for(let i=0;i<4;i++){
      let z=-1.03+.237*i;
      beam(pick(planks),[3.247+j(.033),.007,z],[2.957,1.556+j(.194),z+.238],.078,.225);
    }
    beam('board',[3.238,.025,.182],[2.931,2.337,.649],.058);
    beam('post',[3.286,.035,.323],[2.947,2.242,.842],.069);
    beam('cork',[2.769,1.698,.826],[3.094,1.754,.826],.047);
    for(let k=0;k<3;k++){
      const o=ring('hemp',3.011+k*.036,1.401,.938,.347,.019);
      o.rotation.y=1.568;o.scale.x=.61;
    }
    lantern(-2.87,1.967,2.5);
    roof(0,0,5.011,7.05,4.38,1.726,true);
    for(let x of [-2.51,-1.91])barrel(x,2.04+j(.116));
    barrel(2.5,-.82);
  }

  function oar(x,z){
    const a=[x,.011,z],b=[x+.221,2.556,z-.279];
    beam('cork',a,b,.069);
    beam('board',a,[x+.064,.807,z-.078],.165,.068);
    for(let k=0;k<2;k++)beam('dye',[x+.023,.329+k*.079,z-.024],[x+.029,.376+k*.079,z-.029],.17,.076);
  }
  function sail(){
    // Gathered bolt of woad sailcloth with a patch and two undyed selvedge bands.
    function p(i,n){
      let a=i/24,f=n/16;
      return [1.08+a*1.75+.062*f,2.361-.151*sin(a*PI)-f*(1.33-.162*a+.045*sin(13*a)),
        2.392+.076*sin(33*a+f*.579)+.043*f*f];
    }
    for(let i=0;i<24;i++)for(let n=0;n<16;n++){
      let m=(n===14||n===11)?'flax':i>=5&&i<10&&n>=4&&n<8?'rust':'woad';
      sheet(m,[p(i,n+1),p(i+1,n+1),p(i+1,n),p(i,n)]);
      if(n===15) {
        const b=p(i,n+1);
        beam('hemp',b,[b[0]+j(.03),b[1]-.069+j(.041),b[2]],.012);
      }
    }
    for(let x of [1.08,2.833]){
      ring('hemp',x,2.404,2.395,.102,.017);
      beam('cork',[x,2.482,2.11],[x,2.498,2.562],.051);
    }
  }
  function crew(){
    floor(8.756,5.656,-1.486,2.258);
    frame(-1.9,4.873,5.372,3.151);
    roof(-1.9,0,5.988,6.85,5.493,2.447);
    // Leave the party wall open to the workbench.
    for(let z of [-2.658,0,2.164]){
      foot(4.315,z,2.54);
      beam('post',[.461,2.479,z],[4.567,2.479,z],.205);
      beam('post',[4.305,1.647,z],[3.52,2.439,z],.134);
      beam('post',[.608,2.4,z],[.608,3.239,z],.177);
    }
    beam('post',[4.315,2.528,-3.07],[4.315,2.528,2.724],.231);
    roof(.45,-.164,4.55,5.974,3.321,.903,false,true);
    infill(.536,4.314,-2.652,.142,2.339);
    for(let i=0;i<22;i++)box(pick(planks),4.315,.75,-2.54+i*.219,.099,1.089+j(.044),.213);
    for(let y of [.44,1.184])box('post',4.314,y,-.247,.173,.127,4.8);
    infill(-4.3,-2.61,2.698,.242,1.223);
    infill(-.381,.53,2.698,.243,1.218);
    for(let x of [-2.61,-.381])box('board',x,.751,2.698,.195,1.243,.189);
    for(let x of [-3.826]){
      for(let z of [-2,.27,1.693])box('post',x,.474,z,.615,.558,.155);
      box('worn',x,.762,.16,.722,.136,4.407);
    }
    box('tar',-1.9,3.828,3.387,1.392,.738,.116);
    for(let i=0;i<5;i++)box('worn',-1.9,3.533+.135*i,3.486,1.284,.061,.138).rotation.x=.27;
    for(let s of S){
      beam('worn',[-1.9+s*.559,5.119,3.384],[-1.9-s*.263,5.831,3.384],.117);
      box('post',-1.9+s*.699,3.839,3.482,.091,.871,.113);
    }
    for(let i=0;i<5;i++)rope('rust',.025,[-1.883,5.526,3.456],[-1.95+j(.08),5.271,3.543],[-1.84+j(.1),4.882+j(.168),3.554]);
    beam('worn',[-3.51,1.013,2.716],[-3.51,1.87,2.716],.107);
    beam('board',[-3.51,1.729,2.686],[-3.51,1.82,3.264],.079);
    for(let i=0;i<5;i++)ring('hemp',-3.493,1.313,2.89+.047*i,.46+j(.027),.028).scale.x=.683;
    rope('hemp',.022,[-3.15,1.421,3.091],[-3.168,1.08,3.09],[-3.23,.38,3.156]);
    cyl('iron',-3.23,.318,3.156,.065,.161,.033,7);
    for(let x of [1.48,3.664])for(let z of [1.144,1.877])box('post',x,.678,z,.141,.991,.126);
    for(let i=0;i<4;i++)box('worn',2.574,1.219,1.035+i*.308,2.992,.133,.298);
    stack(2.587,1.552,.195,9);
    sail();
    beam('board',[3.41,1.397,2.243],[3.883,.619,2.383],.216,.091);
    beam('cork',[2.538,1.352,1.589],[4.128,1.352,1.769],.074);
    barrel(3.627,-.65,.188);
    // A split skiff oar in two pieces, left beside the repair bench.
    beam('worn',[3.395,1.406,2.253],[4.02,.295,2.428],.087);
    for(let i=0;i<3;i++){
      beam('cork',[3.396+i*.027,1.391,2.253],[3.355+i*.038,1.481+j(.043),2.25],.022);
    }
    beam('board',[3.984,.425,2.425],[4.087,.213,2.441],.229,.083);
    for(let n=0;n<2;n++){
      const f=.534+.067*n;
      beam('dye',[3.41+f*.473,1.397-f*.778,2.243+f*.14],[3.41+(f+.039)*.473,1.397-(f+.039)*.778,2.243+(f+.039)*.14],.224,.099);
    }
    for(let x of [-2.973,-2.72]){
      const h=1.262;
      beam('cork',[x,1.14,2.722],[x,1.703,2.856],.047);
      cyl('bark',x,h+.182,2.826,.129,.389,.082,8).rotation.x=.105;
      cyl('post',x,h+.05,2.81,.132,.058,.136,8);
      beam('bark',[x,h+.396,2.832],[x,h+.441,3.057],.171,.154);
      beam('tar',[x,h+.488,2.796],[x,h+.517,3.088],.183,.049);
      box('iron',x,h+.475,2.801,.183,.077,.116);
      for(let k=0;k<2;k++)box('hemp',x,h+.311+k*.04,2.924,.104,.016,.019);
    }
    box('tar',-2.982,1.489,2.937,.044,.131,.015).rotation.z=-.286;
    for(let i=0;i<3;i++){
      const x=-1.08-i*.75;
      beam('post',[x,1.95,-2.671],[x,2.014,-2.299],.071);
      for(let k=0;k<=i;k++)ring('hemp',x,1.536,-2.502+.042*k,.453+j(.048),.021).scale.x=.61;
    }
  }
  function hut(){
    frame(-.772,4.426,4.173,2.864);
    roof(-.772,0,5.457,5.296,4.795,2.052);
    box('lime',-.758,1.364,2.086,4.42,2.663,.19);
    box('post',-.758,.173,2.086,4.48,.302,.267);
    for(let x of [.641])box('post',x,1.312,2.155,1.321,2.39,.128);
    infill(.142,1.156,2.23,.135,2.373);
    for(let h of [.453,1.892])box('iron',.411,h,2.298,.574,.065,.044);
    ring('iron',1,1.18,2.332,.072,.017);
    box('lime',-1.722,1.37,2.23,1.369,2.514,.072);
    for(let row=0;row<2;row++){
      for(let k=0;k<8;k++){
        box(pick(['stone','stone','worn']),-2.739+k*.354+j(.009),.104+row*.205+j(.009),2.226,.349,.209,.297).rotation.y=j(.064);
      }
    }
    for(let y of [.479,2.497])beam('post',[-2.96,y,2.251],[.036,y,2.251],.118,.188);
    for(let x of [-2.885,-.452,-.021,1.246]){
      beam('post',[x,.35,2.283],[x,2.646,2.283],.112,.178);
      for(let y of [.51,2.468])cyl('iron',x,y,2.378,.025,.037).rotation.x=PI/2;
    }
    box('tar',-1.722,1.569,2.272,1.111,1.223,.085);
    for(let i=0;i<3;i++)box('post',-2.23+.507*i,1.569,2.374,.093,1.202,.142);
    for(let h of [.938,1.672,2.202])box('worn',-1.722,h,2.368,1.294,.127,.148);
    for(let s of S){
      let x=-1.722+s*.889;
      for(let i=0;i<4;i++)box(pick(['dye','board','dye']),x+(.132*i-.197),1.568,2.315,.124,1.132,.092);
      for(let h of [1.183,1.974])box('post',x,h,2.378,.555,.099,.093);
    }
    for(let i=0;i<14;i++){
      let y=2.808+.188*i;
      box(i>=11?'smoke':'stone',-2.16+j(.019),y,-1.085,.681+j(.021),.192,.719+j(.021)).rotation.y=j(.035);
    }
    box('stone',-2.16,5.413,-1.085,.924,.199,.88);
    for(let dx of [-.172,.172]){
      cyl('dye',-2.16+dx,5.69,-1.085,.15,.41,.117,8);
      cyl('tar',-2.16+dx,5.867,-1.085,.14,.052,.144,8);
    }
    for(let z of [-1.837,1.837]){
      foot(3.132,z,1.963);
      beam('post',[1.392,1.879,z],[3.325,1.879,z],.162);
    }
    beam('post',[3.132,1.965,-2.176],[3.132,1.965,2.176],.174);
    roof(1.399,0,2.061,4.6,2.685,.796,false,true);
    stack(2.261,1.438,.014,5);barrel(3.161,2.252);
  }
  function cargo(x,y,z,turn=0){
    const p=[[0,.15],[.062,.288],[.24,.31],[.485,.29],[.57,.232],[.662,.083],[.761,.132]];
    const g=new T.LatheGeometry(p.map(([h,r])=>new T.Vector2(r,h)),10);
    let v=g.attributes.position;
    for(let i=0;i<v.count;i++)v.setXYZ(i,v.getX(i)+v.getY(i)**3*.142,v.getY(i),v.getZ(i)*.846);
    g.computeVertexNormals();
    const sack=put(pick(['flax','hemp','hemp']),g,x,y,z);sack.rotation.y=turn;
    cyl('tar',x+.045*cos(turn),y+.658,z-.045*sin(turn),.101,.058,.087);
    if(abs(turn)<.17){
      for(let dx of [-.071,0,.071])box('dye',x+dx,y+.328,z+.251,.027,.174,.025);
    }
  }
  function grain(){
    floor(8.657,6.69,0,2.842);frame(0,8.481,6.544,3.491,false);
    roof(0,0,9.937,8.022,6.218,2.819);
    infill(-4.276,4.276,-3.217,.162,1.196,true);
    for(let s of S){
      for(let h of [.469,1.498])box('post',s*4.244,h,0,.146,.172,6.456);
      if(s===1)beam('post',[0,6.02,0],[0,3.357,0],.176);
      beam('post',[s*4.262,2.192,3.283],[s*2.98,3.382,3.283],.124);
    }
    beam('post',[-4.422,3.401,0],[4.422,3.401,0],.177);
    beam('post',[0,5.984,-3.99],[0,5.984,3.99],.212);
    for(let i=0;i<105;i++){
      let x=-2.541+j(1.408),z=1.933+j(1.245);
      beam(pick(['reed','wheat','cork']),[x,.198,z],[x+j(.205),.196,z+j(.192)],.013);
    }
    for(let row=0;row<4;row++)for(let i=0;i<3;i++)for(let k=0;k<(row===3?1:2);k++){
      const x=-3.686+i*.81+j(.037),y=.527+.655*k,z=-1.484+row*1.147+j(.052);
      const g=new T.BoxGeometry(.769,.628,1.113,3,3,3);
      const p=g.attributes.position;
      for(let q=0;q<p.count;q++){
        let a=p.getX(q),b=p.getY(q),c=p.getZ(q),off=sin(26*a+17*b+21*c+x)*.018;
        const t=abs(a)>.31&&abs(b)>.28?.888:1;
        p.setXYZ(q,t*a+off,b*t+off,c*(t*.47+.53)+off);
      }
      g.computeVertexNormals();
      put(pick(['wheat','reed','wheat']),g,x,y,z);
      for(let a of [-.32,.32]){
        box('bark',x,y,z+a,.787,.657,.027);
      }
      for(let h=0;h<12;h++){
        let dx=j(.36);
        beam('reed',[x+dx,y+j(.265),z+.555],[x+dx+j(.086),y+j(.24),z+.563],.021);
      }
    }
    for(let i=0;i<4;i++)for(let k=0;k<4;k++){
      if(k===3&&i===0)continue;
      const x=1.882+.598*i+j(.055),z=.53+k*.528+j(.076);
      cargo(x,.197,z,j(.315));
      if(k<3&&i<3&&!(k===2&&i===0))cargo(x+.291,.786,z+.261,j(.089));
    }
    const start=root.children.length;
    cargo(0,0,0,.026);
    let laid=root.children.slice(start);
    for(let o of laid){
      o.rotateZ(1.239);o.position.applyAxisAngle(new T.Vector3(0,0,1),1.239).add(new T.Vector3(3.68,.423,2.892));
    }
    for(let i=0;i<3;i++)barrel(1.956+i*.728,-1.89+j(.081),.184);
    barrel(-3.69,2.896,.2);
  }
  function boat(){
    frame(0,5.962,4.55,2.721,false);
    roof(0,0,7.082,5.698,4.456,1.849);
    infill(-2.926,2.926,-2.223,.041,2.388,true);
    for(let x of [-1.197,1.197]){
      beam('post',[x,.651,-.916],[x,.651,1.32],.17);
      for(let s of S)beam('worn',[x,.126,.176+s*.904],[x,.655,.176+s*.298],.101);
      for(let z of [-.701,1.14])box('board',x,.334,z,.157,.662,.156);
    }
    function hull(i,k){
      let u=(i-8)/8,shape=1-u*u;
      let a=PI*k/16;
      return [2.558*u,.722+(.413+.324*shape)*sin(a),.026+.27*u+.904*shape*cos(a)];
    }
    for(let i=0;i<16;i++){
      beam('tar',hull(i,8),hull(i+1,8),.118);
      for(let k=0;k<16;k++)sheet(k===1||k===14?'dye':pick(['worn','board','worn']),[hull(i,k),hull(i+1,k),hull(i+1,k+1),hull(i,k+1)]);
      for(let n of [0,2,4,6,10,12,14,16])beam('bark',hull(i,n),hull(i+1,n),n===0||n===16?.128:.032);
    }
    for(let i=0;i<4;i++)oar(-2.56+i*.243,2.553+j(.065));
    barrel(2.426,1.684);barrel(1.831,1.917);
    for(let i=0;i<4;i++){
      let x=-1.907+i*.466;
      beam('board',[x,2.125,-2.228],[x,2.196,-1.969],.055);
      for(let k=0;k<3;k++)ring('hemp',x,1.852,-2.129+k*.042,.36,.024).scale.x=.512;
    }
    for(let s of S)for(let y of [.963,1.889])box('post',s*2.962,y,-.167,.132,.13,4.761);
  }
  ({toll,crew,hut,boat,grain})[kind]();
  // Store material tints and dirt in vertex color. The same map can be batched across
  // unrelated components without an atlas, shader patch or one draw per timber hue.
  const ground=kind==='grain'||kind==='crew'?.188:.026;
  const probe=new T.Vector3();
  for(const o of root.children){
    const paint=o.material,grain=paint.map?.name;
    if(!grain||grain==='Crossing slate'||grain==='Emergency writ')continue;
    const key=grain+'_'+paint.roughness;
    if(!families.has(key)){
      const m=paint.clone();m.color.set(0xffffff);m.name='Landing_'+key;
      m.vertexColors=true;families.set(key,m);
    }
    o.material=families.get(key);
    const pos=o.geometry.attributes.position;
    const values=new Float32Array(pos.count*3);
    const {r,g,b}=paint.color;
    const knots=grain==='Cleft grain';
    const factor=knots?.97+.073*sin(6.333*o.position.x-17.241*o.position.y+5.173*o.position.z):1;
    o.updateMatrix();
    for(let i=0;i<pos.count;i++){
      probe.fromBufferAttribute(pos,i).applyMatrix4(o.matrix);
      const {x,y,z}=probe;
      const lift=Math.max(0,Math.min(1,(y-ground)/.46));
      const moss=(1-lift)*(.27+.14*sin(3.21*x+1.923*z));
      const fade=Math.min(1,1.12-.58*(1-lift)+.06*sin(x*5.32+2.57*z));
      const f=factor*(knots&&y<ground+.017?.78:fade);
      values[i*3]=Math.min(1,r*f*(1-moss*.35));
      values[i*3+1]=Math.min(1,g*f);
      values[i*3+2]=Math.min(1,b*f*(1-moss*.24));
    }
    o.geometry.setAttribute('color',new T.BufferAttribute(values,3));
  }
  return root;
}
