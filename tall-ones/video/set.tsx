// 17 THE TALL ONES (2026-12-13): "In this town... the Tall Ones walk past every evening. Everyone says it's normal."
// Our blocky town at golden hour / day / night, giant silhouettes over the rooftops, the TV studio, the classroom, Lily's room,
// and the end of the world (the town is a toy set on a giant's table). ~56 shots, a cut every ~1.7 s.
import React from 'react';
import * as THREE from 'three';
import type {Tod} from '../../engine/look/look';
import {useMats, type Mats} from '../../engine/kits/grocery/store';
import {Plaza} from '../../engine/kits/plaza/plaza';
import {KProps} from '../../engine/kits/plaza/props';
import {Roblox, type RobloxP, type RWho} from '../../engine/chars/roblox';
import {WatcherHand} from '../../engine/kits/watcher/watcher';
import {DuskSky} from '../../engine/kits/watcher/photo';
import {CrossingGuard, TallHouse, TallMother} from '../../engine/kits/watcher/monsters';
import {TVStudio, Classroom, LilyRoom, NoobHouse, Biscuit, TableEdge} from '../../engine/kits/tallones/sets';
import {shotAt} from '../../engine/core/clock';
import type {Stage} from './stage';
import {MOUTH} from './mouth';
import {SHOT_REAL as R, END_REAL} from './timeline';
import {VOICE_RANGES} from './speakers';

export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
export const useSetData = () => useMats();
type P = {d: Mats; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};
const sm = (x: number) => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const talkAt = (t: number, who: string) => { const rs = VOICE_RANGES[who] ?? []; if (!rs.some(([a, b]) => t >= a - 0.03 && t <= b + 0.03)) return 0;
  return (MOUTH[Math.round(t * 30)] ?? 0.5) * (0.75 + 0.25 * Math.sin(t * 31)); };
const OL = 0.016;
const r = (n: string) => (R as any)[n] as number;

export const GOLD = ['hook', 'hook_b', 'normal', 'biscuit', 'mayor1', 'rules', 'curt', 'shoes', 'count', 'wave', 'wave_b', 'blazewave', 'guard', 'nothing', 'foot', 'bus', 'stomp'];
export const DAY = ['moved', 'moved2', 'bathroom', 'bathroom_b', 'mayor2', 'gone', 'gone_b', 'square'];
export const NIGHT = ['grandpa', 'grandpa_b', 'ran', 'shoesin', 'lift', 'shoesin_b', 'final', 'picked2'];
const STUDIO = ['weather', 'tall6'], CLASS = ['missing', 'dash', 'backpack', 'bag'], LILY = ['lily', 'drawings', 'hold', 'looking', 'looking_b', 'pick1'];
export const EDGE = ['hill', 'hill_b', 'ended', 'ended_b', 'edge', 'pencil', 'pencil_b', 'reveal', 'nottown', 'toyset', 'picked'];

// town layout (plaza centre 0,0,12.5): Noob W's blue house on the west side, Dash's yellow house on the east side
export const HOUSE: [number, number, number] = [-10, 0, 22];
export const DOOR: [number, number, number] = [-5.6, 0, 22.6];
const DASHH: [number, number, number] = [12, 0, 8];

const Shoes: React.FC<{p: [number, number, number]; c: string; ry?: number}> = ({p, c, ry = 0}) => (
  <group position={p} rotation={[0, ry, 0]}>{[-0.13, 0.13].map((x) => <mesh key={x} position={[x, 0.07, 0]} castShadow><boxGeometry args={[0.2, 0.14, 0.42]} /><meshStandardMaterial color={c} roughness={0.6} /></mesh>)}</group>);
const Bus: React.FC<{p: [number, number, number]; squash: number}> = ({p, squash}) => (
  <group position={p} scale={[1 + squash * 0.25, Math.max(0.12, 1 - squash), 1 + squash * 0.1]}>
    <mesh position={[0, 1.6, 0]} castShadow><boxGeometry args={[10, 2.6, 2.6]} /><meshStandardMaterial color="#f2b91c" roughness={0.5} /></mesh>
    <mesh position={[0, 2.1, 1.31]}><boxGeometry args={[8.6, 0.9, 0.02]} /><meshStandardMaterial color="#2a3a4a" roughness={0.2} /></mesh>
    <mesh position={[0, 1.2, 1.31]}><boxGeometry args={[9.6, 0.18, 0.02]} /><meshStandardMaterial color="#1a1a1a" /></mesh>
    {[-3.4, 3.4].map((x) => <mesh key={x} position={[x, 0.5, 1.2]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.5, 0.5, 0.4, 16]} /><meshStandardMaterial color="#111" /></mesh>)}
  </group>);
