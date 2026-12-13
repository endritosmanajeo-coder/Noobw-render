// THE TALL ONES sets (2026-12-13): TV weather studio, classroom, Lily's bedroom of drawings, Noob W's house, Biscuit the dog,
// and the end of the world: the town is a toy set on a giant's table (wooden edge, pencil the size of a bridge, a mug, a far wall).
import React, {useMemo} from 'react';
import * as THREE from 'three';
type V = [number, number, number];
let seed = 3; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
const tex = (w: number, h: number, draw: (g: CanvasRenderingContext2D, w: number, h: number) => void) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
const box = (w: number, h: number, d: number, m: THREE.Material | THREE.Material[], x: number, y: number, z: number, parent: THREE.Object3D) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; parent.add(o); return o; };
const std = (color: string, rough = 0.8, extra: Partial<THREE.MeshStandardMaterialParameters> = {}) => new THREE.MeshStandardMaterial({color, roughness: rough, ...extra});
/** a crude crayon drawing of a Tall One (optionally holding a tiny house) */
function crayon(g: CanvasRenderingContext2D, w: number, h: number, kind: number, holding: boolean) {
  g.fillStyle = '#fbf8f0'; g.fillRect(0, 0, w, h); g.lineCap = 'round'; g.lineJoin = 'round';
  const scrib = (c: string, lw: number, pts: [number, number][]) => { g.strokeStyle = c; g.lineWidth = lw; g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x * w + (rnd() - 0.5) * 3, y * h + (rnd() - 0.5) * 3) : g.moveTo(x * w, y * h)); g.stroke(); };
  scrib('#4caf50', 6, [[0, 0.9], [1, 0.88]]); for (let i = 0; i < 4; i++) { const x = 0.1 + i * 0.22; scrib('#d84a3a', 4, [[x, 0.9], [x, 0.8], [x + 0.06, 0.74], [x + 0.12, 0.8], [x + 0.12, 0.9]]); }
  const cx = 0.3 + (kind % 3) * 0.2; g.fillStyle = '#121014';
  scrib('#121014', 7, [[cx - 0.05, 0.9], [cx - 0.03, 0.4]]); scrib('#121014', 7, [[cx + 0.05, 0.9], [cx + 0.03, 0.4]]);
  g.fillRect((cx - 0.06) * w, 0.2 * h, 0.12 * w, 0.22 * h); g.beginPath(); g.arc(cx * w, 0.15 * h, 0.06 * w, 0, 7); g.fill();
  g.fillStyle = '#fff'; g.beginPath(); g.arc((cx - 0.02) * w, 0.14 * h, 4, 0, 7); g.arc((cx + 0.02) * w, 0.14 * h, 4, 0, 7); g.fill();
  scrib('#121014', 5, [[cx + 0.06, 0.25], [cx + 0.2, 0.4], [cx + 0.24, 0.5]]);
  if (holding) { scrib('#d84a3a', 4, [[cx + 0.2, 0.56], [cx + 0.2, 0.5], [cx + 0.24, 0.46], [cx + 0.28, 0.5], [cx + 0.28, 0.56], [cx + 0.2, 0.56]]); g.fillStyle = '#ffd23a'; g.fillRect((cx + 0.225) * w, 0.52 * h, 6, 6); }
  g.fillStyle = '#1565c0'; g.font = `bold ${Math.round(h * 0.07)}px Comic Sans MS, cursive`; g.fillText(['THEY LOOK', 'THEY COUNT', 'THEY PICK', 'TALL ONES'][kind % 4], 0.05 * w, 0.08 * h);
}

