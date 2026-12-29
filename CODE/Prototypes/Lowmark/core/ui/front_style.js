// Look of the front screens (title, loading, character creation): carved oak
// frames with bronze fittings around parchment, a cast-gold wordmark, and a
// wooden loading track. The surfaces are painted once into canvases here
// (grain, fibre, foxing), so nothing reads as a flat rectangle. Injected after
// core/ui/style.js; every rule is scoped to the front screens' own classes.
const seeded = n => {let s = n >>> 0 || 1; return (a = 0, b = 1) => {s = (Math.imul(1664525, s) + 1013904223) >>> 0; return a + (b - a) * s / 4294967296}};
function paint(w, h, fn) {const c = document.createElement('canvas'); c.width = w; c.height = h; fn(c.getContext('2d'), w, h); return c.toDataURL('image/png')}

// Dark oak, grain running along the board.
function oak(c, w, h) {
 const r = seeded(17);
 const g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#3e2a1a'); g.addColorStop(.5, '#4a321f'); g.addColorStop(1, '#36241a');
 c.fillStyle = g; c.fillRect(0, 0, w, h);
 for (let i = 0; i < 520; i++) {
  const y = r(0, h), amp = r(.5, 3.5), f = r(.004, .02), ph = r(0, 6.3);
  c.strokeStyle = r() < .6 ? `rgba(20,12,6,${r(.08, .3)})` : `rgba(140,100,60,${r(.05, .16)})`; c.lineWidth = r(.4, 1.8);
  c.beginPath(); for (let x = 0; x <= w; x += 6) {const yy = y + amp * Math.sin(x * f + ph) + 2 * Math.sin(x * .003 + i); x ? c.lineTo(x, yy) : c.moveTo(x, yy)} c.stroke();
 }
 for (let i = 0; i < 6; i++) {
  const x = r(0, w), y = r(0, h), rx = r(6, 16), ry = r(2, 5);
  for (let k = 5; k > 0; k--) {c.strokeStyle = `rgba(22,12,6,${.08 * k})`; c.lineWidth = 1; c.beginPath(); c.ellipse(x, y, rx * k / 3, ry * k / 3, 0, 0, 6.3); c.stroke()}
 }
 for (let i = 0; i < 2500; i++) {c.fillStyle = `rgba(${r() < .5 ? '0,0,0' : '255,220,170'},${r(.02, .07)})`; c.fillRect(r(0, w), r(0, h), r(1, 6), 1)}
}
// Parchment: warm vellum with fibres, mottling and foxing.
function vellum(c, w, h) {
 const r = seeded(23);
 c.fillStyle = '#e8d5aa'; c.fillRect(0, 0, w, h);
 for (let i = 0; i < 90; i++) {
  const x = r(0, w), y = r(0, h), s = r(30, 160), g = c.createRadialGradient(x, y, 0, x, y, s), dark = r() < .55;
  g.addColorStop(0, dark ? `rgba(150,110,60,${r(.04, .11)})` : `rgba(255,246,220,${r(.08, .2)})`); g.addColorStop(1, 'rgba(0,0,0,0)');
  c.fillStyle = g; c.fillRect(x - s, y - s, s * 2, s * 2);
 }
 for (let i = 0; i < 3200; i++) {
  const x = r(0, w), y = r(0, h), a = r(0, 6.3), l = r(3, 14);
  c.strokeStyle = `rgba(${r() < .5 ? '120,88,48' : '255,250,232'},${r(.04, .13)})`; c.lineWidth = r(.3, .9);
  c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); c.stroke();
 }
 for (let i = 0; i < 46; i++) {const x = r(0, w), y = r(0, h), s = r(1, 4); c.fillStyle = `rgba(130,80,40,${r(.08, .26)})`; c.beginPath(); c.arc(x, y, s, 0, 6.3); c.fill()}
}
// Rough stone for the loading track's bed.
function slate(c, w, h) {
 const r = seeded(41);
 c.fillStyle = '#211b15'; c.fillRect(0, 0, w, h);
 for (let i = 0; i < 4000; i++) {c.fillStyle = `rgba(${r() < .5 ? '0,0,0' : '200,170,130'},${r(.03, .09)})`; c.fillRect(r(0, w), r(0, h), r(1, 3), r(1, 3))}
}
// A bronze corner bracket with rivets (drawn for the top-left corner).
const CORNER = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f3d38c"/><stop offset=".35" stop-color="#c08a3e"/><stop offset=".7" stop-color="#7a4c1c"/><stop offset="1" stop-color="#b07a36"/></linearGradient>
<filter id="s"><feDropShadow dx="1" dy="2" stdDeviation="1.4" flood-color="#000" flood-opacity=".7"/></filter></defs>
<g filter="url(#s)"><path d="M4 4h46c3 0 4 2 2 4l-8 6c-2 1-3 2-5 2H18c-1 0-2 1-2 2v13c0 2-1 3-2 5l-6 8c-2 2-4 1-4-2z" fill="url(#g)" stroke="#3a220c" stroke-width="1.6"/>
<path d="M8 8h38M8 8v36" stroke="#fff3c8" stroke-opacity=".45" stroke-width="1.2" fill="none"/>
<circle cx="10" cy="10" r="3.2" fill="#e8c27a" stroke="#4a2c10"/><circle cx="34" cy="10" r="2.4" fill="#d9b06a" stroke="#4a2c10"/><circle cx="10" cy="34" r="2.4" fill="#d9b06a" stroke="#4a2c10"/>
<circle cx="9.2" cy="9.2" r="1" fill="#fff6dc"/></g></svg>`;

let done = false;
export function frontStyle() {
 if (done) return; done = true;
 const wood = paint(512, 256, oak), parch = paint(512, 512, vellum), stone = paint(256, 64, slate);
 const corner = 'data:image/svg+xml,' + encodeURIComponent(CORNER);
 const css = `
