// THE GIANT'S BEDROOM (2026-12-13): Kenney's CC0 Furniture Pack (public/room, license in kenney_LICENSE.txt) scaled up ~12x around
// our blocky kids, plus our own giant toys: crayons, building bricks, a toy race car, a nightlight glow, a giant cat in the dark,
// and a giant eye that peeks into the toy box.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {staticFile} from 'remotion';
import {OBJLoader} from 'three/examples/jsm/loaders/OBJLoader.js';
import {PRELOADS} from '../../core/preload';

type V = [number, number, number];
export type RoomProp = 'bear' | 'bedSingle' | 'cardboardBoxOpen' | 'cardboardBoxClosed' | 'lampRoundTable' | 'rugRound' | 'bookcaseOpen' | 'books' | 'chairDesk' | 'desk'
  | 'pillow' | 'cabinetBed' | 'sideTable' | 'pottedPlant' | 'trashcan' | 'wallWindow';
const NAMES: RoomProp[] = ['bear', 'bedSingle', 'cardboardBoxOpen', 'cardboardBoxClosed', 'lampRoundTable', 'rugRound', 'bookcaseOpen', 'books', 'chairDesk', 'desk', 'pillow', 'cabinetBed', 'sideTable', 'pottedPlant', 'trashcan', 'wallWindow'];
const LOADED: Partial<Record<RoomProp, THREE.Group>> = {};
function parseMtl(txt: string) { const out: Record<string, THREE.Color> = {}; let cur = '';
  for (const l of txt.split('\n')) { const p = l.trim().split(/\s+/); if (p[0] === 'newmtl') cur = p[1]; else if (p[0] === 'Kd' && cur) out[cur] = new THREE.Color(+p[1], +p[2], +p[3]); } return out; }
const RECOLOR: Record<string, string> = {fur: '#a8743f', carpet: '#7a5aa8', carpetDarker: '#4a3a78', carpetWhite: '#e8e2f0'};
if (typeof document !== 'undefined') {
  const loader = new OBJLoader();
  for (const n of NAMES) PRELOADS.push((async () => { try {
    const [obj, mtl] = await Promise.all([fetch(staticFile(`room/${n}.obj`)).then((r) => r.text()), fetch(staticFile(`room/${n}.mtl`)).then((r) => r.text())]);
    const cols = parseMtl(mtl); const g = loader.parse(obj);
    g.traverse((o) => { const m = o as THREE.Mesh; if (!m.isMesh) return; m.castShadow = true; m.receiveShadow = true;
      const mk = (mt: THREE.Material) => { const name = (mt as any).name as string; const c = RECOLOR[name] ? new THREE.Color(RECOLOR[name]) : cols[name] ?? new THREE.Color('#cccccc');
        return new THREE.MeshStandardMaterial({color: c, roughness: name.startsWith('metal') ? 0.35 : 0.8, metalness: name.startsWith('metal') ? 0.6 : 0, emissive: name === 'lamp' ? '#ffcf7a' : '#000000', emissiveIntensity: name === 'lamp' ? 1.4 : 0}); };
      m.material = Array.isArray(m.material) ? m.material.map(mk) : mk(m.material); });
    const bb = new THREE.Box3().setFromObject(g), c = bb.getCenter(new THREE.Vector3());   // recentre: middle of the footprint at the origin, bottom on the floor
    g.children.forEach((ch) => ch.position.sub(new THREE.Vector3(c.x, bb.min.y, c.z)));
    LOADED[n] = g; } catch { /* missing model: skip */ } })());
}
export type RoomAt = {n: RoomProp; p: V; ry?: number; s?: number};
export const RProps: React.FC<{items: RoomAt[]}> = ({items}) => {
  const objs = useMemo(() => items.map((it) => { const src = LOADED[it.n]; if (!src) return null; const c = src.clone(true);
    c.position.set(...it.p); c.rotation.y = it.ry ?? 0; c.scale.setScalar(it.s ?? 5.7); return c; }), [items]);
  return <>{objs.map((o, i) => o && <primitive key={i} object={o} />)}</>;
};

