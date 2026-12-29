// Dialogue box: the speaker's head, name and line, Continue, or numbered
// choices. The head is the speaker's own figure in the world, framed by a
// close camera and drawn into the box's round window after the main frame
// (one small render target and one blit; the scene is drawn with its usual
// programs, so nothing new compiles). While a line is new the head nods and
// the mouth moves. Keys: Space or Enter continues, 1-9 choose.
import * as T from 'three';
import {headOf} from './look.js';

const V = () => new T.Vector3();
export function dialogue({renderer: r, scene, clip, root}) {
 root.insertAdjacentHTML('beforeend', '<section id="talk" class="frame parch" role="dialog" aria-live="polite" tabindex="-1" hidden><div class="face"><i></i></div><div class="body"><div class="who"></div><div class="line"></div><div class="opts" role="list"></div><button class="more">Click here to continue</button></div></section>');
 const box = root.querySelector('#talk'), face = box.querySelector('.face'), hole = face.querySelector('i'), who = box.querySelector('.who'), line = box.querySelector('.line'), opts = box.querySelector('.opts'), more = box.querySelector('.more');
 const rt = new T.WebGLRenderTarget(256, 256, {samples: 2});
 // The head is drawn behind the box, then copied into this canvas in the same frame.
 const view = document.createElement('canvas'); view.width = view.height = 256; hole.append(view); const v2 = view.getContext('2d');
 const pcam = new T.PerspectiveCamera(26, 1, .05, 40), LAYER = 7; pcam.layers.set(LAYER);
 let isolated = null;
 const blit = new T.Scene(), bcam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1);
 const bmat = new T.ShaderMaterial({uniforms: {map: {value: rt.texture}}, transparent: true, depthTest: false, depthWrite: false,
  vertexShader: 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}',
  fragmentShader: `uniform sampler2D map;varying vec2 vUv;void main(){
   float d=length(vUv-.5);vec4 t=texture2D(map,vUv);vec3 c=t.rgb;
   c=mix(vec3(dot(c,vec3(.24,.66,.1))),c,1.08);c=pow(max(vec3(0.),c),vec3(1.065,1.077,1.09))*1.22+vec3(.006,.007,.012);
   gl_FragColor=vec4(c,t.a*(1.-smoothstep(.485,.5,d)));
   #include <colorspace_fragment>
  }`});
 blit.add(new T.Mesh(new T.PlaneGeometry(2, 2), bmat));
 let shownAt = 0, state = null, talkUntil = 0, now = 0, speaker = null, mouth = null;
 const c = V(), f = V(), up = new T.Vector3(0, 1, 0), side = V();
 function mouthFor(head) {
  if (!head) return null;
  if (head.userData.mouth) return head.userData.mouth;
  const mesh = head.children.find(m => m.isMesh); if (!mesh) return null;
  const g = new T.BoxGeometry(.05, .012, .012), n = g.attributes.position.count, col = new T.Color(0x3a1712);
  g.setAttribute('color', new T.Float32BufferAttribute(Array.from({length: n * 3}, (_, i) => [col.r, col.g, col.b][i % 3]), 3));
  const m = new T.Mesh(g, mesh.material); m.position.set(0, .05, .127); m.name = 'Talking mouth'; m.visible = false;
  head.add(m); head.userData.mouth = m; return m;
 }
 function keys(e) {
  if (box.hidden || e.repeat) return;
  // Space or Enter continues only on a continue screen; on a choice screen it does
  // nothing (WS5: it used to pick option 1). A line just shown is never skipped by the
  // same key press (buttons are never focused, so the key's release clicks nothing).
  // Polish 5 (blind playtest 4): a single reply needs no "1": Space or Enter takes it, as
  // RuneScape's one-option "Click here to continue" reply line does.
  if (e.key === ' ' || e.key === 'Enter') {e.preventDefault(); e.stopPropagation(); if (!e.repeat && performance.now() - shownAt > 350) {   // polish 6: a held or doubled key never skips the line just shown
   if (!more.hidden) more.click(); else if (opts.children.length === 1) opts.children[0].click()} return}
  const n = +e.key; if (n >= 1 && n <= 9 && opts.children[n - 1]) {e.preventDefault(); e.stopPropagation(); opts.children[n - 1].click()}
 }
 addEventListener('keydown', keys, true);
 // Polish 5: replies end the same way (a full stop unless they already end in . ? ! or a quote).
 const tidy = t => /[.?!"\u2019\u201d)]$/.test(t = String(t).trim()) ? t : t + '.';
 const api = {
  get open() {return !box.hidden}, get state() {return state},
  onLine: null,
  // s: {name, text, object (speaker figure or null), choices: [{label, fn}] | null, next: fn | null}
  show(s) {
   state = s; box.hidden = false;
   if (s.text && !s.choices) api.onLine?.(s.name || '', s.text);
   who.textContent = s.name || ''; who.hidden = !s.name;
   line.textContent = s.text || (s.choices ? 'Select an option' : '');
   if (s.choices) {line.textContent = s.text || 'Select an option'; line.style.flex = s.text ? '' : '0'} else line.style.flex = '';
   // Polish 7: options are shown as content writes them; a deed ("Show the two proofs") is not given a
   // full stop as if it were spoken.
   opts.replaceChildren(...(s.choices || []).map((ch, i) => {const b = document.createElement('button'); b.textContent = (s.choices.length > 1 ? (i + 1) + '. ' : '') + ch.label; b.setAttribute('role', 'listitem'); b.onclick = () => ch.fn(); return b}));
   more.hidden = !!s.choices?.length;
   // Polish 6 (pt5): "Select an option" over a single option read as a menu of one. RuneScape
   // shows a lone reply as a line to click through; it is offered as one here, with its words.
   const single = s.choices?.length === 1 && !s.text ? s.choices[0] : null;
   if (single) {line.textContent = tidy(single.label); line.style.flex = ''; opts.replaceChildren(); more.hidden = false}
   if (speaker?.userData.mouth) speaker.userData.mouth.visible = false;
   speaker = s.object ? headOf(s.object) || s.object : null; mouth = speaker?.name === 'Head' ? mouthFor(speaker) : null;
   face.classList.toggle('none', !s.object);
   talkUntil = s.text && !s.choices ? now + Math.min(4.5, .6 + s.text.length * .04) : now;
   more.onclick = () => (single ? single.fn() : s.next ? s.next() : api.hide());
   shownAt = performance.now(); box.focus({preventScroll: true});
  },
  hide() {box.hidden = true; state = null; if (mouth) mouth.visible = false; speaker = null},
  // After the figures are posed for this frame: nod and mouth.
  update(t) {
   now = t;
   if (box.hidden || !speaker) return;
   const talking = t < talkUntil;
   if (speaker.name === 'Head') {
    // Offsets on top of whatever posed the head this frame; a head nobody
    // re-poses keeps its own rotation (the last offset is taken back first).
    const rot = speaker.rotation, u = speaker.userData;
    const bx = rot.x === u.nodSetX ? rot.x - u.nodX : rot.x, bz = rot.z === u.nodSetZ ? rot.z - u.nodZ : rot.z;
    u.nodX = talking ? .07 * Math.sin(t * 7.3) + .03 : 0; u.nodZ = talking ? .035 * Math.sin(t * 3.1) : 0;
    rot.x = u.nodSetX = bx + u.nodX; rot.z = u.nodSetZ = bz + u.nodZ;
    if (mouth) {mouth.visible = true; mouth.scale.y = talking ? 1.3 + 1.7 * Math.abs(Math.sin(t * 11.3) * Math.sin(t * 4.1 + 1)) : .8}
   }
  },
  // After the main frame: the head into the round window.
  // pt3: never while a cutscene hides the interface (the box is only visibility-hidden
  // then, so its rect is live and the head was blitted into the world: the floating
  // heads of "First light" and the crossing).
  render() {
   if (box.hidden || !speaker || face.classList.contains('none') || document.body.classList.contains('cine')) return;
   const rect = hole.getBoundingClientRect(); if (!rect.width) return;
   const o = speaker;
   o.updateWorldMatrix(true, false);
   if (o.name === 'Head') {o.localToWorld(c.set(0, .13, .04)); o.localToWorld(f.set(0, .13, 1)).sub(c).normalize()}
   else {c.copy(o.getWorldPosition(V())).y += 1.55; f.set(0, 0, 1).applyQuaternion(o.getWorldQuaternion(new T.Quaternion()))}
   side.crossVectors(f, up).normalize();
   pcam.position.copy(c).addScaledVector(f, .78).addScaledVector(side, -.16).addScaledVector(up, .04);
   pcam.lookAt(c.x, c.y + .015, c.z); pcam.updateMatrixWorld();
   // pt3: a chathead, as RuneScape draws it: the speaker's head alone on the window's
   // own backdrop (oldschool.runescape.wiki/w/Chathead). The head and the lights go on
   // a private layer for this one render, so nobody standing nearer the lens (the crowd
   // at the fire) fills the window with an eye; the background is cleared transparent.
   if (isolated !== speaker) {isolated?.traverse(m => m.layers.disable(LAYER)); speaker.traverse(m => m.layers.enable(LAYER)); isolated = speaker}
   const lights = []; scene.traverse(m => {if (m.isLight && !m.layers.isEnabled(LAYER)) lights.push(m)});
   for (const m of lights) m.layers.enable(LAYER);
   const clipped = clip?.value; if (clip) clip.value = 0;
   const bg = scene.background, cc = r.getClearColor(new T.Color()), ca = r.getClearAlpha();
   scene.background = null; r.setClearColor(0x000000, 0);
   r.setRenderTarget(rt); r.clear(); r.render(scene, pcam); r.setRenderTarget(null);
   scene.background = bg; r.setClearColor(cc, ca);
   for (const m of lights) m.layers.disable(LAYER);
   if (clip) clip.value = clipped;
   const auto = r.autoClear; r.autoClear = false;
   r.setScissorTest(true); const y = innerHeight - rect.bottom;
   r.setViewport(rect.left, y, rect.width, rect.height); r.setScissor(rect.left, y, rect.width, rect.height);
   r.render(blit, bcam);
   r.setScissorTest(false); r.setViewport(0, 0, innerWidth, innerHeight); r.autoClear = auto;
   const pr = r.getPixelRatio(); v2.clearRect(0, 0, 256, 256);
   v2.drawImage(r.domElement, rect.left * pr, rect.top * pr, rect.width * pr, rect.height * pr, 0, 0, 256, 256);
  }
 };
 return api;
}
