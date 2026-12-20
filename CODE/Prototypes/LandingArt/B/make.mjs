import {scene,range,plank as box,mesh,loft,timber as post,cord as rope,ring,rand,group,stream} from './yard.mjs';
const start=performance.now();
const {sin,cos,PI,abs,min,max}=Math;
const jitter=(a)=>a*(rand()-.5),side=[-1,1];
function pier(x,y){
 const t=rand()*.5;
 for(let k of [0,1]){
  const ring=(r,z)=>range(8).map(i=>[x+r*cos(t+i*PI/4)+jitter(.036),y+r*sin(t+i*PI/4)+jitter(.036),z+jitter(.019)]);
  loft('Pier_courses','Stone',ring(k?.297:.386,k?.085:-.54),ring(k?.26:.34,k?.309:.104),.018);
 }
}
function framing(){
 for(let j=0;j<3;j++){
  const y=[-2.64,.02,2.66][j];
  for(let s of side){
   let x=-1.88+s*2.5;pier(x,y);
   box('Bents_post','Oak',x,y,1.635,.24,.26,2.73,.014).rotation.z=jitter(.05);
   box('Bents_plinth','Tar',x,y,.457,.256,.276,.314,.011);
   box('Bents_binding','Iron',x,y,.625,.257,.28,.084,.005);
   post('Bents_knee','Oak',[x,y,1.97],[x-s*.96,y,2.947],.157,.17);
   if(j===0){
    for(const [shift,h] of [[0,2.12],[.68,2.68],[.03,2.96]])
     rope('Bents_dowels','Patch',[[x-s*shift,y-.07,h],[x-s*shift,y-.166,h]],.032,7);
   }
   for(let b of side)if(j+b>=0&&j+b<=2)
     post('Bents_stay','Oak',[x,y,2.13],[x,y+b*.74,2.9],.148);
   post('Loft_queen','Oak',[-1.88+s*.89,y,2.99],[-1.88+s*.89,y,4.38],.157);
  }
  box('Bents_tie','Oak',-1.88,y,2.927,5.68,.237,.25,.018);
  const q=[-1.84,.48,2.67][j];
  pier(4.43,q);
  box('Lean_post','Oak',4.43,q,1.34,.226,.23,2.22,.014);
  box('Lean_boot','Tar',4.43,q,.44,.268,.265,.27,.012);
  box('Lean_binding','Iron',4.43,q,.566,.27,.28,.071,.003);
  box('Lean_tie','Oak',2.544,q,2.354,4.22,.2,.21,.011);
  post('Lean_knee','Oak',[4.43,q,1.68],[3.68,q,2.317],.141);
  post('Lean_knee','Oak',[.62,q,1.73],[1.3,q,2.317],.141);
 }
 for(let x of [-4.38,.62])box('Bents_plate','Oak',x,0,2.88,.235,6.34,.235,.012);
 box('Lean_plate','Oak',4.43,.39,2.375,.232,5.39,.22,.012);
 for(let i of range(8)){
   let lean=i>4;
   box('Deck_joists','Tar',lean?1.27+1.47*(i-5):-4.33+i*1.208,lean?.435:.01,.1,.205,lean?4.85:5.62,.218,.009);
 }
 for(let [x,y,w,d,n] of [[-1.91,.02,5.32,5.65,25],[2.68,.435,3.85,4.82,21]]){
   for(let i of range(n))box('Deck_boards',rand()>.79?'Oak':'Ash',x+jitter(.035),y+d*((i+.5)/n-.5),.244,w,d/n-.009,.096,.005);
   box('Deck_beam','Oak',x,y-d/2,.158,w,.17,.193,.01);
 }
}
function walls(){
 for(let i of range(4)){
   let west=i<2;
   let x=[-3.13,-.63,1.58,3.47][i],w=west?2.5:1.91;
   let h=west?2.49:1.93;
   box('Back_lime','Lime',x,2.68,.315+h/2,w,.143,h);
   box('Back_skirt','Tar',x,2.68,.436,w,.212,.216,.01);
   let e=i%2?1:-1;
   post('Back_ties','Oak',[x+.444*w*e,2.775,.513],[x-.445*w*e,2.775,h+.204],.128,.156);
   for(let j of [0,1,2])box('Back_laps','Ash',x,2.804,.49+j*.142,w-.11,.086,.154,.005).rotation.x=-.095;
 }
 for(let x of [-1.88,2.54])box('Back_post','Oak',x,2.68,x<0?1.56:1.32,.194,.228,x<0?2.55:2.1,.011);
 for(let y of [-1.31,1.34]){
   box('West_bay','Lime',-4.38,y,1.45,.153,2.59,2.27);
   post('West_brace','Oak',[-4.45,y-1.23,.66],[-4.45,y+1.23,2.47],.143,.16);
   for(let j of range(3))box('West_board','Ash',-4.51,y,.448+.177*j,.094,2.53,.171,.006);
   box('West_cap','Oak',-4.38,y,2.5,.249,2.68,.16,.009);
 }
 for(let i of range(20))box('East_break','Ash',4.43,-1.82+(i+.5)*.226,.863,.078,.216,1.16+jitter(.122),.004);
 for(let z of [.46,1.33])box('East_rail','Oak',4.43,.41,z,.211,4.66,.117,.007);
 for(let e of side){
   let y=e*2.67;
   for(let j of range(26)){
     const x=-1.88+(j-12.5)*.189,lo=3.008+(abs(j-12.5)<4?.694:0)+jitter(.046),hi=5.117-abs(x+1.88)*.815;
     box('Gable_pales',rand()>.43?'Ash':'Oak',x,y,(hi+lo)/2,.179,.094,hi-lo,.004);
   }
   for(let k of range(5))box('Gable_vent','Oak',-1.88,y,3.13+.118*k,1.53,.188,.061,.003).rotation.x=.39*e;
   box('Gable_hood','Ash',-1.88,y+.13*e,3.735,1.81,.445,.102,.009).rotation.x=-e*.12;
   for(let s of side){
     box('Gable_divider','Oak',-1.88+s*.79,y+.087*e,3.599,.123,.135,1.114,.006);
     post('Gable_ribs','Oak',[-1.88+s*.81,y+.11*e,3.033],[-1.88+s*1.57,y+.11*e,3.808],.117,.124);
   }
 }
}
function roof(){
 for(const s of [-1,1,0]){
   const r=s?3.05:4.4,c=s?-1.88:.51,m=s?.816:.226,h=s?5.36:3.47;
   let ya=s?-3.407:-2.496,yb=s?3.33:3.17;
   const height=(d,y,z=0)=>h-m*d+z-.085*Math.pow(sin(PI*y/2.674),2)+.015*sin(2*y);
   const at=(d,y,z=0)=>[c+(s||1)*d,y,height(d,y,z)];
   const n=s?13:15;
   for(let k of range(9)){
     let y=ya+.15+(yb-ya-.3)*k/8;
     post('Rafter_jack','Oak',at(.014,y,-.177),at(r-.07,y,-.177),.137,.207);
   }
   // Split the cover at eave and post stations. Laps are solid and cast shadows.
   for(let j of range(9)){
     let a=ya+j*(yb-ya)/9,b=a+(yb-ya)/9;
     const strip=z=>[at(0,a,z),at(r,a,z),at(r,b,z),at(0,b,z)];
     loft('Rafter_deck','Tar',strip(-.107),strip(-.025));
   }
   for(let i of range(n)){
    let d=r*i/n,v=d+r/n;
    let y=ya;
    while(y<yb-.002){
     let end=min(yb,y+.35+jitter(.26));
     if(yb-end<.135)end=yb;
     let toe=.035+jitter(.046),drip=.046+jitter(.039);
     const shape=z=>[at(d,y,z),at(v+toe,y,z+drip),at(v+toe+.01,end,z+drip),at(d,end,z)];
     const scale=-(s||1)*.3*n/r;
     loft('Roof_laps','Shakes',shape(-.039),shape(.016),0,[1,0,0],[scale,-scale*c,.153]);
     y=end;
    }
   }
   for(let y of [ya,yb]){
     post('Roof_barge','Oak',at(-.12,y,.036),at(r+.104,y,.036),.16,.17,.013);
     post('Roof_sap','Ash',at(-.12,y,.118),at(r+.116,y,.118),.177,.037,.004);
   }
   for(let i of range(8)){
     let y=ya+i*(yb-ya)/8;
     post('Roof_edge','Tar',at(r,y,-.065),at(r,y+(yb-ya)/8,-.065),.125,.146);
   }
 }
 for(let j of range(8)){
   let y=-3.62+.883*j;
   for(let s of side)box('Roof_ridge','Oak',-1.88+.092*s,y+.45,5.392,.258,.907,.119,.008).rotation.y=.58*s;
 }
 for(let s of side)post('Roof_crown','Oak',[-1.88+s*.395,-3.429,5.052],[-1.88-s*.318,-3.429,5.81],.138,.159);
}
function approach(x=-1.88,w=1.88){
 box('Access_sub','Tar',x,-.6,.238,w-.032,4.49,.056);
 post('Access_sub','Tar',[x,-2.771,.239],[x,-4.602,-.138],w-.038,.053,0);
 for(let s of side){
   let inner=x+s*w/2,outer=-1.88+2.49*s,mid=(inner+outer)*.5,span=abs(outer-inner);
   box('Access_post','Oak',inner,-2.66,.82,.157,.164,1.24,.011);
   for(let h of [.453,1.236])box('Access_rail','Oak',mid,-2.66,h,span,.145,.137,.008);
   for(let i of range(6))box('Access_inset','Ash',inner+(outer-inner)*(i+.5)/6,-2.66,.845,span/6-.011,.106,.747,.004);
   post('Access_rib','Tar',[inner-s*.14,-2.75,.191],[inner-s*.14,-4.608,-.187],.162);
 }
 for(let i of range(10))box('Access_ramp','Ash',x,-2.87-.184*i,.245-.0377*i,w+jitter(.057),.185,.086,.006).rotation.x=.198;
}

