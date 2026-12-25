// One stylesheet for the game interface: front screens, HUD, side panel,
// chatbox, dialogue, menus and windows. The host serves only .js, so the CSS
// lives here. Rem scale follows the window height (index.html), so 720p and
// 1080p read alike. Material (Director 12/24: "more artistic design and less SVG
// perfect styling"): weathered river oak frames with bronze corner brackets,
// dark fieldstone panels, stone tab stones, a carved oak and bronze minimap
// ring, bronze orb bezels and vellum, all painted once by hudart.js and read
// here as the --h-* images. Layout and sizes are unchanged.
import {hudArt} from './hudart.js';
hudArt();
const css = `
:root{--wood:#1f1b15;--wood2:#2c261d;--rim:#8c7047;--brass:#c39a5c;--hi:#ecd093;--ink:#f3e4c2;--mute:#c9ad7c;--parch:#e7d7b2;--pink:#2c2116;
--q0:#e58a6f;--q1:#ecd06d;--q2:#93d27c;--npc:#f2dc6a;--obj:#7fd6d0;--item:#f2a65a;--foe:#f2dc6a;--serif:'Palatino Linotype','Book Antiqua',Palatino,Georgia,serif;
--bevel:inset 0 1px 0 #ffe2b022,inset 0 -1px 0 #0008,inset 1px 0 0 #ffffff0c,inset -1px 0 0 #0006}
#ui{position:absolute;inset:0;pointer-events:none;font-family:Georgia,serif;color:var(--ink);text-shadow:0 1px 2px #0009;z-index:3}
#ui[hidden]{display:none}
/* A frame: fieldstone field, an oak band drawn outside the box, bronze corners on top. */
.frame{isolation:isolate;background:var(--h-stone) 0 0/256px,#2e2a24;border:2px solid transparent;border-image:var(--h-band) 30 stretch;border-image-width:1.12rem;border-image-outset:.64rem;
 box-shadow:inset 0 0 1.1rem #000b,inset 0 0 0 1px #0009,0 .35rem 1.3rem .62rem #0007;border-radius:0}
.frame::after{content:'';position:absolute;inset:-1.05rem;pointer-events:none;z-index:9;
 background:var(--h-tl) left top/3rem 3rem no-repeat,var(--h-tr) right top/3rem 3rem no-repeat,var(--h-bl) left bottom/3rem 3rem no-repeat,var(--h-br) right bottom/3rem 3rem no-repeat}
.frame.parch{background:var(--h-vellum) 0 0/256px,#e7d4aa;color:var(--pink);text-shadow:none;box-shadow:inset 0 0 1.6rem #7a4e1e70,inset 0 0 .3rem #3a220c99,0 .35rem 1.3rem .62rem #0007}
/* A page inside a window: vellum only, no band or corners of its own. */
.page.frame{border:0;border-image:none;box-shadow:inset 0 0 1.6rem #7a4e1e70,inset 0 0 .3rem #3a220c99,0 0 0 1px #1a0f07,0 1px 0 2px #a07a4455}
.page.frame::after{display:none}
.cap{font:700 .64rem var(--serif);letter-spacing:.2em;text-transform:uppercase;color:var(--mute)}
.frame.parch .cap,.frame.parch header{color:#6b4a26}
.ui-btn{pointer-events:auto;font:700 1rem var(--serif);color:var(--ink);background:var(--h-oak) 0 0/256px,#4a3220;border:1px solid #160d06;border-radius:3px;padding:.55rem 1.3rem;cursor:pointer;
 box-shadow:inset 0 0 0 1px #b48a4c77,inset 0 1px 0 #ffe0a855,inset 0 -2px 3px #0009,0 2px 4px #0008;text-shadow:0 1px 2px #000}
.ui-btn:hover{box-shadow:inset 0 0 0 1px #f0c878,inset 0 1px 0 #ffe0a888,inset 0 -2px 3px #0009,0 0 .7rem #f3c56a44,0 2px 4px #0008;color:#fff3cf}
.ui-btn:active{transform:translateY(1px)}.ui-btn:focus-visible{outline:2px solid var(--hi);outline-offset:2px}
.ui-btn[disabled]{opacity:.45;cursor:default}
/* ---- Minimap, compass and orbs (top right) ---- */
#mapbox{position:absolute;top:.6rem;right:.6rem;width:15.6rem;height:12.2rem;pointer-events:none}
#minimap{position:absolute;right:0;top:0;width:12rem;height:12rem;border-radius:50%;pointer-events:auto;cursor:pointer;background:#24301f}
#mapring{position:absolute;right:-.6rem;top:-.6rem;width:13.2rem;height:13.2rem;background:var(--h-ring) center/100% 100% no-repeat;pointer-events:none}
#compass{position:absolute;right:9.85rem;top:-.1rem;width:2.9rem;height:2.9rem;border-radius:50%;pointer-events:auto;cursor:pointer;padding:0;border:0;background:var(--h-dial) center/100% 100% no-repeat}
#compass svg{position:absolute;inset:12%;width:76%;height:76%;will-change:transform}
.orb{position:absolute;width:3.5rem;height:3.5rem;pointer-events:auto;display:flex;align-items:center;cursor:default;padding:0;border:0;background:none;font:inherit;color:inherit}
.orb::after{content:'';position:absolute;right:-.45rem;top:-.45rem;width:4.4rem;height:4.4rem;background:var(--h-bezel) center/100% 100% no-repeat;pointer-events:none}
.orb .num{position:absolute;right:4.15rem;top:.95rem;min-width:2.7rem;white-space:nowrap;padding:.1rem .55rem .1rem .45rem;font:700 .84rem system-ui,sans-serif;color:#9ee07a;text-align:right;
 background:var(--h-plate) center/100% 100% no-repeat;text-shadow:0 1px 1px #000,0 0 3px #000}
.orb .ball{position:absolute;right:0;top:0;width:3.5rem;height:3.5rem;border-radius:50%;overflow:hidden;background:radial-gradient(circle at 50% 40%,#1e1812,#0a0806)}
.orb .ball::after{content:'';position:absolute;inset:0;border-radius:50%;background:var(--h-gloss) center/100% 100% no-repeat;pointer-events:none}
.orb .fill{position:absolute;left:0;right:0;bottom:0;height:100%;transition:height .25s}
.orb .ball svg{position:absolute;inset:20%;width:60%;height:60%;z-index:1;filter:drop-shadow(0 1px 1px #000c)}
.orb.hp{right:12.25rem;top:3.1rem}.orb.run{right:11.55rem;top:7.25rem;cursor:pointer}
.orb.hp .fill{background:var(--h-grit) 0 0/3.5rem,radial-gradient(circle at 40% 26%,#ee8a6c,#a8301f 46%,#5e150d 78%,#360a06)}
.orb.run .fill{background:var(--h-grit) 0 0/3.5rem,radial-gradient(circle at 40% 26%,#d9cf9a,#8d7c48 46%,#4f4120 80%,#2e2410)}
.orb.run.on .fill{background:var(--h-grit) 0 0/3.5rem,radial-gradient(circle at 40% 26%,#fff0b0,#d8a944 44%,#8a5e1c 78%,#4a300c)}
.orb.run.on .ball{box-shadow:0 0 1rem .35rem #f3c56a88}
.orb:focus-visible .ball{outline:2px solid var(--hi);outline-offset:6px}
/* ---- Side panel (right) ---- */
#side{position:absolute;right:.6rem;top:13.3rem;width:16.2rem;pointer-events:auto;display:flex;flex-direction:column}
#side.solo:has(> #pane[hidden]){width:3.6rem}
#gains{position:absolute;right:18.6rem;top:19.5rem;display:flex;flex-direction:column;align-items:flex-end;gap:.3rem;pointer-events:none;z-index:4}
#gains .gain{display:flex;align-items:center;gap:.45rem;padding:.2rem .7rem .2rem .3rem;background:linear-gradient(90deg,#0000,#1a120bcc 25%);border-right:2px solid #c9a24a;font:600 .9rem Palatino Linotype,Georgia,serif;color:#f6e7c1;text-shadow:0 1px 2px #000;animation:gain 2.6s ease-out forwards}
#gains .gain canvas,#gains .gain svg{width:2.1rem;height:1.9rem}
@keyframes gain{0%{opacity:0;transform:translateX(1rem)}10%{opacity:1;transform:none}75%{opacity:1}100%{opacity:0;transform:translateY(-.8rem)}}
#tabs{display:flex;gap:1px;padding:2px 1px 3px;margin:0 -1px;background:linear-gradient(#0000 60%,#0006)}
#tabs button{flex:1;height:2.55rem;padding:0;border:0;background:var(--h-tab0) center/100% 100% no-repeat;cursor:pointer;display:grid;place-items:center;filter:drop-shadow(0 1px 1px #000a)}
#tabs button:nth-child(2){background-image:var(--h-tab1)}#tabs button:nth-child(3){background-image:var(--h-tab2)}#tabs button:nth-child(4){background-image:var(--h-tab3)}#tabs button:nth-child(5){background-image:var(--h-tab4)}#tabs button:nth-child(6){background-image:var(--h-tab5)}
#tabs button svg,#tabs button canvas{width:1.75rem;height:1.75rem;opacity:.85;filter:drop-shadow(0 1px 0 #000) drop-shadow(0 -1px 0 #ffe6b022)}
#tabs button canvas{width:2.05rem;height:2.05rem;filter:none}
#tabs button:hover svg,#tabs button:hover canvas{opacity:1}#tabs button:hover{filter:drop-shadow(0 0 .3rem #f3c56a55) drop-shadow(0 1px 1px #000a)}
#tabs button[aria-selected=true]:nth-child(1){background-image:var(--h-tabon0)}#tabs button[aria-selected=true]:nth-child(2){background-image:var(--h-tabon1)}#tabs button[aria-selected=true]:nth-child(3){background-image:var(--h-tabon2)}
#tabs button[aria-selected=true]:nth-child(4){background-image:var(--h-tabon3)}#tabs button[aria-selected=true]:nth-child(5){background-image:var(--h-tabon4)}#tabs button[aria-selected=true]:nth-child(6){background-image:var(--h-tabon5)}
#tabs button[aria-selected=true] svg,#tabs button[aria-selected=true] canvas{opacity:1}
#tabs button:focus-visible{outline:2px solid var(--hi);outline-offset:-3px}
#tabs button.flash{animation:flash 1s 4}
@keyframes flash{50%{filter:brightness(1.7) drop-shadow(0 0 .5rem #f3c56a)}}
#pane{height:19.9rem;padding:.55rem .55rem .5rem;overflow:hidden;position:relative;box-shadow:inset 0 .5rem .7rem -.4rem #000c}
#pane h3{margin:0 0 .45rem;font:700 .7rem var(--serif);letter-spacing:.22em;text-transform:uppercase;color:var(--mute);text-align:center;text-shadow:0 1px 0 #000,0 0 4px #000}
#pane h3::before,#pane h3::after{content:'';display:inline-block;width:1.6rem;height:1px;margin:0 .5rem;vertical-align:.22rem;background:linear-gradient(90deg,#0000,#b48a4c)}#pane h3::after{background:linear-gradient(90deg,#b48a4c,#0000)}
.slots{display:grid;grid-template-columns:repeat(4,1fr);gap:.22rem}
.slot{aspect-ratio:1/1.02;position:relative;border-radius:3px;background:var(--h-slot0) center/100% 100% no-repeat;display:grid;place-items:center;cursor:default}
.slot:nth-child(4n+2){background-image:var(--h-slot1)}.slot:nth-child(4n+3){background-image:var(--h-slot2)}.slot:nth-child(4n+4){background-image:var(--h-slot3)}
.slot canvas{width:100%;height:100%;pointer-events:none}
.slot.full{cursor:pointer}.slot.full:hover{box-shadow:inset 0 0 .9rem #f3c56a2e}.slot.full:hover canvas{filter:brightness(1.1)}
.slot .n{position:absolute;left:.12rem;top:.02rem;font:700 .72rem system-ui;color:#ffff00;text-shadow:1px 1px 0 #000,0 0 2px #000}
.slot .n.k{color:#fff}.slot .n.m{color:#00ff80}
.slot.drag{opacity:.35}.slot.over{box-shadow:inset 0 0 0 2px var(--hi)}
.gear{display:grid;grid-template-columns:repeat(3,2.75rem);gap:.16rem 1.15rem;justify-content:center}
.gear .slot{width:2.75rem;background:var(--h-tab2) center/100% 100% no-repeat;filter:drop-shadow(0 1px 1px #000c)}
.gear .slot:nth-child(3n+1){background-image:var(--h-tab4)}.gear .slot:nth-child(3n+2){background-image:var(--h-tab0)}
.gear .slot svg{width:58%;height:58%;opacity:.22;filter:drop-shadow(0 1px 0 #000)}
.gear .slot.worn{box-shadow:inset 0 0 0 1px #c89a5466,inset 0 0 .7rem #f3c56a22}
.gear .blank{visibility:hidden}
.gear .kept-btn{border:0;padding:0;cursor:pointer;width:2.75rem}.gear .kept-btn svg{opacity:.9;width:66%;height:66%}.gear .kept-btn:hover{box-shadow:inset 0 0 0 1px var(--brass)}
table.bonus{width:100%;margin:.25rem 0 0;border-collapse:separate;border-spacing:1px;font:.72rem system-ui}
table.bonus th{font:700 .68rem var(--serif);color:var(--mute);text-align:left;padding:.08rem .3rem;letter-spacing:.04em}
table.bonus tr:first-child th{text-align:center}table.bonus th svg,table.bonus th img{width:1.25rem;height:1.25rem;vertical-align:middle}
table.bonus td{text-align:center;color:#d8c9a8;padding:.1rem .3rem;background:#0004;box-shadow:var(--bevel);border-radius:2px}table.bonus td.up{color:#9ee07a}table.bonus td.down{color:#ff8a6a}
.gfoot{display:flex;justify-content:space-between;font:.7rem system-ui;color:var(--mute);margin-top:.35rem;padding:0 .15rem}.gfoot span:first-child{color:var(--item);font:700 .74rem var(--serif)}
.slot.locked::after{content:'';position:absolute;inset:8%;border-radius:4px;background:#8e241455;box-shadow:inset 0 0 .5rem #c8402caa}
#hovertext .req-ok{color:#9ee07a;font-size:.78rem}#hovertext .req-no{color:#ff7a5a;font-size:.78rem}
.slots.banking .slot.full{box-shadow:inset 0 0 0 1px #c39a5c44}
.note{font:.72rem system-ui;color:var(--mute);text-align:center;line-height:1.4;margin:.6rem .2rem 0}
.skills{display:grid;grid-template-columns:1fr 1fr;gap:.26rem;height:15.4rem}
.skill{display:flex;align-items:center;gap:.22rem;padding:.2rem .3rem;border-radius:3px;background:var(--h-stone2) 0 0/256px,#2a251f;box-shadow:var(--bevel),0 1px 2px #0008;cursor:default;min-width:0}
.skill:nth-child(odd){background-position:37px 61px}.skill:nth-child(3n){background-position:113px 23px}
.skill svg,.skill img{width:1.45rem;height:1.45rem;flex:none}
.skill b{font:700 .9rem system-ui;color:#f4e08a;margin-left:auto;flex:none;padding-left:.15rem;text-shadow:1px 1px 0 #000}
.skill span{font:.7rem var(--serif);line-height:1.1;flex:1;min-width:0;white-space:nowrap;letter-spacing:-.01em;overflow:hidden;text-overflow:ellipsis}
.skill span i{display:block;height:.24rem;margin-top:.26rem;background:#0b0805;border-radius:2px;overflow:hidden;box-shadow:0 1px 0 #ffe2b018}.skill span em{display:block;height:100%;background:linear-gradient(#c9e070,#7a9a3a 60%,#4f6a22)}
.skill.pulse{animation:skpulse 1s ease-in-out 6}
@keyframes skpulse{50%{box-shadow:inset 0 0 0 1px var(--hi),inset 0 0 .8rem #f3c56a66,0 0 10px #f3d17f88}}
.skill:hover{box-shadow:inset 0 0 0 1px var(--brass),0 1px 2px #0008}
.total{margin-top:.55rem;text-align:center;font:.78rem var(--serif);color:var(--mute)}.total b{color:#f4e08a;font-family:system-ui}
#qlist{height:16.2rem;overflow:auto;scrollbar-width:thin;scrollbar-color:#8c7047 #1a1612;padding:.2rem .3rem;background:#0003;box-shadow:inset 0 1px 4px #000a;border-radius:2px}
#qlist .grp{font:700 .62rem var(--serif);letter-spacing:.18em;text-transform:uppercase;color:var(--mute);margin:.35rem 0 .15rem}
#qlist button{display:block;width:100%;text-align:left;background:none;border:0;padding:.22rem .3rem;font:.92rem var(--serif);cursor:pointer;border-radius:2px;color:var(--q0);text-shadow:1px 1px 0 #000}
#qlist button.s1{color:var(--q1)}#qlist button.s2{color:var(--q2)}
#qlist button:hover,#qlist button:focus-visible{background:linear-gradient(90deg,#f3c56a22,#0000);outline:0}
.qkey{display:flex;justify-content:space-between;font:.66rem system-ui;margin-top:.4rem;color:var(--mute)}
.qkey i{font-style:normal}.qkey .k0{color:var(--q0)}.qkey .k1{color:var(--q1)}.qkey .k2{color:var(--q2)}
.set{display:flex;flex-direction:column;gap:.4rem;height:100%;overflow:auto;scrollbar-width:thin;scrollbar-color:#8c7047 #0000}
.set .row{display:flex;justify-content:space-between;align-items:center;font:.88rem var(--serif)}
.set .ui-btn{padding:.35rem .8rem;font-size:.82rem}
.set .ui-btn.retaliate{align-self:center;margin-top:.15rem;padding:.45rem 1.2rem;line-height:1.15}.set .ui-btn.retaliate small{font:600 .7rem system-ui;letter-spacing:.12em;text-transform:uppercase;color:#c9b48a;margin-left:.4rem}
.combat .weapon{display:flex;align-items:center;gap:.5rem;padding:.35rem .5rem;border-radius:3px;background:#0004;box-shadow:var(--bevel)}
.combat .weapon svg,.combat .weapon img{width:2.2rem;height:2.2rem;flex:none}.combat .weapon div{flex:1;line-height:1.2}.combat .weapon b{font:700 .9rem var(--serif);color:var(--item)}
.combat .weapon small{display:block;font:.68rem system-ui;color:var(--mute)}.combat .weapon > span{font:.62rem system-ui;color:var(--mute);text-align:center;line-height:1.15}.combat .weapon > span b{display:block;font:700 1.05rem system-ui;color:#f4e08a}
.stances{display:flex;flex-direction:column;gap:.28rem}
.stance{pointer-events:auto;text-align:left;padding:.42rem .7rem;border:1px solid #160d06;border-radius:3px;background:var(--h-oak) 0 0/256px,#3a2818;color:var(--ink);cursor:pointer;font:inherit;box-shadow:inset 0 0 0 1px #8a6a3c66,inset 0 1px 0 #ffe0a833,inset 0 -2px 3px #0008}
.stance:nth-child(2){background-position:0 -90px}
.stance b{display:block;font:700 .92rem var(--serif)}.stance small{font:.68rem system-ui;color:var(--mute)}
.stance:hover{box-shadow:inset 0 0 0 1px #d0a868,inset 0 1px 0 #ffe0a855,inset 0 -2px 3px #0008}
.stance.on{box-shadow:inset 0 0 0 1px var(--hi),inset 0 0 1.2rem #c8642a55,0 0 8px #f3d17f44}.stance.on small{color:#f1dfb5}
.stance:focus-visible{outline:2px solid var(--hi);outline-offset:1px}
.set .ui-btn.retaliate.on{box-shadow:inset 0 0 0 1px var(--hi),inset 0 0 1rem #c8642a44,0 0 8px #f3d17f55}.set .ui-btn.retaliate.on small{color:#9ee07a}
.set dl{display:grid;grid-template-columns:max-content 1fr;gap:.18rem .6rem;margin:.1rem 0 0;font-size:.72rem;line-height:1.25}
.set dt{color:var(--hi);font:700 .7rem var(--serif)}.set dd{margin:0;color:#e9dcc0}
.set .logout{margin-top:auto}
.dbg{max-height:7rem;overflow:auto;font-size:.72rem}.dbg button{display:block;width:100%;text-align:left;background:none;border:0;color:#bfe6d6;cursor:pointer;padding:.1rem}
/* ---- Chatbox (bottom left) ---- */
#chat{position:absolute;left:.6rem;bottom:.6rem;width:min(33rem,42vw);height:9.2rem;pointer-events:auto;display:flex;flex-direction:column;background:var(--h-oak) 0 0/256px,#2c1f13}
#chat .log{flex:1;overflow:auto;padding:.45rem .7rem .2rem;-webkit-mask-image:linear-gradient(#0000 0,#000 1rem);mask-image:linear-gradient(#0000 0,#000 1rem);font:.88rem/1.32 var(--serif);scrollbar-width:thin;scrollbar-color:#8c7047 #0000;
 background:var(--h-vellum) 0 0/256px,#e4d3ac;color:#2a1f13;text-shadow:none;border-radius:1px;box-shadow:inset 0 0 1.4rem #7a4e1e80,inset 0 0 .25rem #3a220caa,0 0 0 1px #120a05}
#chat .log p{margin:0 0 .08rem}#chat .log .game{color:#2a1f13}#chat .log .quest{color:#7a1f10}#chat .log .warn{color:#8c2a12}#chat .log .ex{color:#1d3d57}#chat .log .lvl{color:#235c12}#chat .log .say{color:#22307a}
#chat .bar{display:flex;gap:3px;padding:4px 2px 1px;font:700 .72rem var(--serif)}
#chat .bar span{padding:.16rem .8rem;border-radius:2px;background:var(--h-tabon3) center/100% 100%;color:#fff0cc;text-shadow:0 1px 1px #000;box-shadow:0 1px 2px #000a}
#chat .bar em{margin-left:auto;font:italic .74rem var(--serif);color:#e8d2a2;padding:.2rem .4rem}
/* ---- Hover text, context menu, overhead health ---- */
#hovertext{position:absolute;left:0;top:0;font:700 .92rem system-ui,sans-serif;white-space:nowrap;color:#fff;text-shadow:1px 1px 0 #000,0 0 3px #000;pointer-events:none;display:none;z-index:6;
 padding:.2rem .55rem .24rem;background:var(--h-stone2) 0 0/256px,#211c16;border:1px solid #0d0804;border-radius:2px;box-shadow:inset 0 0 0 1px #9a7440aa,inset 0 1px 0 #ffe0a833,0 3px 8px #000b}
#hovertext .more{font-weight:400;color:#e8e0cf;font-size:.78rem}
.c-npc{color:var(--npc)}.c-obj{color:var(--obj)}.c-item{color:var(--item)}.c-peer{color:#fff}.c-lv0{color:#7fe05a}.c-lv1{color:#f6e24a}.c-lv2{color:#ff6a3d}
#ctx{position:absolute;min-width:11rem;pointer-events:auto;z-index:8;padding:0 0 .2rem;font:.88rem system-ui,sans-serif;border-image-width:.7rem;border-image-outset:.45rem;box-shadow:inset 0 0 .8rem #000b,0 .3rem 1rem .45rem #0008}
#ctx::after{inset:-.72rem;background-size:1.8rem 1.8rem}
#ctx header{position:static;all:unset;display:block;font:700 .8rem var(--serif);color:#e8cf98;padding:.32rem .6rem .3rem;border-bottom:1px solid #0d0804;background:var(--h-oak) 0 -40px/256px,#2a1c10;box-shadow:0 1px 0 #b48a4c66;text-shadow:0 1px 1px #000}
#ctx button{display:block;width:100%;text-align:left;font:inherit;color:#fff;background:none;border:0;padding:.24rem .6rem;cursor:pointer;white-space:nowrap;text-shadow:1px 1px 0 #000}
#ctx button:hover,#ctx button:focus-visible{background:linear-gradient(90deg,#f3c56a30,#f3c56a08);outline:0}
.ohp{position:absolute;width:3.2rem;height:.42rem;transform:translate(-50%,-100%);background:#b3241a;box-shadow:0 0 0 1px #000;display:none;pointer-events:none}
.ohp i{display:block;height:100%;background:#4fc23b}
/* ---- Area banner ---- */
#area{position:absolute;top:1.1rem;left:50%;transform:translateX(-50%);text-align:center;opacity:0;transition:opacity 1.2s;pointer-events:none}
#area.show{opacity:1}#area b{display:block;font:1.75rem var(--serif);letter-spacing:.08em;color:#f6e7c6;text-shadow:0 2px 6px #000c,0 0 1px #000}
#area .cap{color:#e5c98f;text-shadow:0 1px 3px #000}
/* ---- Dialogue ---- */
#talk{position:absolute;left:calc((100% - 17rem) / 2);bottom:11.8rem;transform:translateX(-50%);width:min(40rem,62vw);min-height:9.6rem;pointer-events:auto;display:flex;align-items:stretch;z-index:5}
#talk[hidden]{display:none}
#talk .face{flex:none;width:9rem;display:grid;place-items:center;position:relative}
#talk .face i{display:block;overflow:hidden;background:radial-gradient(circle at 50% 42%,#efe3c2,#cdb88d 70%,#a8916a);width:7.6rem;height:7.6rem;border-radius:50%;box-shadow:inset 0 0 14px #000a}
#talk .face::after{content:'';position:absolute;left:50%;top:50%;width:9.1rem;height:9.1rem;margin:-4.55rem 0 0 -4.55rem;background:var(--h-bezel) center/100% 100% no-repeat;pointer-events:none;filter:drop-shadow(0 2px 3px #0009)}
#talk .face.none{display:none}
#talk .face canvas{width:100%;height:100%;display:block}
#talk .body{flex:1;padding:.7rem 1.4rem .75rem .4rem;display:flex;flex-direction:column;text-align:center}
#talk .who{font:700 1.04rem var(--serif);color:#7a1f10;letter-spacing:.05em;margin-bottom:.35rem}
#talk .line{flex:1;font:1.02rem/1.42 var(--serif);color:#2a1f13;display:flex;align-items:center;justify-content:center;min-height:3.2rem;white-space:pre-line}
#talk .opts{display:flex;flex-direction:column;gap:.12rem;align-items:center;margin:.1rem 0 .1rem}
#talk .opts button{background:none;border:0;font:1.02rem var(--serif);color:#2a1f13;cursor:pointer;padding:.14rem .6rem;border-radius:2px}
#talk .opts button:hover,#talk .opts button:focus-visible{color:#fff3cf;background:var(--h-oak) 0 0/256px,#4a3220;text-shadow:0 1px 1px #000;outline:0}
#talk .more{align-self:center;margin-top:.3rem;font:italic .84rem var(--serif);color:#5a3a1c;background:none;border:0;cursor:pointer;padding:.2rem .8rem}
#talk .more:hover,#talk .more:focus-visible{color:#000;text-decoration:underline;outline:0}
/* ---- Windows (quest journal, controls) ---- */
.win{position:absolute;left:calc((100% - 17rem) / 2);top:47%;transform:translate(-50%,-50%);width:min(40rem,64vw);max-height:78vh;display:flex;flex-direction:column;pointer-events:auto;z-index:7}
.win[hidden]{display:none}
.win > header{position:static;all:unset;display:flex;align-items:center;justify-content:center;padding:.7rem 2.4rem .6rem;background:var(--h-oak) 0 0/256px,#3a2818;box-shadow:0 1px 0 #0d0804,0 2px 0 #b48a4c66,inset 0 -1px 4px #0008;position:relative}
.win > header b{font:700 1.3rem var(--serif);color:var(--hi);letter-spacing:.06em;text-shadow:0 2px 3px #000}
.win > header button{position:absolute;right:.45rem;top:.4rem;width:2rem;height:2rem;border-radius:50%;border:0;background:var(--h-bezel) center/100% 100%,radial-gradient(#7a2a18 52%,#0000 54%);color:#f8e8c6;cursor:pointer;font:700 .85rem system-ui;padding:0;text-shadow:0 1px 1px #000;filter:drop-shadow(0 1px 2px #000a)}
.win > header button:hover{filter:brightness(1.2) drop-shadow(0 0 .3rem #f3c56a88)}
.win .page{margin:.7rem;padding:1rem 1.6rem 1.2rem;overflow:auto;font:1rem/1.5 var(--serif);text-align:center}
.win .page h4{font:700 .7rem var(--serif);letter-spacing:.22em;text-transform:uppercase;color:#6b4a26;margin:1rem 0 .3rem}
.win .page p{margin:.25rem 0}.win .page .intro{font-style:italic;color:#4a3a24}.win .page .now{font-weight:600;color:#2a1f13}.win .page s{color:#7d6a4f}.win .page .ok{color:#2f6a1c}.win .page .no{color:#8e2414}
.win .page .done{font:700 1.05rem var(--serif);color:#7a1f10;margin-top:.8rem}
.win .page ul{list-style:none;margin:0;padding:0}
.win .page .qpt{font:700 1rem var(--serif);color:#7a1f10}.win .page small{font:.74rem system-ui;color:#6b5a40}.win .page .qtot{margin-top:.7rem;font:.86rem system-ui;color:#4a3a22}
/* ---- Bank ---- */
#bankwin{width:min(36rem,62vw);height:min(30rem,74vh)}
#bankwin .btop{display:flex;align-items:center;justify-content:space-between;gap:.6rem;padding:.5rem .8rem .2rem;font:.78rem var(--serif);color:var(--mute)}
#bankwin .btop input{width:11rem;font:.85rem var(--serif);padding:.28rem .5rem;background:#0c0907;color:var(--ink);border:1px solid #0d0804;box-shadow:inset 0 0 0 1px #8a6a3c88,inset 0 2px 4px #000;border-radius:2px;pointer-events:auto}
#bankwin .bgrid{flex:1;overflow:auto;display:grid;grid-template-columns:repeat(auto-fill,minmax(3.1rem,1fr));grid-auto-rows:min-content;gap:.25rem;margin:.35rem .7rem;padding:.4rem;background:#0006;box-shadow:inset 0 0 0 1px #0d0b08,inset 0 2px 10px #000c;scrollbar-width:thin;scrollbar-color:#8c7047 #1a1612;align-content:start}
#bankwin .bgrid .slot.dim{opacity:.55;cursor:default}
#bankwin .bgrid .empty{grid-column:1/-1;text-align:center;font:.86rem var(--serif);color:var(--mute);margin:2rem 0}
#bankwin .bnote{margin:0 .8rem;font:.74rem system-ui;color:#f2c27a;text-align:center}
#bankwin footer{display:flex;align-items:center;justify-content:space-between;gap:.6rem;padding:.45rem .8rem .6rem;border-top:1px solid #0d0804;box-shadow:inset 0 1px 0 #b48a4c44;flex-wrap:wrap}
#bankwin .qty{display:flex;align-items:center;gap:2px;font:.72rem var(--serif);color:var(--mute)}#bankwin .qty span{margin-right:.4rem}
#bankwin .qty button{min-width:2.1rem;padding:.3rem .45rem;font:700 .76rem system-ui;color:var(--ink);background:var(--h-tab1) center/100% 100%;border:0;border-radius:2px;cursor:pointer;text-shadow:0 1px 1px #000}
#bankwin .qty button.on{background-image:var(--h-tabon1);color:#fff}
#bankwin .xin input{width:5.2rem;font:.85rem system-ui;padding:.25rem .4rem;background:#0c0907;color:var(--ink);border:1px solid #8c7047}
#bankwin .dep{display:flex;gap:.35rem}#bankwin .dep .ui-btn{padding:.38rem .7rem;font-size:.78rem}
#bankwin.chest .qty{visibility:hidden}
/* ---- Level-up message: takes over the chatbox, as the pre-EoC one did ---- */
#lvlwin{position:absolute;left:.6rem;bottom:.6rem;width:min(33rem,42vw);height:9.2rem;pointer-events:auto;display:flex;align-items:center;gap:.9rem;padding:.5rem 1.1rem .5rem .9rem;z-index:6}
#lvlwin[hidden]{display:none}
#lvlwin.pop{animation:lvlpop .45s cubic-bezier(.2,1.6,.4,1)}
@keyframes lvlpop{from{transform:scale(.9);opacity:0}}
#lvlwin .ico{flex:none;width:4.6rem;height:4.6rem;display:grid;place-items:center;border-radius:50%;background:radial-gradient(circle,#fff6d8,#e2c98f 60%,#b8954f);box-shadow:0 0 18px #f3d17faa;animation:glow 1.2s ease-in-out infinite alternate;position:relative}
#lvlwin .ico::after{content:'';position:absolute;inset:-.45rem;background:var(--h-bezel) center/100% 100% no-repeat}
#lvlwin .ico svg,#lvlwin .ico img{width:68%;height:68%}
@keyframes glow{to{box-shadow:0 0 30px #f6dc8f}}
#lvlwin .txt{flex:1;text-align:center;display:flex;flex-direction:column;justify-content:center;height:100%}
#lvlwin b{font:700 1.22rem var(--serif);color:#7a1f10;letter-spacing:.03em}
#lvlwin .say{margin:.2rem 0 .15rem;font:.97rem/1.35 var(--serif);color:#2a1f13}
#lvlwin .new{margin:0;font:.86rem/1.35 var(--serif);color:#2f4a16}#lvlwin .new .cap{color:#6b4a26;margin-right:.3rem;font-size:.6rem}
#lvlwin .more{align-self:center;margin-top:.2rem;font:italic .8rem var(--serif);color:#5a3a1c;background:none;border:0;cursor:pointer;padding:.1rem .8rem}
#lvlwin .more:hover{color:#000;text-decoration:underline}
/* ---- Quest complete scroll ---- */
#scroll{width:min(27rem,60vw);max-height:70vh;top:40%;filter:drop-shadow(0 10px 24px #000b)}
#scroll.pop{animation:unroll .6s ease-out}
@keyframes unroll{from{clip-path:inset(48% 0 48% 0);opacity:.4}to{clip-path:inset(0 0 0 0);opacity:1}}
#scroll .roll{height:1.3rem;margin:0 -.6rem;border-radius:.7rem;background:var(--h-oak) 0 0/256px,#5a3c22;box-shadow:inset 0 .3rem .3rem #ffe0a844,inset 0 -.35rem .35rem #000a,0 2px 4px #0008}
#scroll .sheet{position:relative;padding:1rem 1.8rem 1.1rem;text-align:center;color:#2c2116;text-shadow:none;background:var(--h-vellum) 0 0/256px,#eadcb6;box-shadow:inset 1.2rem 0 1rem -1rem #7a4e1e99,inset -1.2rem 0 1rem -1rem #7a4e1e99;overflow:auto}
#scroll .x{position:absolute;right:.5rem;top:.4rem;width:1.8rem;height:1.8rem;border-radius:50%;border:0;background:var(--h-bezel) center/100% 100%,radial-gradient(#7a2a18 52%,#0000 54%);color:#f3e4c2;cursor:pointer;font:700 .8rem system-ui;padding:0}
#scroll h2{margin:.1rem 0 .2rem;font:700 1.6rem var(--serif);color:#7a1f10;letter-spacing:.04em}
#scroll .qn{margin:0;font:1rem var(--serif)}
#scroll .seal{width:4.2rem;height:4.2rem;margin:.6rem auto .2rem}#scroll .seal svg{width:100%;height:100%}
#scroll h4{font:700 .7rem var(--serif);letter-spacing:.22em;text-transform:uppercase;color:#6b4a26;margin:.6rem 0 .3rem}
#scroll ul{list-style:none;margin:0;padding:0;font:.97rem/1.45 var(--serif)}#scroll li.big{font:700 1.05rem var(--serif);color:#7a1f10}
#scroll .qp{margin:.8rem 0 0;font:.86rem system-ui;color:#4a3a22}#scroll .qp b{color:#7a1f10}
/* ---- Fallen ---- */
#fallen{width:min(30rem,62vw);z-index:9}
#fallen .page .soft{font-size:.86rem;color:#5a4830}
#fallen .kept{display:flex;flex-wrap:wrap;justify-content:center;gap:.25rem;margin:.3rem 0}
#fallen .kept .slot{width:2.9rem;background-color:#0002;border-radius:50%}
#fallen .packline{display:flex;align-items:center;gap:.6rem;text-align:left;margin:.2rem 0;font-size:.92rem}
#fallen .packline svg{flex:none;width:2.4rem;height:2.4rem}
#fallen .page .ok{color:#2f6a1c}
#fallveil{position:absolute;inset:0;display:grid;place-items:center;background:radial-gradient(60% 60% at 50% 50%,#1a0806aa,#060302f2);opacity:0;z-index:8;pointer-events:none}
#fallveil b{font:400 2.6rem var(--serif);letter-spacing:.18em;color:#e9c3a6;text-shadow:0 3px 14px #000}
#fallveil.go{animation:veil 2.6s ease-in-out}
@keyframes veil{0%{opacity:0}20%{opacity:1}65%{opacity:1}100%{opacity:0}}
/* ---- Front screens: title, loading, creation ---- */
#front{position:fixed;inset:0;z-index:20;font-family:Georgia,serif;color:var(--ink);overflow:hidden}
#front[hidden]{display:none}
#front .sky{position:absolute;inset:0;background:linear-gradient(180deg,#24343a 0%,#4f6a63 34%,#c8a876 58%,#e9c88c 63%,#384a35 64%,#1c2419 100%)}
#front svg.vale{position:absolute;left:0;bottom:0;width:100%;height:100%}
#front .mist{position:absolute;left:-20%;right:-20%;height:14%;top:52%;background:radial-gradient(50% 50% at 50% 50%,#f1dfc0aa,#0000);filter:blur(8px);animation:drift 38s ease-in-out infinite alternate;opacity:.55}
#front .mist.b{top:61%;height:10%;animation-duration:51s;animation-direction:alternate-reverse;opacity:.4}
@keyframes drift{from{transform:translateX(-6%)}to{transform:translateX(6%)}}
#front .veil{position:absolute;inset:0;background:radial-gradient(80% 70% at 50% 40%,#0000,#0b0d0b99)}
.brand{position:absolute;left:50%;top:15%;transform:translateX(-50%);text-align:center;width:90%}
.brand svg{width:7.4rem;height:7.4rem;filter:drop-shadow(0 3px 6px #000a)}
.brand h1{margin:.35rem 0 0;font:400 clamp(3rem,7.5vh,5.4rem) Georgia,serif;letter-spacing:.32em;padding-left:.32em;color:#f4e2bb;text-shadow:0 3px 0 #3b2c1a,0 6px 22px #000c}
.brand p{margin:.4rem 0 0;font:600 .78rem system-ui;letter-spacing:.42em;text-transform:uppercase;color:#e9cf98;text-shadow:0 2px 4px #000}
.login{position:absolute;left:50%;top:56%;transform:translateX(-50%);width:min(25rem,88vw);padding:1.2rem 1.6rem 1.25rem;text-align:center}
.login label{display:block;font:600 .66rem system-ui;letter-spacing:.2em;text-transform:uppercase;color:var(--mute);margin-bottom:.45rem}
.login input{width:100%;font:1.15rem Georgia,serif;padding:.55rem .7rem;background:#120f0c;color:var(--ink);border:1px solid #8c7047;border-radius:2px;text-align:center;box-shadow:inset 0 2px 5px #000a}
.login input:focus{outline:2px solid var(--hi);outline-offset:1px}
.login .ui-btn{margin-top:.9rem;width:100%;font-size:1.08rem;padding:.7rem}
.login small{display:block;margin-top:.75rem;font:.72rem/1.4 system-ui;color:var(--mute)}
.login .err{color:#f19a7c;min-height:1em;font:.76rem system-ui;margin-top:.4rem}
.foot{position:absolute;bottom:.9rem;width:100%;text-align:center;font:.7rem system-ui;letter-spacing:.12em;color:#d9c49a99}
.load{position:absolute;left:50%;top:58%;transform:translateX(-50%);width:min(34rem,86vw);text-align:center}
.load .track{height:1.15rem;border:2px solid var(--rim);box-shadow:0 0 0 1px #0b0a07,inset 0 0 0 1px #0b0a07;background:#16120e;border-radius:2px;overflow:hidden}
.load .track i{display:block;height:100%;width:0;background:linear-gradient(#e8c779,#a47c3c 60%,#7c5a26);box-shadow:inset 0 1px 0 #fff4;transition:width .3s}
.load .what{margin-top:.55rem;font:.86rem Georgia;color:#ecdcb8}
.load .tip{margin-top:2.2rem;padding:.9rem 1.3rem;font:1rem/1.45 Georgia;color:#f0e2c2}
.load .tip .cap{margin-bottom:.35rem}
#make{position:fixed;inset:0;z-index:15;pointer-events:none}
#make[hidden]{display:none}
#make .panel2{position:absolute;left:1.2rem;top:50%;transform:translateY(-50%);width:23rem;max-height:94vh;overflow:auto;padding:1rem 1.25rem 1.1rem;pointer-events:auto;scrollbar-width:thin}
#make h2{margin:0 0 .15rem;font:400 1.5rem Georgia;color:var(--hi);text-align:center;letter-spacing:.04em}
#make .sub{text-align:center;font:.76rem system-ui;color:var(--mute);margin-bottom:.6rem}
#make .grp{margin-top:.6rem}
#make .grp > div{display:flex;flex-wrap:wrap;gap:.3rem;align-items:center}
#make .sw{width:1.85rem;height:1.85rem;border-radius:50%;border:2px solid #0b0a07;box-shadow:0 0 0 1px #8c7047;cursor:pointer;padding:0}
#make .sw[aria-pressed=true]{box-shadow:0 0 0 2px var(--hi),0 0 8px #f3d17f}
#make .sw:focus-visible{outline:2px solid #fff;outline-offset:2px}
#make .pick{display:flex;align-items:center;justify-content:space-between;width:100%;background:#120f0c;border:1px solid #6d5636;border-radius:2px}
#make .pick button{background:none;border:0;color:var(--hi);font:1.1rem system-ui;padding:.25rem .75rem;cursor:pointer}
#make .pick button:hover{background:#ffffff14}#make .pick span{font-size:.95rem}
#make .seg{display:flex;width:100%;gap:2px}#make .seg button{flex:1;padding:.35rem;font:.9rem Georgia;color:var(--ink);background:#120f0c;border:1px solid #6d5636;cursor:pointer}
#make .seg button[aria-pressed=true]{background:linear-gradient(#6a5434,#3d3121);border-color:var(--hi)}
#make input{width:100%;font:1rem Georgia;padding:.4rem .6rem;background:#120f0c;color:var(--ink);border:1px solid #8c7047;border-radius:2px}
#make .act{display:flex;gap:.5rem;margin-top:1rem}#make .act .ui-btn{flex:1;padding:.6rem .4rem}
#make .spin{position:absolute;left:25rem;right:0;top:0;bottom:0;pointer-events:auto;cursor:grab}
#make .hint{position:absolute;bottom:1.4rem;left:calc(25rem + (100% - 25rem) / 2);transform:translateX(-50%);font:.78rem system-ui;letter-spacing:.12em;color:#f1e2c2;text-shadow:0 1px 3px #000;pointer-events:none}
#fade{position:fixed;inset:0;background:#0b0d0b;z-index:30;pointer-events:none;opacity:0;transition:opacity .6s}
@media (max-width:1100px){#chat,#lvlwin{width:min(28rem,48vw);height:9rem}}
`;
const style = document.createElement('style');
style.textContent = css;
document.head.append(style);
