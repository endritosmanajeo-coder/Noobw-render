// 18 THE TOY BOX (2026-12-13): "I got picked up by a giant kid... now I live in his toy box." Sequel to The Tall Ones.
// A giant bedroom at night (Kenney CC0 furniture at ~30x), our kids toy-sized, the toy box, the race car, the bed, the tiny door,
// Grandpa's note, the crayon trail, the cat's eyes, and the reveal: the whole room sits inside an even bigger toy box.
import React from 'react';
import * as THREE from 'three';
import type {Tod} from '../../engine/look/look';
import {useMats, type Mats} from '../../engine/kits/grocery/store';
import {Roblox, type RobloxP, type RWho} from '../../engine/chars/roblox';
import {WatcherHand} from '../../engine/kits/watcher/watcher';
import {GiantRoom, RProps, Crayon, Brick, ToyCar, GiantCat, GiantEye} from '../../engine/kits/room/room';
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
const OL = 0.016; const r = (n: string) => (R as any)[n] as number;

// world (1 unit = 1 m, our kids are toys ~2 m tall; the room is ~30x real size)
export const BOX: [number, number, number] = [-30, 0, 0];            // toy box: ~21 x 16 x 12 m
export const NOOB_IN: [number, number, number] = [-31, 0.4, 1.5];
const DASH_IN: [number, number, number] = [-26.8, 0.4, 2.6];
const CAR_C: [number, number, number] = [10, 0, 20];
export const DOOR: [number, number, number] = [24, 0, -58.5];
const NOTE: [number, number, number] = [22.5, 0.05, -54];
const ROOM2: [number, number, number] = [1200, 0, 0];
const SKIN = '#e8b48c';

const Note: React.FC<{p: [number, number, number]; ry?: number}> = ({p, ry = 0.3}) => {
  const tx = React.useMemo(() => { const c = document.createElement('canvas'); c.width = 512; c.height = 384; const g = c.getContext('2d')!; g.fillStyle = '#f4ecd4'; g.fillRect(0, 0, 512, 384);
    g.strokeStyle = 'rgba(80,110,180,0.35)'; for (let i = 1; i < 9; i++) { g.beginPath(); g.moveTo(0, i * 42); g.lineTo(512, i * 42); g.stroke(); }
    g.fillStyle = '#2a2a3a'; g.font = 'italic 40px Georgia, serif'; g.fillText('If you\'re reading this...', 30, 70); g.fillText('I escaped once.', 30, 140); g.fillText('Follow the crayons.', 30, 210);
    g.font = 'italic bold 44px Georgia, serif'; g.fillText('— Grandpa W', 220, 320); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }, []);
  return <mesh position={p} rotation={[-Math.PI / 2, 0, ry]} receiveShadow><planeGeometry args={[2.4, 1.8]} /><meshStandardMaterial map={tx} roughness={0.9} /></mesh>;
};
/** glitter: little coloured flecks stuck all over Blaze */
const Glitter: React.FC<{p: [number, number, number]; t: number}> = ({p, t}) => {
  const pts = React.useMemo(() => { let s = 7; const rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
    return Array.from({length: 90}, () => ({x: (rnd() - 0.5) * 1.2, y: rnd() * 2.3, z: (rnd() - 0.3) * 0.8, c: ['#ff4ad8', '#ffd23a', '#4ad8ff', '#a0ff4a', '#ffffff'][Math.floor(rnd() * 5)], ph: rnd() * 6})); }, []);
  return <>{pts.map((q, i) => <mesh key={i} position={[p[0] + q.x, p[1] + q.y, p[2] + q.z]} rotation={[q.ph, q.ph * 2, 0]}><planeGeometry args={[0.07, 0.07]} />
    <meshBasicMaterial color={q.c} toneMapped={false} side={THREE.DoubleSide} transparent opacity={0.6 + 0.4 * Math.sin(t * 9 + q.ph)} /></mesh>)}</>;
};
const BoxLabel: React.FC<{p: [number, number, number]; s: number; ry?: number}> = ({p, s, ry = 0}) => {
  const tx = React.useMemo(() => { const c = document.createElement('canvas'); c.width = 512; c.height = 256; const g = c.getContext('2d')!; g.clearRect(0, 0, 512, 256);
    g.fillStyle = '#c8231c'; g.font = 'bold 170px Arial Black, Arial'; g.textAlign = 'center'; g.fillText('TOYS', 256, 190); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }, []);
  return <mesh position={p} rotation={[0, ry, 0]}><planeGeometry args={[2 * s, s]} /><meshStandardMaterial map={tx} transparent roughness={0.9} /></mesh>;
};
/** inside a cardboard box: a wall of corrugated card with giant letters printed backwards (we are INSIDE the TOYS box) */
const InsideToys: React.FC = () => {
  const tx = React.useMemo(() => { const c = document.createElement('canvas'); c.width = 1024; c.height = 768; const g = c.getContext('2d')!; g.fillStyle = '#c8955e'; g.fillRect(0, 0, 1024, 768);
    for (let x = 0; x < 1024; x += 14) { g.fillStyle = 'rgba(90,55,20,0.12)'; g.fillRect(x, 0, 5, 768); }
    g.save(); g.translate(1024, 0); g.scale(-1, 1); g.fillStyle = 'rgba(150,30,25,0.75)'; g.font = 'bold 330px Arial Black, Arial'; g.textAlign = 'center'; g.fillText('TOYS', 512, 470); g.restore();
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }, []);
  return <mesh position={[900, 45, -20]}><planeGeometry args={[160, 120]} /><meshBasicMaterial map={tx} fog={false} color="#d8c8b8" /></mesh>;
};
const ROOMPROPS = [{n: 'bedSingle', p: [24, 0, -28]}, {n: 'cardboardBoxOpen', p: BOX}, {n: 'bear', p: [60, 0, -40], ry: -0.6}, {n: 'rugRound', p: [10, 0, 20], s: 6},
  {n: 'lampRoundTable', p: [55, 0, 10]}, {n: 'bookcaseOpen', p: [-60, 0, -50]}, {n: 'pillow', p: [-5, 0, -10], ry: 0.4}] as any;
