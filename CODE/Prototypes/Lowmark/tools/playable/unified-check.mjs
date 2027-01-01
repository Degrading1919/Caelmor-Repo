import assert from 'node:assert/strict';
import {applyFields,encoder,decoder} from './wire.mjs';
const encode=encoder(),decode=decoder();
const target=id=>({id,name:id.repeat(32),opts:[{label:'Inspect'}]});
const a=target('a'),b=target('b');
const base={vi:{near:[a,b],skills:[1],journal:{stage:1}}};
const changes=[base,{vd:{near:[b,a],skills:[2]}},{vd:{near:[b]}},{vd:{near:[a,{...b,name:'changed'}]}},
 {vi:{near:[],journal:{stage:2}}}];
let view,expected,used=false;
for(const msg of changes){
 const wire=encode(JSON.stringify(msg));
 used ||= wire.kind==='view';
 const decoded=decode(wire.text);
 assert.deepEqual(decoded,msg);
 view=applyFields(view,decoded);
 expected=msg.vi||{...expected,...msg.vd};
 assert.deepEqual(view,expected);
}
assert(used);
assert.throws(()=>applyFields(null,{vd:{near:['a']}}));
assert.throws(()=>applyFields(view,{vd:{near:['unknown']}}));
const first=applyFields(null,base);
assert.deepEqual(applyFields(first,{vd:{near:['b','a']}}).near,[b,a]);
assert.deepEqual(first.near,[a,b]);
console.log('Field order, replacement, re-entry, removal and baseline checks passed.');
