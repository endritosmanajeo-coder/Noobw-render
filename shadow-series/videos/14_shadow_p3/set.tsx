// 14 SHADOW PART 3 (2026-12-13): noon in the square. The clock strikes 13, every shadow peels off and runs away, except Noob W's monster shadow.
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
// the crowd at noon (our cast) + where their shadows run (yaw, away from the boy)
const CROWD: {who: RWho; p: [number, number, number]; ry: number; run: number; delay: number}[] = [
  {who: 'blaze', p: [2.6, 0, 10.2], ry: -2.4, run: 2.4, delay: 0.0},
  {who: 'skye', p: [-2.8, 0, 10.6], ry: 2.3, run: -2.2, delay: 0.15},
  {who: 'tank', p: [3.8, 0, 14.6], ry: -0.9, run: 1.0, delay: 0.3},
  {who: 'dash', p: [-4.2, 0, 14.4], ry: 0.9, run: -0.9, delay: 0.05},
];
const BLAZE_SHADOW_LATE = 0.0;   // Blaze's shadow runs with the others (the eyebrows joke is told after)

const SUBJ: Record<string, THREE.Vector3> = Object.fromEntries(TAKES.map((tk) => { const m = /pos:([-\d.]+),([-\d.]+),([-\d.]+)/.exec(tk.keys[0].sub[0]);
  return [tk.name, m ? new THREE.Vector3(+m[1], +m[2], +m[3]) : new THREE.Vector3()]; }));
const FaceKey: React.FC<{n: string; cam: THREE.Vector3}> = ({n, cam}) => {
  const s = SUBJ[n]; if (!s || s.y > 3) return null;
  const d = new THREE.Vector3(cam.x - s.x, 0, cam.z - s.z); if (d.lengthSq() < 1e-6) d.set(0, 0, 1); d.normalize().applyAxisAngle(new THREE.Vector3(0, 1, 0), 0.8);
  return <pointLight position={[s.x + d.x * 1.1, s.y + 0.55, s.z + d.z * 1.1]} intensity={1.6} distance={3.2} decay={1.8} color="#fff1e0" />;
};

const FLASH = ['flash', 'flash2', 'strongest', 'price'];
const NIGHT = ['spin', 'gears', 'pulling', 'nothim', 'stopped', 'feet', 'takeme', 'welcome'];
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const DAYPROPS = [{n: 'stall-red', p: [9, 0, 5.5], ry: -0.4}, {n: 'stall-green', p: [-10, 0, 5.2], ry: 0.5}, {n: 'cart', p: [10, 0, 9], ry: 2.2},
  {n: 'banner-red', p: [-6, 0, 4.8]}, {n: 'banner-green', p: [6, 0, 4.8]}, {n: 'tree', p: [-16, 0, 4], s: 3.2}, {n: 'tree-high', p: [15, 0, 3], s: 3.2},
  {n: 'stall-bench', p: [-8, 0, 20], ry: 1.2}, {n: 'lantern', p: [4, 0, 6]}] as any;
const OLDPROPS = [{n: 'cart', p: [-6, 0, 16], ry: 0.8}, {n: 'wheel', p: [-4.5, 0.6, 17.5], ry: 1.2}, {n: 'fence-broken', p: [7, 0, 6], ry: 0.2}, {n: 'lantern', p: [3, 0, 8]},
  {n: 'lantern', p: [-3, 0, 8]}, {n: 'poles', p: [10, 0, 14]}, {n: 'rock-large', p: [-11, 0, 9]}, {n: 'hedge', p: [12, 0, 18]}] as any;

