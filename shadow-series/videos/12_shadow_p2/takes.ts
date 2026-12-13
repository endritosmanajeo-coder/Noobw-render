// 12 SHADOW PART 2: SensBlox-style camera: most shots travel (drone glides, arcs, slow push-ins); hard cuts on the phrases.
// Beast kneels at (-9,0,12.5) facing +x, head ~(-6,11,12.5). Noob W at (-1.2,0,12.5). Kids on the sidewalk x 3..6, z 6..7.5. Grandpa stops at (9.6,0,8.7).
import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R, END_REAL} from './timeline';
export const PROPS: Props = {};
const ORDER = Object.entries(R).sort((a, b) => a[1] - b[1]).map((e) => e[0]);
const d = (a: string) => { const i = ORDER.indexOf(a), nx = ORDER[i + 1]; return Math.max(0.6, (nx ? (R as any)[nx] : END_REAL) - (R as any)[a]); };
const T = (name: string, why: string, ...keys: ReturnType<typeof K>[]): Take => ({name, why, keys});
const mv = (name: string, why: string, k0: [string, string, number, number, number], k1: [string, string, number, number, number], move = 'arc', fov = 50): Take =>
  T(name, why, K((R as any)[name], [k0[0]], k0[1] as any, k0[2], k0[3], fov, {}), K((R as any)[name] + 0.05, [k1[0]], k1[1] as any, k1[2], k1[3], fov, {move: move as any, dur: d(name)}));
const st = (name: string, why: string, k: [string, string, number, number, number], push = 1.08, fov = 44): Take => T(name, why, K((R as any)[name], [k[0]], k[1] as any, k[2], k[3], fov, {push}));
export const TAKES: Take[] = [
  T('hook', 'HOOK: the giant crouches over tiny Noob W, low behind the boy, rising drone',
    K(R.hook, ['pos:-5,6.5,12.5,4.2'], 'WS', 78, -14, 64, {}), K(R.hook + 0.05, ['pos:-6,8,12.5,4.0'], 'WS', 105, -6, 64, {move: 'arc', dur: d('hook')})),
  mv('town', 'the rule: low wide glide across the square, the beast against the clock tower', ['pos:-8,7,12.5,8.5', 'WS', 60, 18], ['pos:-8,7,12.5,8', 'WS', 100, 22]),
  mv('powers', 'the power kids, tracking past them', ['pos:4.4,1.0,6.8,1.8', 'MS', -70, 6], ['pos:4.6,1.0,6.8,1.6', 'MS', -115, 4], 'dolly', 46),
  mv('car', 'giant shadow: the big kid throws a car across the square', ['pos:13,3.0,20,3.4', 'WS', -160, 6], ['pos:11,4.0,19.5,4.0', 'WS', -130, 10], 'arc', 54),
  mv('mine', 'my shadow on the cobbles: the beast shape with gold eyes', ['pos:1.5,0.5,12.5,3.2', 'WS', 15, 38], ['pos:2.5,0.4,12.5,3.6', 'WS', 55, 62]),
  st('shadowless', 'they laughed: Shadowless (his tiny dot of a shadow)', ['pos:5.2,0.9,10.4,1.5', 'MS', 20, 14], 1.08, 48),
  mv('showed', 'last night: the beast rises out of the ground, low wide', ['pos:-11,5,12.5,6.5', 'WS', 100, -8], ['pos:-11,8,12.5,7.0', 'WS', 118, 0], 'arc', 56),
  mv('attacked', 'the heroes charge: tracking behind them', ['pos:1.5,1.2,13,2.6', 'FS', 95, 8], ['pos:-1.5,1.4,13,2.8', 'FS', 80, 6], 'dolly', 52),
  mv('fire', 'fire bounces off it: side view, fireballs and sparks', ['pos:-4.5,5,14,5.5', 'WS', 150, 6], ['pos:-4.5,5,14,5.2', 'WS', 128, 4], 'arc', 54),
  st('push', 'the giant kid pushes its hand and slides back', ['pos:-1.9,1.3,8.1,2.3', 'MS', 182, 6], 1.03, 52),
  mv('eyesopen', 'its eyes open; everyone runs', ['pos:-6,10,12.5,5', 'WS', 88, -14], ['pos:-6.5,11,12.5,4.2', 'WS', 96, -10], 'dolly', 56),
  st('candle', 'the dragon kid tries a flame near me: it goes out (funny)', ['pos:3.2,1.05,6.6,0.55', 'MS', -105, 6], 1.1),
  st('nosleep', 'could not sleep: alone on the bench, his shadow eyes glow on the ground', ['pos:12,0.7,5.8,1.2', 'MS', 165, 22], 1.06, 46),
  mv('asked', 'that night I asked it: orbit from below', ['pos:-3.5,4.5,12.5,3.4', 'WS', 60, -20], ['pos:-3.5,4.5,12.5,3.2', 'WS', 140, -16]),
  st('whyme', 'Why me?: his small face, the giant behind', ['pos:-1.2,1.2,12.5,0.34', 'CU', -75, 6], 1.08, 42),
  mv('blood', 'the beast answers: low on its face, eyes burning, slow push', ['pos:-6.6,14.2,12.5,3.4', 'CU', 88, -22], ['pos:-6.6,14.2,12.5,2.9', 'CU', 96, -18], 'dolly', 46),
  st('whose', 'His? Whose?: Noob W, quick', ['pos:-1.2,1.15,12.5,0.5', 'MS', -45, 8], 1.06),
  mv('locked', 'locked me in the dark: the face from the side, slow', ['pos:-6.6,14.2,12.5,3.2', 'CU', 55, -12], ['pos:-6.6,14.2,12.5,2.8', 'CU', 72, -14], 'arc', 46),
  mv('grandpa', 'Grandpa walks into the square: tracking with him', ['pos:15.2,1.1,8.7,1.0', 'MS', -70, 6], ['pos:11.7,1.1,8.7,1.0', 'MS', -80, 6], 'dolly', 48),
  st('found', 'So... you found him: Grandpa close, under the lamp', ['pos:9.6,1.25,8.7,0.45', 'CU', -110, 4], 1.08),
  st('told', 'I told you: Grandpa, sad, wider', ['pos:9.6,1.1,8.7,0.8', 'MS', -70, 2], 1.05, 46),
  st('saw', 'that is when I saw it: Noob W eyes', ['pos:-1.2,1.15,12.5,0.32', 'CU', 100, 4], 1.12, 42),
  mv('noshadow', 'TWIST: Grandpa has no shadow; tilt down to the ground', ['pos:9.4,1.0,8.6,1.4', 'FS', -40, 12], ['pos:9.0,0.2,8.6,2.4', 'WS', -30, 52], 'dolly'),
  mv('his', 'used to be HIS: wide, the beast turns its head to Grandpa', ['pos:-4,10,12,5.5', 'WS', 62, -8], ['pos:-4.5,11.5,12,4.6', 'WS', 50, -6], 'dolly', 54),
  st('hisg', 'used to be HIS: Grandpa looks up at the beast, close and slow', ['pos:9.6,1.42,8.7,0.5', 'CU', -100, -4], 1.08, 44),
  st('hisend', 'cliffhanger: the beast eyes, extreme close, burning', ['pos:-6.6,14.6,12.5,1.6', 'CU', 92, -8], 1.12, 40),
];
export const KICKS: Kick[] = [{t: R.push + 0.6, a: 3.5, z: 0.04}, {t: R.push + 1.15, a: 2.0, z: 0.02}]; export const WHIPS: Whip[] = []; export const FLASHES: Flash[] = [];
