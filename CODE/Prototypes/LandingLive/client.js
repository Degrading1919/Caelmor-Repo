import * as T from 'three';

// Presentation only. No position prediction or inferred quest transitions.
const $=id=>document.getElementById(id);
const css=document.createElement('style');
css.textContent=`
#book,#speech{position:absolute;pointer-events:auto;background:linear-gradient(120deg,#171f1efa,#252921e8);border:1px solid #a58a5f;box-shadow:0 4px 18px #12161248}
#book{left:22px;top:100px;width:clamp(235px,23vw,310px);max-height:calc(100% - 186px);overflow:auto;scrollbar-width:thin;scrollbar-color:#977c53 transparent}
#quest{line-height:1.26;padding:12px 14px;font-size:16px}#quest small{margin-bottom:7px}
#book button{display:block;text-align:left;width:100%;border-top:1px solid #ac976444;padding:8px 14px;font-size:14px}
#book button span{display:block;color:#d3b886;font:11px system-ui;margin-bottom:2px}
#speech{bottom:19px;left:56%;transform:translateX(-50%);padding:12px 19px;max-height:32vh;overflow:auto;line-height:1.38;font-size:15px;white-space:pre-line;width:min(630px,57%);text-align:center}
#tips{display:none}#book:not(.expanded) #choices button:not(.local){display:none}
#book:not(.expanded) #choices button.local:nth-child(n+4 of .local){display:none}
#book:not(.expanded){max-height:47vh}#book:not(.expanded)::after{content:'Journal  ·  All actions & travel';display:block;padding:9px 14px;font:11px system-ui;color:#bca87c}
#choices button:focus{outline:1px solid #edc681;outline-offset:-2px}#info{bottom:33%;z-index:4}#list{z-index:5;max-height:76vh;overflow:auto}
#bar{position:absolute;top:71px;right:22px;pointer-events:auto;background:#181f1de8;color:#ebd4a6;border:1px solid #ad9068;padding:7px 11px;font:12px system-ui}
#liveNav button{padding:11px}#pack{padding:12px 14px;background:#20241d}
.tag{position:absolute;transform:translate(-50%,-100%);white-space:nowrap;background:#141d1ccf;color:#f9e4b0;padding:4px 9px;border-radius:2px;font:13px Georgia;pointer-events:auto;border-bottom:1px solid #b29b6a}
.tag.peer{color:#bcf5e0;border-color:#6bb89b;pointer-events:none}.tag.enemy{color:#ffcfb0;border-color:#cc7356}
#hud header,#book,#speech,nav,#bar{z-index:2}#hud nav{z-index:3}#book[hidden]{display:none}
@media(max-width:850px){#book{left:7px;top:78px;max-height:56vh}#liveNav button{padding:8px 6px}#bar{right:8px;top:46px}#speech{font-size:13px;bottom:8px}}
`;
document.head.append(css);
function button(parent,label,fn){
 const b=document.createElement('button');b.textContent=label;b.onclick=fn;parent.append(b);return b
}
function creature(id){
 const g=new T.Group(),boar=id.includes('boar'),goose=id.includes('goose'),leech=id.includes('leech')||id==='wreck3';
 function form(c,x,y,z,a,b,d,r=0){
  const m=new T.Mesh(new T.IcosahedronGeometry(1,1),new T.MeshStandardMaterial({color:c,flatShading:true}));
  m.position.set(x,y,z);m.scale.set(a,b,d);m.rotation.x=r;m.castShadow=true;g.add(m)
 }
 if(boar){
  form(0x593829,0,.65,0,.45,.45,.82);form(0x362b28,0,.93,.12,.26,.27,.61);
  form(0x45302a,0,.56,.69,.33,.34,.49,.45);form(0x886052,0,.39,1.06,.21,.12,.14);
  for(const s of [-1,1]){
   for(const z of [-.47,.42])form(0x352924,s*.23,.29,z,.11,.32,.12);
   form(0x352921,s*.21,.88,.63,.09,.2,.1);form(0xf0dbb6,s*.18,.45,1.02,.045,.14,.04,.32);
   form(0xd0a55e,s*.234,.59,.91,.046,.042,.04)
  }
 }else if(goose){
  form(0xd2c7ac,0,.32,0,.26,.22,.44);form(0x584e41,0,.63,.25,.093,.38,.105,.3);
  form(0x393829,0,.97,.37,.11,.13,.17);form(0xbf8033,0,.95,.54,.08,.05,.1)
 }else{
  for(let i=0;i<7;i++){const w=(8-i)*.032;form(leech?0x462932:0x415342,.13*Math.sin(i),.09+w*.46,.36-i*.17,w,w*.72,.21)}
  for(const s of [-1,1]){
   if(!leech)form(0x637463,s*.24,.12,.18,.16,.04,.22);
   form(0xd7a04f,s*.11,.28,.5,.04,.04,.035)
  }
 }
 return g
}

