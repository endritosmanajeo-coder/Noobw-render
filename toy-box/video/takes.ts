// 18 THE TOY BOX: 41 shots (~1.6 s each), mostly faces. Camera distance ~ 8r (WS), 5.8r (MS), 4.5r (CU); az 0 = camera on +z.
import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R, END_REAL} from './timeline';
export const PROPS: Props = {};
const ORDER = Object.entries(R).sort((a, b) => a[1] - b[1]).map((e) => e[0]);
const d = (a: string) => { const i = ORDER.indexOf(a), nx = ORDER[i + 1]; return Math.max(0.5, (nx ? (R as any)[nx] : END_REAL) - (R as any)[a]); };
type KK = [string, string, number, number];
const T = (name: string, why: string, ...keys: ReturnType<typeof K>[]): Take => ({name, why, keys});
const mv = (name: string, why: string, a: KK, b: KK, move = 'arc', fov = 50): Take =>
  T(name, why, K((R as any)[name], [a[0]], a[1] as any, a[2], a[3], fov, {}), K((R as any)[name] + 0.05, [b[0]], b[1] as any, b[2], b[3], fov, {move: move as any, dur: d(name)}));
const st = (name: string, why: string, k: KK, push = 1.1, fov = 46): Take => T(name, why, K((R as any)[name], [k[0]], k[1] as any, k[2], k[3], fov, {push}));
export const TAKES: Take[] = [
  st('hook', 'HOOK: Noob W in the toy box, looking up, a giant eye over the edge', ['pos:-31,2.0,1.5,0.42', 'CU', 10, -22], 1.12, 50),
  st('hook_b', 'the giant eye looks around', ['pos:-30,17.5,-6.5,3.5', 'CU', 0, -15], 1.12, 48),
  mv('box1', 'top: the toy box, kids tiny inside', ['pos:-30,3,0,2.6', 'WS', 15, 55], ['pos:-30,3,0,2.9', 'WS', 35, 62], 'arc', 56),
  st('dash', 'Dash, chilling', ['pos:-26.8,2.0,2.6,0.4', 'CU', -40, 4], 1.1, 46),
  st('dash_b', 'the two of them', ['pos:-31,2.0,1.5,0.5', 'MS', -20, 10], 1.06, 50),
  st('bro', 'Bro, you\'re late', ['pos:-26.8,2.0,2.6,0.36', 'CU', -35, 2], 1.15, 44),
  st('bro_b', 'Noob W, flat face', ['pos:-31,2.0,1.5,0.38', 'CU', 17, 2], 1.12, 44),
  mv('everykid', 'every kid who moved away is in here', ['pos:-30,1,0,1.6', 'WS', -20, 62], ['pos:-30,1,0,1.6', 'WS', 10, 66], 'arc', 52),
  st('everykid_b', 'top-down: the box', ['pos:-30,1,0,1.3', 'WS', 30, 70], 1.08, 56),
  st('plays', 'a giant hand comes into the box', ['pos:-31,8,0,2.2', 'WS', 20, 58], 1.06, 58),
  st('plays_b', 'the kids', ['pos:-32.5,2,2.5,0.45', 'MS', 15, 10], 1.08, 50),
  st('rule1', 'rule one: don\'t move', ['pos:-31,2.0,1.5,0.4', 'CU', 15, 0], 1.12, 44),
  st('rule1_b', 'the hand right above them', ['pos:-31,6,0,1.5', 'WS', 0, 50], 1.08, 56),
  st('tank', 'Tank, round and round the rug', ['pos:10,1,20,3', 'WS', 20, 40], 1.06, 56),
  st('race', 'race car!', ['pos:10,1,20,2.6', 'WS', 60, 35], 1.08, 56),
  st('fine', 'I\'m fine!', ['pos:10,1,20,2.4', 'WS', 100, 30], 1.08, 56),
  st('fine_b', 'spin out', ['pos:10,1,20,3', 'WS', 140, 40], 1.08, 56),
  st('rule2', 'rule two', ['pos:-31,2.0,1.5,0.4', 'CU', 17, -4], 1.12, 44),
  st('rule2_b', 'the favourite: the teddy bear looms', ['pos:60,12,-40,5', 'WS', 30, 15], 1.08, 56),
  st('show', 'the hand picks Blaze', ['pos:-33,8,-1.5,2.2', 'WS', 30, 58], 1.06, 58),
  st('showtell', 'Blaze dangling high in the air', ['pos:-33,26,-1.5,0.9', 'MS', 20, -10], 1.1, 52),
  st('glitter', 'Blaze, back, covered in glitter', ['pos:-34,2.0,-1.5,0.42', 'CU', 34, 2], 1.12, 44),
  st('door', 'under the giant bed', ['pos:27,1.6,-43,1.0', 'MS', 190, 6], 1.08, 52),
  st('door_b', 'deeper under the bed', ['pos:24,1.6,-50,0.8', 'MS', 170, 4], 1.08, 52),
  st('doorfound', 'a door, our size', ['pos:24,1.4,-58.5,0.6', 'MS', 0, 4], 1.12, 48),
  st('note', 'a note on the floor', ['pos:23,1.2,-53.4,0.8', 'MS', 60, 35], 1.08, 50),
  st('note_b', 'Grandpa\'s handwriting', ['pos:22.5,0.1,-54,0.35', 'CU', 0, 80], 1.12, 46),
  st('grandpa', 'the note', ['pos:22.5,0.1,-54,0.3', 'CU', 10, 75], 1.15, 46),
  st('grandpa_b', 'Noob W reading', ['pos:23.2,1.9,-52.6,0.4', 'CU', -128, 0], 1.1, 44),
  st('toytoo', 'Grandpa was a toy too?!', ['pos:23.2,1.9,-52.6,0.38', 'CU', -120, -4], 1.2, 44),
  st('ran', 'they burst out and run', ['pos:-20,1.5,1,1.6', 'MS', 141, 8], 1.08, 54),
  st('floor', 'tiny kids on a floor the size of a city', ['pos:-2,1,-22,5', 'WS', 100, 65], 1.06, 58),
  st('floor_b', 'past the crayon trail', ['pos:6,1,-22,1.6', 'MS', 90, 5], 1.08, 54),
  st('eyes', 'two eyes open in the dark', ['pos:-8,5,-30,2.5', 'WS', 5, 0], 1.06, 54),
  st('eyes_b', 'they freeze', ['pos:-8,4,-28,2.5', 'WS', -15, 5], 1.1, 50),
  st('cat', 'the cat', ['pos:-8,7,-34,1.8', 'WS', 10, 2], 1.12, 50),
  st('run', 'Dash: bro... run', ['pos:9,1.5,-33,1.4', 'MS', 141, 8], 1.12, 44),
  st('run_b', 'sprint for the bed', ['pos:14,1.5,-40,1.8', 'MS', 120, 10], 1.08, 56),
  st('made', 'through the door, into the light', ['pos:24,1.5,-56,1.2', 'MS', 20, 8], 1.08, 52),
  mv('bigger', 'the other side: an even bigger room', ['pos:900,1.5,4,0.8', 'MS', 0, 4], ['pos:900,4,2,3', 'WS', 0, 6], 'dolly', 56),
  mv('bigger_b', 'PULL OUT: it is all inside a giant TOYS box', ['pos:900,22,-10,18', 'WS', 0, 4], ['pos:900,30,-10,24', 'WS', 0, 4], 'dolly', 60),
];
export const KICKS: Kick[] = [{t: R.plays + 1.4, a: 2, z: 0.03}, {t: R.show + 0.9, a: 2.5, z: 0.03}, {t: R.eyes + 0.7, a: 1.5, z: 0.02}, {t: R.fine_b + 0.1, a: 2, z: 0.03}, {t: R.toytoo + 0.05, a: 1.2, z: 0.02}];
export const WHIPS: Whip[] = []; export const FLASHES: Flash[] = [];
