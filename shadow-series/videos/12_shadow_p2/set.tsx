// 12 SHADOW PART 2 (2026-12-13): the night street. The shadow beast kneels in the road in front of Noob W;
// the power kids watch from the sidewalk; Grandpa walks up to the streetlight and casts NO shadow.
import React from 'react';
import {getInputProps} from 'remotion';
import * as THREE from 'three';
import type {Tod} from '../../engine/look/look';
import {useMats, type Mats} from '../../engine/kits/grocery/store';
import {Plaza, PLAZA} from '../../engine/kits/plaza/plaza';
import {Roblox, robloxPoint, sitHeight, type RobloxP} from '../../engine/chars/roblox';
import {RCar} from '../../engine/kits/suburb/suburb';
import {ShadowBeast, BeastShadowDecal} from '../../engine/kits/shadow/beast';
import {shotAt} from '../../engine/core/clock';
import type {Stage} from './stage';
import {TAKES} from './takes';
import {MOUTH} from './mouth';
import {SHOT_REAL as R, END_REAL} from './timeline';
import {VOICE_RANGES} from './speakers';

export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};   // sound is mixed outside Remotion
export const useSetData = () => useMats();
type P = {d: Mats; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};
const sm = (x: number) => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
const talkAt = (t: number, who: string) => {
  const rs = VOICE_RANGES[who] ?? []; if (!rs.some(([a, b]) => t >= a - 0.03 && t <= b + 0.03)) return 0;
  return (MOUTH[Math.round(t * 30)] ?? 0.5) * (0.75 + 0.25 * Math.sin(t * 31));
};

// layout (metres): the street runs along x; road z 8.3..16.7, near sidewalk z 4.25..8.3, lamps at x ±9 (z 7.3)
export const BEAST = {p: [-12, 0, 12.5] as [number, number, number], ry: Math.PI / 2, scale: 1.35};   // kneels facing +x
export const NOOB = [-1.2, 0, 12.5] as [number, number, number];
const GRANDPA_STOP = 9.6, GZ = 8.7;

/** subject point of every take (a soft key light follows it, 45 deg off the camera axis) */
const SUBJ: Record<string, THREE.Vector3> = Object.fromEntries(TAKES.map((tk) => { const m = /pos:([-\d.]+),([-\d.]+),([-\d.]+)/.exec(tk.keys[0].sub[0]);
  return [tk.name, m ? new THREE.Vector3(+m[1], +m[2], +m[3]) : new THREE.Vector3()]; }));
const FaceKey: React.FC<{n: string; cam: THREE.Vector3}> = ({n, cam}) => {
  const s = SUBJ[n]; if (!s || s.y > 3) return null;
  const d = new THREE.Vector3(cam.x - s.x, 0, cam.z - s.z); if (d.lengthSq() < 1e-6) d.set(0, 0, 1); d.normalize().applyAxisAngle(new THREE.Vector3(0, 1, 0), 0.8);
  return <pointLight position={[s.x + d.x * 1.1, s.y + 0.55, s.z + d.z * 1.1]} intensity={2.4} distance={3.2} decay={1.8} color="#ffe2c4" />;
};

const Flame: React.FC<{p: [number, number, number]; k: number; t: number}> = ({p, k, t}) => {
  if (k <= 0.01) return null; const fl = 1 + 0.15 * Math.sin(t * 40) + 0.1 * Math.sin(t * 23);
  return (<group position={p} scale={[k * 0.12, k * 0.2 * fl, k * 0.12]}>
    <mesh position={[0, 0.5, 0]}><sphereGeometry args={[0.6, 14, 10]} /><meshBasicMaterial color={new THREE.Color('#ff9a2a').multiplyScalar(3)} toneMapped={false} /></mesh>
    <mesh position={[0, 0.55, 0]} scale={[0.5, 0.7, 0.5]}><sphereGeometry args={[0.6, 12, 8]} /><meshBasicMaterial color={new THREE.Color('#fff1a8').multiplyScalar(3)} toneMapped={false} /></mesh>
    <pointLight position={[0, 0.6, 0]} intensity={4 * k} distance={2.5} decay={1.6} color="#ffab4a" />
  </group>);
};