const CRAYONS: [[number, number, number], number, string][] = [[[-18, 0, -4], 0.5, '#2a6ad8'], [[-6, 0, -12], -0.6, '#e8323a'], [[6, 0, -22], 0.3, '#3aa05a'], [[14, 0, -34], -0.4, '#f2c21c'], [[19, 0, -46], 0.7, '#a04ad8']];

export const SetBefore: React.FC<P> = ({f}) => {
  const sh = shotAt(f), t = f / 30, n = sh.name;
  const people: RobloxP[] = []; const extra: React.ReactNode[] = [];
  const P = (who: RWho, p: [number, number, number], ry: number, o: Partial<RobloxP> = {}) => people.push({who, p, ry, t, outline: OL, expr: 'smile', ...o});
  const Done = () => <>{people.map((c, i) => <Roblox key={n + i + c.who} c={c} />)}{extra}</>;
  const inBox = ['hook', 'hook_b', 'box1', 'dash', 'dash_b', 'bro', 'bro_b', 'everykid', 'everykid_b', 'plays', 'plays_b', 'rule1', 'rule1_b', 'rule2', 'rule2_b', 'show', 'showtell', 'glitter'].includes(n);
  const frozen = n === 'plays' || n === 'plays_b' || n === 'rule1' || n === 'rule1_b';

  // ---------------- the reveal: through the door, an even bigger room, itself inside a giant TOYS box
  if (n === 'made' || n === 'bigger' || n === 'bigger_b') {
    if (n === 'made') { const k = sm((t - r('made')) / 1.6);
      for (const [who, dx] of [['noobw', 0], ['dash', 1.4], ['tank', -1.5], ['blaze', 2.6]] as [RWho, number][]) P(who, [DOOR[0] + dx * 0.6, 0, lerp(-50, -57.4, k) + Math.abs(dx) * 0.3], Math.PI, {expr: 'scared', walk: t * 5, run: 1, stride: 1.4, stepLen: 0.6});
      return <><GiantRoom t={t} /><RProps items={ROOMPROPS} /><pointLight position={[DOOR[0], 2, DOOR[2] - 1]} intensity={60} distance={14} decay={1.5} color="#ffd89a" /><Done /></>; }
    for (const [who, dx] of [['noobw', 0], ['dash', 1.6], ['tank', -1.7], ['blaze', 3.1]] as [RWho, number][]) P(who, [900 + dx, 0, 4 + Math.abs(dx) * 0.4], Math.PI, {expr: 'wow', nod: -0.4});
    return <>
      <mesh position={[900, 0, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[400, 400]} /><meshStandardMaterial color="#b88a58" roughness={0.95} fog={false} /></mesh>
      <InsideToys />
      <pointLight position={[900, 30, 40]} intensity={500} distance={140} decay={1.2} color="#ffe2b0" />
      <hemisphereLight args={['#e8d8c0', '#5a4030', 0.8]} />
      <Done />
    </>;
  }

  // ---------------- the bedroom
  const H = n.startsWith('show') ? 1 : n === 'plays' || n === 'plays_b' ? 1 : 0;
  if (inBox) {
    const lifted = n === 'showtell' || (n === 'show' && t > r('show') + 0.9);
    P('noobw', NOOB_IN, n === 'bro_b' || n === 'rule2' || n === 'rule2_b' ? 0.3 : 0.15, {expr: frozen ? 'scared' : n === 'hook' ? 'scared' : n === 'bro_b' ? 'neutral' : n === 'glitter' ? 'neutral' : 'worried', talk: talkAt(t, 'noob') * 0.5,
      nod: n === 'hook' ? -0.45 : frozen ? 0 : 0});
    P('dash', DASH_IN, -0.7, {expr: n === 'bro' || n === 'dash_b' ? 'neutral' : frozen ? 'scared' : 'neutral', talk: talkAt(t, 'dash')});
    P('skye', [-34.5, 0.4, 3.5], 0.5, {expr: frozen ? 'scared' : 'sad'});
    P('tank', [-25.5, 0.4, -2.2], -0.4, {expr: frozen ? 'scared' : 'worried'});
    if (!lifted) P('blaze', [-34, 0.4, -1.5], 0.6, {expr: n === 'glitter' ? 'neutral' : frozen ? 'scared' : 'worried'});
    if (n === 'glitter') extra.push(<Glitter key="gl" p={[-34, 0.4, -1.5]} t={t} />);
    if (lifted) { const ly = n === 'showtell' ? 26 + Math.sin(t * 2) * 0.6 : lerp(0.4, 26, sm((t - r('show') - 0.9) / 1.0));
      P('blaze', [-33, ly, -1.5], 0.6, {expr: 'scared', hands: {r: {at: [-0.4, 1.7, 0.1], palm: [0, 0, 1], fingers: [0, 1, 0]}, l: {at: [0.4, 1.7, 0.1], palm: [0, 0, 1], fingers: [0, 1, 0]}, k: 1}}); }
    const hy = n === 'plays' ? lerp(40, 14, sm((t - r('plays')) / 1.4)) : n === 'plays_b' ? 14 : n === 'show' ? (t < r('show') + 0.9 ? lerp(40, 3, sm((t - r('show')) / 0.9)) : lerp(3, 28, sm((t - r('show') - 0.9) / 1.0))) : 28;
    if (H || n === 'showtell') extra.push(<WatcherHand key="kh" h={{t, base: [-60, hy + 30, -40], tip: [-33, hy, -1.5], curl: n === 'showtell' || (n === 'show' && t > r('show') + 0.9) ? 0.9 : 0.35, scale: 0.42, skin: SKIN}} />);
    if (n === 'hook' || n === 'hook_b' || n === 'box1') extra.push(<GiantEye key="eye" p={[-30, 17.5, -6.5]} look={[Math.sin(t * 1.3) * 0.6, -0.7]} open={1} t={t} />);
  }
  // Tank's ride: round and round the rug at speed
  const race = n === 'tank' || n === 'race' || n === 'fine' || n === 'fine_b';
  const ca = (t - r('tank')) * 2.6, carP: [number, number, number] = [CAR_C[0] + Math.cos(ca) * 5, 0, CAR_C[2] + Math.sin(ca) * 5], carRy = -ca;
  if (race) { P('tank', [carP[0], 1.15, carP[2]], carRy, {expr: 'scared', nod: n === 'fine' || n === 'fine_b' ? Math.sin(t * 7) * 0.4 : -0.1, talk: talkAt(t, 'tank'), noShadow: true});
    extra.push(<WatcherHand key="ch" h={{t, base: [carP[0] - 25, 40, carP[2] - 30], tip: [carP[0], 4, carP[2]], curl: 0.8, scale: 0.42, skin: SKIN}} />); }
  // the night run: under the bed, the door, the note, the crayon trail, the cat
  const under = ['door', 'door_b', 'doorfound', 'note', 'note_b', 'grandpa', 'grandpa_b', 'toytoo'].includes(n);
  if (under) { const k = n === 'door' ? sm((t - r('door')) / 2) : 1;
    P('noobw', n === 'door' || n === 'door_b' ? [lerp(30, 24, k), 0, lerp(-36, -50, k)] : [23.2, 0, -52.6], Math.PI + (n === 'note' || n.startsWith('grandpa') || n === 'toytoo' ? 0.9 : 0.2),
      {expr: n === 'toytoo' ? 'wow' : 'worried', walk: n === 'door' || n === 'door_b' ? t * 3 : 0, stepLen: 0.5, stride: n === 'door' || n === 'door_b' ? 1 : 0, nod: n === 'note' || n === 'note_b' || n === 'grandpa' ? 0.5 : 0,
        hands: n === 'grandpa' || n === 'grandpa_b' || n === 'note_b' ? {r: {at: [-0.15, 1.05, 0.45], palm: [0, 1, 0], fingers: [0, 0, 1]}, l: {at: [0.15, 1.05, 0.45], palm: [0, 1, 0], fingers: [0, 0, 1]}, k: 1} : undefined});
    extra.push(<pointLight key="ul" position={[24, 2.5, -50]} intensity={14} distance={12} decay={1.6} color="#ffd89a" />); }
  const running = ['ran', 'floor', 'floor_b', 'eyes', 'eyes_b', 'cat', 'run', 'run_b'].includes(n);
  if (running) { const k = Math.min(1, (t - r('ran')) / (r('made') - r('ran'))), stop = n === 'eyes_b' || n === 'cat';
    const base: [number, number] = [lerp(-24, 22, k), lerp(6, -50, k)];
    for (const [who, dx, dz] of [['noobw', 0, 0], ['dash', 1.6, 1.2], ['tank', -1.6, 1.4], ['blaze', 0.4, 2.6]] as [RWho, number, number][])
      P(who, [base[0] + dx, 0, base[1] + dz], Math.atan2(46, -56), {expr: n === 'eyes' || n === 'eyes_b' || n === 'cat' ? 'scared' : 'worried', walk: stop ? 0 : t * 7, run: stop ? 0 : 1, stride: stop ? 0 : 1.5, stepLen: 0.7, talk: who === 'dash' ? talkAt(t, 'dash') : 0}); }
  const catOpen = n === 'eyes' ? sm((t - r('eyes') - 0.6) / 0.5) : ['eyes_b', 'cat', 'run', 'run_b'].includes(n) ? 1 : 0;
  return <>
    <GiantRoom t={t} />
    <RProps items={ROOMPROPS} />
    <Note p={NOTE} />
    {CRAYONS.map(([p, ry, c], i) => <Crayon key={i} p={p} ry={ry} color={c} />)}
    <Brick p={[-8, 0, 18]} ry={0.3} color="#f2c21c" /><Brick p={[-4, 0, 14]} ry={-0.5} color="#3aa05a" w={2} />
    <ToyCar p={race ? carP : [0, 0, 10]} ry={race ? carRy : 0.6} t={t} spin={n === 'fine_b' ? (t - r('fine_b')) * 9 : 0} />
    <GiantCat p={[-8, 7, -36]} ry={0.5} open={catOpen} t={t} s={0.55} />
    {catOpen > 0.1 && <><pointLight position={[-24, 20, -22]} intensity={120} distance={40} decay={1.4} color="#9fb0ff" /><pointLight position={[8, 12, -40]} intensity={70} distance={30} decay={1.4} color="#c8ff8a" /></>}
    <Done />
  </>;
};
export const SetAfter: React.FC<P> = () => null;
export const END = END_REAL;