export const SetBefore: React.FC<P> = ({f, cam}) => {
  const sh = shotAt(f), t = f / 30, n = sh.name, flash = FLASH.includes(n), night = NIGHT.includes(n);
  const tRun = R.run + 0.35;
  const people: RobloxP[] = []; const shadows: React.ReactNode[] = []; const extra: React.ReactNode[] = [];
  if (n === 'gears') return <ClockTowerInside t={t} spin={12} />;
  if (flash) {   // 60 YEARS AGO: young Grandpa, the strongest shadow in town (the beast's shape), lifting a cart over his head
    const lift = sm((t - R.flash - 0.3) / 0.8);
    const yp: RobloxP = {who: 'youngpaw', p: [0, 0, 12.5], ry: 0.3, t, expr: n === 'price' ? 'worried' : 'grin', outline: OL, noShadow: true, lean: -0.05,
      hands: n === 'price' ? undefined : {r: {at: [-0.32, lerp(1.0, 1.9, lift), 0.1], palm: [0, 1, 0], fingers: [0, 0, 1]}, l: {at: [0.32, lerp(1.0, 1.9, lift), 0.1], palm: [0, 1, 0], fingers: [0, 0, 1]}, k: 1}};
    people.push(yp);
    if (n !== 'price') { const h = robloxPoint(yp, 'handR'); extra.push(<KProps key="liftcart" items={[{n: 'cart', p: [0, h[1] + 0.15, 12.5 + 0.05], ry: 1.57 + Math.sin(t * 2) * 0.05, s: 1.5}]} />); }
    return (<>
      <Plaza t={t} day={n !== 'price'} clockH={n === 'price' ? (Math.PI * 2 / 12) : 0} />
      <KProps items={OLDPROPS} />
      <BeastShadowDecal p={[0, 0, 12.5]} dir={Math.PI + 0.85} len={8.5} eyes={n === 'price' ? 1 : 0.15} />
      {people.map((c, i) => <Roblox key={'f' + i} c={c} />)}{extra}
      {n === 'price' && <pointLight position={[-24, 19, 0.5]} intensity={80} distance={18} decay={1.5} color="#ff3a2a" />}
      <FaceKey n={n} cam={cam} />
    </>);
  }
  // ---- the crowd (present day): their shadows ran at noon
  if (!night || n === 'spin') for (const c of CROWD) { const k = (t - tRun - c.delay) / 1.6, gone = k > 0;
    const expr = (n === 'eyebrows' || n === 'brows2') && c.who === 'blaze' ? 'wow' : n === 'accuse' && c.who === 'blaze' ? 'angry' : n === 'spin' ? 'scared' : gone ? 'scared' : 'smile';
    const blazePoint = n === 'accuse' && c.who === 'blaze';
    people.push({who: c.who, p: c.p, ry: blazePoint ? Math.atan2(NOOB[0] - c.p[0], NOOB[2] - c.p[2]) : c.ry, t, expr: expr as RobloxP['expr'], noShadow: gone, outline: OL,
      lean: gone && k < 0.4 ? -0.15 : 0, nod: gone ? -0.1 : 0, talk: c.who === 'blaze' ? talkAt(t, 'blaze') : 0,
      hands: blazePoint ? {r: {at: [-0.15, 1.25, 0.75], palm: [0, -1, 0], fingers: [0, 0, 1]}, k: 1} : undefined});
    if (gone && k < 3.5) shadows.push(<RunningShadow key={'rs' + c.who} p={c.p} dir={c.run} len={c.who === 'tank' ? 3.0 : 2.6} k={k} t={t} crest={c.who === 'blaze'} />); }
  if (n === 'brows2') shadows.push(<RunningShadow key="blazeLate" p={[2.6, 0, 10.2]} dir={2.4} len={2.6} k={(t - R.brows2 + 0.25) / 0.9} t={t} crest />);
  // ---- Grandpa W (present): walks in on 'deal', stays for 'hid'
  if (t >= R.deal && !night) { const k = sm((t - R.deal) / 1.2);
    people.push({who: 'grandpaw', p: [lerp(4.5, 1.25, k), 0, lerp(15.5, 13.3, k)], ry: Math.atan2(NOOB[0] - 1.25, NOOB[2] - 13.3), t, walk: k * 7, stepLen: 0.45, stride: k < 0.98 ? 1 : 0,
      expr: n === 'hid' ? 'sad' : 'worried', outline: OL, noShadow: true, talk: talkAt(t, 'grandpa'),
      hands: k > 0.95 && n === 'deal' ? {l: {at: [0.15, 1.25, 0.65], palm: [0, -1, 0], fingers: [0, 0, 1]}, k: 1} : undefined}); }
  // ---- Noob W
  const lookG = t >= R.deal && !night;
  const noobExpr = n === 'noon' || n === 'run' ? 'wow' : n === 'roast' ? 'neutral' : n === 'small' ? 'sad' : n === 'nothim' ? 'angry' : n === 'takeme' ? 'angry' : night ? 'scared' : 'worried';
  const pull = n === 'pulling' ? sm((t - R.pulling) / (R.nothim - R.pulling)) : n === 'nothim' || n === 'stopped' || n === 'feet' || n === 'takeme' ? 1 : 0;
  const noobP: [number, number, number] = night && n !== 'spin' ? [lerp(0, -9, pull), 0, 12.5] : NOOB;
  const reach = n === 'nothim';
  const ink = n === 'feet' ? sm((t - R.feet - 0.3) / 2.2) : n === 'takeme' || n === 'welcome' ? 1 : 0;
  people.push({who: 'noobw', p: noobP, ry: n === 'roast' || n === 'accuse' ? Math.atan2(2.6 - NOOB[0], 10.2 - NOOB[2]) : lookG ? Math.atan2(1.25 - NOOB[0], 13.3 - NOOB[2]) : night ? -Math.PI / 2 : 0,
    t, expr: noobExpr as RobloxP['expr'], outline: OL, noShadow: true, talk: talkAt(t, 'noob'), nod: n === 'small' ? 0.4 : n === 'takeme' ? -0.35 : 0,
    walk: n === 'pulling' ? (t - R.pulling) * 4 : 0, stepLen: 0.6, run: n === 'pulling' ? 1 : 0, stride: n === 'pulling' ? 1.4 : 0,
    hands: reach ? {r: {at: [-0.2, 1.05, 0.7], palm: [0, 0, 1], fingers: [0, 0.3, 1]}, l: {at: [0.2, 1.05, 0.7], palm: [0, 0, 1], fingers: [0, 0.3, 1]}, k: 1} : undefined});
  if (ink > 0) {   // his legs turn into shadow: inky shells creep up from the feet + smoke
    const h = 0.9 * ink; extra.push(<mesh key="ink" position={[noobP[0], h / 2, noobP[2]]}><boxGeometry args={[0.62, h, 0.34]} /><meshStandardMaterial color="#06050c" roughness={1} emissive="#1a0a33" emissiveIntensity={0.4} /></mesh>);
    for (let i = 0; i < 10; i++) { const a = i * 0.63 + t * 2, r = 0.35 + (i % 3) * 0.08, y = ((t * 0.8 + i * 0.13) % 1) * (h + 0.4);
      extra.push(<mesh key={'sm' + i} position={[noobP[0] + Math.cos(a) * r, y, noobP[2] + Math.sin(a) * r]}><sphereGeometry args={[0.09, 8, 6]} /><meshBasicMaterial color="#120a22" transparent opacity={0.6 * (1 - y / (h + 0.4))} /></mesh>); } }
  const eyes = t < tRun + 1.0 ? 0 : sm((t - tRun - 1.0) / 0.5);
  // ---- the beast: on the ground as a shadow by day; at night it rises out of his shadow and is dragged to the tower
  const beastNight = ['pulling', 'nothim', 'stopped', 'feet', 'takeme'].includes(n);
  const bx = lerp(-4, -18, pull), bz = lerp(12.5, 3, pull);
  // clock hands: 13 at noon; spinning wildly at 'spin'; stop back at 13 on 'stopped'
  const H13 = Math.PI * 2 / 12;
  const clockH = n === 'noon' ? (t < 0.7 ? 0 : H13 * sm((t - 0.7) / 0.25)) : n === 'spin' || n === 'pulling' || n === 'nothim' ? H13 + (t - R.spin) * 9 : n === 'stopped' ? H13 + (Math.max(0, R.stopped + 0.9 - t)) * 9 : H13;
  const clockM = n === 'spin' || n === 'pulling' || n === 'nothim' ? (t - R.spin) * 23 : n === 'stopped' ? Math.max(0, R.stopped + 0.9 - t) * 23 : 0;
  const welcome = n === 'welcome';
  return (<>
    <Plaza t={t} day={!night} clockH={clockH} clockM={clockM} />
    <KProps items={DAYPROPS} />
    {!beastNight && !welcome && <BeastShadowDecal p={NOOB} dir={Math.PI + 0.85} len={6.5} eyes={eyes} />}
    {beastNight && <ShadowBeast b={{p: [bx, 0, bz], ry: Math.atan2(NOOB[0] - bx, NOOB[2] - bz) + 0.4, t, rise: n === 'pulling' ? sm((t - R.pulling) / 1.0) : 1, bow: 0.5, scale: 1.1, eyes: 1}} />}
    {beastNight && <pointLight position={[-24, 19, 1]} intensity={120} distance={30} decay={1.4} color="#ff3a2a" />}
    {beastNight && <pointLight position={[bx + 6, 9, bz + 9]} intensity={160} distance={30} decay={1.3} color="#8fa8ff" />}
    {beastNight && <pointLight position={[bx - 4, 6, bz - 6]} intensity={110} distance={24} decay={1.3} color="#ff5a3a" />}
    {welcome && Array.from({length: 12}, (_, i) => <RunningShadow key={'w' + i} p={[-12 + (i % 4) * 7, 0, 4 + Math.floor(i / 4) * 7]} dir={i * 1.3} len={2.4} k={0.15 + ((t * 0.12 + i * 0.37) % 1) * 0.6} t={t} crest={i % 5 === 0} />)}
    {shadows}{extra}
    {people.map((c, i) => <Roblox key={'p' + i + c.who} c={c} />)}
    <FaceKey n={n} cam={cam} />
  </>);
};
export const SetAfter: React.FC<P> = () => null;
export const END = END_REAL;
