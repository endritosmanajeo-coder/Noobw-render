// 15 SHADOW PART 4 (2026-12-13): the Shadow World. Noob W is a shadow; shadow people walk, real people lie flat. A town hangs upside down from the sky.
// Our own cast only (noobw, blaze, skye, tank, dash, grandpaw, youngpaw). Cartoon outline on every character.
import React from 'react';
import * as THREE from 'three';
import type {Tod} from '../../engine/look/look';
import {useMats, type Mats} from '../../engine/kits/grocery/store';
import {Plaza, PLAZA} from '../../engine/kits/plaza/plaza';
import {KProps} from '../../engine/kits/plaza/props';
import {ClockTowerInside} from '../../engine/kits/plaza/tower';
import {Roblox, robloxPoint, type RobloxP, type RWho} from '../../engine/chars/roblox';
import {ShadowBeast, BeastShadowDecal, RunningShadow} from '../../engine/kits/shadow/beast';
import {shotAt} from '../../engine/core/clock';
import type {Stage} from './stage';
import {TAKES} from './takes';
import {MOUTH} from './mouth';
import {SHOT_REAL as R, END_REAL} from './timeline';
import {VOICE_RANGES} from './speakers';

export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
export const useSetData = () => useMats();
type P = {d: Mats; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};
const sm = (x: number) => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
const talkAt = (t: number, who: string) => { const rs = VOICE_RANGES[who] ?? []; if (!rs.some(([a, b]) => t >= a - 0.03 && t <= b + 0.03)) return 0;
  return (MOUTH[Math.round(t * 30)] ?? 0.5) * (0.75 + 0.25 * Math.sin(t * 31)); };
const OL = 0.016;   // cartoon outline (metres)

export const NOOB: [number, number, number] = [0, 0, 12.5];
const SIL = '#a77bff';   // rim glow of everything in the Shadow World
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const SUBJ: Record<string, THREE.Vector3> = Object.fromEntries(TAKES.map((tk) => { const m = /pos:([-\d.]+),([-\d.]+),([-\d.]+)/.exec(tk.keys[0].sub[0]);
  return [tk.name, m ? new THREE.Vector3(+m[1], +m[2], +m[3]) : new THREE.Vector3()]; }));
const FaceKey: React.FC<{n: string; cam: THREE.Vector3}> = ({n, cam}) => {
  const s = SUBJ[n]; if (!s || s.y > 3) return null;
  const d = new THREE.Vector3(cam.x - s.x, 0, cam.z - s.z); if (d.lengthSq() < 1e-6) d.set(0, 0, 1); d.normalize().applyAxisAngle(new THREE.Vector3(0, 1, 0), 0.8);
  return <pointLight position={[s.x + d.x * 1.1, s.y + 0.55, s.z + d.z * 1.1]} intensity={1.6} distance={3.2} decay={1.8} color="#fff1e0" />;
};
const SW = ['woke', 'walk', 'step', 'brows', 'party', 'hanging', 'hang2', 'beast', 'keeps', 'backwards'];
const TOWER = ['stairs', 'rope', 'pull', 'back', 'bell'];
const DAYPROPS = [{n: 'stall-red', p: [9, 0, 5.5], ry: -0.4}, {n: 'stall-green', p: [-10, 0, 5.2], ry: 0.5}, {n: 'cart', p: [10, 0, 9], ry: 2.2},
  {n: 'banner-red', p: [-6, 0, 4.8]}, {n: 'banner-green', p: [6, 0, 4.8]}, {n: 'tree', p: [-16, 0, 4], s: 3.2}, {n: 'tree-high', p: [15, 0, 3], s: 3.2}, {n: 'lantern', p: [4, 0, 6]}] as any;

/** the upside-down town: a clock tower and a ring of houses hanging from the sky, windows glowing */
function winTex() { const c = document.createElement('canvas'); c.width = 64; c.height = 128; const g = c.getContext('2d')!; g.fillStyle = '#000'; g.fillRect(0, 0, 64, 128);
  for (let y = 0; y < 4; y++) for (let x = 0; x < 2; x++) if ((x + y * 3) % 4 !== 1) { g.fillStyle = '#ffcf7a'; g.fillRect(8 + x * 30, 10 + y * 30, 18, 20); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; }
function clockTex() { const c = document.createElement('canvas'); c.width = 256; c.height = 256; const g = c.getContext('2d')!; g.fillStyle = '#f2e6c8'; g.beginPath(); g.arc(128, 128, 120, 0, 7); g.fill();
  g.lineWidth = 10; g.strokeStyle = '#3a2a1a'; g.stroke(); g.fillStyle = '#3a2a1a'; for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; g.fillRect(128 + Math.sin(a) * 100 - 4, 128 - Math.cos(a) * 100 - 4, 8, 8); }
  g.lineWidth = 9; g.beginPath(); g.moveTo(128, 128); g.lineTo(128 + Math.sin(0.52) * 62, 128 - Math.cos(0.52) * 62); g.stroke(); g.lineWidth = 6; g.beginPath(); g.moveTo(128, 128); g.lineTo(128, 30); g.stroke();
  return new THREE.CanvasTexture(c); }