:root{--oak:url(${wood});--vellum:url(${parch});--slate:url(${stone});--corner:url("${corner}");--gold:#f1cf82;--inkd:#2b1b0c;--inkm:#5a3f22}
#front{font-family:'Palatino Linotype','Book Antiqua',Palatino,Georgia,serif;background:#0d0b09}
#front .scene3d,#shape .scene3d{position:absolute;inset:0;width:100%!important;height:100%!important;display:block}
#front .cm-bg{position:absolute;inset:-3%;background:center/cover no-repeat;animation:cmKen 70s ease-in-out infinite alternate;opacity:0;transition:opacity 1.6s}
#front .cm-bg.on{opacity:1}
@keyframes cmKen{from{transform:scale(1.0) translate(0,0)}to{transform:scale(1.07) translate(-1.5%,-1%)}}
#front .cm-sky{position:absolute;inset:0;background:radial-gradient(70% 55% at 62% 62%,#f0c88e 0%,#b98c62 26%,#4c5a62 62%,#1d2329 100%);transition:opacity 2.2s}
#front .cm-sky.gone{opacity:0}
#front .cm-shade{position:absolute;inset:0;pointer-events:none;background:linear-gradient(180deg,#0b0d1070 0%,#0b0d1000 22%,#0000 64%,#0a080680 100%)}
#front .cm-veil{position:absolute;inset:0;pointer-events:none;background:radial-gradient(75% 70% at 50% 45%,#0000 40%,#07060599 100%);transition:background 1s}
#front.loading .cm-veil{background:radial-gradient(80% 80% at 50% 50%,#0d0b0988,#050403e6)}
/* Wordmark */
#front .cm-mark{position:absolute;left:50%;top:5.5vh;transform:translateX(-50%);width:min(64vw,66rem);text-align:center;transition:top 1s ease,width 1s ease;pointer-events:none}
#front.loading .cm-mark{top:9vh;width:min(48vw,46rem)}
#front .cm-mark svg.wm,#front .cm-mark img{display:block;width:100%;height:auto;filter:drop-shadow(0 .6rem 1.4rem #000b)}
#front .cm-mark img{display:none}#front .cm-mark.png img{display:block}#front .cm-mark.png svg.wm{display:none}
#front .cm-sub{display:flex;align-items:center;justify-content:center;gap:1rem;margin-top:-.6rem;font:600 .86rem 'Palatino Linotype',Georgia,serif;letter-spacing:.5em;padding-left:.5em;text-transform:uppercase;color:#f2dcab;text-shadow:0 2px 4px #000,0 0 12px #000c}
#front .cm-sub svg{width:8rem;height:1rem;flex:none}
/* Carved frame: oak border, bronze corners, parchment field */
.cm-board{position:relative;padding:.95rem;background:var(--oak) center/512px 256px,#3a2818;border-radius:.5rem;
 box-shadow:inset 0 1px 0 #ffdcaa40,inset 0 -2px 3px #0009,inset 0 0 0 1px #120a05,inset 2px 0 2px #ffffff10,0 0 0 1px #0a0603,0 .9rem 2.4rem #000a,0 0 4rem #0006}
.cm-board::before{content:'';position:absolute;inset:.42rem;border-radius:.3rem;pointer-events:none;box-shadow:inset 0 0 0 1px #0d0804,inset 0 0 0 2px #a07a44aa,inset 0 0 0 3px #1a0f07}
.cm-board > i.cn{position:absolute;width:2.6rem;height:2.6rem;background:var(--corner) center/contain no-repeat;pointer-events:none;z-index:2}
.cm-board > i.cn.tl{left:-.35rem;top:-.35rem}.cm-board > i.cn.tr{right:-.35rem;top:-.35rem;transform:scaleX(-1)}
.cm-board > i.cn.bl{left:-.35rem;bottom:-.35rem;transform:scaleY(-1)}.cm-board > i.cn.br{right:-.35rem;bottom:-.35rem;transform:scale(-1,-1)}
.cm-parch{position:relative;background:var(--vellum) center/512px,#e8d5aa;color:var(--inkd);text-shadow:none;border-radius:.18rem;
 box-shadow:0 0 0 1px #2a1a0c,inset 0 0 1.6rem #7a4e1e66,inset 0 0 .35rem #3a220c88,inset 0 1px 0 #fff6}
.cm-parch h2{margin:0;font:700 1.45rem 'Palatino Linotype',Georgia,serif;letter-spacing:.06em;color:#4a2410;text-align:center;text-shadow:0 1px 0 #fff8e0aa}
.cm-rule{display:block;width:72%;height:.9rem;margin:.25rem auto .3rem}
.cm-parch .cap{display:block;font:700 .66rem 'Palatino Linotype',Georgia,serif;letter-spacing:.24em;text-transform:uppercase;color:#6b4a26;margin:0 0 .3rem}
.cm-field{width:100%;font:1.22rem 'Palatino Linotype',Georgia,serif;padding:.55rem .8rem;color:#24160a;background:linear-gradient(#f8eed4cc,#efe0bccc);border:1px solid #8a6534;border-bottom:2px solid #5a3c1a;border-radius:.2rem;
 box-shadow:inset 0 2px 5px #6a48224d;text-align:center;outline:none;pointer-events:auto}
.cm-field::placeholder{color:#8a6c48}.cm-field:focus{border-color:#3a6a6a;box-shadow:inset 0 2px 5px #6a48224d,0 0 0 2px #3f7f7a66}
.cm-err{color:#9a2a14;min-height:1.1em;font:italic .82rem Georgia,serif;margin-top:.3rem;text-align:center}
.cm-small{display:block;margin-top:.7rem;font:italic .78rem/1.4 Georgia,serif;color:#6a5032;text-align:center}
/* Buttons: a cast-bronze plate for the main action, oak for the rest */
.cm-btn{pointer-events:auto;position:relative;cursor:pointer;font:700 1rem 'Palatino Linotype',Georgia,serif;letter-spacing:.04em;color:#f6e4b8;padding:.6rem 1.1rem;border-radius:.3rem;border:1px solid #1a0f06;
 background:var(--oak) center/512px 256px,#4a3220;box-shadow:inset 0 0 0 1px #b48a4c88,inset 0 1px 0 #ffe0a855,inset 0 -2px 3px #0008,0 2px 4px #0008;text-shadow:0 1px 2px #000}
.cm-btn:hover{box-shadow:inset 0 0 0 1px #f0c878,inset 0 1px 0 #ffe0a888,inset 0 -2px 3px #0008,0 0 .9rem #f3c56a55,0 2px 4px #0008;color:#fff3cf}
.cm-btn:active{transform:translateY(1px)}
.cm-btn.go{font-size:1.18rem;letter-spacing:.1em;text-transform:uppercase;color:#2c1606;text-shadow:0 1px 0 #ffe9b4aa;padding:.75rem 1.2rem;
 background:linear-gradient(180deg,#f6dc95 0%,#dcae58 38%,#b27a32 62%,#8a5a22 100%);border:1px solid #3a2008;box-shadow:inset 0 1px 0 #fff4cc,inset 0 -2px 3px #5a3410,0 0 0 2px #2a1606,0 0 0 3px #c79a52aa,0 .3rem .8rem #000a}
.cm-btn.go:hover{filter:brightness(1.08);box-shadow:inset 0 1px 0 #fff4cc,inset 0 -2px 3px #5a3410,0 0 0 2px #2a1606,0 0 0 3px #f3d27f,0 0 1.4rem #f6c86a88,0 .3rem .8rem #000a}
.cm-btn:focus-visible{outline:2px solid #7fd6d0;outline-offset:3px}
/* Title login */
#front .cm-login{position:absolute;left:50%;top:max(47vh,calc(5.5vh + min(64vw,66rem) * .27 + 3.4rem));transform:translateX(-50%);width:min(26rem,90vw);transition:opacity .5s}
#front .cm-login .cm-parch{padding:1.1rem 1.6rem 1.15rem}
#front .cm-login .lede{margin:.1rem 0 .85rem;text-align:center;font:italic .98rem Georgia,serif;color:#5a3f22}
#front .cm-login .cm-btn.go{display:block;width:100%;margin-top:.8rem}
#front.loading .cm-login{opacity:0;pointer-events:none}
#front .cm-foot{position:absolute;bottom:.8rem;left:0;right:0;display:flex;justify-content:space-between;padding:0 1.2rem;font:.74rem 'Palatino Linotype',Georgia,serif;letter-spacing:.14em;color:#e9d3a6b0;text-shadow:0 1px 3px #000;pointer-events:none}
/* Loading */
#front .cm-load{position:absolute;left:50%;top:58%;transform:translateX(-50%);width:min(38rem,88vw);text-align:center;opacity:0;transition:opacity .6s;pointer-events:none}
#front.loading .cm-load{opacity:1}
#front .cm-track{position:relative;height:2.1rem;padding:.42rem;border-radius:1.05rem;background:var(--oak) center/512px 256px,#3a2818;
 box-shadow:inset 0 1px 0 #ffdcaa40,inset 0 -2px 3px #0009,0 0 0 1px #0a0603,0 .5rem 1.4rem #000a}
#front .cm-track::before,#front .cm-track::after{content:'';position:absolute;top:50%;width:2.3rem;height:2.3rem;margin-top:-1.15rem;border-radius:50%;
 background:radial-gradient(circle at 35% 30%,#fff0c0,#d6a254 35%,#7a4a18 75%,#3a200a);box-shadow:0 0 0 1px #1a0d04,0 2px 4px #000a;z-index:2}
#front .cm-track::before{left:-1rem}#front .cm-track::after{right:-1rem}
#front .cm-bed{position:relative;height:100%;border-radius:.7rem;overflow:hidden;background:var(--slate) center/256px 64px,#1d1712;box-shadow:inset 0 2px 5px #000,inset 0 0 0 1px #000}
#front .cm-fill{position:absolute;left:0;top:0;bottom:0;width:0;border-radius:.7rem;
 background:linear-gradient(180deg,#fff0b8 0%,#f2c766 30%,#c88a2c 62%,#8a5418 100%);box-shadow:inset 0 1px 0 #fff8,0 0 .8rem #f4b44a88}
#front .cm-fill::after{content:'';position:absolute;inset:0;background:linear-gradient(100deg,#fff0 30%,#fff6 50%,#fff0 70%) 0 0/12rem 100% no-repeat;animation:cmSheen 2.4s linear infinite;mix-blend-mode:overlay}
@keyframes cmSheen{from{background-position:-12rem 0}to{background-position:40rem 0}}
#front .cm-pct{position:absolute;inset:0;display:grid;place-items:center;font:700 .82rem 'Palatino Linotype',Georgia,serif;letter-spacing:.16em;color:#fff4d6;text-shadow:0 1px 2px #000,0 0 6px #000}
#front .cm-what{margin-top:.7rem;font:italic 1rem 'Palatino Linotype',Georgia,serif;color:#f1e0bc;text-shadow:0 1px 3px #000}
#front .cm-tip{margin:2.2rem auto 0;width:min(32rem,88vw)}
#front .cm-tip .cm-parch{padding:.85rem 1.4rem .95rem;font:1rem/1.45 'Palatino Linotype',Georgia,serif;color:#2e1f10}
#front .cm-tip .cap{text-align:center}
/* Character creation */
#shape{position:fixed;inset:0;z-index:15;font-family:'Palatino Linotype','Book Antiqua',Palatino,Georgia,serif;color:#f3e4c2;background:#0d0b09}
#shape .cm-panel{position:absolute;top:50%;left:max(1rem,calc(31vw - 13rem));transform:translateY(-50%);width:26rem;max-height:96vh;display:flex;flex-direction:column;z-index:2}
#shape .cm-panel .cm-parch{padding:.9rem 1.25rem 1rem;overflow:auto;scrollbar-width:thin;scrollbar-color:#8a6534 #0000}
#shape .sub{text-align:center;font:italic .86rem Georgia,serif;color:#6a4c2a;margin:-.1rem 0 .15rem}
#shape .sec{margin-top:.55rem;padding-top:.5rem;border-top:1px solid #8a65344d}
#shape .sec > h3{margin:0 0 .3rem;font:700 .74rem 'Palatino Linotype',Georgia,serif;letter-spacing:.3em;text-transform:uppercase;color:#7a3a18;text-align:center}
#shape .row{display:grid;grid-template-columns:5.9rem 1fr;align-items:center;gap:.45rem;margin:.32rem 0}
#shape .row > label{font:700 .78rem 'Palatino Linotype',Georgia,serif;color:#4a3018;letter-spacing:.03em}
#shape .sex{display:grid;grid-template-columns:1fr 1fr;gap:.5rem;margin:.45rem 0 .1rem}
#shape .sex button{pointer-events:auto;display:flex;align-items:center;justify-content:center;gap:.55rem;padding:.5rem .6rem;cursor:pointer;font:700 1.02rem 'Palatino Linotype',Georgia,serif;color:#3a2410;
 border:1px solid #8a6534;border-radius:.3rem;background:linear-gradient(#f6ead0aa,#e2cfa6aa);box-shadow:inset 0 1px 0 #fff8,0 1px 2px #6a482244}
#shape .sex button svg{width:1.3rem;height:1.7rem;flex:none;fill:#6a4a28}
#shape .sex button[aria-pressed=true]{color:#fff1cf;background:var(--oak) center/512px 256px,#4a3220;border-color:#2a1606;box-shadow:inset 0 0 0 1px #e8c27a,0 0 .6rem #c8903e88;text-shadow:0 1px 2px #000}
#shape .sex button[aria-pressed=true] svg{fill:#f1cf82}
#shape .pick{display:grid;grid-template-columns:2.1rem 1fr 2.1rem;align-items:center;height:2.2rem;border-radius:.3rem;background:linear-gradient(#f8eed4aa,#ead9b2aa);border:1px solid #8a6534;box-shadow:inset 0 1px 3px #6a482244}
#shape .pick button{pointer-events:auto;height:100%;cursor:pointer;border:0;background:none;padding:0;display:grid;place-items:center}
#shape .pick button svg{width:1.25rem;height:1.25rem}
#shape .pick button:hover svg path{fill:#b8402a}
#shape .pick span{text-align:center;font:700 .96rem 'Palatino Linotype',Georgia,serif;color:#2b1b0c;line-height:1.05}
#shape .pick span small{display:block;font:italic .66rem Georgia,serif;color:#7a5a36;letter-spacing:.04em}
#shape .row.off{opacity:.5}#shape .row.off .pick button{visibility:hidden}
#shape .sws{display:flex;flex-wrap:wrap;gap:.26rem}
#shape .sw{pointer-events:auto;width:1.56rem;height:1.56rem;border-radius:50%;padding:0;cursor:pointer;border:1px solid #2a1a0c;
 background-image:radial-gradient(circle at 34% 28%,#ffffff70,#fff0 46%),radial-gradient(circle at 60% 75%,#0000 40%,#0006);box-shadow:0 1px 2px #5a3a1a88,inset 0 -1px 2px #0005;transition:transform .12s}
#shape .sw:hover{transform:scale(1.12)}
#shape .sw[aria-pressed=true]{box-shadow:0 0 0 2px #f5e6c4,0 0 0 4px #8a5a22,0 0 .6rem #b8802a;transform:scale(1.08)}
#shape .namer{display:grid;grid-template-columns:1fr 2.4rem;gap:.35rem}
#shape .namer .cm-field{font-size:1.08rem;padding:.42rem .6rem}
#shape .namer button{pointer-events:auto;cursor:pointer;border:1px solid #8a6534;border-radius:.3rem;background:linear-gradient(#f8eed4aa,#e2cfa6aa);display:grid;place-items:center;padding:0}
#shape .namer button svg{width:1.4rem;height:1.4rem}#shape .namer button:hover{background:#fff6dccc}
#shape .act{display:grid;grid-template-columns:1fr 1.6fr;gap:.55rem;margin-top:.8rem}
#shape .stage{position:absolute;bottom:1.3rem;left:62%;transform:translateX(-50%);display:flex;align-items:center;gap:.4rem;z-index:2}
#shape .stage .cm-btn{padding:.42rem .75rem;font-size:.86rem}
#shape .stage .cm-btn svg{width:1rem;height:1rem;vertical-align:-.15rem;fill:#f1cf82}
#shape .hint{position:absolute;top:1.4rem;left:62%;transform:translateX(-50%);font:italic .86rem Georgia,serif;letter-spacing:.06em;color:#e9d6ae;text-shadow:0 1px 3px #000;pointer-events:none;z-index:2;white-space:nowrap}
#shape .plate{position:absolute;top:3.4rem;left:62%;transform:translateX(-50%);font:700 1.3rem 'Palatino Linotype',Georgia,serif;letter-spacing:.14em;color:#f1d391;text-shadow:0 2px 6px #000;pointer-events:none;z-index:2}
#fade{z-index:40}
@media (max-width:900px){#shape .cm-panel{left:1rem;width:min(26rem,calc(100vw - 2rem))}}
`;
 const style = document.createElement('style'); style.id = 'front-style'; style.textContent = css; document.head.append(style);
}
