// One stylesheet for the game interface: front screens, HUD, side panel,
// chatbox, dialogue, menus and windows. The host serves only .js, so the CSS
// lives here. Rem scale follows the window height (index.html), so 720p and
// 1080p read alike. Palette: stained timber, brass fittings and parchment,
// taken from Whisperflow Landing's boards, lamps and notices.
const css = `
:root{--wood:#1f1b15;--wood2:#2c261d;--rim:#8c7047;--brass:#c39a5c;--hi:#ecd093;--ink:#f3e4c2;--mute:#bfa77d;--parch:#e7d7b2;--pink:#2c2116;
--q0:#e58a6f;--q1:#ecd06d;--q2:#93d27c;--npc:#f2dc6a;--obj:#7fd6d0;--item:#f2a65a;--foe:#f2dc6a}
#ui{position:absolute;inset:0;pointer-events:none;font-family:Georgia,serif;color:var(--ink);text-shadow:0 1px 2px #0009;z-index:3}
#ui[hidden]{display:none}
.frame{background:linear-gradient(180deg,#2d271ef4,#1c1914f4),repeating-linear-gradient(90deg,#0000 0 7px,#ffffff05 7px 9px);border:2px solid var(--rim);
 box-shadow:0 0 0 1px #0b0a07,inset 0 0 0 1px #0d0b08,inset 0 0 0 2px #5a4730aa,0 6px 18px #0007;border-radius:3px}
.frame.parch{background:linear-gradient(180deg,#eadcb9,#dccaa0);color:var(--pink);text-shadow:none}
.cap{font:600 .64rem system-ui,sans-serif;letter-spacing:.2em;text-transform:uppercase;color:var(--mute)}
.ui-btn{pointer-events:auto;font:1rem Georgia,serif;color:var(--ink);background:linear-gradient(#5a4730,#3a2e20);border:1px solid #c7a065;border-radius:2px;padding:.55rem 1.3rem;cursor:pointer;
 box-shadow:inset 0 1px 0 #f3d79a55,0 2px 4px #0008;text-shadow:0 1px 2px #000}
.ui-btn:hover{background:linear-gradient(#73603f,#4a3b28)}.ui-btn:focus-visible{outline:2px solid var(--hi);outline-offset:2px}
.ui-btn[disabled]{opacity:.45;cursor:default}
/* ---- Minimap, compass and orbs (top right) ---- */
#mapbox{position:absolute;top:.6rem;right:.6rem;width:15.6rem;height:12.2rem;pointer-events:none}
#minimap{position:absolute;right:0;top:0;width:12rem;height:12rem;border-radius:50%;pointer-events:auto;cursor:pointer;
 box-shadow:0 0 0 3px #0b0a07,0 0 0 6px var(--rim),0 0 0 8px #0b0a07,0 6px 16px #0009;background:#24301f}
#compass{position:absolute;right:9.85rem;top:-.1rem;width:2.9rem;height:2.9rem;border-radius:50%;pointer-events:auto;cursor:pointer;padding:0;border:0;background:none}
#compass svg{width:100%;height:100%;filter:drop-shadow(0 2px 2px #000a)}
.orb{position:absolute;width:3.5rem;height:3.5rem;pointer-events:auto;display:flex;align-items:center;cursor:default;padding:0;border:0;background:none;font:inherit;color:inherit}
.orb .num{position:absolute;right:3.55rem;top:.95rem;min-width:2.5rem;white-space:nowrap;padding:.08rem .35rem;font:700 .82rem system-ui,sans-serif;color:#9ee07a;text-align:right;
 background:linear-gradient(90deg,#0000,#141210e8 35%);border-radius:3px 0 0 3px;text-shadow:0 1px 1px #000}
.orb .ball{position:absolute;right:0;top:0;width:3.5rem;height:3.5rem;border-radius:50%;box-shadow:0 0 0 2px #0b0a07,0 0 0 4px var(--rim),0 0 0 5px #0b0a07,0 3px 6px #000a;overflow:hidden;background:#151311}
.orb .fill{position:absolute;left:0;right:0;bottom:0;height:100%;transition:height .25s}
.orb .ball svg{position:absolute;inset:18%;width:64%;height:64%}
.orb.hp{right:12.25rem;top:3.1rem}.orb.run{right:11.55rem;top:7.25rem;cursor:pointer}
.orb.hp .fill{background:radial-gradient(circle at 40% 30%,#e0705a,#8c2a1f 60%,#4e130e)}
.orb.run .fill{background:radial-gradient(circle at 40% 30%,#d8c690,#8a7340 60%,#4a3a1c)}
.orb.run.on .fill{background:radial-gradient(circle at 40% 30%,#f5e49a,#c9a24a 60%,#7a5a1f)}
.orb.run.on .ball{box-shadow:0 0 0 2px #0b0a07,0 0 0 4px var(--hi),0 0 0 5px #0b0a07,0 0 10px #f3d17f88}
.orb:focus-visible .ball{outline:2px solid var(--hi);outline-offset:4px}
/* ---- Side panel (right) ---- */
#side{position:absolute;right:.6rem;top:13.3rem;width:16.2rem;pointer-events:auto;display:flex;flex-direction:column}
#tabs{display:flex;gap:2px;padding:3px 3px 0}
#tabs button{flex:1;height:2.55rem;padding:0;border:1px solid #6d5636;border-bottom:0;border-radius:4px 4px 0 0;background:linear-gradient(#3a3024,#231e17);cursor:pointer;display:grid;place-items:center}
#tabs button svg{width:1.55rem;height:1.55rem;opacity:.82}
#tabs button:hover{background:linear-gradient(#4c3f2d,#2a241b)}
#tabs button[aria-selected=true]{background:linear-gradient(#6a5434,#3d3121);border-color:#d0a868}
#tabs button[aria-selected=true] svg{opacity:1}
#tabs button:focus-visible{outline:2px solid var(--hi);outline-offset:-3px}
#tabs button.flash{animation:flash 1s 4}
@keyframes flash{50%{background:linear-gradient(#a7823f,#6b5229)}}
#pane{height:19.9rem;padding:.55rem .55rem .5rem;overflow:hidden;position:relative}
#pane h3{margin:0 0 .45rem;font:600 .66rem system-ui;letter-spacing:.2em;text-transform:uppercase;color:var(--mute);text-align:center}
.slots{display:grid;grid-template-columns:repeat(4,1fr);gap:.22rem}
.slot{aspect-ratio:1/1.02;position:relative;border-radius:3px;background:radial-gradient(circle at 50% 45%,#3a3125,#231e17 70%);box-shadow:inset 0 0 0 1px #0d0b08,inset 0 1px 0 #ffffff10;display:grid;place-items:center;cursor:default}
.slot canvas{width:94%;height:94%;pointer-events:none}
.slot.full{cursor:pointer}.slot.full:hover{box-shadow:inset 0 0 0 1px var(--brass)}
.slot .n{position:absolute;left:.18rem;top:.06rem;font:700 .7rem system-ui;color:#f4e08a;text-shadow:0 1px 1px #000,0 0 2px #000}
.slot.drag{opacity:.35}.slot.over{box-shadow:inset 0 0 0 2px var(--hi)}
.gear{display:grid;grid-template-columns:repeat(3,2.75rem);gap:.28rem 1.15rem;justify-content:center}
.gear .slot{width:2.75rem}.gear .slot svg{width:58%;height:58%;opacity:.2}
.gear .slot.worn{background:radial-gradient(circle at 50% 45%,#4a3d2a,#2a231a 72%);box-shadow:inset 0 0 0 1px #0d0b08,inset 0 0 0 2px #8c704766}
.gear .blank{visibility:hidden}
.gear .kept-btn{border:0;padding:0;cursor:pointer;width:2.75rem}.gear .kept-btn svg{opacity:.85;width:66%;height:66%}.gear .kept-btn:hover{box-shadow:inset 0 0 0 1px var(--brass)}
table.bonus{width:100%;margin:.45rem 0 0;border-collapse:collapse;font:.74rem system-ui}
table.bonus th{font-weight:600;color:var(--mute);text-align:left;padding:.08rem .3rem;font-size:.68rem;letter-spacing:.04em}
table.bonus tr:first-child th{text-align:center}table.bonus th svg{width:1.15rem;height:1.15rem;vertical-align:middle}
table.bonus td{text-align:center;color:#d8c9a8;padding:.1rem .3rem;background:#ffffff08;border:1px solid #0d0b08}table.bonus td.up{color:#9ee07a}table.bonus td.down{color:#ff8a6a}
.gfoot{display:flex;justify-content:space-between;font:.7rem system-ui;color:var(--mute);margin-top:.35rem;padding:0 .15rem}.gfoot span:first-child{color:var(--item)}
.slot.locked::after{content:'';position:absolute;inset:0;border-radius:3px;background:#8e241466;box-shadow:inset 0 0 0 1px #c8402c88}
#hovertext .req-ok{color:#9ee07a;font-size:.78rem}#hovertext .req-no{color:#ff7a5a;font-size:.78rem}
.slots.banking .slot.full{box-shadow:inset 0 0 0 1px #c39a5c55}
.note{font:.72rem system-ui;color:var(--mute);text-align:center;line-height:1.4;margin:.6rem .2rem 0}
.skills{display:grid;grid-template-columns:1fr 1fr;gap:.26rem;height:15.4rem}
.skill{display:flex;align-items:center;gap:.22rem;padding:.2rem .3rem;border-radius:3px;background:linear-gradient(#352c21,#241f18);box-shadow:inset 0 0 0 1px #0d0b08;cursor:default;min-width:0}
.skill svg{width:1.35rem;height:1.35rem;flex:none}
.skill b{font:700 .9rem system-ui;color:#f4e08a;margin-left:auto;flex:none;padding-left:.15rem}
.skill span{font-size:.68rem;line-height:1.1;flex:1;min-width:0;white-space:nowrap;letter-spacing:-.02em;overflow:hidden;text-overflow:ellipsis}
.skill span i{display:block;height:.22rem;margin-top:.26rem;background:#0d0b08;border-radius:2px;overflow:hidden}.skill span em{display:block;height:100%;background:linear-gradient(90deg,#7a9a3a,#b5d35a)}
.skill.pulse{animation:skpulse 1s ease-in-out 6}
@keyframes skpulse{50%{background:linear-gradient(#7a6234,#4a3a20);box-shadow:inset 0 0 0 1px var(--hi),0 0 10px #f3d17f88}}
.skill:hover{box-shadow:inset 0 0 0 1px var(--brass)}
.total{margin-top:.55rem;text-align:center;font:.78rem system-ui;color:var(--mute)}.total b{color:#f4e08a}
#qlist{height:16.2rem;overflow:auto;scrollbar-width:thin;scrollbar-color:#8c7047 #1a1612;padding-right:.2rem}
#qlist .grp{font:600 .6rem system-ui;letter-spacing:.18em;text-transform:uppercase;color:var(--mute);margin:.35rem 0 .15rem}
#qlist button{display:block;width:100%;text-align:left;background:none;border:0;padding:.22rem .3rem;font:.9rem Georgia,serif;cursor:pointer;border-radius:2px;color:var(--q0)}
#qlist button.s1{color:var(--q1)}#qlist button.s2{color:var(--q2)}
#qlist button:hover,#qlist button:focus-visible{background:#ffffff12;outline:0}
.qkey{display:flex;justify-content:space-between;font:.66rem system-ui;margin-top:.4rem;color:var(--mute)}
.qkey i{font-style:normal}.qkey .k0{color:var(--q0)}.qkey .k1{color:var(--q1)}.qkey .k2{color:var(--q2)}
.set{display:flex;flex-direction:column;gap:.4rem;height:100%;overflow:auto;scrollbar-width:thin;scrollbar-color:#8c7047 #0000}
.set .row{display:flex;justify-content:space-between;align-items:center;font-size:.86rem}
.set .ui-btn{padding:.35rem .8rem;font-size:.82rem}
.set .ui-btn.retaliate{align-self:center;margin-top:.15rem;padding:.45rem 1.2rem;line-height:1.15}.set .ui-btn.retaliate small{font:600 .7rem system-ui;letter-spacing:.12em;text-transform:uppercase;color:#c9b48a;margin-left:.4rem}
.combat .weapon{display:flex;align-items:center;gap:.5rem;padding:.35rem .5rem;border-radius:3px;background:#00000033;box-shadow:inset 0 0 0 1px #0d0b08}
.combat .weapon svg{width:2rem;height:2rem;flex:none}.combat .weapon div{flex:1;line-height:1.2}.combat .weapon b{font:700 .88rem Georgia,serif;color:var(--item)}
.combat .weapon small{display:block;font:.68rem system-ui;color:var(--mute)}.combat .weapon > span{font:.62rem system-ui;color:var(--mute);text-align:center;line-height:1.15}.combat .weapon > span b{display:block;font:700 1.05rem system-ui;color:#f4e08a}
.stances{display:flex;flex-direction:column;gap:.28rem}
.stance{pointer-events:auto;text-align:left;padding:.42rem .7rem;border:1px solid #6d5636;border-radius:3px;background:linear-gradient(#3a3024,#231e17);color:var(--ink);cursor:pointer;font:inherit}
.stance b{display:block;font:700 .9rem Georgia,serif}.stance small{font:.68rem system-ui;color:var(--mute)}
.stance:hover{background:linear-gradient(#4c3f2d,#2a241b)}.stance.on{background:linear-gradient(#6a5434,#3d3121);border-color:var(--hi);box-shadow:0 0 8px #f3d17f44}.stance.on small{color:#f1dfb5}
.stance:focus-visible{outline:2px solid var(--hi);outline-offset:1px}
.qskill{display:flex;align-items:center;justify-content:space-between;gap:.4rem;font:.7rem system-ui;color:var(--mute);white-space:nowrap}
.qskill .seg{display:flex;gap:2px}.qskill .seg button{width:1.9rem;height:1.9rem;padding:.2rem;border:1px solid #6d5636;border-radius:3px;background:#1a1612;cursor:pointer}
.qskill .seg button svg{width:100%;height:100%;opacity:.55}.qskill .seg button[aria-pressed=true]{border-color:var(--hi);background:#4a3b28}.qskill .seg button[aria-pressed=true] svg{opacity:1}
.set .ui-btn.retaliate.on{border-color:var(--hi);box-shadow:0 0 8px #f3d17f55}.set .ui-btn.retaliate.on small{color:#9ee07a}
.set dl{display:grid;grid-template-columns:max-content 1fr;gap:.18rem .6rem;margin:.1rem 0 0;font-size:.72rem;line-height:1.25}
.set dt{color:var(--hi);font:600 .68rem system-ui}.set dd{margin:0;color:#e9dcc0}
.set .logout{margin-top:auto}
.dbg{max-height:7rem;overflow:auto;font-size:.72rem}.dbg button{display:block;width:100%;text-align:left;background:none;border:0;color:#bfe6d6;cursor:pointer;padding:.1rem}
/* ---- Chatbox (bottom left) ---- */
#chat{position:absolute;left:.6rem;bottom:.6rem;width:min(33rem,42vw);height:9.2rem;pointer-events:auto;display:flex;flex-direction:column}
#chat .log{flex:1;overflow:auto;padding:.45rem .7rem .2rem;font:.86rem/1.32 Georgia,serif;scrollbar-width:thin;scrollbar-color:#8c7047 #0000;
 background:linear-gradient(#0000,#0000),linear-gradient(180deg,#e4d3acd0,#d8c497c4);color:#2a1f13;text-shadow:none;border-radius:2px 2px 0 0;box-shadow:inset 0 0 12px #6d55305e}
#chat .log p{margin:0 0 .08rem}#chat .log .game{color:#2a1f13}#chat .log .quest{color:#7a1f10}#chat .log .warn{color:#8c2a12}#chat .log .ex{color:#1d3d57}#chat .log .lvl{color:#235c12}#chat .log .say{color:#22307a}
#chat .bar{display:flex;gap:2px;padding:3px 3px 2px;font:.7rem system-ui}
#chat .bar span{padding:.18rem .7rem;border-radius:2px;background:linear-gradient(#4c3f2d,#2a241b);color:var(--ink);border:1px solid #6d5636}
#chat .bar em{margin-left:auto;font-style:normal;color:var(--mute);padding:.2rem .4rem}
/* ---- Hover text, context menu, overhead health ---- */
#hovertext{position:absolute;left:0;top:0;font:700 .92rem system-ui,sans-serif;white-space:nowrap;color:#fff;text-shadow:1px 1px 0 #000,0 0 3px #000;pointer-events:none;display:none;z-index:6}
#hovertext .more{font-weight:400;color:#e8e0cf;font-size:.78rem}
.c-npc{color:var(--npc)}.c-obj{color:var(--obj)}.c-item{color:var(--item)}.c-peer{color:#fff}.c-lv0{color:#7fe05a}.c-lv1{color:#f6e24a}.c-lv2{color:#ff6a3d}
#ctx{position:absolute;min-width:11rem;pointer-events:auto;z-index:8;padding:0 0 .2rem;font:.88rem system-ui,sans-serif}
#ctx header{position:static;all:unset;display:block;font:700 .78rem system-ui;color:var(--mute);padding:.32rem .6rem .28rem;border-bottom:1px solid #6d5636;background:#14110d}
#ctx button{display:block;width:100%;text-align:left;font:inherit;color:#fff;background:none;border:0;padding:.24rem .6rem;cursor:pointer;white-space:nowrap;text-shadow:1px 1px 0 #000}
#ctx button:hover,#ctx button:focus-visible{background:#ffffff1c;outline:0}
.ohp{position:absolute;width:3.2rem;height:.42rem;transform:translate(-50%,-100%);background:#b3241a;box-shadow:0 0 0 1px #000;display:none;pointer-events:none}
.ohp i{display:block;height:100%;background:#4fc23b}
/* ---- Area banner ---- */
#area{position:absolute;top:1.1rem;left:50%;transform:translateX(-50%);text-align:center;opacity:0;transition:opacity 1.2s;pointer-events:none}
#area.show{opacity:1}#area b{display:block;font:1.65rem Georgia,serif;letter-spacing:.06em;color:#f6e7c6;text-shadow:0 2px 6px #000c}
#area .cap{color:#e5c98f;text-shadow:0 1px 3px #000}
/* ---- Dialogue ---- */
#talk{position:absolute;left:calc((100% - 17rem) / 2);bottom:11.8rem;transform:translateX(-50%);width:min(40rem,62vw);min-height:9.6rem;pointer-events:auto;display:flex;align-items:stretch;z-index:5}
#talk[hidden]{display:none}
#talk .face{flex:none;width:9rem;display:grid;place-items:center}
#talk .face i{display:block;overflow:hidden;background:#1d1a15;width:7.6rem;height:7.6rem;border-radius:50%;box-shadow:0 0 0 3px #0b0a07,0 0 0 6px var(--rim),0 0 0 7px #0b0a07,inset 0 0 14px #000a}
#talk .face.none{display:none}
#talk .face canvas{width:100%;height:100%;display:block}
#talk .body{flex:1;padding:.7rem 1.4rem .75rem .4rem;display:flex;flex-direction:column;text-align:center}
#talk .who{font:700 1rem Georgia,serif;color:#7a1f10;letter-spacing:.04em;margin-bottom:.35rem}
#talk .line{flex:1;font:1rem/1.42 Georgia,serif;color:#2a1f13;display:flex;align-items:center;justify-content:center;min-height:3.2rem;white-space:pre-line}
#talk .opts{display:flex;flex-direction:column;gap:.12rem;align-items:center;margin:.1rem 0 .1rem}
#talk .opts button{background:none;border:0;font:1rem Georgia,serif;color:#2a1f13;cursor:pointer;padding:.14rem .6rem;border-radius:2px}
#talk .opts button:hover,#talk .opts button:focus-visible{color:#fff;background:#6d5636;outline:0}
#talk .more{align-self:center;margin-top:.3rem;font:.8rem system-ui;color:#5a3a1c;background:none;border:0;cursor:pointer;padding:.2rem .8rem}
#talk .more:hover,#talk .more:focus-visible{color:#000;text-decoration:underline;outline:0}
/* ---- Windows (quest journal, controls) ---- */
.win{position:absolute;left:calc((100% - 17rem) / 2);top:47%;transform:translate(-50%,-50%);width:min(40rem,64vw);max-height:78vh;display:flex;flex-direction:column;pointer-events:auto;z-index:7}
.win[hidden]{display:none}
.win > header{position:static;all:unset;display:flex;align-items:center;justify-content:center;padding:.7rem 2.4rem .6rem;border-bottom:2px solid var(--rim);background:linear-gradient(#3c3123,#241e16);position:relative}
.win > header b{font:700 1.25rem Georgia,serif;color:var(--hi);letter-spacing:.05em}
.win > header button{position:absolute;right:.45rem;top:.45rem;width:1.9rem;height:1.9rem;border-radius:50%;border:1px solid #c7a065;background:#5a2a1c;color:#f3e4c2;cursor:pointer;font:700 .9rem system-ui;padding:0}
.win .page{margin:.7rem;padding:1rem 1.6rem 1.2rem;overflow:auto;font:1rem/1.5 Georgia,serif;text-align:center}
.win .page h4{font:600 .66rem system-ui;letter-spacing:.2em;text-transform:uppercase;color:#6b4a26;margin:1rem 0 .3rem}
.win .page p{margin:.25rem 0}.win .page .intro{font-style:italic;color:#4a3a24}.win .page .now{font-weight:600;color:#2a1f13}.win .page s{color:#7d6a4f}.win .page .ok{color:#2f6a1c}.win .page .no{color:#8e2414}
.win .page .done{font:700 1.05rem Georgia;color:#7a1f10;margin-top:.8rem}
.win .page ul{list-style:none;margin:0;padding:0}
.win .page .qpt{font:700 1rem Georgia;color:#7a1f10}.win .page small{font:.74rem system-ui;color:#6b5a40}.win .page .qtot{margin-top:.7rem;font:.86rem system-ui;color:#4a3a22}
/* ---- Bank ---- */
#bankwin{width:min(36rem,62vw);height:min(30rem,74vh)}
#bankwin .btop{display:flex;align-items:center;justify-content:space-between;gap:.6rem;padding:.5rem .8rem .2rem;font:.76rem system-ui;color:var(--mute)}
#bankwin .btop input{width:11rem;font:.85rem Georgia,serif;padding:.28rem .5rem;background:#120f0c;color:var(--ink);border:1px solid #6d5636;border-radius:2px;pointer-events:auto}
#bankwin .bgrid{flex:1;overflow:auto;display:grid;grid-template-columns:repeat(auto-fill,minmax(3.1rem,1fr));grid-auto-rows:min-content;gap:.25rem;margin:.35rem .7rem;padding:.4rem;background:#0f0d0a88;box-shadow:inset 0 0 0 1px #0d0b08,inset 0 2px 8px #000a;scrollbar-width:thin;scrollbar-color:#8c7047 #1a1612;align-content:start}
#bankwin .bgrid .slot.dim{opacity:.55;cursor:default}
#bankwin .bgrid .empty{grid-column:1/-1;text-align:center;font:.86rem Georgia;color:var(--mute);margin:2rem 0}
#bankwin .bnote{margin:0 .8rem;font:.74rem system-ui;color:#f2c27a;text-align:center}
#bankwin footer{display:flex;align-items:center;justify-content:space-between;gap:.6rem;padding:.45rem .8rem .6rem;border-top:1px solid #6d5636;flex-wrap:wrap}
#bankwin .qty{display:flex;align-items:center;gap:2px;font:.7rem system-ui;color:var(--mute)}#bankwin .qty span{margin-right:.4rem}
#bankwin .qty button{min-width:2.1rem;padding:.3rem .45rem;font:600 .76rem system-ui;color:var(--ink);background:linear-gradient(#3a3024,#231e17);border:1px solid #6d5636;border-radius:2px;cursor:pointer}
#bankwin .qty button.on{background:linear-gradient(#6a5434,#3d3121);border-color:var(--hi);color:#fff}
#bankwin .xin input{width:5.2rem;font:.85rem system-ui;padding:.25rem .4rem;background:#120f0c;color:var(--ink);border:1px solid #8c7047}
#bankwin .dep{display:flex;gap:.35rem}#bankwin .dep .ui-btn{padding:.38rem .7rem;font-size:.78rem}
#bankwin.chest .qty{visibility:hidden}
/* ---- Level-up message: takes over the chatbox, as the pre-EoC one did ---- */
#lvlwin{position:absolute;left:.6rem;bottom:.6rem;width:min(33rem,42vw);height:9.2rem;pointer-events:auto;display:flex;align-items:center;gap:.9rem;padding:.5rem 1.1rem .5rem .9rem;z-index:6}
#lvlwin[hidden]{display:none}
#lvlwin.pop{animation:lvlpop .45s cubic-bezier(.2,1.6,.4,1)}
@keyframes lvlpop{from{transform:scale(.9);opacity:0}}
#lvlwin .ico{flex:none;width:4.6rem;height:4.6rem;display:grid;place-items:center;border-radius:50%;background:radial-gradient(circle,#fff6d8,#e2c98f 60%,#b8954f);box-shadow:0 0 0 2px #6d5636,0 0 18px #f3d17faa;animation:glow 1.2s ease-in-out infinite alternate}
#lvlwin .ico svg{width:68%;height:68%}
@keyframes glow{to{box-shadow:0 0 0 2px #6d5636,0 0 30px #f6dc8f}}
#lvlwin .txt{flex:1;text-align:center;display:flex;flex-direction:column;justify-content:center;height:100%}
#lvlwin b{font:700 1.18rem Georgia,serif;color:#7a1f10;letter-spacing:.03em}
#lvlwin .say{margin:.2rem 0 .15rem;font:.95rem/1.35 Georgia,serif;color:#2a1f13}
#lvlwin .new{margin:0;font:.84rem/1.35 Georgia,serif;color:#2f4a16}#lvlwin .new .cap{color:#6b4a26;margin-right:.3rem;font-size:.6rem}
#lvlwin .more{align-self:center;margin-top:.2rem;font:.78rem system-ui;color:#5a3a1c;background:none;border:0;cursor:pointer;padding:.1rem .8rem}
#lvlwin .more:hover{color:#000;text-decoration:underline}
/* ---- Quest complete scroll ---- */
#scroll{width:min(27rem,60vw);max-height:70vh;top:40%;filter:drop-shadow(0 10px 24px #000b)}
#scroll.pop{animation:unroll .6s ease-out}
@keyframes unroll{from{clip-path:inset(48% 0 48% 0);opacity:.4}to{clip-path:inset(0 0 0 0);opacity:1}}
#scroll .roll{height:1.3rem;margin:0 -.6rem;border-radius:.7rem;background:linear-gradient(#c9b07a,#f0dfb2 40%,#a88a52 80%,#6d5530);box-shadow:0 2px 4px #0008}
#scroll .sheet{position:relative;padding:1rem 1.8rem 1.1rem;text-align:center;color:#2c2116;text-shadow:none;background:linear-gradient(90deg,#d8c495,#eadcb6 12%,#efe3c1 50%,#eadcb6 88%,#d8c495);overflow:auto}
#scroll .x{position:absolute;right:.5rem;top:.4rem;width:1.7rem;height:1.7rem;border-radius:50%;border:1px solid #8c7047;background:#5a2a1c;color:#f3e4c2;cursor:pointer;font:700 .8rem system-ui;padding:0}
#scroll h2{margin:.1rem 0 .2rem;font:700 1.55rem Georgia,serif;color:#7a1f10;letter-spacing:.04em}
#scroll .qn{margin:0;font:1rem Georgia,serif}
#scroll .seal{width:4.2rem;height:4.2rem;margin:.6rem auto .2rem}#scroll .seal svg{width:100%;height:100%}
#scroll h4{font:600 .66rem system-ui;letter-spacing:.2em;text-transform:uppercase;color:#6b4a26;margin:.6rem 0 .3rem}
#scroll ul{list-style:none;margin:0;padding:0;font:.95rem/1.45 Georgia,serif}#scroll li.big{font:700 1.05rem Georgia;color:#7a1f10}
#scroll .qp{margin:.8rem 0 0;font:.86rem system-ui;color:#4a3a22}#scroll .qp b{color:#7a1f10}
/* ---- Fallen ---- */
#fallen{width:min(30rem,62vw);z-index:9}
#fallen .page .soft{font-size:.86rem;color:#5a4830}
#fallen .kept{display:flex;flex-wrap:wrap;justify-content:center;gap:.25rem;margin:.3rem 0}
#fallen .kept .slot{width:2.9rem}
#fallen .packline{display:flex;align-items:center;gap:.6rem;text-align:left;margin:.2rem 0;font-size:.92rem}
#fallen .packline svg{flex:none;width:2.4rem;height:2.4rem}
#fallen .page .ok{color:#2f6a1c}
#fallveil{position:absolute;inset:0;display:grid;place-items:center;background:radial-gradient(60% 60% at 50% 50%,#1a0806aa,#060302f2);opacity:0;z-index:8;pointer-events:none}
#fallveil b{font:400 2.6rem Georgia,serif;letter-spacing:.18em;color:#e9c3a6;text-shadow:0 3px 14px #000}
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
