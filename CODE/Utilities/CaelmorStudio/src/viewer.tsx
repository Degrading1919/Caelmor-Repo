import { useEffect, useRef, useState } from 'react';
import { Box, LoaderCircle, Maximize, RotateCcw } from 'lucide-react';
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import type { Media } from '../shared/types.js';

import { mediaUrl } from './api.js';
import type { CameraBus, CameraPose } from './asset-inspection.js';
const views = {
  Orbit: [1.25, 0.75, 1.7], Front: [0, 0.03, 2.1], Side: [2.1, 0.03, 0],
  Rear: [0, 0.03, -2.1], Gameplay: [1, 1.65, 1.2]
} as const;
type View = keyof typeof views;
type Stage = {
  camera: THREE.PerspectiveCamera; controls: OrbitControls; model: THREE.Object3D;
  lights: THREE.HemisphereLight; key: THREE.DirectionalLight; scene: THREE.Scene;
  material: Set<THREE.Material>; fit: number; mixer?: THREE.AnimationMixer; clips: THREE.AnimationClip[];
};
type Stats = { meshes: number; triangles: number; materials: number; textures: number; size: string };
const distance = (view: View, stage: Stage) => {
  stage.controls.target.set(0, 0, 0);
  const [x, y, z] = views[view];
  stage.camera.position.set(x, y, z).multiplyScalar(stage.fit);
  stage.controls.update();
};