/** TV weather studio, built at x=500 */
export const TVStudio: React.FC<{t: number}> = ({t}) => {
  const g = useMemo(() => { const r = new THREE.Group(); r.position.set(500, 0, 0);
    box(30, 0.2, 20, std('#2a2f3a'), 0, -0.1, 0, r); box(30, 12, 0.3, std('#16324f'), 0, 6, -6, r);
    const map = tex(1024, 576, (c, w, h) => { const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#2a7fd4'); gr.addColorStop(1, '#5ab0f0'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
      c.fillStyle = '#5bbf5a'; c.beginPath(); c.moveTo(0, h * 0.75); c.bezierCurveTo(w * 0.3, h * 0.55, w * 0.6, h * 0.85, w, h * 0.6); c.lineTo(w, h); c.lineTo(0, h); c.fill();
      c.fillStyle = '#ffd23a'; c.beginPath(); c.arc(w * 0.2, h * 0.3, 60, 0, 7); c.fill();
      for (const [x, s] of [[0.55, 1], [0.7, 1.3], [0.85, 0.9]] as [number, number][]) { c.fillStyle = '#0e0c12'; c.fillRect(w * x - 8 * s, h * 0.18, 16 * s, h * 0.42); c.fillRect(w * x - 20 * s, h * 0.3, 40 * s, 70 * s); c.beginPath(); c.arc(w * x, h * 0.2, 18 * s, 0, 7); c.fill(); }
      c.fillStyle = '#fff'; c.font = 'bold 64px Arial'; c.fillText('TODAY', 40, 80); c.font = 'bold 54px Arial'; c.fillText('☀ 24°   TALL ONES: 6 PM', 40, h - 40); });
    const screen = new THREE.Mesh(new THREE.PlaneGeometry(16, 9), new THREE.MeshBasicMaterial({map, toneMapped: false})); screen.position.set(-2, 6, -5.8); r.add(screen);
    const desk = box(8, 2.2, 2.4, std('#e8e8ee', 0.4), 6, 1.1, 1, r); void desk;
    const logo = new THREE.Mesh(new THREE.PlaneGeometry(7.6, 1.4), new THREE.MeshBasicMaterial({map: tex(512, 96, (c, w, h) => { c.fillStyle = '#e8323a'; c.fillRect(0, 0, w, h); c.fillStyle = '#fff'; c.font = 'bold 60px Arial'; c.fillText('TOWN NEWS 6', 20, 72); })}));
    logo.position.set(6, 1.4, 2.25); r.add(logo); return r; }, []);
  return <><primitive object={g} /><pointLight position={[505, 9, 8]} intensity={90} distance={30} decay={1.4} color="#fff4e6" /><pointLight position={[492, 7, 6]} intensity={50} distance={25} decay={1.4} color="#cfe4ff" /></>;
};

/** classroom at x=600: desks, a chalkboard, Dash's empty chair with his backpack still on it */
export const Classroom: React.FC<{t: number}> = ({t}) => {
  const g = useMemo(() => { const r = new THREE.Group(); r.position.set(600, 0, 0);
    box(30, 0.2, 24, std('#a77b52'), 0, -0.1, 0, r); box(30, 10, 0.3, std('#e8dcc0'), 0, 5, -8, r); box(0.3, 10, 24, std('#e8dcc0'), -12, 5, 0, r);
    const board = new THREE.Mesh(new THREE.PlaneGeometry(14, 5), new THREE.MeshStandardMaterial({roughness: 0.9, map: tex(1024, 366, (c, w, h) => { c.fillStyle = '#25402f'; c.fillRect(0, 0, w, h); c.fillStyle = '#f2f2e8'; c.font = '56px Comic Sans MS, cursive';
      c.fillText('ATTENDANCE', 40, 80); c.fillText('Dash ......... moved away', 40, 170); c.fillText('Mia .......... moved away', 40, 245); c.fillText('Leo .......... moved away', 40, 320); })}));
    board.position.set(0, 5, -7.8); r.add(board);
    const wood = std('#c9955a', 0.6), metal = std('#5a5f66', 0.4, {metalness: 0.6});
    for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) { const x = -6 + i * 6, z = -2 + j * 5; box(3.2, 0.2, 2, wood, x, 2.2, z, r); box(0.2, 2.2, 0.2, metal, x - 1.4, 1.1, z - 0.8, r); box(0.2, 2.2, 0.2, metal, x + 1.4, 1.1, z + 0.8, r);
      box(1.6, 0.15, 1.6, wood, x, 1.3, z + 1.8, r); box(1.6, 1.8, 0.15, wood, x, 2.2, z + 2.6, r); }
    const bag = box(1.2, 1.4, 0.7, std('#3aa05a', 0.7), 0, 2.1, 3 + 1.9, r); bag.rotation.y = 0.2;   // Dash's green backpack on the empty middle chair
    box(0.9, 0.5, 0.2, std('#2a7a42', 0.7), 0, 1.9, 3 + 2.3, r); return r; }, []);
  return <><primitive object={g} /><pointLight position={[600, 9, 4]} intensity={80} distance={30} decay={1.3} color="#fff2dc" /></>;
};