const HangingTown: React.FC<{t: number}> = ({t}) => {
  const g = React.useMemo(() => {
    const root = new THREE.Group(); const wt = winTex(); const brick = new THREE.MeshStandardMaterial({color: '#2a1d3d', roughness: 0.9});
    const tower = new THREE.Mesh(new THREE.BoxGeometry(6, 30, 6), brick); tower.position.set(0, 55, 0); root.add(tower);
    const spire = new THREE.Mesh(new THREE.ConeGeometry(4.6, 9, 4), new THREE.MeshStandardMaterial({color: '#3a1d4d', roughness: 0.7})); spire.rotation.set(Math.PI, Math.PI / 4, 0); spire.position.set(0, 35.5, 0); root.add(spire);
    const face = new THREE.Mesh(new THREE.CircleGeometry(2.4, 48), new THREE.MeshStandardMaterial({map: clockTex(), emissive: '#ffffff', emissiveMap: clockTex(), emissiveIntensity: 0.9}));
    face.position.set(0, 42, 3.05); face.rotation.z = Math.PI; root.add(face);
    let seed = 5; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    for (let i = 0; i < 22; i++) { const a = i / 22 * Math.PI * 2, r = 22 + rnd() * 8, h = 10 + rnd() * 9, w = 6 + rnd() * 3;
      const tex = wt.clone(); tex.needsUpdate = true; tex.repeat.set(w / 4, h / 5);
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, 6), [brick, brick, brick, brick, new THREE.MeshStandardMaterial({color: '#1d1430', emissive: '#ffffff', emissiveMap: tex, emissiveIntensity: 1.2}), brick]);
      m.position.set(Math.sin(a) * r, 72 - h / 2, 12.5 + Math.cos(a) * r - 12); m.rotation.y = a + Math.PI; root.add(m);
      const roof = new THREE.Mesh(new THREE.ConeGeometry(w * 0.75, 4, 4), new THREE.MeshStandardMaterial({color: '#4a2050'})); roof.rotation.set(Math.PI, Math.PI / 4 + a, 0); roof.position.set(m.position.x, 72 - h - 2, m.position.z); root.add(roof); }
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(120, 120), new THREE.MeshStandardMaterial({color: '#160e24', side: THREE.DoubleSide})); ground.rotation.x = Math.PI / 2; ground.position.y = 72; root.add(ground);
    return root; }, []);
  g.rotation.y = Math.sin(t * 0.1) * 0.03;
  return <primitive object={g} />;
};
/** chains from the beast up into the hanging tower */
const Chains: React.FC<{from: [number, number, number][]}> = ({from}) => <>{from.map((p, i) => { const top = new THREE.Vector3(i % 2 ? 2 : -2, 40, 0), b = new THREE.Vector3(...p);
  const mid = b.clone().add(top).multiplyScalar(0.5), len = top.distanceTo(b); const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), top.clone().sub(b).normalize());
  return <mesh key={i} position={mid} quaternion={q}><cylinderGeometry args={[0.12, 0.12, len, 6]} /><meshStandardMaterial color="#2b2535" metalness={0.8} roughness={0.35} emissive="#5a2a9a" emissiveIntensity={0.35} /></mesh>; })}</>;
/** a real person squashed flat on the ground, like a shadow */
const Flat: React.FC<{c: RobloxP; p: [number, number, number]; ry: number}> = ({c, p, ry}) => (
  <group position={[p[0], 0.03, p[2]]} rotation={[0, ry, 0]}><group rotation={[-Math.PI / 2, 0, 0]}><group scale={[1, 1, 0.05]}><Roblox c={{...c, p: [0, 0, 0], ry: 0}} /></group></group></group>);

const WALKERS: {who: RWho; z: number; v: number; x0: number}[] = [{who: 'skye', z: 9, v: 1.1, x0: -9}, {who: 'tank', z: 14.5, v: -0.9, x0: 8}, {who: 'dash', z: 7, v: 1.5, x0: -12},
  {who: 'grandpaw', z: 16.5, v: 0.6, x0: -6}, {who: 'youngpaw', z: 5.5, v: -1.2, x0: 10}, {who: 'skye', z: 18, v: -1.0, x0: 6}];

