// A tripod on the open bank. Handle, pot and suspension share an axis.
import {range,loft,cord,ring,stream,rand} from './yard.mjs';
const {sin,cos,PI}=Math;
const circle=(r,z,n=16)=>range(n).map(i=>[r*cos(2*PI*i/n),r*sin(2*PI*i/n),z]);
const profile=[[.103,.349],[.246,.406],[.283,.565],[.226,.739],[.249,.754],[.246,.784],[.205,.778],[.199,.727],[.242,.561],[.216,.435],[.092,.39]];
for(let j=1;j<profile.length;j++){
 const a=circle(...profile[j-1]),b=circle(...profile[j]);
 // Use an open band per profile interval, retaining the inner cavity.
 const f=range(16).map(i=>[i,(i+1)%16,(i+1)%16+16,i+16]);
 mesh('Kettle_cast','Iron',a.concat(b),f);
}
import {mesh} from './yard.mjs';
loft('Kettle_cast','Iron',circle(...profile[0]),circle(...profile.at(-1)));
for(let i of range(3)){
 let t=PI*.5+i*PI*2/3;
 cord('Kettle_ash','Oak',[[.821*cos(t),.821*sin(t),-.145],[.34*cos(t),.34*sin(t),.98],[.062*cos(t),.062*sin(t),1.621],[-.057*cos(t),-.057*sin(t),1.944+rand()*.175]],.047,8);
}
for(let j of range(5))ring('Kettle_lash','Flax',0,0,1.563+j*.038,.143-j*.01,.143-j*.01,.019,true);
for(let i of range(6)){
 const pts=range(10).map(j=>[.034*cos(PI*j/5),0,1.211+.07*i+.062*sin(PI*j/5)]);
 cord('Kettle_chain','Iron',pts,.009,5,true,10).rotation.z=i*PI/2;
}
cord('Kettle_bail','Iron',range(15).map(i=>[.283*cos(i*PI/14),0,.651+.526*sin(i*PI/14)]),.014);
for(let s of [-1,1])ring('Kettle_ear','Iron',.256*s,0,.679,.058,.051,.017);
for(let i of range(11)){
 let a=i*PI*2/11;
 let shape=(r,h)=>range(7).map(j=>[.565*cos(a)+r*cos(j*PI*2/7),.565*sin(a)+r*sin(j*PI*2/7),h+rand()*.034]);
 loft('Kettle_ring','Stone',shape(.173,-.158),shape(.148,.014+rand()*.087),.017);
}
loft('Kettle_bed','Char',circle(.438,-.135),circle(.438,-.051));
for(let i of range(8)){
 let y=(i%3-1)*.135,z=-.016+Math.floor(i/3)*.105;
 cord('Kettle_embers','Char',[[-.31,y,z],[.35,y,z+.02]],.063,7).rotation.z=Math.floor(i/3)*1.42+rand()*.26;
}
loft('Kettle_surface','Tar',circle(.228,.574),circle(.228,.588));
stream('.work/pot.json');