const tex = (w: number, h: number, draw: (g: CanvasRenderingContext2D, w: number, h: number) => void, rep?: [number, number]) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); } return t; };
let seed = 5; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
const std = (color: string, rough = 0.7, x: Partial<THREE.MeshStandardMaterialParameters> = {}) => new THREE.MeshStandardMaterial({color, roughness: rough, ...x});
const add = (parent: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material, p: V, r: V = [0, 0, 0]) => { const m = new THREE.Mesh(geo, mat); m.position.set(...p); m.rotation.set(...r); m.castShadow = m.receiveShadow = true; parent.add(m); return m; };

/** the room shell: plank floor, starry wallpaper, a tall window with the moon, a baseboard with OUR-size door under the bed */
export const GiantRoom: React.FC<{t: number; night?: number}> = ({t, night = 1}) => {
  const g = useMemo(() => { const r = new THREE.Group();
    const planks = tex(512, 512, (c, w, h) => { for (let i = 0; i < 8; i++) { c.fillStyle = ['#b07848', '#a86f40', '#b9824f', '#a26a3c'][i % 4]; c.fillRect(0, i * 64, w, 64); c.fillStyle = 'rgba(60,30,10,0.5)'; c.fillRect(0, i * 64, w, 3);
      c.fillRect((i * 173) % w, i * 64, 3, 64); for (let k = 0; k < 30; k++) { c.fillStyle = `rgba(70,35,10,${0.05 + rnd() * 0.08})`; c.fillRect(rnd() * w, i * 64 + rnd() * 60, 40 + rnd() * 80, 2); } } }, [6, 6]);
    add(r, new THREE.PlaneGeometry(260, 260), std('#ffffff', 0.6, {map: planks}), [0, 0, 0], [-Math.PI / 2, 0, 0]);
    const paper = tex(512, 512, (c, w, h) => { c.fillStyle = '#2c3a6e'; c.fillRect(0, 0, w, h); c.fillStyle = '#f2e6a8';
      for (let i = 0; i < 26; i++) { const x = rnd() * w, y = rnd() * h, s = 6 + rnd() * 10; c.beginPath(); for (let k = 0; k < 10; k++) { const a = k / 10 * Math.PI * 2 - Math.PI / 2, rr = k % 2 ? s * 0.45 : s; c.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } c.fill(); }
      c.beginPath(); c.arc(w * 0.7, h * 0.3, 22, 0, 7); c.fill(); c.fillStyle = '#2c3a6e'; c.beginPath(); c.arc(w * 0.7 + 9, h * 0.3 - 5, 19, 0, 7); c.fill(); }, [5, 2]);
    const wall = std('#ffffff', 0.9, {map: paper});
    add(r, new THREE.PlaneGeometry(260, 110), wall, [0, 55, -60]); add(r, new THREE.PlaneGeometry(260, 110), wall, [-80, 55, 0], [0, Math.PI / 2, 0]);
    add(r, new THREE.BoxGeometry(260, 4, 1.2), std('#e8e0d0', 0.6), [0, 2, -59.4]); add(r, new THREE.BoxGeometry(1.2, 4, 260), std('#e8e0d0', 0.6), [-79.4, 2, 0]);
    // the tiny door (our size) in the baseboard under the bed, with light leaking round it
    add(r, new THREE.BoxGeometry(1.6, 2.7, 0.15), std('#6a4428', 0.7), [24, 1.35, -58.75]); add(r, new THREE.SphereGeometry(0.08, 8, 6), std('#d8b040', 0.3, {metalness: 0.8}), [24.55, 1.3, -58.6]);
    const leak = new THREE.Mesh(new THREE.PlaneGeometry(1.9, 3.0), new THREE.MeshBasicMaterial({color: '#ffd89a', transparent: true, opacity: 0.55, toneMapped: false})); leak.position.set(24, 1.45, -58.86); r.add(leak);
    // window with the moon
    const win = new THREE.Mesh(new THREE.PlaneGeometry(50, 60), new THREE.MeshBasicMaterial({toneMapped: false, map: tex(256, 320, (c, w, h) => { const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#0b1030'); gr.addColorStop(1, '#2a3a7a'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
      c.fillStyle = '#f4f0dc'; c.beginPath(); c.arc(w * 0.62, h * 0.3, 34, 0, 7); c.fill(); c.fillStyle = '#e8e0c8'; for (let i = 0; i < 40; i++) c.fillRect(rnd() * w, rnd() * h, 2, 2);
      c.fillStyle = '#d8d0c0'; c.fillRect(w / 2 - 4, 0, 8, h); c.fillRect(0, h / 2 - 4, w, 8); c.strokeStyle = '#d8d0c0'; c.lineWidth = 16; c.strokeRect(0, 0, w, h); })}));
    win.position.set(-40, 62, -59.3); r.add(win);
    return r; }, []);
  return <><primitive object={g} />
    <pointLight position={[-40, 62, -40]} intensity={600 * night} distance={200} decay={1.2} color="#8fa8ff" />
    <hemisphereLight args={['#8a94c8', '#2a2030', 0.35 * night + 0.5]} />
    <pointLight position={[24, 2, -57]} intensity={18} distance={9} decay={1.8} color="#ffcf8a" />
  </>;
};