const FLASH = ['shadowless', 'showed', 'attacked', 'fire', 'push', 'eyesopen'];   // last night (flashback)
const BEAST_CHEST: [number, number, number] = [-8.5, 9.5, 12.5];
/** fireballs from Sam's hands to the beast chest; each bursts into sparks when it hits */
const Fire: React.FC<{from: [number, number, number]; t: number; t0: number}> = ({from, t, t0}) => {
  const out: React.ReactNode[] = []; const hot = new THREE.Color('#ff8a1e').multiplyScalar(3), spark = new THREE.Color('#ffd27a').multiplyScalar(3);
  for (let i = 0; i < 6; i++) { const ti = t - t0 - 0.15 - i * 0.32; if (ti < 0) continue; const fl = 0.55, k = ti / fl;
    if (k < 1) { const p = from.map((v, j) => v + (BEAST_CHEST[j] - v) * k + (j === 1 ? Math.sin(k * Math.PI) * 1.5 : 0)) as [number, number, number];
      out.push(<mesh key={'fb' + i} position={p}><sphereGeometry args={[0.32, 12, 8]} /><meshBasicMaterial color={hot} toneMapped={false} /></mesh>);
      out.push(<pointLight key={'fl' + i} position={p} intensity={8} distance={6} decay={1.6} color="#ff9a3a" />); }
    else if (k < 2.2) { const q = k - 1; for (let j = 0; j < 14; j++) { const a = j * 2.4, e = (j % 5) / 5 - 0.3;
        const p: [number, number, number] = [BEAST_CHEST[0] + 1.2 + Math.cos(a) * q * 2.4, BEAST_CHEST[1] + e * 3 + q * 1.2 - q * q * 1.4, BEAST_CHEST[2] + Math.sin(a) * q * 2.4];
        out.push(<mesh key={'sp' + i + '_' + j} position={p}><sphereGeometry args={[0.07 * (1.2 - q * 0.5), 6, 4]} /><meshBasicMaterial color={spark} toneMapped={false} /></mesh>); }
      if (q < 0.3) out.push(<pointLight key={'bl' + i} position={[BEAST_CHEST[0] + 1.3, BEAST_CHEST[1], BEAST_CHEST[2]]} intensity={14} distance={8} decay={1.6} color="#ffb04a" />); } }
  return <>{out}</>;
};