/** Lily's bedroom at x=700: every wall covered in crayon drawings of the Tall Ones */
export const LilyRoom: React.FC<{t: number; lamp?: number}> = ({t, lamp = 1}) => {
  const g = useMemo(() => { const r = new THREE.Group(); r.position.set(700, 0, 0); seed = 21;
    box(16, 0.2, 14, std('#8a6a8a'), 0, -0.1, 0, r); const wall = std('#c9b8d8', 0.9); box(16, 8, 0.3, wall, 0, 4, -6, r); box(0.3, 8, 14, wall, -7.5, 4, 0, r); box(0.3, 8, 14, wall, 7.5, 4, 0, r);
    for (let i = 0; i < 26; i++) { const onBack = i < 12, k = i % 12; const paper = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.1), new THREE.MeshStandardMaterial({roughness: 0.95, map: tex(256, 188, (c, w, h) => crayon(c, w, h, i, i % 3 !== 0))}));
      if (onBack) paper.position.set(-6 + (k % 6) * 2.3 + (rnd() - 0.5) * 0.4, 2.5 + Math.floor(k / 6) * 1.8 + (rnd() - 0.5) * 0.3, -5.8);
      else { const s = i < 19 ? -1 : 1, kk = i < 19 ? i - 12 : i - 19; paper.position.set(s * 7.3, 2.4 + (kk % 2) * 1.7, -4 + Math.floor(kk / 2) * 2.4); paper.rotation.y = -s * Math.PI / 2; }
      paper.rotation.z = (rnd() - 0.5) * 0.25; r.add(paper); }
    box(4, 0.8, 7, std('#e8e2ee', 0.9), 4.5, 0.6, 1.5, r); box(4, 1.6, 0.4, std('#6a4a6a', 0.8), 4.5, 1.3, -2, r);   // bed
    box(3, 0.15, 1.8, std('#c9955a', 0.6), -3.5, 1.8, 2, r);   // little drawing table
    for (let i = 0; i < 6; i++) { const cr = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.6, 8), std(['#d84a3a', '#121014', '#1565c0', '#4caf50', '#ffd23a', '#121014'][i], 0.5)); cr.rotation.z = Math.PI / 2; cr.rotation.y = rnd() * 3; cr.position.set(-4 + i * 0.25, 1.95, 2 + (rnd() - 0.5) * 0.8); r.add(cr); }
    return r; }, []);
  return <><primitive object={g} /><pointLight position={[697, 5, 3]} intensity={45 * lamp} distance={18} decay={1.5} color="#ffcf8a" /></>;
};

/** Noob W's house: a little blocky house with a door, two windows and his shoes */
export const NoobHouse: React.FC<{p: V; lift?: number; tilt?: number; ry?: number; color?: string; lit?: number}> = ({p, lift = 0, tilt = 0, ry = 0, color = '#7fb3d9', lit = 1}) => {
  const winM = useMemo(() => new THREE.MeshStandardMaterial({color: '#ffe8a8', emissive: '#ffcf6a', emissiveIntensity: 0.7}), []);
  const g = useMemo(() => { const r = new THREE.Group();
    box(7, 5, 6, std(color, 0.8), 0, 2.5, 0, r); const roof = new THREE.Mesh(new THREE.ConeGeometry(5.6, 3, 4), std('#b04a3a', 0.7)); roof.rotation.y = Math.PI / 4; roof.position.y = 6.5; roof.castShadow = true; r.add(roof);
    box(1.4, 2.4, 0.2, std('#5a3a2a', 0.6), 0, 1.2, 3.05, r); for (const s of [-1, 1]) { box(1.4, 1.2, 0.15, winM, s * 2.3, 3, 3.05, r); }
    box(7.2, 0.4, 6.2, std('#6a6a6a', 0.9), 0, 0.2, 0, r);   // foundation slab (comes up with the house)
    return r; }, [color]);
  winM.emissiveIntensity = 0.7 * lit; winM.color.set(lit > 0.3 ? '#ffe8a8' : '#3a3a48');
  g.position.set(p[0], p[1] + lift, p[2]); g.rotation.set(tilt * 0.3, ry, tilt); return <primitive object={g} />;
};

/** Biscuit: a blocky little dog; bark 0..1 opens the mouth and lifts the head */
export const Biscuit: React.FC<{p: V; ry?: number; t: number; bark?: number}> = ({p, ry = 0, t, bark = 0}) => {
  const b = useMemo(() => { const r = new THREE.Group(); const fur = std('#d9a05a', 0.9), dark = std('#6a4428', 0.9);
    box(0.7, 0.55, 1.2, fur, 0, 0.6, 0, r); for (const [x, z] of [[-0.25, 0.4], [0.25, 0.4], [-0.25, -0.4], [0.25, -0.4]]) box(0.18, 0.4, 0.18, fur, x, 0.2, z, r);
    const head = new THREE.Group(); head.position.set(0, 1.0, 0.65); r.add(head); box(0.55, 0.5, 0.5, fur, 0, 0, 0, head); const jaw = box(0.4, 0.12, 0.35, dark, 0, -0.2, 0.3, head);
    box(0.36, 0.2, 0.3, fur, 0, -0.05, 0.32, head); box(0.12, 0.1, 0.06, std('#1a1a1a', 0.4), 0, 0.02, 0.48, head);
    for (const s of [-1, 1]) { box(0.14, 0.3, 0.08, dark, s * 0.27, 0.22, -0.05, head); box(0.08, 0.08, 0.02, std('#1a1a1a', 0.3), s * 0.13, 0.1, 0.26, head); }
    const tail = box(0.1, 0.1, 0.45, fur, 0, 0.9, -0.75, r); return {r, head, jaw, tail}; }, []);
  b.r.position.set(...p); b.r.rotation.y = ry; b.head.rotation.x = -bark * 0.35; b.jaw.position.y = -0.2 - bark * 0.12 * (0.5 + 0.5 * Math.sin(t * 30)); b.tail.rotation.y = Math.sin(t * 14) * 0.6;
  return <primitive object={b.r} />;
};