const Toilet: React.FC<{p: [number, number, number]}> = ({p}) => (
  <group position={p}><mesh position={[0, 0.45, 0]} castShadow><cylinderGeometry args={[0.35, 0.28, 0.9, 16]} /><meshStandardMaterial color="#f4f6f8" roughness={0.2} /></mesh>
    <mesh position={[0, 1.0, -0.35]} castShadow><boxGeometry args={[0.8, 0.9, 0.3]} /><meshStandardMaterial color="#f4f6f8" roughness={0.2} /></mesh></group>);
const Dirt: React.FC<{p: [number, number, number]; w: number; d: number}> = ({p, w, d}) => (
  <mesh position={[p[0], 0.03, p[2]]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[w, d]} /><meshStandardMaterial color="#6a5236" roughness={1} /></mesh>);
const Crosswalk: React.FC = () => <>{Array.from({length: 7}, (_, i) => <mesh key={i} position={[-4.5 + i * 1.5, 0.03, 4]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[0.8, 5]} /><meshStandardMaterial color="#f2f2ee" roughness={0.8} /></mesh>)}</>;
/** a giant black boot coming down from the sky */
const Foot: React.FC<{p: [number, number, number]; y: number}> = ({p, y}) => (
  <group position={[p[0], y, p[2]]}>
    <mesh position={[0, 2.5, 0.8]} castShadow><boxGeometry args={[7, 5, 13]} /><meshBasicMaterial color="#07050b" /></mesh>
    <mesh position={[0, 30, -1.5]} castShadow><cylinderGeometry args={[3.2, 3.6, 50, 12]} /><meshBasicMaterial color="#07050b" /></mesh></group>);

/** the three Tall Ones on the hills behind the north rooftops; they drift a little between shots (they only move when you don't look) */
const Giants: React.FC<{t: number; drift?: number; only?: string}> = ({t, drift = 0, only}) => (<>
  {(!only || only === 'mother') && <group scale={1.7}><TallMother t={t} p={[-16 + drift * 3, 0, -36 + drift * 2]} ry={0.3} tilt={1.2 + drift * 0.1} sil /></group>}
  {(!only || only === 'guard') && <group scale={1.7}><CrossingGuard t={t} p={[13 - drift * 2, 0, -30 + drift * 3]} ry={-0.25} tilt={0.3} sil /></group>}
  {(!only || only === 'house') && <group scale={1.5}><TallHouse t={t} p={[drift * 2, 0, -55 + drift * 4]} look={Math.sin(t * 0.3) * 0.5} sil /></group>}
</>);