export const SetBefore: React.FC<P> = ({f, cam}) => {
  const sh = shotAt(f), t = f / 30, n = sh.name, flash = FLASH.includes(n);
  const late = t >= R.grandpa;
  const people: RobloxP[] = [];
  // ---- Noob W
  const turn = sm((t - (R.grandpa + 0.6)) / 0.6);
  const noobExpr = n === 'hook' || n === 'town' ? 'wow' : n === 'mine' || n === 'candle' ? 'grin' : n === 'shadowless' ? 'sad' : flash ? 'scared'
    : n === 'nosleep' || n === 'asked' || n === 'whyme' ? 'worried' : late && t > R.saw ? 'scared' : 'worried';
  if (n === 'shadowless') people.push({who: 'noobw', p: [5, 0, 10.5], ry: -0.3, t, expr: 'sad', nod: 0.25, talk: talkAt(t, 'noob')});
  else if (flash) people.push({who: 'noobw', p: [8, 0, 6.4], ry: -Math.PI / 2 - 0.3, t, expr: 'scared', nod: -0.3});
  else if (n === 'nosleep') people.push({who: 'noobw', p: [12, 0.48 + 0.07 - sitHeight('noobw'), 6.25 - 0.05], ry: Math.PI, sit: 1, sitFix: true, t, expr: 'worried', nod: 0.35, talk: talkAt(t, 'noob')});
  else people.push({who: 'noobw', p: NOOB, ry: -Math.PI / 2 + turn * Math.PI, t, expr: noobExpr as RobloxP['expr'], nod: late ? 0 : -0.35, talk: talkAt(t, 'noob')});
  // ---- the power kids
  let sam: RobloxP | null = null;
  if (n === 'shadowless') {   // they laugh at him
    people.push({who: 'sam', p: [6.6, 0, 9.6], ry: -2.2, t, expr: 'laugh', lean: 0.1, wave: 0.6, waveT: t * 2});
    people.push({who: 'maya', p: [4.0, 0, 8.9], ry: 2.6, t, expr: 'laugh'}); people.push({who: 'nina', p: [6.0, 0, 11.9], ry: -0.9 - Math.PI / 2, t, expr: 'grin'});
  } else if (n === 'attacked' || n === 'fire' || n === 'push') {   // the heroes charge the beast
    const k = n === 'attacked' ? (t - R.attacked) : 3;
    const run = (who: RobloxP['who'], x0: number, z: number, v: number) => { const x = Math.max(x0 - 6.5, x0 - v * k); people.push({who, p: [x, 0.1, z], ry: -Math.PI / 2, t, walk: (x0 - x) / 1.1, stepLen: 1.1, run: x > x0 - 6.49 ? 1 : 0, stride: x > x0 - 6.49 ? 1.4 : 0, expr: 'angry'}); };
    if (n === 'attacked') { run('sam', 4.5, 15, 4.6); run('nina', 6, 10.5, 5.4); run('dad', 5, 13, 4.2); run('maya', 7, 17, 4); }
    if (n === 'fire') { sam = {who: 'sam', p: [-1.2, 0, 15.2], ry: -Math.PI / 2 - 0.25, t, expr: 'angry', lean: 0.12,
        hands: {r: {at: [-0.2, 1.15, 0.6], palm: [0, 0, 1], fingers: [0, 1, 0.2]}, l: {at: [0.2, 1.15, 0.6], palm: [0, 0, 1], fingers: [0, 1, 0.2]}, k: 1}}; people.push(sam);
      people.push({who: 'maya', p: [1.5, 0, 17], ry: -Math.PI / 2, t, expr: 'wow'}); }
    if (n === 'push') {   // v2 (user: more violent): charge -> SLAM into the hand -> strain -> the hand flicks -> flung back across the cobbles
      const tp = t - R.push, run = sm(tp / 0.6), fly = sm((tp - 1.15) / 0.5), hop = Math.sin(Math.min(1, Math.max(0, (tp - 1.15) / 0.5)) * Math.PI) * 0.5;
      const x = 2.2 - 4.5 * run + 5.6 * fly, running = tp < 0.6;
      people.push({who: 'dad', p: [x, 0.1 + hop, 8.1], ry: -Math.PI / 2 + fly * 0.5, t, walk: (2.2 - x) / 1.1, stepLen: 1.1, run: running ? 1 : 0, stride: running ? 1.4 : 0,
        expr: tp < 1.1 ? 'angry' : 'scared', lean: running ? 0.2 : fly > 0 ? -0.4 : 0.45,
        hands: tp < 0.5 ? undefined : {r: {at: [-0.25, 1.25, 0.6], palm: [0, 0, 1], fingers: [0, 1, 0]}, l: {at: [0.25, 1.25, 0.6], palm: [0, 0, 1], fingers: [0, 1, 0]}, k: 1 - fly}});
      PUSH.dust = tp; }
  } else if (n === 'eyesopen') {   // they run away
    const k = Math.max(0, t - R.eyesopen - 1.3), go = k > 0;
    const flee = (who: RobloxP['who'], x0: number, z: number) => { const x = x0 + 5.5 * k; people.push({who, p: [x, 0.1, z], ry: go ? Math.PI / 2 : -Math.PI / 2, t, walk: (x - x0) / 1.1, stepLen: 1.1, run: go ? 1 : 0, stride: go ? 1.4 : 0, expr: 'scared'}); };
    flee('sam', -1.2, 15.2); flee('dad', -0.4, 8.4); flee('nina', 0.5, 10.5); flee('maya', 1.5, 17);
  } else if (n === 'car') {
    people.push({who: 'dad', p: [15, 0, 20], ry: -0.4, t, expr: 'grin', hands: {r: {at: [-0.3, 2.0, 0.1], palm: [0, 1, 0], fingers: [0, 0, 1]}, l: {at: [0.3, 2.0, 0.1], palm: [0, 1, 0], fingers: [0, 0, 1]}, k: 1 - sm((t - R.car - 1.0) / 0.2)}});
  } else if (!flash) {   // present day: they watch from the sidewalk, scared
    const flameOn = n === 'candle' ? 1 - sm((t - (R.candle + 1.6)) / 0.35) : 0;
    sam = {who: 'sam', p: [3.2, 0, 6.6], ry: -Math.PI / 2 - 0.35, t, expr: n === 'candle' && flameOn < 0.5 ? 'scared' : 'worried', nod: -0.3, lean: -0.05,
      hands: n === 'candle' ? {r: {at: [-0.22, 1.0, 0.38], palm: [0, 1, 0], fingers: [0, 0.2, 1]}, k: 1} : undefined};
    people.push(sam);
    people.push({who: 'maya', p: [4.6, 0, 7.4], ry: -Math.PI / 2 - 0.2, t, expr: 'scared', nod: -0.35});
    people.push({who: 'nina', p: [5.6, 0, 6.2], ry: -Math.PI / 2 - 0.5, t, expr: 'scared', nod: -0.3});
    if (n === 'candle') { const h = robloxPoint(sam, 'handR'); EXTRA.flame = [h[0], h[1] + 0.06, h[2], flameOn]; }
  }
  // ---- Grandpa (ollie) walks up to the lamp and stops; he casts no shadow
  if (late) { const tg = t - R.grandpa, x = Math.max(GRANDPA_STOP, 15.5 - 1.1 * tg), walking = x > GRANDPA_STOP + 0.01;
    people.push({who: 'ollie', p: [x, 0, GZ], ry: -Math.PI / 2, t, walk: (15.5 - x) / 0.45, stepLen: 0.45, stride: walking ? 1 : 0, expr: n === 'hisg' ? 'scared' : t > R.told ? 'sad' : 'worried', nod: n === 'hisg' ? -0.4 : 0, noShadow: true, talk: talkAt(t, 'grandpa')}); }
  // ---- the beast
  const rise = n === 'shadowless' ? 0 : n === 'showed' ? sm((t - R.showed - 0.2) / (R.attacked - R.showed - 0.4)) : 1;
  const eyes = ['showed', 'attacked', 'fire', 'push'].includes(n) ? 0 : n === 'eyesopen' ? sm((t - R.eyesopen - 0.7) / 0.4) : 1;
  const look = ['his', 'hisg', 'hisend'].includes(n) ? sm((t - R.his - 0.6) / 1.4) * 0.3 : late ? 0.18 * sm((t - R.found) / 1.5) : 0;
  const carK = n === 'car' ? Math.max(0, t - R.car - 1.0) : -1;
  const flame = n === 'candle' ? EXTRA.flame : null;
  return (<>
    <Plaza t={t} />
    {rise > 0.001 && <ShadowBeast b={{p: BEAST.p, ry: BEAST.ry, t, rise, bow: 0.85, scale: BEAST.scale, eyes, headTurn: look}} />}
    {!flash && n !== 'nosleep' && <BeastShadowDecal p={NOOB} dir={Math.PI / 2} len={9} eyes={1} />}
    {n === 'nosleep' && <BeastShadowDecal p={[12, 0, 6.0]} dir={Math.PI} len={4.5} eyes={1} />}
    {n === 'shadowless' && <mesh position={[5, 0.02, 10.75]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[0.18, 16]} /><meshBasicMaterial color="#05040a" transparent opacity={0.85} /></mesh>}
    {people.map((c, i) => <Roblox key={'p' + i + c.who} c={OUTLINE > 0 ? {...c, outline: OUTLINE} : c} />)}
    {n === 'fire' && sam && <Fire from={[robloxPoint(sam, 'handR')[0], robloxPoint(sam, 'handR')[1], robloxPoint(sam, 'handR')[2]]} t={t} t0={R.fire} />}
    {n === 'push' && [0.6, 1.2].map((t0, i) => { const k = PUSH.dust - t0; if (k < 0 || k > 0.9) return null;
      return Array.from({length: 10}, (_, j) => { const a = j * 0.63; return <mesh key={'d' + i + j} position={[-2.4 + i * 1.5 + Math.cos(a) * k * 1.4, 0.3 + k * 0.6 + (j % 3) * 0.15, 8.1 + Math.sin(a) * k * 1.4]}><sphereGeometry args={[0.18 + k * 0.35, 8, 6]} /><meshBasicMaterial color="#9a8f86" transparent opacity={0.55 * (1 - k / 0.9)} depthWrite={false} /></mesh>; }); })}
    {flame && <Flame p={[flame[0], flame[1], flame[2]]} k={flame[3]} t={t} />}
    {carK >= 0 && <group position={[15 - 9 * carK, 2.2 + 9 * carK - 9.8 * carK * carK * 0.9, 20 - 2 * carK]} rotation={[carK * 2.5, 0.4, carK * 1.6]}><RCar p={[0, 0, 0]} ry={0} col="#c83a32" /></group>}
    {n === 'car' && carK < 0 && <group position={[15, 2.2, 20]} rotation={[0, 0.4, 0]}><RCar p={[0, 0, 0]} ry={0} col="#c83a32" /></group>}
    {PLAZA.lamps.map(([x, z]) => <pointLight key={x + '_' + z} position={[x, 4.1, z]} intensity={26} distance={16} decay={1.6} color={'#ffcf88'} />)}
    <pointLight position={[-26, 18, 20]} intensity={300} distance={70} decay={1.4} color="#7f9cff" />
    <FaceKey n={n} cam={cam} />
  </>);
};
const PUSH = {dust: -1};
const OUTLINE = (() => { try { return +((getInputProps() as any)?.outline ?? 0); } catch { return 0; } })();
const EXTRA: {flame: [number, number, number, number] | null} = {flame: null};
export const SetAfter: React.FC<P> = () => null;
export const END = END_REAL;