function dress(){
 for(let s of side){
   let x=-1.88+s*1.71;
   for(let y of [-.51,1.77])box('Bench_feet','Tar',x,y,.554,.493,.161,.512,.006);
   for(let dx of [-.16,.16])box('Bench_boards','Ash',x+dx,.69,.844,.312,2.83,.104,.006);
 }
 for(let x of [1.391,3.88]){
   for(let y of [-1.23,-.75])box('Bench_oak','Oak',x,y,.716,.123,.134,.9,.008);
   box('Bench_oak','Oak',x,-.97,1.056,.141,.82,.138,.005);
 }
 for(let i of range(3))box('Bench_planks','Ash',2.637,-1.24+i*.274,1.191,3.18,.268,.107,.006);
 box('Stow_rail','Oak',-1.86,2.51,1.693,3.85,.155,.17,.007);
 for(let j of range(8)){
   let x=-3.52+.47*j;
   rope('Stow_pegs','Patch',[[x,2.47,1.66],[x,2.195,1.766]],.031,7);
 }
 for(let j of range(4))ring('Stow_coil','Flax',-3.05,2.271-j*.022,1.282,.287+.016*j,.443,.02);
 for(let i of range(6)){
   const a=range(20).map(j=>j*PI/10);
   rope('Line_hemp','Flax',a.map(t=>[-3.723+(.33-i*.018)*sin(t)*(1-.32*cos(t)),-2.85-.033*i+.029*sin(t),1.306+(.505-.008*i)*cos(t)]),.024,6,true,20);
 }
 box('Line_peg','Oak',-3.727,-2.66,1.56,.115,.149,.767,.007);
 rope('Line_peg','Patch',[[-3.727,-2.64,1.71],[-3.727,-3.122,1.796]],.051,8);
 rope('Line_fall','Flax',[[-3.99,-2.98,1.4],[-4.077,-2.963,.76],[-4.03,-3.036,.011],[-3.71,-3.399,-.088]],.023,6,false,10);
 for(let i of range(4))ring('Line_seizing','Ochre',-3.718,-2.93,1.636+.041*i,.136,.154,.021,true);
 function bucket(x,y){
   for(let i of range(12)){
     function end(z,r){
       return [[0,0],[.49,0],[.49,.027],[0,.027]].map(([a,d])=>[x+(r-d)*cos(i*PI/6+a),y+(r-d)*sin(i*PI/6+a),z]);
     }
     loft('Stow_pail','Ash',end(.29,.18),end(.738,.234),0,[0,0,1]);
   }
   for(let h of [.361,.65])ring('Stow_bands','Iron',x,y,h,.19+.119*(h-.3),.19+.119*(h-.3),.019,true);
   rope('Stow_bail','Iron',range(12).map(j=>[x+.224*cos(j*PI/11),y,.68+.25*sin(j*PI/11)]),.013);
   rope('Stow_floor','Tar',[[x,y,.313],[x,y,.356]],.17,12);
 }
 bucket(-3.18,-1.74);bucket(3.72,-.038);
 let section=[[-.108,0],[-.161,.19],[-.142,.55],[-.063,.785],[-.045,1.273],[0,1.337],[.013,1.26],[.04,1.362],[.06,.853],[.143,.63],[.162,.103],[.094,0]];
 const blade=t=>section.map(([x,h])=>[4.507+x-.197*h,-2.136+t+.067*h,h-.094]);
 loft('Stow_oar','Patch',blade(-.038),blade(.038),.003,[-.197,.067,1]);
 for(let h of [.327,.438])box('Stow_oar','Ochre',4.507-.197*h,-2.178+.067*h,h-.094,.294,.012,.049);
 rope('Stow_shaft','Patch',[[2.584,-1.22,1.293],[4.11,-.866,1.293]],.046,9);
 box('Stow_grip','Patch',4.11,-.866,1.293,.109,.207,.107,.011);
 for(let i of range(4))ring('Stow_twist','Flax',3.133,-.858,1.264+i*.028,.195,.168,.015,true);
 // Halyard and tackle.
 post('Tackle_jib','Oak',[-.27,-2.45,3.19],[-.27,-3.697,3.19],.165,.171);
 post('Tackle_brace','Ash',[-.27,-2.52,2.755],[-.27,-3.46,3.166],.106);
 ring('Tackle_ring','Iron',-.27,-3.558,3.134,.111,.173,.023);
 rope('Tackle_line','Flax',[[-.27,-3.558,2.987],[-.27,-3.558,2.366]],.021);
 ring('Tackle_becket','Iron',-.27,-3.558,2.258,.074,.129,.022);
 for(let i of range(3))ring('Gable_wrap','Flax',-1.88,-3.44,5.342+.05*i,.149,.131,.023,true);
 for(let i of range(6))post('Gable_stream','Ochre',[-1.88,-3.521,5.363],[-1.819+jitter(.211),-3.561,4.79+jitter(.22)],.029,.052,0);
}
function sail(){
 const at=(i,j)=>{
   let a=i/18,h=j/12;
   return [1.031+1.435*a+.062*h,-2.016-.135*h*h+(.074+.024*a)*sin(28*a+.46*h),
    2.29-.133*sin(PI*a)-h*(1.205-.193*a+.044*cos(14*a))];
 };
 for(let j of range(12))for(let i of range(18)){
    let p=[at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)];
    mesh('Drying_sail',[8,11].includes(j)?'Flax':'Woad',p,[[0,1,2,3]]);
    if(j===11){
      const [x,y,z]=p[3];rope('Drying_fray','Flax',[[x,y,z],[x+jitter(.062),y-.01,z-.05-rand()*.072]],.008,4);
    }
 }
 for(let x of [1.039,2.464])ring('Drying_ties','Flax',x,-1.934,2.334,.089,.148,.015);
}
import {weather} from './weather.mjs';
if(process.argv.includes('--entry')){
  approach(-1.2,2.36);
  stream('.work/entry.json');
}else{
  framing();walls();roof();approach();dress();sail();weather();
  stream('.work/yard.json');
}
console.log('Three build, traverse and write ms',performance.now()-start);