export const SetBefore: React.FC<P> = ({f}) => {
  const sh = shotAt(f), t = f / 30, n = sh.name;
  const people: RobloxP[] = []; const extra: React.ReactNode[] = [];
  const P = (who: RWho, p: [number, number, number], ry: number, o: Partial<RobloxP> = {}) => people.push({who, p, ry, t, outline: OL, expr: 'smile', ...o});
  const order = Object.entries(R).sort((a, b) => a[1] - b[1]).map((e) => e[0]); const drift = order.indexOf(n) / order.length;   // creeps closer every shot
  const Done = () => <>{people.map((c, i) => <Roblox key={n + i + c.who} c={c} />)}{extra}</>;

  // ---------------- TV studio
  if (STUDIO.includes(n)) { P('sunny', [500, 0, 1.8], 0, {expr: 'grin', talk: talkAt(t, 'sunny'), wave: n === 'weather' ? 0.8 : 0, waveT: t * 1.3,
      hands: n === 'tall6' ? {r: {at: [-0.5, 1.5, 0.3], palm: [-1, 0, 0], fingers: [-1, 0.3, 0]}, k: 1} : undefined});
    return <><TVStudio t={t} /><Done /></>; }
  // ---------------- classroom
  if (CLASS.includes(n)) { P('ruler', [600, 0, -5.2], 0, {expr: 'neutral', talk: talkAt(t, 'ruler')});
    for (const [who, x, z] of [['skye', -6, 4], ['tank', 6, -1], ['lily', -6, -1]] as [RWho, number, number][]) P(who, [600 + x, 0, z + 1.6], Math.PI, {expr: 'worried'});
    P('noobw', [606, 0, 4.6], Math.PI + 0.5, {expr: n === 'bag' || n === 'backpack' ? 'scared' : 'worried', talk: talkAt(t, 'noob') * 0.4});
    return <><Classroom t={t} /><Done /></>; }
  // ---------------- Lily's room
  if (LILY.includes(n)) { P('lily', [697, 0, 2.6], n === 'looking' || n === 'looking_b' ? 0.9 : 0.2, {expr: n === 'looking' || n === 'looking_b' ? 'neutral' : 'sad', talk: talkAt(t, 'lily'), nod: n === 'lily' ? 0.35 : 0,
      hands: n === 'lily' ? {r: {at: [-0.2, 1.0, 0.55], palm: [0, -1, 0], fingers: [0, 0, 1]}, k: 1} : undefined});
    P('noobw', [702.5, 0, 4], -1.9, {expr: n === 'hold' || n === 'pick1' ? 'scared' : 'worried'});
    return <><LilyRoom t={t} /><Done /></>; }
  // ---------------- the end of the world
  if (EDGE.includes(n)) { const k = (t - r(n));
    const nx = n === 'hill' || n === 'hill_b' ? lerp(-118, -134, sm((t - r('hill')) / (r('ended') - r('hill')))) : -136.5;
    P('noobw', [0, 0, nx], Math.PI, {expr: n === 'hill' || n === 'hill_b' ? 'worried' : n === 'ended' || n === 'ended_b' || n === 'edge' ? 'wow' : 'scared',
      walk: n === 'hill' || n === 'hill_b' ? t * 3 : 0, stepLen: 0.55, stride: n === 'hill' || n === 'hill_b' ? 1 : 0, talk: talkAt(t, 'noob') * 0.5});
    if (n === 'picked') extra.push(<WatcherHand key="ph" h={{t, base: [30, 160, -320], tip: [10, 40, -200], curl: 0.4 + 0.2 * Math.sin(k), scale: 1.4}} />);
    return <><DuskSky k={0.55} sunAz={0.05} /><TableEdge t={t} /><Plaza t={t} noSky fog={0.3} /><Done /></>; }
  // ---------------- night
  if (NIGHT.includes(n)) {
    const L = n === 'lift' ? sm((t - r('lift') - 0.6) / 2.2) * 14 : n === 'shoesin_b' ? 14 + (t - r('shoesin_b')) * 6 : n === 'final' ? 30 + (t - r('final')) * 5 : n === 'picked2' ? 42 + (t - r('picked2')) * 0.6 : 0;
    const tilt = n === 'lift' || n === 'shoesin_b' || n === 'final' || n === 'picked2' ? Math.sin(t * 1.7) * 0.06 : 0;
    if (n === 'grandpa' || n === 'grandpa_b') { P('grandpaw', [-2, 0, 15], 0.4, {expr: 'scared', talk: talkAt(t, 'grandpa'), nod: -0.1}); P('noobw', [-0.6, 0, 16.6], Math.PI + 0.7, {expr: 'worried'}); }
    if (n === 'ran') { const k = sm((t - r('ran')) / 2.8); P('noobw', [lerp(10, -4, k), 0, lerp(8, 21.5, k)], Math.atan2(-14, 13.5), {expr: 'scared', walk: (t - r('ran')) * 7, run: 1, stride: 1.5, stepLen: 0.7}); }
    if (n === 'shoesin') P('noobw', [DOOR[0] - 0.9, 0, DOOR[2]], Math.PI / 2, {expr: 'scared', nod: 0.6});
    if (n === 'lift' || n === 'shoesin_b' || n === 'final' || n === 'picked2') P('noobw', [HOUSE[0] + 3.9, L + 0.4, HOUSE[2] + 0.6], Math.PI / 2, {expr: n === 'picked2' ? 'scared' : 'wow', noShadow: true,
      hands: {l: {at: [0.55, 1.3, 0.1], palm: [1, 0, 0], fingers: [0, 1, 0]}, k: 1}});
    const handOn = n === 'lift' || n === 'shoesin_b' || n === 'final';
    const hy = n === 'lift' ? lerp(70, 26, sm((t - r('lift')) / 0.9)) + L : 26 + L;
    return <>
      <Plaza t={t} />
      <hemisphereLight args={['#6a7cff', '#140f22', 1.3]} />
      <pointLight position={[-2, 3.2, 18]} intensity={28} distance={12} decay={1.6} color="#ffcf8a" />
      <pointLight position={[HOUSE[0] + 8, L + 10, HOUSE[2] + 6]} intensity={160} distance={45} decay={1.3} color="#b8c4ff" />
      <NoobHouse p={HOUSE} ry={Math.PI / 2} lift={L} tilt={tilt} lit={n === 'grandpa' || n === 'grandpa_b' ? 0 : 1} />
      <Shoes p={[DOOR[0] + 0.5, 0, DOOR[2] + 1.1]} c="#2a2a30" />
      {handOn && <WatcherHand h={{t, base: [HOUSE[0] - 2, hy + 40, HOUSE[2] - 25], tip: [HOUSE[0], hy, HOUSE[2]], curl: 0.75, scale: 0.75}} />}
      {(n === 'final' || n === 'picked2') && <pointLight position={[HOUSE[0] + 6, L + 4, HOUSE[2] + 4]} intensity={40} distance={20} decay={1.5} color="#cfd8ff" />}
      <Done />
    </>;
  }
  // ---------------- day (next morning)
  if (DAY.includes(n)) {
    if (n.startsWith('moved') || n.startsWith('bathroom')) { P('blaze', [4.6, 0, 19], 0.6, {expr: n.startsWith('bathroom') ? 'angry' : 'wow', talk: talkAt(t, 'blaze'),
        hands: n.startsWith('bathroom') ? {r: {at: [-0.3, 1.6, 0.4], palm: [0, 0, 1], fingers: [0, 1, 0]}, l: {at: [0.3, 1.6, 0.4], palm: [0, 0, 1], fingers: [0, 1, 0]}, k: 1} : undefined});
      P('noobw', [1.5, 0, 22], 2.4, {expr: 'wow'}); }
    if (n === 'mayor2') P('mayor', [2, 0, 18], 0.2, {expr: 'grin', talk: talkAt(t, 'mayor'), wave: 1, waveT: t * 1.5});
    if (n.startsWith('gone') || n === 'square') { P('noobw', [DASHH[0] - 4.8, 0, DASHH[2] + 0.5], Math.PI / 2, {expr: 'scared'}); P('dash', [DASHH[0] - 5.5, 0, DASHH[2] + 3.5], Math.PI / 2, {expr: 'sad', noShadow: false}); }
    const blazeMoved = n.startsWith('moved') || n.startsWith('bathroom') || n === 'mayor2';
    return <>
      <Plaza t={t} day clockH={1.6} />
      <NoobHouse p={HOUSE} ry={Math.PI / 2} />
      {blazeMoved && <><Dirt p={[12, 0, 26]} w={7.6} d={6.6} /><NoobHouse p={[7, 0, 26]} ry={-Math.PI / 2 + 0.25} tilt={0.04} color="#e86a4a" /><Toilet p={[7.5, 0, 21.2]} /></>}
      {!n.startsWith('gone') && n !== 'square' && <NoobHouse p={DASHH} ry={-Math.PI / 2} color="#f2d24a" />}
      {(n.startsWith('gone') || n === 'square') && <Dirt p={DASHH} w={7.6} d={6.6} />}
      <Done />
    </>;
  }
  // ---------------- golden hour town (default)
  const nightK = GOLD.indexOf(n) / GOLD.length;
  if (n === 'hook' || n === 'hook_b' || n === 'rules' || n === 'curt' || n === 'wave' || n === 'wave_b') P('noobw', DOOR, 0.15, {expr: n === 'hook' ? 'worried' : n.startsWith('wave') ? 'scared' : 'worried', talk: talkAt(t, 'noob') * 0.5,
    hands: n === 'wave' ? {r: {at: [-0.25, lerp(1.1, 1.6, sm(Math.sin((t - r('wave')) * 2) * 0.5 + 0.5)), 0.25], palm: [0, 0, 1], fingers: [0, 1, 0]}, k: sm((t - r('wave')) / 0.6) * (1 - sm((t - r('wave') - 2.6) / 0.6))} : undefined});
  if (n === 'normal') { P('mayor', [3, 0, 17], 0.3, {expr: 'grin', walk: t * 2, stepLen: 0.5, stride: 1}); P('skye', [lerp(-8, 2, sm((t - r('normal')) / 1.5)), 0, 20], Math.PI / 2, {walk: t * 3, stepLen: 0.5, stride: 1});
    P('tank', [-3, 0, 9], -0.4, {expr: 'grin'}); P('noobw', DOOR, 0.15, {expr: 'worried'}); }
  if (n === 'biscuit') P('noobw', [DOOR[0] + 1.6, 0, DOOR[2] + 1.6], Math.PI, {expr: 'worried'});
  if (n === 'mayor1') P('mayor', [1.5, 0, 20], 0.05, {expr: 'grin', talk: talkAt(t, 'mayor'), wave: 1, waveT: t * 1.5});
  if (n === 'blazewave') P('blaze', [3, 0, 18], Math.PI, {expr: 'laugh', wave: 1, waveT: t * 1.8, nod: -0.4});
  if (n === 'guard' || n === 'nothing' || n === 'foot' || n === 'bus' || n === 'stomp') { P('noobw', [-6, 0, 9], 0.6, {expr: n === 'stomp' || n === 'bus' ? 'scared' : 'worried', nod: -0.35});
    P('blaze', [-7.5, 0, 10.2], 0.8, {expr: n === 'stomp' ? 'scared' : 'worried', nod: -0.35}); }
  if (n === 'shoes' || n === 'count') for (const [x, z, c] of [[DOOR[0] + 0.5, DOOR[2] + 1.1, '#c8231c'], [8, 30, '#2a5ad8'], [-14, 31, '#f2f2f2'], [16, 22, '#3aa05a'], [-18, 9, '#7a1a2a']] as [number, number, string][]) extra.push(<Shoes key={x} p={[x, 0, z]} c={c} />);
  if (n === 'count') extra.push(<WatcherHand key="ch" h={{t, base: [DOOR[0] - 6, 40, DOOR[2] - 30], tip: [DOOR[0] + 0.5, lerp(14, 6, sm((t - r('count')) / 0.8)), DOOR[2] + 1.1], curl: 0.15, scale: 0.55}} />);
  const sk = sm((t - r('stomp')) / 0.35), footY = n === 'stomp' ? lerp(70, 0, sk) : n === 'bus' ? 80 : 999;
  const guardBig = ['guard', 'nothing', 'foot', 'bus', 'stomp'].includes(n);
  return <>
    <DuskSky k={0.15 + nightK * 0.75} sunAz={0.15} />
    <Plaza t={t} noSky fog={0.35} />
    <NoobHouse p={HOUSE} ry={Math.PI / 2} lit={n === 'curt' ? 1 - sm((t - r('curt') - 0.4) / 0.4) : 1} />
    <NoobHouse p={DASHH} ry={-Math.PI / 2} color="#f2d24a" lit={0.6} />
    {(n === 'biscuit' || n === 'hook_b') && <Biscuit p={[DOOR[0] + 1.2, 0, DOOR[2] - 1]} ry={Math.PI} t={t} bark={n === 'biscuit' ? 1 : 0} />}
    {!guardBig && <Giants t={t} drift={drift} />}
    {guardBig && <><Giants t={t} drift={drift} only="house" /><group scale={2.6}><CrossingGuard t={t} p={[2, 0, -9]} ry={0.1} tilt={0.25} sil /></group><Crosswalk /></>}
    {(n === 'bus' || n === 'stomp') && <Bus p={[2, 0, 4]} squash={n === 'stomp' ? sk * 0.85 : 0} />}
    {(n === 'bus' || n === 'stomp') && <Foot p={[2, 0, 4]} y={footY} />}
    <Done />
  </>;
};
export const SetAfter: React.FC<P> = () => null;
export const END = END_REAL;
