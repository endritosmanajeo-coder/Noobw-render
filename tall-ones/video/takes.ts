// 17 THE TALL ONES: a cut every ~1.7 s, every shot moves. az 0 = camera on the +z (south) side looking north at the giants.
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
  mv('hook', 'HOOK: Noob W on his doorstep, pull back to reveal three giant shapes over the rooftops', ['pos:-5.6,1.5,22.6,0.7', 'CU', 10, -6], ['pos:-5.6,1.7,22.6,1.6', 'MS', -5, -14], 'dolly', 50),
  mv('hook_b', 'crane over the rooftops: the Tall Ones walking along the hills', ['pos:0,18,-20,28', 'WS', 0, -2], ['pos:0,22,-20,30', 'WS', 14, 0], 'arc', 58),
  mv('normal', 'everyone strolls by, nobody looks up', ['pos:0,1.5,17,3', 'MS', 20, 6], ['pos:0,1.5,17,3.4', 'MS', 40, 8], 'arc', 56),
  st('weather', 'TV: Ms. Sunny forecast', ['pos:500,2,1.8,1.2', 'MS', 5, 4], 1.08, 46),
  st('tall6', 'the forecast screen: TALL ONES 6 PM', ['pos:498,6,-5.8,3.6', 'CU', 0, 0], 1.15, 44),
  mv('biscuit', 'Biscuit barks at the hills', ['pos:-4.4,0.9,21.6,1.1', 'CU', 35, -6], ['pos:-4.4,1.3,21.6,2', 'MS', 12, -14], 'dolly', 50),
  st('mayor1', 'the Mayor: totally normal!', ['pos:1.5,1.6,20,0.55', 'CU', 10, 2], 1.14, 42),
  st('rules', 'the rules: Noob W\'s house', ['pos:-10,3.5,22,6', 'WS', 75, 8], 1.08, 52),
  st('curt', 'curtains at six: the windows go dark', ['pos:-6.9,3,22,1.7', 'MS', 90, 4], 1.15, 46),
  mv('shoes', 'shoes outside every door', ['pos:-5.1,0.3,23.7,0.8', 'CU', 60, 25], ['pos:-5.1,0.3,23.7,0.9', 'CU', 100, 20], 'arc', 48),
  st('count', 'THEY COUNT THEM: a giant finger over the shoes', ['pos:-5.1,4,23.7,4.5', 'MS', 40, -18], 1.08, 56),
  st('wave', 'never wave back: his hand twitches', ['pos:-5.6,1.4,22.6,0.9', 'MS', 15, -4], 1.12, 44),
  mv('wave_b', 'the Tall Mother\'s head tilts', ['pos:-26,85,-58,16', 'CU', 0, -4], ['pos:-26,86,-58,13', 'CU', 8, -6], 'dolly', 46),
  mv('blazewave', 'Blaze waves back', ['pos:3,2.5,18,2.2', 'MS', 20, -14], ['pos:3,2.5,18,2.4', 'MS', -10, -18], 'arc', 52),
  mv('moved', 'next morning: his house is in the street', ['pos:9,2,25,8', 'WS', 20, 14], ['pos:9,2,25,8', 'WS', 50, 18], 'arc', 56),
  st('moved2', 'the empty dirt where it was', ['pos:10,1,26,6', 'WS', 90, 30], 1.1, 54),
  st('bathroom', 'Blaze: my bathroom is in the street!', ['pos:4.6,1.6,19,0.6', 'CU', 35, 2], 1.14, 42),
  st('bathroom_b', 'the toilet, alone in the street', ['pos:7.5,1,21.2,2.6', 'MS', 200, 10], 1.12, 48),
  st('mayor2', 'NORMAL!', ['pos:2,1.6,18,0.5', 'CU', 12, 0], 1.22, 40),
  mv('missing', 'classroom: empty chairs', ['pos:600,2,1,8', 'WS', 25, 25], ['pos:600,2,1,8', 'WS', 5, 20], 'arc', 56),
  st('dash', 'teacher: Dash moved away', ['pos:600,2.2,-5.2,0.6', 'CU', 0, 2], 1.12, 42),
  st('backpack', 'Noob W stares at the chair', ['pos:603,2,4.6,3.5', 'WS', 30, 15], 1.08, 48),
  st('bag', 'his backpack is still there', ['pos:600,2.3,4.9,2', 'MS', 150, 25], 1.15, 44),
  mv('lily', 'Lily never talks. She draws.', ['pos:697.5,1.1,2.6,1.8', 'MS', 35, 12], ['pos:697.5,1.1,2.6,2', 'MS', 15, 10], 'arc', 54),
  mv('drawings', 'every wall: drawings of the Tall Ones', ['pos:696,3.5,-5.8,4', 'WS', -10, 0], ['pos:703,3.5,-5.8,4', 'WS', 10, 0], 'dolly', 52),
  st('hold', 'holding something small', ['pos:694,2.6,-5.75,1.2', 'CU', 0, 0], 1.2, 44),
  st('looking', 'Lily turns: they are looking', ['pos:697,1.0,2.6,0.45', 'CU', 50, 2], 1.15, 42),
  st('looking_b', 'her eyes', ['pos:697,1.02,2.6,0.3', 'CU', 50, 0], 1.2, 40),
  mv('guard', 'dusk: the Crossing Guard towers over the street, STOP', ['pos:-6,1.6,9.5,1.4', 'MS', 20, -25], ['pos:-6,3,9.5,2', 'MS', 0, -35], 'dolly', 60),
  st('nothing', 'the crossing is empty', ['pos:0,0.4,4,3', 'WS', 0, 30], 1.12, 50),
  st('foot', 'a shadow falls over the kids', ['pos:0,40,-15,25', 'WS', 0, -30], 1.06, 62),
  st('bus', 'the school bus', ['pos:2,2,4,6', 'WS', 35, 8], 1.08, 52),
  st('stomp', 'THE FOOT COMES DOWN', ['pos:2,4,4,16', 'WS', 35, 8], 1.12, 56),
  st('gone', 'morning: Dash\'s house is gone', ['pos:9.5,1.4,8.5,3', 'MS', 90, 10], 1.1, 50),
  mv('gone_b', 'crane up over the empty square', ['pos:12,1,8,6', 'WS', 60, 30], ['pos:12,1,8,9', 'WS', 90, 60], 'dolly', 56),
  st('square', 'top-down: just a square of grass', ['pos:12,0,8,8', 'WS', 0, 85], 1.1, 54),
  st('grandpa', 'Grandpa: nobody moves away', ['pos:-2,1.6,15,0.6', 'CU', 30, 2], 1.12, 42),
  st('grandpa_b', 'over Noob W\'s shoulder', ['pos:-1.3,1.5,15.8,1.6', 'MS', -150, 4], 1.08, 46),
  mv('hill', 'he climbs the hill toward the sunset', ['pos:0,1.4,-120,2.5', 'MS', 20, 6], ['pos:0,1.4,-126,2.5', 'MS', 10, 6], 'dolly', 50),
  mv('hill_b', 'still climbing', ['pos:0,1.4,-128,2.5', 'MS', -20, 4], ['pos:0,1.4,-134,3', 'MS', 0, 4], 'dolly', 50),
  st('ended', 'the town just ends', ['pos:0,1.5,-137,4', 'WS', 0, 4], 1.08, 54),
  st('ended_b', 'his face', ['pos:0,1.6,-136.5,0.6', 'CU', 180, 0], 1.12, 42),
  st('edge', 'looking down: a giant table far below', ['pos:0,-15,-175,40', 'WS', 0, 40], 1.08, 56),
  mv('pencil', 'a pencil the size of a bridge', ['pos:-60,-5,-225,30', 'WS', 20, 15], ['pos:-20,-5,-235,30', 'WS', 40, 15], 'dolly', 56),
  st('pencil_b', 'the pencil tip, the edge above', ['pos:50,-5,-195,25', 'WS', -60, 10], 1.08, 56),
  mv('reveal', 'PULL BACK: the whole town sits on a board on a giant table', ['pos:0,0,-120,40', 'WS', 180, 18], ['pos:0,0,-120,80', 'WS', 185, 24], 'dolly', 60),
  st('nottown', 'we are not a town', ['pos:0,1.6,-136.5,0.5', 'CU', 170, 0], 1.15, 42),
  st('toyset', 'from the table: the town is a toy set', ['pos:0,-10,-150,30', 'WS', 200, 5], 1.08, 58),
  st('picked', 'a giant hand reaches in, far away', ['pos:15,60,-230,90', 'WS', 160, 10], 1.06, 58),
  st('pick1', 'Lily\'s drawing: THEY PICK', ['pos:698.6,2.55,-5.75,1', 'CU', 0, 0], 1.2, 44),
  mv('ran', 'night: he runs home', ['pos:3,1.4,15,3.5', 'MS', 40, 6], ['pos:-4,1.4,21.5,3.5', 'MS', 20, 6], 'dolly', 54),
  st('shoesin', 'his shoes are on his feet: inside', ['pos:-6.5,0.4,22.6,0.8', 'CU', 80, 20], 1.15, 46),
  st('lift', 'the hand comes down over his house', ['pos:-10,16,22,18', 'WS', 20, 14], 1.06, 58),
  st('shoesin_b', 'the house rips off the ground', ['pos:-10,18,22,14', 'WS', 30, -22], 1.08, 60),
  mv('final', 'up past the rooftops, the town shrinks below', ['pos:-10,36,22,16', 'WS', 40, 20], ['pos:-10,42,22,20', 'WS', 60, 30], 'arc', 58),
  st('picked2', 'Noob W in the doorway, high in the sky', ['pos:-6.1,43.6,22.6,0.8', 'CU', 90, -5], 1.12, 46),
];
export const KICKS: Kick[] = [{t: R.stomp + 0.35, a: 4, z: 0.05}, {t: R.stomp + 0.6, a: 2, z: 0.02}, {t: R.lift + 0.9, a: 3, z: 0.04}, {t: R.shoesin_b + 0.1, a: 2.5, z: 0.03},
  {t: R.count + 0.6, a: 1.2, z: 0.015}, {t: R.mayor2 + 0.1, a: 1.2, z: 0.02}, {t: R.reveal + 0.05, a: 1.5, z: 0.02}];
export const WHIPS: Whip[] = []; export const FLASHES: Flash[] = [];
