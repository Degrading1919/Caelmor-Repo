// Retain every triangle corner's attribute bits and original corner order.
// This can change indexed vertex reuse without changing visual representation.
export function indexPacket(packet) {
 const padded = packet.readUInt32LE();
 const {metadata, ranges} = JSON.parse(packet.subarray(4,4+padded).toString());
 const blocks = ranges.map(r => packet.subarray(4+padded+r.start,4+padded+r.start+r.size));
 const next = [];
 const save = b => next.push(b) - 1;
 let oldCount=0, newCount=0, indexed=0;
 function convert(node) {
  const {g} = node;
  if (g && !g.index && Object.values(g.attributes).every(a=>a.type==='Float32Array')) {
   const attributes = Object.entries(g.attributes).map(([key,a])=>({key, a, bytes:blocks[a.part]}));
   const count = attributes[0].bytes.length/4/attributes[0].a.itemSize;
   if (!Number.isInteger(count) || count < 3 || count%3 || attributes.some(({a,bytes})=>bytes.length!==count*a.itemSize*4)) throw new Error('Invalid triangle stream for '+node.name);
   const mask = 2 ** Math.ceil(Math.log2(count*2)) - 1;
   const slots = new Uint32Array(mask+1), offsets = new Uint32Array(count), map = new Uint32Array(count);
   let unique = 0;
   for (let i=0;i<count;i++) {
    let hash=2166136261;
    for(const {a,bytes} of attributes) for(let j=0;j<a.itemSize;j++) hash=Math.imul(hash^bytes.readUInt32LE(4*(i*a.itemSize+j)),16777619);
    let p=(hash^(hash>>>16))&mask;
    while(slots[p]) {
     const previous=offsets[slots[p]-1];
     const same=attributes.every(({a,bytes})=>{
      const stride=a.itemSize*4;
      return bytes.subarray(i*stride,(i+1)*stride).equals(bytes.subarray(previous*stride,(previous+1)*stride));
     });
     if(same)break;
     p=(p+1)&mask;
    }
    if(!slots[p]){offsets[unique]=i;slots[p]=++unique}
    map[i]=slots[p]-1;
   }
   oldCount+=count; newCount+=unique; indexed++;
   for(const {key,a,bytes} of attributes) {
    const stride=a.itemSize*4, packed=Buffer.allocUnsafe(stride*unique);
    for(let v=0;v<unique;v++) bytes.copy(packed,v*stride,offsets[v]*stride,(offsets[v]+1)*stride);
    for(let i=0;i<count;i++) if(!bytes.subarray(i*stride,(i+1)*stride).equals(packed.subarray(map[i]*stride,(map[i]+1)*stride))) throw new Error('Indexed geometry changed vertex bits');
    g.attributes[key].part=save(packed);
   }
   const indices=unique<=65536?Uint16Array.from(map):map;
   g.index={part:save(Buffer.from(indices.buffer)),type:indices.constructor.name,itemSize:1,normalized:false};
  } else if (g) {
   for(const a of Object.values(g.attributes))a.part=save(blocks[a.part]);
   if(g.index)g.index.part=save(blocks[g.index.part]);
  }
  node.children.forEach(convert);
 }
 convert(metadata);
 let offset=0;
 const entries=[], sections=[];
 for(const b of next) {
  entries.push({start:offset,size:b.length});
  sections.push(b);
  const padding=(4-b.length%4)%4;
  if(padding)sections.push(Buffer.alloc(padding));
  offset+=b.length+padding;
 }
 const json=Buffer.from(JSON.stringify({metadata,ranges:entries}));
 const prefix=Buffer.alloc(4+((json.length+3)&~3),32);
 prefix.writeUInt32LE(prefix.length-4);json.copy(prefix,4);
 return {bytes:Buffer.concat([prefix,...sections]),oldCount,newCount,indexed};
}
