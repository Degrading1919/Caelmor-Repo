// Fairway decking, mooring furniture and ferry cargo. Designed for the quay frame in yard.js.
import * as T from 'three';
const {PI,sin,cos,abs}=Math;
export function dock(){
  let seed=202;
  const rand=()=>((seed=Math.imul(48271,seed)+5347>>>0)/4294967296);
  const j=w=>w*(rand()*2-1), pick=a=>a[Math.floor(rand()*a.length)];
  const group=new T.Group();group.name='Whisperflow_Quay';
  const sides=[-1,1],boards=[0x7b6047,0x827055,0x8c7560,0x695747,0x967453];
  const tar=0x49382f,rush=0xb99d70,iron=0x3e3630;
  function surface(cloth=false){
    let c=document.createElement('canvas');c.width=c.height=512;
    let g=c.getContext('2d');g.fillStyle='#eee7d9';g.fillRect(0,0,512,512);
    for(let i=0;i<5200;i++){
      const x=512*rand(),y=512*rand();
      g.globalAlpha=rand()*(cloth?.16:.33);
      g.fillStyle=i%3?'#36261c':'#fff8ec';
      g.fillRect(x,y,cloth?2:2+rand()**5*59,.65+rand()**3*2.6);
    }
    if(cloth){
      for(let i=0;i<620;i++){
        g.beginPath();g.moveTo(0,i*2-600);g.lineTo(512,i*2-88);
        g.strokeStyle='#725035';g.lineWidth=.56;g.globalAlpha=.156;g.stroke();
      }
    }else{
      let edge=g.createLinearGradient(0,0,512,0);
      edge.addColorStop(0,'#291e0d85');edge.addColorStop(.203,'#52453211');edge.addColorStop(.48,'#fff5df56');
      edge.addColorStop(.847,'#61523f21');edge.addColorStop(1,'#281f14a2');
      g.globalAlpha=1;g.fillStyle=edge;g.fillRect(0,0,512,512);
      for(let i=0;i<31;i++){
        const x=rand()>.5?0:512,y=rand()*512;
        g.globalAlpha=rand()*.47;g.strokeStyle='#331f0c';
        g.lineWidth=.69+rand()*2.29;
        g.beginPath();g.moveTo(x,y);g.lineTo(x===0?30:490,y+2);
        g.lineTo(x+(x===0?1:-1)*(63+rand()*150),y);g.stroke();
      }
    }
    const map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace;
    map.anisotropy=4;map.wrapS=map.wrapT=T.RepeatWrapping;
    map.name=cloth?'Stout hemp':'Water washed pier';
    const m=new T.MeshStandardMaterial({vertexColors:true,roughness:cloth?.937:.84,map,side:T.DoubleSide});m.name=map.name;return m;
  }
  const plank=surface(),cloth=surface(true);
  function add(g,col,x=0,y=0,z=0,m=plank,lift=false){
    const o=new T.Mesh(g,m),p=g.attributes.position,c=new T.Color(col),a=[];
    for(let i=0;i<p.count;i++){
      const f=lift?.74+.23*p.getY(i):1;
      a.push(c.r*f,c.g*f,c.b*f);
    }
    g.setAttribute('color',new T.Float32BufferAttribute(a,3));
    o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;group.add(o);
    return o;
  }
  function block(x,y,z,w,h,d,col){
    const g=new T.BoxGeometry(w,h,d),v=g.attributes.uv;
    let shift=rand();
    for(let i=0;i<v.count;i++)v.setY(i,v.getY(i)*.35+shift);
    return add(g,col,x,y,z);
  }
  function stake(x,y,z,r1,r2,h,c,n=9,lift=false){
    return add(new T.CylinderGeometry(r2,r1,h,n),c,x,y,z,plank,lift);
  }
  function stick(a,b,c,w,d=w){
    const dV=new T.Vector3(...b).sub(new T.Vector3(...a));
    const o=block((a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2,w,dV.length(),d,c);
    o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),dV.normalize());return o;
  }
  function hawser(points,r=.022,c=rush){
    const path=new T.CatmullRomCurve3(points.map(p=>new T.Vector3(...p)));
    return add(new T.TubeGeometry(path,points.length*4,r,5,false),c,0,0,0,cloth);
  }
  function loop(x,y,z,r,t=.02,c=rush){
    let o=add(new T.TorusGeometry(r,t,5,14),c,x,y,z,cloth);o.rotation.x=PI/2+j(.067);return o;
  }
  function panel(p,c,m=plank){
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute(p.flat(),3));
    g.setAttribute('uv',new T.Float32BufferAttribute([0,0,1,0,1,1,0,1],2));
    g.setIndex([0,1,2,2,3,0]);g.computeVertexNormals();return add(g,c,0,0,0,m);
  }
  // Bearers beneath the slats and spliced stringers run down the two pile lines.
  for(let x of [3.15,4.85]){
    stick([x,.334,-1.713],[x,.334,7.31],0x503f32,.195,.196);
    for(let i=0;i<4;i++){
      let z=-.7+i*2.54,h=1.054+j(.133);
      stake(x,(h-1.39)/2,z,.164,.133,h+1.39,0x684f39,9,true);
      stake(x,h+.027,z,.134,.117,.064,0x96836b);
      stake(x,.086,z,.166,.152,.31,0x423e32,9);
      for(let n=0;n<5;n++){
        const a=2*PI*n/5;
        stick([x+.134*cos(a),.62,z+.134*sin(a)],[x+.128*cos(a-.016),h+.024,z+.128*sin(a-.016)],tar,.01);
      }
      for(let n=0;n<4;n++)loop(x,.677+n*.046,z,.146,.026,n%2?0xcab389:0xb79e7c);
      stake(x,.617,z,.15,.15,.073,iron);
      if(x<4){
        block(4,.242,z,2.14,.156,.179,tar);
        if(i<3)stick([x,-.241,z],[x,.292,z+1.82],tar,.101,.127);
      }
    }
  }
  // Slack safety line along the exposed edge, leave the berth clear.
  for(let i=0;i<3;i++){
    const z=-.7+i*2.54;
    hawser([[3.15,.814,z],[3.163,.768,z+.311],[3.119,.646+j(.037),z+1.302],[3.153,.731,z+2.207],[3.15,.824,z+2.54]],.03,0xa48d61);
  }
  let z0=-1.76;
  for(let i=0;i<32;i++){
    const d=(7.314-z0)/(32-i)+(i<30?j(.037):0),z=z0+d*.5,y=.542+j(.008),w=2.127+j(.099);
    let m=block(4+j(.022),y-.061,z,w,.122,d-.007,pick(boards));m.rotation.y=j(.004);
    for(let s of sides){
      const x=4+s*.748;
      stake(x+j(.039),y,z+j(.071),.022,.015,.016,iron,7);
      if(rand()<.43){
        const edge=m.position.x+s*w*.499,cut=j(.094);
        panel([[edge,y+.003,z+cut-.007],[edge,y+.003,z+cut+.013],[edge-s*.127,y+.002,z+cut],[edge-s*(.193+.151*rand()),y+.001,z+cut-.012]],tar);
      }
    }
    z0+=d;
  }
  // Two end rings, repair straps and a loose coil leave the walking strip clear.
  for(let y of [1.84,6.92]){
    block(4.564,.559,y,.547,.026,.088,iron);
    for(let x of [4.374,4.733])stake(x,.58,y,.016,.017,.024,0xa38351,6);
  }
  for(let n=0;n<5;n++)loop(3.412+j(.022),.584+n*.027,5.447+j(.024),.237-n*.023,.021).scale.y=1.21;
  hawser([[3.613,.601,5.585],[3.528,.576,5.859],[3.318,.584,6.199],[3.144,.799,6.92]],.021);
  // Existing ferry, centre x6.36 z4.6, bows at z.4 and 8.8. Rising bilge boards seal
  // the water shader out of the hold. A wet darker strake covers the old open seams.
  const C=6.36;
  function hull(i,y,s){
    const t=i/8;
    return [C+s*(1.16*(.61+y*.39)*(1-abs(t)**2.46)+.07),-.25+y*.76+.25*t*t,4.6-4.2*t];
  }
  for(let i=-8;i<8;i++){
    for(let s of sides){
      for(let q of [.442,.879]){
        panel([hull(i,q-.03,s),hull(i+1,q-.03,s),hull(i+1,q+.028,s),hull(i,q+.028,s)],q<.5?tar:0x805237);
      }
      panel([hull(i,.092,s*.987),hull(i+1,.092,s*.987),hull(i+1,.995,s*.987),hull(i,.995,s*.987)],tar);
    }
    const deck=u=>.797-.184*(u/8)**2;
    panel([hull(i,.728,1),hull(i+1,.728,1),hull(i+1,.728,-1),hull(i,.728,-1)],tar);
    for(let j=0;j<2;j++){
      const a=i+j*.5,b=a+.494;
      panel([hull(a,deck(a),1),hull(b,deck(b),1),hull(b,deck(b),-1),hull(a,deck(a),-1)],pick(boards));
    }
  }
  function crate(x,y,z,w,h,d){
    const n=Math.round(h/.146);
    for(let j=0;j<n;j++)block(x,y+(j+.5)*h/n,z,w,h/n-.005,d,pick(boards));
    for(let s of sides){
      for(let k of sides){
        block(x+s*(w*.5-.054),y+.5*h,z+k*d*.5,.091,h,.043,0x94704a);
        block(x+s*w*.5,y+.5*h,z+k*(d*.5-.039),.039,h,.075,0x91734e);
      }
      for(let a of [.071,h-.071]){
        block(x+s*(w*.5+.014),y+a,z,.04,.041,d+.041,iron);
        block(x,y+a,z+s*(d*.5+.018),w+.06,.041,.032,iron);
      }
      block(x+s*w*.358,y+h+.013,z,.062,.039,d+.024,0x80705a);
    }
    for(let i=0;i<4;i++)block(x+(.375-i*.25)*w,y+h,z,w*.25-.006,.018,d,pick(boards));
    stick([x-w*.41,y+.11,z+d*.5+.025],[x+w*.41,y+h-.11,z+d*.5+.025],0xa68b64,.078,.045);
  }
  const bed=.363;
  crate(C-.428,bed,3.389,.813,.781,.876);
  crate(C+.404,bed,3.389,.763,.746,.844);
  crate(C-.122,bed+.799,3.381,.782,.438,.636);
  crate(C+.178,bed,4.339,1.137,.663,.894);
  crate(C-.153,bed+.683,4.359,.433,.31,.517);
  crate(C+.063,bed,5.167,.823,.492,.685);
  for(let x of [C-.643,C+.536]){
    hawser([[x,.39,2.847],[x,1.093,2.896],[x,1.177,2.942],[x,1.189,3.671],
      [x+.039,1.139,3.924],[x+.186,1.114,4.401],[x+.14,1.093,4.807],[x+.098,.421,4.866]],.025);
    block(x,.401,2.843,.117,.113,.076,iron);
  }
  // A separate transverse lashing binds the upper load to the ferry's rails.
  hawser([[5.219,.551,3.283],[5.471,1.087,3.271],[5.543,1.19,3.273],[5.836,1.608,3.283],
    [6.273,1.636,3.374],[6.638,1.631,3.434],[7.111,1.176,3.59],[7.226,1.052,3.706],[7.553,.549,3.901]],.024);
  // Short spare punts, boots tarred and lashed to a cleat.
  for(let k=0;k<3;k++){
    const x=C-.309+.083*k;
    stick([x,.473,1.81],[x+.055,.433,2.764],0x9d804e,.073);
    stick([x,.473,1.795],[x+.01,.462,1.934],tar,.079);
  }
  for(let i=0;i<4;i++)block(C-.21,.472,2+i*.033,.263,.112,.022,rush);
  for(let i=0;i<3;i++)loop(C+.216,.482+.039*i,2.251,.239-i*.034,.026);
  for(let s of sides)for(let j of [2.81,5.312]){
    let u=(4.6-j)/4.2*8;
    let [x,y,z]=hull(u,1,s);
    for(let k=0;k<5;k++){
      loop(x+s*.15,.421-k*.061,z,.118-abs(k-2)*.013,.035,k%2?0xbda073:0x9b845d);
    }
    hawser([[x+s*.137,.253,z-.104],[x+s*.136,.487,z],[x,y+.089,z],[x-s*.047,y-.011,z]],.026);
  }
  for(let i=0;i<5;i++)loop(C-.624,.428+.034*i,4.671,.24-.024*i,.022);
  // Buff sailcloth over three bent willow hoops, tightened at the selvage and
  // sagging between spars. One narrow red stripe locates the covered stern.
  const cover=(i,j)=>{
    let a=PI*i/14,k=j/14;
    let w=1.022-k*.474+.058*sin(PI*k);
    let t=(5.49+2.113*k-4.6)/4.2;
    const crease=.075*abs(sin(k*2*PI));
    return [C+cos(a)*(w-crease),.555+.25*t*t+sin(a)*(.973-crease*1.66-.173*k)+.038*cos(i*1.14+k*3.12),5.49+2.113*k];
  };
  for(let j=0;j<14;j++)for(let i=0;i<14;i++){
    panel([cover(i,j),cover(i+1,j),cover(i+1,j+1),cover(i,j+1)],j===1||j===12?0x99523a:pick([0xc0af96,0xc4b797,0xc2b599]),cloth);
  }
  for(let j of [0,7,14]){
    hawser(Array.from({length:15},(_,i)=>cover(i,j)),.037,tar);
    for(let i of [0,14]){
      let a=cover(i,j);hawser([a,hull((4.6-a[2])/4.2*8,.723,i===0?1:-1)],.018);
    }
  }
  for(let i of [0,14])hawser(Array.from({length:15},(_,j)=>cover(i,j)),.021,0x846440);
  for(let i of [1,11])hawser(Array.from({length:15},(_,j)=>cover(j,i)),.021);
  for(let s of sides){
    // Moor bow and stern to the jetty, then secure the forward ends of the cargo.
    let i=8*s,p=hull(i,1.073,0),z=s===1?1.84:6.92;
    hawser([[4.84,.718,z],[5.171,.643,z-.222*s],[5.859,.797,z-.831*s],p],.029);
    loop(C,p[1],p[2],.106,.026);
  }
  return group;
}