export const SetBefore: React.FC<P> = ({f, cam}) => {
  const sh = shotAt(f), t = f / 30, n = sh.name;
  const people: RobloxP[] = []; const extra: React.ReactNode[] = [];
  // ---------------- inside the tower (Shadow World version)
  if (TOWER.includes(n)) {
    const TI = 300; const swing = n === 'pull' ? Math.sin((t - R.pull) * 5) * 0.25 * Math.exp(-(t - R.pull) * 0.4) : n === 'bell' ? Math.sin((t - R.bell) * 4) * 0.18 : 0;
    if (n === 'stairs') { const k = Math.min(1, (t - R.stairs) / Math.max(0.6, R.rope - R.stairs));
      extra.push(<group key="fall" position={[TI, lerp(2.2, 14.2, k), 2]} rotation={[0, 0, Math.sin(t * 2.2) * 0.5]}><Roblox c={{who: 'noobw', p: [0, 0, 0], ry: 0.6, t, expr: 'wow', silhouette: SIL, walk: t * 5, run: 1, stride: 1.5, stepLen: 0.6}} /></group>); }
    else { const yank = n === 'pull' ? Math.min(1, (t - R.pull) / 0.25) * 0.8 : 0; const ringT = n === 'bell' ? (Math.sin((t - R.bell) * 4) * 0.5 + 0.5) * 0.6 : 0;
      const y = 19 - yank - ringT;
      people.push({who: 'noobw', p: [TI, y, -1.25], ry: Math.PI, t, expr: n === 'pull' ? 'angry' : n === 'bell' ? 'sad' : 'worried', silhouette: SIL,
        hands: {r: {at: [-0.06, 2.05, 0.25], palm: [0, 0, -1], fingers: [0, 1, 0]}, l: {at: [0.06, 1.75, 0.25], palm: [0, 0, -1], fingers: [0, 1, 0]}, k: 1}, noShadow: true});
      extra.push(<mesh key="rope" position={[TI, 24 - (24 - (y + 0.3)) / 2 - 2, -1.5]}><cylinderGeometry args={[0.05, 0.05, 24 - y + 4, 6]} /><meshStandardMaterial color="#b8955a" roughness={0.9} /></mesh>); }
    return (<>
      <ClockTowerInside t={t} spin={n === 'back' ? -30 : n === 'stairs' ? 6 : 2} swing={1 + Math.abs(swing) * 10} />
      <pointLight position={[TI + 3, 20, 3]} intensity={60} distance={14} decay={1.5} color={n === 'bell' ? '#a77bff' : '#ffd29a'} />
      {n === 'bell' && <pointLight position={[TI - 2, 22, -4]} intensity={40} distance={12} decay={1.5} color="#7a4dff" />}
      {people.map((c, i) => <Roblox key={'t' + i} c={c} />)}{extra}
      <FaceKey n={n} cam={cam} />
    </>);
  }
  // ---------------- back at noon (bright day): shadows are back, except his
  if (!SW.includes(n)) {
    const CROWD: {who: RWho; p: [number, number, number]}[] = [{who: 'blaze', p: [2.6, 0, 10.2]}, {who: 'skye', p: [-2.8, 0, 10.6]}, {who: 'tank', p: [3.8, 0, 14.6]}, {who: 'dash', p: [-4.2, 0, 14.4]}];
    for (const c of CROWD) people.push({who: c.who, p: c.p, ry: Math.atan2(NOOB[0] - c.p[0], NOOB[2] - c.p[2]), t, expr: n === 'noon' ? 'wow' : 'laugh', outline: OL, nod: 0.45});
    people.push({who: 'grandpaw', p: [1.25, 0, 13.3], ry: Math.atan2(NOOB[0] - 1.25, NOOB[2] - 13.3), t, expr: n === 'gotback' ? 'wow' : 'smile', outline: OL, nod: 0.4});
    people.push({who: 'noobw', p: NOOB, ry: Math.atan2(1.25, 0.8), t, expr: n === 'except' ? 'sad' : 'wow', outline: OL, noShadow: true, nod: 0.45, talk: 0});
    return (<>
      <Plaza t={t} day clockH={Math.PI * 2 / 12} />
      <KProps items={DAYPROPS} />
      {n === 'gotback' && <BeastShadowDecal p={[1.25, 0, 13.3]} dir={Math.PI + 0.85} len={6.5} eyes={Math.min(1, (t - R.gotback) / 0.8)} />}
      {people.map((c, i) => <Roblox key={'d' + i + c.who} c={c} />)}
      <FaceKey n={n} cam={cam} />
    </>);
  }
  // ---------------- THE SHADOW WORLD
  const woke = n === 'woke';
  if (woke) { const up = Math.max(0, (t - (R.walk - 0.9)) / 0.9);
    extra.push(<group key="lie" position={[0, 0.25 + up * 0.6, 12.5]} rotation={[-Math.PI / 2 * (1 - Math.min(1, up)), 0, 0]}><Roblox c={{who: 'noobw', p: [0, 0, 0], ry: 0, t, expr: t < 1.2 ? 'neutral' : 'wow', silhouette: SIL}} /></group>); }
  else if (!['beast', 'keeps', 'backwards'].includes(n)) people.push({who: 'noobw', p: NOOB, ry: n === 'brows' ? Math.PI / 2 : n === 'beast' || n === 'keeps' || n === 'backwards' || n === 'hanging' || n === 'hang2' ? Math.PI : 0.3, t,
    expr: n === 'brows' ? 'neutral' : n === 'party' ? 'grin' : n === 'beast' ? 'scared' : 'wow', silhouette: SIL, nod: n === 'hanging' || n === 'hang2' ? -0.5 : 0, talk: talkAt(t, 'noob') * 0.6});
  // shadow people walking across
  for (const w of WALKERS) { const x = w.x0 + w.v * (t - R.walk) * 1.6; if (Math.abs(x) > 26) continue;
    people.push({who: w.who, p: [x, 0, w.z], ry: w.v > 0 ? Math.PI / 2 : -Math.PI / 2, t, walk: Math.abs(w.v * (t - R.walk) * 1.6) / 0.55, stepLen: 0.55, stride: 1, expr: 'grin', silhouette: SIL}); }
  // a real kid squashed flat; a shadow strides over him on 'step'
  const flatKid: RobloxP = {who: 'blaze', p: [0, 0, 0], ry: 0, t, expr: 'scared', outline: OL};
  extra.push(<Flat key="flat" c={flatKid} p={[3, 0, 14.6]} ry={Math.PI / 2} />);
  extra.push(<Flat key="flat2" c={{who: 'skye', p: [0, 0, 0], ry: 0, t, expr: 'worried', outline: OL}} p={[-5, 0, 9.5]} ry={-0.6} />);
  if (n === 'step') { const k = (t - R.step) * 0.9; people.push({who: 'tank', p: [lerp(0.6, 5.2, Math.min(1, k)), 0, 14.6], ry: Math.PI / 2, t, walk: k * 7, stepLen: 0.65, stride: 1, expr: 'grin', silhouette: SIL}); }
  // Blaze's shadow wearing his eyebrows
  if (n === 'brows') { const bp: RobloxP = {who: 'blaze', p: [1.45, 0, 12.5], ry: -Math.PI / 2, t, expr: 'grin', silhouette: SIL, nod: -0.05};
    people.push(bp); const h = robloxPoint(bp, 'head');
    for (const s of [-1, 1]) extra.push(<mesh key={'brow' + s} position={[h[0] - 0.33, h[1] + 0.22, h[2] + s * 0.13]} rotation={[s * 0.25, 0, 0]}><boxGeometry args={[0.04, 0.05, 0.16]} /><meshBasicMaterial color="#ff8a1c" /></mesh>); }
  // party: shadows jump and wave around a lantern
  if (n === 'party') for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2 + t * 0.4; const who = (['blaze', 'skye', 'tank', 'dash', 'youngpaw', 'grandpaw'] as RWho[])[i];
    people.push({who, p: [Math.sin(a) * 2.6, Math.abs(Math.sin(t * 6 + i)) * 0.5, 12.5 + Math.cos(a) * 2.6], ry: a + Math.PI, t, expr: 'laugh', silhouette: SIL, wave: 1, waveT: t * 1.6 + i}); }
  const beastOn = ['beast', 'keeps', 'backwards', 'hanging', 'hang2'].includes(n);
  return (<>
    <Plaza t={t} fog={1.6} />
    <hemisphereLight args={['#9a6bff', '#12081f', 1.1]} />
    <pointLight position={[0, 30, 6]} intensity={300} distance={70} decay={1.3} color="#b48cff" />
    <HangingTown t={t} />
    {beastOn && <ShadowBeast b={{p: [0, 0, 2], ry: 0, t, rise: 1, bow: 0.3, scale: 1.3, eyes: 1}} />}
    {beastOn && <Chains from={[[-1.6, 3.5, 2], [1.6, 3.5, 2]]} />}
    {beastOn && <pointLight position={[0, 6, 7]} intensity={70} distance={16} decay={1.4} color="#c9a8ff" />}
    {extra}
    {people.map((c, i) => <Roblox key={'s' + i + c.who} c={c} />)}
  </>);
};
export const SetAfter: React.FC<P> = () => null;
export const END = END_REAL;
