import {range,plank as box,loft,timber as beam,cord,rand} from './yard.mjs';
const {sin,cos,PI,abs}=Math;
export function weather(){
 // Close off the undermined bank edge with hand-laid rubble.
 const fret=(x,y,w,d)=>{
   const row=(h,s)=>range(7).map(i=>[x+w*s*cos(i*2*PI/7+.24),y+d*s*sin(i*2*PI/7+.24),h+rand()*.04]);
   loft('Pier_curb','Stone',row(-.326,.564),row(.138,.534),.013);
 };
 for(let [left,right,y] of [[-4.31,.64,-2.61],[.9,4.414,-1.835],[-4.41,4.416,2.573]]){
   let n=Math.round((right-left)/.59),w=(right-left)/n;
   for(let i of range(n))fret(left+w*(i+.5),y,w,.384);
 }
 for(let [x,start] of [[-4.37,-2.592],[4.32,-1.86]]){
   let d=(2.65-start)/9;
   for(let i of range(9))fret(x,start+(i+.5)*d,.36,d);
 }
 box('Lean_ledger','Oak',.635,.29,2.31,.197,5.39,.227,.008);
 box('Lean_cleat','Oak',.735,.29,3.207,.197,5.39,.212,.008);
 for(let y of [-1.81,.38,2.623])box('Lean_stud','Oak',.698,y,2.814,.174,.163,1.013,.007);
 for(let [x,y] of [[-4.38,-2.64],[.62,-2.64],[4.43,-1.84]]){
  box('Bents_iron','Iron',x,y,1.76,.273,.287,.076,.007);
  for(let z of [.635,1.76])cord('Bents_bolt','Patch',[[x,y-.128,z],[x,y-.176,z]],.026,7);
 }
 for(let s of [-1,1])for(let i of range(6)){
   const d=.28+.508*i;
   cord('Roof_pin','Iron',[[-1.88+s*d,-3.475,5.36-d*.816],[-1.88+s*d,-3.506,5.36-d*.816]],.03,7);
 }
 // Stitch a corner patch into the woad cover.
 let at=(a,h)=>[1.031+1.435*a+.062*h,-2.043-.135*h*h+(.074+.024*a)*sin(28*a+.46*h),2.29-.133*sin(PI*a)-h*(1.205-.193*a+.044*cos(14*a))];
 for(let j of range(5)){
    const a=(j+4)/18,aa=a+1/18;
    let seam=[at(a,.32),at(aa,.32),at(aa,.55),at(a,.55)];
    loft('Drying_patch','Ochre',seam,seam.map(([x,y,z])=>[x,y+.007,z]));
 }
 // A bound set of floats, two cut lines and a sagging repair net.
 const knot=(i,j)=>{
   const k=i/14;
   return [4.644+.12*sin(PI*k)+.02*cos(j),-1.795+4.28*k,1.359-.367*sin(k*PI)-j*.117];
 };
 for(let i of range(14))for(let j of range(5)){
   cord('Net_mesh','Flax',[knot(i,j),knot(i+1,j+1)],.009,4);
   if(i+j!==10)cord('Net_mesh','Flax',[knot(i,j+1),knot(i+1,j)],.009,4);
 }
 cord('Net_braid','Flax',range(15).map(i=>knot(i,0)),.026);
 for(let [i,y] of [[0,-1.84],[14,2.67]])for(let j of [0,5]){
   const q=knot(i,j),h=q[2]+.12;
   cord('Net_braid','Flax',[q,[4.613,y,h],[4.41,y,h]],.022,6);
   cord('Net_peg','Oak',[[4.43,y,h],[4.69,y,h]],.037,7);
 }
 for(let [x,d] of [[1.039,1],[2.464,-1]]){
   cord('Drying_pin','Patch',[[x,-1.83,2.411],[x,-2.081,2.501]],.041,7);
   cord('Drying_ties','Flax',[[x,-1.934,2.189],[x+.01*d,-2.034,2.187]],.019,6);
 }
 for(let i of [1,3,5,7,9,11,13]){
   const [x,y,z]=knot(i,0);
   cord('Net_float','Patch',[[x,y-.092,z],[x,y+.092,z]],.071,8);
   cord('Net_marker','Ochre',[[x,y-.022,z],[x,y+.022,z]],.074,8);
 }
 for(let j of range(3))for(let i of range(7-j)){
   let x=1.851+(i+j*.5)*.252,y=-1.56+rand()*.12,z=.423+j*.2;
   cord('Stow_logs','Tar',[[x,y,z],[x-.02,y+.713,z]],.119,8);
   cord('Stow_cuts','Patch',[[x,y-.008,z],[x,y+.006,z]],.078+rand()*.024,8);
 }
 // Scupper repairs and replacement slats on the west wall.
 for(let i of range(5)){
   let x=-4.502,h=.552+rand()*.746;
   box('West_patch','Ash',x,-1.713+i*.218,.712+h*.5,.083,.208,h,.005);
 }
 beam('West_patch','Patch',[-4.572,-1.88,1.17],[-4.572,-.637,1.312],.064,.091,.005);
 for(let j of range(7)){
   const x=-2.601+j*.24;
   let face=[[x-.101,-3.038,3.686],[x+.101,-3.038,3.686],[x,-3.038,3.564]];
   loft('Gable_lip','Patch',face,face.map(([x,y,z])=>[x,y+.074,z]),.004);
 }
 for(let j of range(4))cord('Line_lead','Ochre',[[-4.011,-3.0,.307+j*.039],[-4.011,-3,.337+j*.039]],.036);
 cord('Line_sink','Iron',[[-4.034,-3.02,.038],[-4.034,-3.02,.28]],.059,8);
}
