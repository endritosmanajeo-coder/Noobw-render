// 14 SHADOW PART 3: bright noon, a new beat every 2-3 s, the camera always moving. Tower at (-24,0,-4), clock face (+z side) at (-24,19,-1.5).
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
  st('noon', 'HOOK frame 1: the clock face in hard noon sun, the hand jumps one tick past twelve: 13', ['pos:-24,19,-1.4,2.1', 'CU', 8, -6], 1.12, 40),
  mv('run', 'every shadow peels off and runs: low, wide, across the sunny cobbles', ['pos:0,0.6,12.3,3.0', 'WS', 30, 16], ['pos:0,0.6,12.3,3.6', 'WS', 65, 30], 'arc', 58),
  mv('except', 'except mine: crane up over the boy, the monster shadow opens its eyes', ['pos:-1.8,0.4,10.8,2.6', 'WS', 160, 50], ['pos:-2.1,0.3,10.6,3.1', 'WS', 205, 74], 'arc', 52),
  st('eyebrows', 'Blaze, shocked, no shadow', ['pos:2.6,1.15,10.2,0.6', 'MS', -140, 6], 1.08, 44),
  mv('brows2', 'the joke: his flame-haired shadow sprints off along the cobbles, camera low behind it', ['pos:4.2,0.1,8.8,1.5', 'WS', 120, 62], ['pos:5.8,0.1,7.0,1.7', 'WS', 110, 56], 'dolly', 50),
  st('accuse', 'Blaze points: your monster did this!', ['pos:1.6,1.1,11.2,1.6', 'MS', -100, 8], 1.06, 46),
  st('roast', 'deadpan roast: Noob W, flat face', ['pos:0,1.15,12.5,0.42', 'CU', 131, 4], 1.08, 42),
  st('deal', 'Grandpa W steps in, hand on his shoulder', ['pos:0.7,1.2,12.9,1.0', 'MS', 150, 6], 1.05, 46),
  mv('flash', 'SIXTY YEARS AGO: young Grandpa lifts a cart over his head, his monster shadow huge on the old cobbles', ['pos:0,1.3,12.5,2.2', 'FS', 20, 4], ['pos:0,1.5,12.5,2.8', 'FS', -10, 10], 'arc', 50),
  st('strongest', 'the strongest shadow in town (wide)', ['pos:-1.5,0.6,11,4', 'WS', 140, 38], 1.05, 52),
  st('flash2', 'young Grandpa grins, cocky', ['pos:0,1.2,12.5,0.45', 'CU', 30, 4], 1.08, 42),
  st('price', 'the price: the clock face glows red', ['pos:-24,19,-1.4,2.4', 'CU', 8, -8], 1.12, 40),
  st('hid', 'So I hid mine inside yours: Grandpa, sad', ['pos:1.25,1.3,13.3,0.45', 'CU', -150, 4], 1.08, 42),
  st('small', 'Noob W looks down at himself', ['pos:0,1.1,12.5,0.5', 'CU', 100, 12], 1.08, 42),
  st('spin', 'the sky goes dark, the clock hands spin wildly', ['pos:-24,19,-1.4,3.2', 'CU', 18, -12], 1.15, 46),
  mv('gears', 'INSIDE THE TOWER: giant gears racing, camera rises up the shaft', ['pos:300,6,-4,5', 'WS', 15, 8], ['pos:300,14,-4,5', 'WS', -10, -4], 'dolly', 60),
  mv('pulling', 'the beast rises out of his shadow and is dragged toward the tower; he runs after it', ['pos:-8,4.5,10,8', 'WS', 72, 12], ['pos:-11,4.5,8,7', 'WS', 58, 10], 'arc', 58),
  st('nothim', 'NOT HIM: he grabs on', ['pos:-9,1.1,12.5,0.7', 'MS', -60, 4], 1.1, 44),
  st('stopped', 'the hands stop at 13', ['pos:-24,19,-1.4,2.1', 'CU', 8, -6], 1.12, 40),
  mv('feet', 'his feet turn into shadow, camera rises from the feet', ['pos:-9,0.3,12.5,0.8', 'MS', -100, 15], ['pos:-9,0.9,12.5,1.0', 'MS', -110, 8], 'dolly', 46),
  st('takeme', 'Then take ME instead: low hero shot, the red clock behind', ['pos:-9,1.3,12.5,0.6', 'CU', -70, -14], 1.1, 46),
  mv('welcome', 'THE SHADOW WORLD (inverted in post): shadows wander, slow drone', ['pos:-6,1,12,9', 'WS', 60, 20], ['pos:-6,1,12,8', 'WS', 90, 26], 'arc', 56),
];
export const KICKS: Kick[] = [{t: R.noon + 0.75, a: 2.5, z: 0.03}, {t: R.run + 0.35, a: 1.5, z: 0.02}, {t: R.spin + 0.1, a: 3, z: 0.03}, {t: R.spin + 0.8, a: 2, z: 0.02}, {t: R.pulling + 0.3, a: 3, z: 0.03}, {t: R.stopped + 0.9, a: 3.5, z: 0.04}];
export const WHIPS: Whip[] = []; export const FLASHES: Flash[] = [];