/** giant crayons lying on the floor, like fallen tree trunks */
export const Crayon: React.FC<{p: V; ry: number; color: string; len?: number}> = ({p, ry, color, len = 26}) => {
  const K = 0.22;
  const g = useMemo(() => { const r = new THREE.Group(); const m = std(color, 0.55);
    add(r, new THREE.CylinderGeometry(1.4, 1.4, len, 12), m, [0, 0, 0], [0, 0, Math.PI / 2]);
    add(r, new THREE.CylinderGeometry(1.45, 1.45, len * 0.55, 12), std('#f4efe2', 0.8), [-len * 0.05, 0, 0], [0, 0, Math.PI / 2]);
    add(r, new THREE.ConeGeometry(1.4, 4, 12), m, [len / 2 + 2, 0, 0], [0, 0, -Math.PI / 2]); return r; }, [color, len]);
  g.position.set(p[0], 1.4 * K + p[1], p[2]); g.rotation.y = ry; g.scale.setScalar(K); return <primitive object={g} />;
};
/** a giant building brick with studs */
export const Brick: React.FC<{p: V; ry?: number; color: string; w?: number; d?: number}> = ({p, ry = 0, color, w = 4, d = 2}) => {
  const g = useMemo(() => { const r = new THREE.Group(); const m = std(color, 0.25);
    add(r, new THREE.BoxGeometry(w * 3.2, 3.8, d * 3.2), m, [0, 1.9, 0]);
    for (let i = 0; i < w; i++) for (let j = 0; j < d; j++) add(r, new THREE.CylinderGeometry(0.95, 0.95, 0.8, 16), m, [(i - (w - 1) / 2) * 3.2, 4.2, (j - (d - 1) / 2) * 3.2]); return r; }, [color, w, d]);
  g.position.set(...p); g.rotation.y = ry; g.scale.setScalar(0.16); return <primitive object={g} />;
};
/** a toy race car big enough for Tank to sit in */
export const ToyCar: React.FC<{p: V; ry: number; t: number; spin?: number}> = ({p, ry, t, spin = 0}) => {
  const g = useMemo(() => { const r = new THREE.Group(); const red = std('#d8231c', 0.3, {metalness: 0.2});
    add(r, new THREE.BoxGeometry(3.2, 1.0, 6.4), red, [0, 1.0, 0]); add(r, new THREE.BoxGeometry(2.6, 0.9, 2.6), red, [0, 1.9, -0.8]);
    add(r, new THREE.BoxGeometry(3.6, 0.2, 1.0), std('#1a1a1a'), [0, 1.8, -3.1]); add(r, new THREE.BoxGeometry(0.4, 0.8, 0.2), std('#1a1a1a'), [-1.4, 1.4, -3.1]); add(r, new THREE.BoxGeometry(0.4, 0.8, 0.2), std('#1a1a1a'), [1.4, 1.4, -3.1]);
    for (const [x, z] of [[-1.7, 2], [1.7, 2], [-1.7, -2], [1.7, -2]]) add(r, new THREE.CylinderGeometry(0.75, 0.75, 0.6, 18), std('#151515', 0.6), [x, 0.75, z], [0, 0, Math.PI / 2]);
    add(r, new THREE.PlaneGeometry(1.2, 1.2), std('#ffffff', 0.4, {map: tex(64, 64, (c) => { c.fillStyle = '#fff'; c.beginPath(); c.arc(32, 32, 30, 0, 7); c.fill(); c.fillStyle = '#111'; c.font = 'bold 40px Arial'; c.fillText('7', 20, 46); })}), [1.61, 1.0, 0.5], [0, Math.PI / 2, 0]);
    return r; }, []);
  g.position.set(...p); g.rotation.set(0, ry + spin, Math.sin(t * 9) * 0.03 * (spin ? 1 : 0)); return <primitive object={g} />;
};
/** the giant cat: only a dark head, ears and two huge glowing eyes in the dark */
export const GiantCat: React.FC<{p: V; ry?: number; open: number; t: number; s?: number}> = ({p, ry = 0, open, t, s: sc = 0.5}) => {
  const g = useMemo(() => { const r = new THREE.Group(); const fur = std('#0c0a12', 0.95);
    const head = add(r, new THREE.SphereGeometry(14, 32, 24), fur, [0, 0, 0]); head.scale.set(1.25, 0.95, 1);
    for (const s of [-1, 1]) add(r, new THREE.ConeGeometry(5.5, 11, 4), fur, [s * 10.5, 13, -1], [0, Math.PI / 4, s * -0.35]);
    const eyes: THREE.Mesh[] = []; for (const s of [-1, 1]) { const e = add(r, new THREE.SphereGeometry(3.6, 24, 16), new THREE.MeshBasicMaterial({color: '#d8ff3a', toneMapped: false}), [s * 6.5, 2.5, 12]); e.scale.set(1, 1, 0.4); eyes.push(e);
      const pu = add(r, new THREE.SphereGeometry(1, 12, 10), new THREE.MeshBasicMaterial({color: '#050505'}), [s * 6.5, 2.5, 13.5]); pu.scale.set(0.45, 3.1, 0.3); eyes.push(pu); }
    for (const s of [-1, 1]) for (let k = 0; k < 3; k++) add(r, new THREE.CylinderGeometry(0.06, 0.06, 16, 4), std('#d8d8d8', 0.6), [s * 13, -3 + k * 1.2, 11], [0, 0, Math.PI / 2 + s * (k - 1) * 0.12]);
    return {r, eyes}; }, []);
  g.r.position.set(...p); g.r.rotation.y = ry; g.r.scale.setScalar(sc); g.eyes.forEach((e, i) => { e.scale.y = (i % 2 ? 3.1 : 1) * Math.max(0.03, open); });
  return <><primitive object={g.r} />{open > 0.2 && <pointLight position={[p[0], p[1] + 1, p[2] + 9]} intensity={40 * open} distance={30} decay={1.4} color="#c8ff3a" />}</>;
};
/** the giant kid's eye peeking in over the edge of the toy box (skin, brow, a huge wet eye that looks around) */
export const GiantEye: React.FC<{p: V; look?: [number, number]; open?: number; t: number; s?: number}> = ({p, look = [0, 0], open = 1, t, s: sc = 0.35}) => {
  const g = useMemo(() => { const r = new THREE.Group();
    const skin = add(r, new THREE.SphereGeometry(30, 40, 30), std('#e8b48c', 0.75), [0, 0, -18]); skin.scale.set(1.3, 1, 0.6);
    const white = add(r, new THREE.SphereGeometry(8, 40, 30), std('#f6f2ea', 0.15), [0, 0, 0]);
    const iris = add(r, new THREE.SphereGeometry(4.2, 32, 24), std('#3a7ad8', 0.2), [0, 0, 5.4]); iris.scale.z = 0.35;
    const pupil = add(r, new THREE.SphereGeometry(2.2, 24, 16), std('#050505', 0.1), [0, 0, 6.6]); pupil.scale.z = 0.3;
    const lid = add(r, new THREE.SphereGeometry(8.6, 40, 20, 0, Math.PI * 2, 0, Math.PI / 2), std('#d8a07a', 0.7), [0, 0, 0]);
    add(r, new THREE.BoxGeometry(20, 2.2, 3), std('#4a2a18', 0.9), [0, 12, 4], [0, 0, 0.12]);   // eyebrow
    void white; return {r, iris, pupil, lid}; }, []);
  g.r.position.set(...p); g.r.scale.setScalar(sc); const [lx, ly] = look; g.iris.position.set(lx * 2.6, ly * 2.6, 5.4); g.pupil.position.set(lx * 2.8, ly * 2.8, 6.6);
  g.pupil.scale.setScalar(1); g.pupil.scale.z = 0.3; g.lid.rotation.x = -Math.PI / 2 * open + 0.1; return <primitive object={g.r} />;
};