export function connect({scene,player,seat,make,district,cam,follow}){
 const nav=document.querySelector('nav');nav.id='liveNav';
 $('hud').insertAdjacentHTML('beforeend','<section id="book"><div id="quest"></div><div id="pack" hidden></div><div id="choices"></div></section><div id="bar">Connecting…</div><div id="speech">Waiting for the crossing keeper…</div>');
 const socket=new WebSocket('ws://'+location.host+'/live');
 let seq=0,packet,j,near=[],lastMove=0,lastMenu='',before='',sent=0,received=0;
 const peers=new Map(),actors=new Map(),tags=[],point=new T.Vector3();
 function send(op,key='',x=0,z=0){
  if(socket.readyState!==1)return;
  if(op!=='save')follow();
  const msg=JSON.stringify({n:++seq,op,key,x,z});socket.send(msg);sent+=new TextEncoder().encode(msg).length;return seq
 }
 const journal=button(nav,'Journal',()=>{
  const open=$('book').classList.toggle('expanded');
  journal.textContent=open?'Nearby':'Journal';$('book').scrollTop=0
 });
 button(nav,'Pack',()=>{$('book').hidden=false;$('pack').hidden=!$('pack').hidden});
 button(nav,'Save',()=>send('save'));button(nav,'Stop',()=>send('cancel'));
 const target=new T.Mesh(new T.RingGeometry(.53,.59,42),new T.MeshBasicMaterial({color:0xffb66b,side:T.DoubleSide,transparent:true,opacity:.87,depthTest:false}));
 target.rotation.x=-Math.PI/2;target.renderOrder=20;target.visible=false;scene.add(target);
 const marker=new T.Group();
 for(const [y,h,color] of [[.66,1.32,0x986137],[1.04,.069,0xe1cd91],[.23,.46,0x594330]]){
  const m=new T.Mesh(new T.CylinderGeometry(.085,.107,h,8),new T.MeshStandardMaterial({color}));m.position.y=y;marker.add(m)
 }
 scene.add(marker);marker.visible=false;
 const rise=new T.Mesh(new T.CylinderGeometry(1.35,1.48,.07,32),new T.MeshStandardMaterial({transparent:true,opacity:.6,color:0x89c4c0}));
 scene.add(rise);rise.visible=false;
 const cargo=new T.Mesh(new T.SphereGeometry(.29,12,9),new T.MeshStandardMaterial({color:0xb9975c}));
 cargo.scale.set(.9,1.45,.75);cargo.position.set(0,1.18,-.31);cargo.visible=false;player.add(cargo);
 function tag(label,o,style,click){
  const b=button($('hud'),label,click);b.className='tag '+style;b.hidden=true;tags.push({b,o})
 }
 function update(){
  const state=JSON.stringify([j.menu,j.stage,j.bag]);
  if(state!==lastMenu){
   lastMenu=state;
   $('quest').replaceChildren();
   const cap=document.createElement('small');cap.textContent='The True Line  ·  '+j.stage;
   $('quest').append(cap,j.objective);$('choices').replaceChildren();$('pack').replaceChildren('Inventory');
   for(const it of j.bag){
    const name=it.name+' × '+it.count;
    if(it.heal)button($('pack'),'Eat · '+name,()=>send('eat',it.id));
    else $('pack').append(document.createElement('br'),name)
   }
   if(!j.bag.length)$('pack').append(' · Empty');
   for(const a of j.menu){
    const b=button($('choices'),a.label,()=>send(a.op,a.key));b.dataset.key=a.key;
    const who=document.createElement('span');who.textContent=a.name;b.prepend(who)
   }
  }
  $('speech').textContent=j.notice||j.text;
  cargo.visible=!!j.carry;
  for(const {b} of tags)b.remove();tags.length=0;
  for(const o of actors.values())o.visible=false;
  for(const [i,o] of district.actors.entries()){
   if(i<9||i>16)continue;
   const ids=['maelin','hollis','wynn','nan','tovin',null,null,'dace'],id=ids[i-9];
   if(!id)continue;
   if(Math.hypot(o.position.x-packet.x,o.position.z-packet.z)<22)
    o.visible=near.some(a=>a.id===id||id==='maelin'&&a.id==='maelin_return')
  }
  for(const a of near){
   const act=j.menu.find(m=>m.target===a.id);
   const enemy=a.kind==='enemy';
   if(enemy||a.kind==='npc'&&(a.id.endsWith('_camp')||['ansel','maelin_footing'].includes(a.id))){
    if(!actors.has(a.id)){
     const o=enemy?creature(a.id):make('person',a.name.charCodeAt(0)%11+1);
     actors.set(a.id,o);scene.add(o);o.position.set(a.x,seat(a.x,a.z),a.z)
    }
    actors.get(a.id).visible=true
   }
   if((act||enemy)&&Math.hypot(a.x-packet.x,a.z-packet.z)<(enemy?11:6))tag(a.name+(enemy?' · '+a.hp+(a.wind?' !':''):''),a,enemy?'enemy':'',()=>{
    if(enemy)send('attack',a.id);
    else{if(!$('book').classList.contains('expanded'))journal.click();$('choices').querySelector('[data-key="'+act.key+'"]')?.focus()}
   })
  }
  for(const a of packet.peers)tag('Traveller '+a.key,a,'peer',()=>{})
 }
 function pose(o,a,t,dt){
  let p=o.position,dx=a.x-p.x,dz=a.z-p.z,d=Math.hypot(dx,dz),k=d>3?1:1-Math.exp(-dt*17);
  p.x+=k*dx;p.z+=k*dz;p.y=seat(p.x,p.z);
  if(d>.04)o.rotation.y=Math.atan2(dx,dz);
  o.userData.tick(t,d>.045)
 }
 socket.onmessage=e=>{
  received+=new TextEncoder().encode(e.data).length;
  packet=JSON.parse(e.data);
  for(const [id,o] of peers)if(!packet.peers.some(a=>a.key===id)){o.visible=false}
  for(const a of packet.peers){
   if(!peers.has(a.key)){
    const o=make('player',a.key+5);scene.add(o);peers.set(a.key,o);o.position.set(a.x,seat(a.x,a.z),a.z)
   }
   peers.get(a.key).visible=true
  }
  const ids=packet.peers.map(a=>a.key).join(',');
  if(packet.view){const data=JSON.parse(packet.view);j=data.journal;near=data.near}
  if(packet.view||ids!==before)update();
  const local=new Set(near.filter(a=>Math.hypot(packet.x-a.x,packet.z-a.z)<6).map(a=>a.id));
  for(const [i,b] of Array.from($('choices').children).entries())b.classList.toggle('local',local.has(j.menu[i].target));
  const post=near.find(a=>a.id==='true_post');
  marker.visible=!!post;if(post)marker.position.set(post.x,seat(post.x,post.z),post.z);
  const danger=near.filter(a=>a.kind==='enemy').sort((a,b)=>Math.hypot(a.x-packet.x,a.z-packet.z)-Math.hypot(b.x-packet.x,b.z-packet.z))[0];
  target.visible=!!danger&&Math.hypot(danger.x-packet.x,danger.z-packet.z)<=1.85;
  if(target.visible){
   target.position.set(danger.x,seat(danger.x,danger.z)+.04,danger.z);
   target.material.color.set(danger.wind?0xff4534:0xffb66b)
  }
  before=ids;
  $('bar').textContent='Life '+j.hp+'   ·   '+(packet.wait?j.activity+' '+(packet.wait/10).toFixed(1)+'s':packet.moving?'Travelling':target.visible?'In reach · '+danger.name+' '+danger.hp:j.carry||'At rest')+'   ·   '+packet.peers.length+' nearby'+(j.saved?'   ·   Saved '+j.saved:'');
 };
 socket.onclose=()=>{$('bar').textContent='Disconnected';$('speech').textContent='Connection closed. Close duplicate tabs and reload to restore your last checkpoint.'};
 return {get combat(){return target.visible},get state(){return {packet,j,near,sent,received}},send,
 animate(t,dt,dx,dz){
  if(!packet)return;
  if((dx||dz)&&t-lastMove>.16){lastMove=t;send('move','',packet.x+dx*1.35,packet.z+dz*1.35)}
  pose(player,packet,t,dt);
  if(target.visible&&!packet.moving)player.rotation.y=Math.atan2(target.position.x-player.position.x,target.position.z-player.position.z);for(const a of packet.peers)pose(peers.get(a.key),a,t,dt);
  for(const a of near)if(a.kind==='enemy'){
   const o=actors.get(a.id);o.rotation.y=Math.atan2(packet.x-a.x,packet.z-a.z);o.rotation.x=a.wind?-.18:Math.sin(t*3)*.026
  }
  rise.visible=packet.rise>0;
  if(rise.visible)rise.position.set(46,seat(46,-.8)+Math.sin(Math.PI*packet.rise/100),-.8);
 },
 labels(){
  const used=[];
  for(const tag of tags){
   const {b,o}=tag,a=b.classList.contains('peer')?packet.peers.find(p=>p.key===o.key):o;
   const far=!a||Math.hypot(a.x-packet.x,a.z-packet.z)>10;
   if(far){b.hidden=true;continue}
   point.set(a.x,seat(a.x,a.z)+(a.kind==='enemy'?1.22:2.06),a.z).project(cam);
   let x=(point.x+1)*innerWidth/2,y=(1-point.y)*innerHeight/2;
   if(a.kind==='enemy'&&Math.abs(x-innerWidth*.5)<80)y-=62;
   for(let i=0;i<5&&used.some(p=>Math.abs(p.x-x)<126&&Math.abs(p.y-y)<28);i++)y-=29;
   b.hidden=x<Math.max(330,innerWidth*.23+80)||y<115&&x>innerWidth-520||point.z>1||point.z<0||x<50||x>innerWidth-50||y<40||y>innerHeight-45;
   if(!b.hidden){used.push({x,y});b.style.left=x+'px';b.style.top=y+'px'}
  }
 }}
}