export function ModelViewer({ models, sync }: { models: Media[]; sync?: CameraBus }) {
  const [variant, setVariant] = useState(() => Math.max(0, models.findIndex(model => /(?:repainted|\bpainted|first-method painted)/i.test(model.label))));
  const [view, setView] = useState<View>('Orbit');
  const [wire, setWire] = useState(false);
  const [light, setLight] = useState('Studio');
  const [clip, setClip] = useState('');
  const [clips, setClips] = useState<string[]>([]);
  const [stats, setStats] = useState<Stats>();
  const [error, setError] = useState('');
  const canvas = useRef<HTMLDivElement>(null);
  const panel = useRef<HTMLElement>(null);
  const stage = useRef<Stage>(undefined);
  const receiving = useRef(false);
  const path = models[variant]?.path;
  useEffect(() => {
    const host = canvas.current;
    if (!host || !path) return;
    let disposed = false;
    let renderer: THREE.WebGLRenderer;
    let frame = 0;
    setError('');
    setStats(undefined);
    setClips([]);
    setClip('');
    try {
      renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    } catch {
      setError('WebGL is unavailable in this browser.');
      return;
    }
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.15;
    host.append(renderer.domElement);
    renderer.domElement.setAttribute('aria-label', 'Interactive 3D asset');
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(34, 1, .001, 1000);
    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    const lights = new THREE.HemisphereLight(0xfff4df, 0x777b88, 2);
    const key = new THREE.DirectionalLight(0xffe6c0, 2.4);
    key.position.set(3, 4, 5);
    const fill = new THREE.DirectionalLight(0xc1d7ff, 1.5);
    fill.position.set(-4, 2, -3);
    scene.add(lights, key, fill);
    const resize = new ResizeObserver(() => {
      const width = host.clientWidth, height = host.clientHeight;
      if (!width || !height) return;
      renderer.setSize(width, height);
      camera.aspect = width / height;
      camera.updateProjectionMatrix();
    });
    resize.observe(host);
    const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
    const geometries = new Set<THREE.BufferGeometry>();
    const textures = new Set<THREE.Texture>();
    const materials = new Set<THREE.Material>();
    const collect = (model: THREE.Object3D) => {
      let triangles = 0, meshes = 0;
      model.traverse(obj => {
        const m = obj as THREE.Mesh;
        if (!m.isMesh) return;
        meshes++;
        if (m.geometry) {
          geometries.add(m.geometry);
          triangles += (m.geometry.index?.count || m.geometry.getAttribute('position')?.count || 0) / 3;
        }
        for (const mat of Array.isArray(m.material) ? m.material : [m.material]) {
          if (!mat) continue;
          materials.add(mat);
          for (const value of Object.values(mat)) if (value?.isTexture) textures.add(value);
        }
      });
      return { meshes, triangles: Math.round(triangles), materials: materials.size, textures: textures.size };
    };
    const free = () => {
      for (const g of geometries) g.dispose();
      for (const t of textures) t.dispose();
      for (const m of materials) m.dispose();
    };
    loader.loadAsync(mediaUrl(path)).then(gltf => {
      const counts = collect(gltf.scene);
      if (disposed) { free(); return; }
      const box = new THREE.Box3().setFromObject(gltf.scene);
      if (box.isEmpty()) {
        setClips(gltf.animations.map(a => a.name));
        setError(gltf.animations.length ? 'This GLB contains clips without a display mesh.' : 'This GLB has no visible mesh.');
        return;
      }
      const size = box.getSize(new THREE.Vector3());
      const model = new THREE.Group();
      model.position.copy(box.getCenter(new THREE.Vector3())).negate();
      model.add(gltf.scene);
      scene.add(model);
      const span = Math.max(.001, size.length());
      camera.near = span / 1000;
      camera.far = span * 100;
      camera.updateProjectionMatrix();
      controls.minDistance = span * .08;
      controls.maxDistance = span * 12;
      const grid = new THREE.GridHelper(span * 2.5, 14, 0x504b40, 0x35342e);
      grid.position.y = -size.y / 2 - span * .025;
      scene.add(grid);
      collect(grid);
      geometries.add(grid.geometry);
      materials.add(grid.material);
      stage.current = {
        scene, camera, controls, model, lights, key, material: materials, fit: span / Math.min(1, camera.aspect),
        mixer: gltf.animations.length ? new THREE.AnimationMixer(gltf.scene) : undefined,
        clips: gltf.animations
      };
      distance(view, stage.current);
      setClips(gltf.animations.map(a => a.name));
      setStats({ ...counts, size: [size.x, size.y, size.z].map(x => x.toFixed(2)).join(' × ') + ' m' });
    }).catch(() => { if (!disposed) setError('This model could not be loaded. The source may be missing or use an unsupported GLB extension.'); });
    const clock = new THREE.Clock();
    function draw() {
      frame = requestAnimationFrame(draw);
      controls.update();
      stage.current?.mixer?.update(Math.min(clock.getDelta(), .05));
      renderer.render(scene, camera);
    }
    draw();
    return () => {
      disposed = true;
      cancelAnimationFrame(frame);
      resize.disconnect();
      controls.dispose();
      stage.current?.mixer?.stopAllAction();
      stage.current = undefined;
      free();
      renderer.dispose();
      renderer.domElement.remove();
      renderer.forceContextLoss();
    };
    // Loading a different file creates a new scene. Inspection controls update that scene below.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [path]);

  useEffect(() => { if (stage.current) distance(view, stage.current); }, [view]);
  useEffect(() => {
    const active = stage.current;
    if (!active || !sync || !stats) return;
    const canvasElement = canvas.current?.querySelector('canvas');
    const markPose = (pose: CameraPose) => {
      if (canvasElement) canvasElement.dataset.cameraPose = JSON.stringify(pose);
    };
    const publish = () => {
      if (receiving.current) return;
      sync.pose = { position: active.camera.position.clone().divideScalar(active.fit).toArray(),
        target: active.controls.target.clone().divideScalar(active.fit).toArray() };
      markPose(sync.pose);
      sync.dispatchEvent(new CustomEvent('camera', { detail: { active, pose: sync.pose } }));
    };
    const receive = (event: Event) => {
      const { active: sender, pose } = (event as CustomEvent<{ active: Stage; pose: CameraPose }>).detail;
      if (sender === active) return;
      receiving.current = true;
      active.camera.position.fromArray(pose.position).multiplyScalar(active.fit);
      active.controls.target.fromArray(pose.target).multiplyScalar(active.fit);
      active.controls.update();
      markPose(pose);
      receiving.current = false;
    };
    active.controls.enableDamping = false;
    if (sync.pose) receive(new CustomEvent('camera', { detail: { pose: sync.pose } }));
    else publish();
    active.controls.addEventListener('change', publish);
    sync.addEventListener('camera', receive);
    return () => {
      active.controls.removeEventListener('change', publish);
      sync.removeEventListener('camera', receive);
      active.controls.enableDamping = true;
    };
  }, [sync, stats]);
  useEffect(() => {
    for (const m of stage.current?.material || []) if ('wireframe' in m) {
      m.wireframe = wire;
      m.needsUpdate = true;
    }
    if (stage.current) {
      stage.current.lights.groundColor.set(light === 'Studio' ? 0x777b88 : 0x6d5236);
      stage.current.lights.color.set(light === 'Studio' ? 0xfff4df : 0xd7e8ff);
      stage.current.key.intensity = light === 'Studio' ? 2.4 : 3.8;
      stage.current.key.position.set(light === 'Studio' ? 3 : -4, 4, 5);
    }
  }, [wire, light, stats]);
  useEffect(() => {
    const current = stage.current;
    if (current?.mixer) {
      current.mixer.stopAllAction();
      const animation = current.clips.find(value => value.name === clip);
      if (animation) current.mixer.clipAction(animation).reset().play();
      else current.mixer.update(0);
    }
  }, [clip]);

  return <section className="model-section" ref={panel}>
    <div className="viewer-bar">
      <span><Box size={15}/> Model inspection</span>
      {models.length > 1 && <select aria-label="Model variant" value={variant} onChange={e => setVariant(Number(e.target.value))}>{models.map((model, index) => <option key={model.path} value={index}>{model.label}</option>)}</select>}
      <select aria-label="Camera view" value={view} onChange={e => setView(e.target.value as View)}>{Object.keys(views).map(v => <option key={v}>{v}</option>)}</select>
      <button aria-label="Reset camera" title="Reset camera" onClick={() => stage.current && distance(view, stage.current)}><RotateCcw size={14}/></button>
      <select aria-label="Lighting" value={light} onChange={e => setLight(e.target.value)}><option>Studio</option><option>Daylight</option></select>
      <button className={wire ? 'selected' : ''} aria-pressed={wire} onClick={() => setWire(!wire)}>Wireframe</button>
      <button title="Full-screen inspection" aria-label="Full-screen inspection" onClick={() => {
        const action = document.fullscreenElement ? document.exitFullscreen() : panel.current?.requestFullscreen();
        void action?.catch(() => setError('Full-screen mode is unavailable.'));
      }}><Maximize size={14}/></button>
    </div>
    <div className="viewport" ref={canvas}>
      {error ? <div role="status" className="viewport-message">{error}</div> : !stats && <div className="viewport-message"><LoaderCircle className="spinning" size={16}/> Loading model…</div>}
    </div>
    <div className="viewer-meta">
      {stats ? <span>{stats.triangles.toLocaleString()} triangles · {stats.meshes} {stats.meshes === 1 ? 'mesh' : 'meshes'} · {stats.materials} {stats.materials === 1 ? 'material' : 'materials'} · {stats.textures} textures · {stats.size}</span> : <span>{models[variant]?.label}</span>}
      {clips.length > 0 && <select aria-label="Play animation" value={clip} onChange={e => setClip(e.target.value)}><option value="">Rest pose</option>{clips.map(c => <option key={c}>{c}</option>)}</select>}
    </div>
  </section>;
}