/** THE END OF THE WORLD (twist): beyond the hill the grass board stops at a wooden edge; below, a giant's table, a pencil the size of a bridge,
 *  a mug like a stadium, and a wall with a giant window far away. Built at z = -140 beyond the town (scale: 1 unit = 1 m). */
export const TableEdge: React.FC<{t: number}> = ({t}) => {
  const g = useMemo(() => { const r = new THREE.Group();
    const grass = std('#5c9a48', 1); box(160, 2, 60, grass, 0, -1, -110, r);   // the last stretch of hill/board
    const woodT = tex(512, 512, (c, w, h) => { c.fillStyle = '#b07a46'; c.fillRect(0, 0, w, h); for (let i = 0; i < 90; i++) { c.strokeStyle = `rgba(90,50,20,${0.1 + rnd() * 0.25})`; c.lineWidth = 1 + rnd() * 3; c.beginPath(); const y = rnd() * h; c.moveTo(0, y); c.bezierCurveTo(w * 0.3, y + (rnd() - 0.5) * 30, w * 0.7, y + (rnd() - 0.5) * 30, w, y + (rnd() - 0.5) * 20); c.stroke(); } });
    woodT.wrapS = woodT.wrapT = THREE.RepeatWrapping; woodT.repeat.set(6, 6);
    const edge = box(160, 14, 4, std('#7a5230', 0.7, {map: woodT}), 0, -8, -142, r); void edge;                // the board's wooden side
    const table = box(1200, 4, 900, std('#c48a52', 0.55, {map: woodT}), 0, -17, -560, r); void table;         // the giant table, 15 m below
    const pencil = new THREE.Group(); pencil.position.set(-40, -7, -230); pencil.rotation.y = 0.35; r.add(pencil);
    const body = new THREE.Mesh(new THREE.CylinderGeometry(6, 6, 180, 6), std('#f2c21c', 0.45)); body.rotation.z = Math.PI / 2; pencil.add(body);
    const tip = new THREE.Mesh(new THREE.ConeGeometry(6, 22, 6), std('#e9c99a', 0.7)); tip.rotation.z = -Math.PI / 2; tip.position.x = 101; pencil.add(tip);
    const lead = new THREE.Mesh(new THREE.ConeGeometry(1.8, 6.6, 6), std('#2a2a2a', 0.4)); lead.rotation.z = -Math.PI / 2; lead.position.x = 109; pencil.add(lead);
    const band = new THREE.Mesh(new THREE.CylinderGeometry(6.3, 6.3, 10, 12), std('#b8bcc4', 0.3, {metalness: 0.8})); band.rotation.z = Math.PI / 2; band.position.x = -95; pencil.add(band);
    const eraser = new THREE.Mesh(new THREE.CylinderGeometry(6, 6, 10, 12), std('#e88a9a', 0.8)); eraser.rotation.z = Math.PI / 2; eraser.position.x = -105; pencil.add(eraser);
    const mug = new THREE.Mesh(new THREE.CylinderGeometry(55, 50, 110, 40, 1, true), std('#e8e4dc', 0.3, {side: THREE.DoubleSide})); mug.position.set(140, 40, -380); r.add(mug);
    const handle = new THREE.Mesh(new THREE.TorusGeometry(30, 8, 12, 30, Math.PI), std('#e8e4dc', 0.3)); handle.rotation.z = -Math.PI / 2; handle.position.set(195, 45, -380); r.add(handle);
    const wall = box(1400, 500, 6, std('#d8c8a8', 0.95), 0, 230, -1000, r); void wall;
    const win = new THREE.Mesh(new THREE.PlaneGeometry(260, 200), new THREE.MeshBasicMaterial({color: '#ffcf8a', toneMapped: false})); win.position.set(-150, 220, -996); r.add(win);
    r.traverse((o) => { const m = (o as THREE.Mesh).material as THREE.Material | undefined; if (m) (m as any).fog = false; });
    return r; }, []);
  return <primitive object={g} />;
};
