// Cutscenes (WS4; Director lighting ruling, 23 Dec 2026): quest atmosphere is shown
// through a short scripted scene, never by changing the open world's light. The host
// decides when one plays and sends it once (frame `cs`: shots already anchored to
// world points, an atmosphere preset, an optional location scene hook such as the
// ferry crossing). This runner only presents it: letterbox bars, captions, a camera
// that moves from shot to shot, the preset light for the scene's length, and the
// location's scene hook (props and riders that move). Input waits while it plays;
// Escape or the Skip button ends a skippable scene and tells the host.
const css = `
.cine-bar{position:fixed;left:0;right:0;height:0;background:#000;z-index:20;transition:height .6s ease;pointer-events:none}
.cine-bar.top{top:0}.cine-bar.bot{bottom:0}
body.cine .cine-bar{height:11vh}
body.cine #ui > *:not(.cine-keep){visibility:hidden}
#cinecap{position:fixed;left:50%;bottom:3.2vh;transform:translateX(-50%);width:min(52rem,80vw);text-align:center;z-index:21;font:1.12rem/1.4 Georgia,serif;color:#f3e6c8;text-shadow:0 2px 4px #000;opacity:0;transition:opacity .5s;pointer-events:none}
#cinecap.on{opacity:1}
#cinecap b{color:#f2d27a;font-weight:600}
#cinetitle{position:fixed;left:50%;top:3.4vh;transform:translateX(-50%);z-index:21;font:600 .72rem system-ui;letter-spacing:.3em;text-transform:uppercase;color:#d7b87e;opacity:0;transition:opacity .8s;pointer-events:none}
body.cine #cinetitle{opacity:.9}
#cineskip{position:fixed;right:1.4rem;bottom:3.6vh;z-index:22;font:600 .78rem system-ui;color:#e8d8b4;background:#0008;border:1px solid #8c7047;padding:.4rem .9rem;cursor:pointer;display:none}
body.cine #cineskip.can{display:block}
`;
const ease = k => k < .5 ? 2 * k * k : 1 - (-2 * k + 2) ** 2 / 2;

export function cutscenes({seat, atmosphere, locations, send, onStart, onEnd}) {
 const st = document.createElement('style'); st.textContent = css; document.head.append(st);
 document.body.insertAdjacentHTML('beforeend', '<div class="cine-bar top"></div><div class="cine-bar bot"></div><div id="cinetitle"></div><div id="cinecap"></div><button id="cineskip">Skip ▸</button>');
 const cap = document.getElementById('cinecap'), title = document.getElementById('cinetitle'), skipBtn = document.getElementById('cineskip');
 let cur = null, t0 = 0, lastCap = null;
 const played = [];
 function end(skipped) {
  if (!cur) return;
  const c = cur; cur = null;
  if (skipped) send('scene');
  for (const loc of locations()) loc.scene?.(c.scene, null);
  atmosphere.override = null;
  document.body.classList.remove('cine'); cap.classList.remove('on'); lastCap = null;
  onEnd?.(c, skipped);
 }
 skipBtn.onclick = () => {if (cur?.skippable) end(true)};
 const api = {
  played,
  get active() {return !!cur},
  get current() {return cur},
  play(cs, now) {
   if (cur) end(false);
   cur = cs; t0 = now; played.push({id: cs.id, at: Date.now()});
   cur.total = cs.shots.reduce((a, s) => a + s.seconds, 0);
   title.textContent = cs.name || '';
   skipBtn.classList.toggle('can', !!cs.skippable);
   document.body.classList.add('cine');
   if (cs.atmosphere) atmosphere.override = cs.atmosphere;
   onStart?.(cs);
  },
  skip() {if (cur?.skippable) {end(true); return true} return false},
  // Per frame: the camera plate [x, y, z, distance, yaw, pitch, fov], or null when
  // no scene plays; `rider` is where the player stands in a scene hook (the ferry deck).
  update(now) {
   if (!cur) return null;
   const t = now - t0;
   if (t >= cur.total) {end(false); return null}
   let acc = 0, shot = cur.shots[0], k = 0;
   for (const s of cur.shots) {if (t < acc + s.seconds) {shot = s; k = (t - acc) / s.seconds; break} acc += s.seconds}
   // Location scene hook (the ferry): where its focus is now and where the player rides.
   let focus = null, rider = null;
   if (cur.scene) for (const loc of locations()) {const r = loc.scene?.(cur.scene, t / cur.total, cur.ferry); if (r) {focus = r.focus; rider = r.rider}}
   const ax = shot.at[0], az = shot.at[1];
   const base = focus && shot.at && cur.scene ? focus : {x: ax, y: seat(ax, az), z: az};
   const e = ease(k), f = shot.from, g = shot.to || f, L = shot.look || [0, 1.2, 0];
   const cx = base.x + f[0] + (g[0] - f[0]) * e, cy = base.y + f[1] + (g[1] - f[1]) * e, cz = base.z + f[2] + (g[2] - f[2]) * e;
   const lx = base.x + L[0], ly = base.y + L[1], lz = base.z + L[2];
   const dx = cx - lx, dy = cy - ly, dz = cz - lz, d = Math.hypot(dx, dy, dz) || 1;
   const yaw = Math.atan2(dx, dz), pitch = Math.asin(dy / d) * 180 / Math.PI;
   const text = shot.caption || '';
   if (text !== lastCap) {
    lastCap = text;
    const m = /^([A-Z][A-Za-z' -]{0,30}): (.+)$/.exec(text);
    cap.innerHTML = m ? '<b>' + m[1] + '</b>  ' + m[2].replace(/[&<>]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;'})[c]) : text.replace(/[&<>]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;'})[c]);
    cap.classList.toggle('on', !!text);
   }
   return {plate: [lx, ly, lz, d, yaw, pitch, 46], rider};
  }
 };
 return api;
}
