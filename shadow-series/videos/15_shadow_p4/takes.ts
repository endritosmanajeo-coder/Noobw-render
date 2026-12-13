// 15 SHADOW PART 4: the Shadow World (purple night, a town hanging upside down from the sky), the tower bell, back to noon.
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
  mv('woke', 'HOOK: top-down on Noob W lying flat, he is a black shadow with a glowing face; camera spirals up', ['pos:0,0.3,11.5,0.55', 'CU', 0, 86], ['pos:0,0.3,11.5,1.5', 'MS', 60, 70], 'dolly', 46),
  mv('walk', 'shadow people stroll across the purple square', ['pos:0,1,11,6', 'WS', 25, 12], ['pos:0,1,11,6.5', 'WS', 60, 16], 'arc', 56),
  st('step', 'a flat (real) kid lies on the cobbles, a shadow steps right over him', ['pos:3,0.3,14,1.9', 'MS', 80, 32], 1.1, 48),
  st('brows', 'Blaze\'s shadow wearing his orange eyebrows, Noob W deadpan behind', ['pos:1.3,1.55,12.5,0.75', 'CU', -70, 4], 1.08, 44),
  mv('party', 'shadows partying: jumping, waving, orbit', ['pos:0,1,12.5,7', 'WS', -35, 28], ['pos:0,1,12.5,7', 'WS', 25, 32], 'arc', 56),
  mv('hanging', 'look UP: the whole town hangs upside down from the sky, the clock tower pointing down', ['pos:0,46,0,15', 'WS', 10, -26], ['pos:0,47,0,17', 'WS', 35, -32], 'arc', 60),
  st('hang2', 'the upside-down clock face', ['pos:0,41.5,3.1,7', 'CU', 0, -18], 1.12, 46),
  st('beast', 'the beast under the hanging tower, chained', ['pos:0,7.5,1.5,6', 'MS', 20, 12], 1.08, 55),
  mv('keeps', 'wide: chains rising into the sky', ['pos:0,9,2,17', 'WS', -30, 6], ['pos:0,11,2,18', 'WS', -10, 10], 'arc', 56),
  st('backwards', 'the secret: close on the glowing eyes', ['pos:0,8.6,1.5,4', 'MS', 5, 6], 1.12, 42),
  mv('stairs', 'INSIDE THE TOWER: he runs in mid-air, rising while the world tumbles', ['pos:300,3,2,1.8', 'MS', 40, -10], ['pos:300,15,2,1.8', 'MS', 70, -4], 'dolly', 52),
  st('rope', 'he grabs the bell rope', ['pos:300,20.2,-1.3,1.3', 'MS', 35, 4], 1.08, 46),
  st('pull', 'PULL: he yanks it, the bell swings', ['pos:300,20,-1.5,2.2', 'MS', -25, -12], 1.15, 50),
  st('back', 'everything rewinds: gears spin backwards (reverse effect in post)', ['pos:300,10,-4,6', 'WS', 15, 6], 1.15, 60),
  mv('noon', 'NOON, bright: everyone looks down, shadows are back', ['pos:0,1,12,7', 'WS', 20, 26], ['pos:0,1,12,7.5', 'WS', 45, 32], 'arc', 54),
  st('gotback', 'Grandpa\'s monster shadow is back too', ['pos:1.25,0.6,13.3,3.4', 'WS', -140, 36], 1.06, 50),
  st('except', 'Except me: Noob W, no shadow', ['pos:0,1.1,12.5,0.5', 'CU', 100, 12], 1.08, 42),
  mv('bell', 'CLIFFHANGER: his shadow is still up in the tower, ringing the bell', ['pos:300,20.4,-1.2,0.7', 'CU', 30, 2], ['pos:300,20.4,-1.2,1.5', 'MS', -20, -6], 'arc', 46),
];
export const KICKS: Kick[] = [{t: R.pull + 0.25, a: 3, z: 0.04}, {t: R.back + 0.05, a: 2.5, z: 0.03}, {t: R.bell + 1.2, a: 2, z: 0.02}];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];
