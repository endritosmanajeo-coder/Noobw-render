// PLAZA (2026-12-13, Noob W shadow series): our own old-town square at night. Not the suburb street.
// Cobblestones (Poly Haven CC0), a ring of narrow shop houses with lit windows and striped awnings, a clock tower,
// a round fountain, black iron lamp posts, benches, and low ground fog. Centre (0,0,12.5); square ~56 x 44 m.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {staticFile} from 'remotion';
import {preloadImage} from '../../core/preload';
import {SkyDome} from '../suburb/suburb';

export const PLAZA = {c: [0, 0, 12.5] as [number, number, number], x: [-28, 28] as [number, number], z: [-9.5, 34.5] as [number, number],
  lamps: [[9, 7.3], [-9, 7.3], [9, 17.8], [-17, 17.8], [17, 25], [-20, 3.5], [20, 3.5]] as [number, number][],
  fountain: [16, 18.5] as [number, number]};

const IMG: Record<string, HTMLImageElement> = typeof document !== 'undefined'
  ? Object.fromEntries(['diff', 'nor_gl', 'rough'].map((k) => [k, preloadImage(staticFile(`plaza/cobble_${k}.jpg`))])) : {};
function tex(k: string, srgb: boolean, rep: number) { const t = new THREE.Texture(IMG[k]); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep * 0.8);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.needsUpdate = true; return t; }

let seed = 1; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
const cv = (w: number, h: number) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')!] as const; };

/** facade texture: plaster or brick, a grid of windows (some lit warm), a shop window + door at the bottom, a sign band */
function facade(wall: string, brick: boolean, floors: number, cols: number, sign: string, signCol: string) {
  const W = 256, H = 128 * floors + 160, [c, g] = cv(W, H), [e, ge] = cv(W, H);
  g.fillStyle = wall; g.fillRect(0, 0, W, H); ge.fillStyle = '#000'; ge.fillRect(0, 0, W, H);
  if (brick) { g.strokeStyle = 'rgba(0,0,0,0.18)'; g.lineWidth = 1.5; for (let y = 0; y < H; y += 10) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke();
      for (let x = (y / 10) % 2 ? 0 : 12; x < W; x += 24) { g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 10); g.stroke(); } } }
  else for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(0,0,0,${rnd() * 0.05})`; g.fillRect(rnd() * W, rnd() * H, 3, 3); }
  const ww = W / cols;
  for (let f = 0; f < floors; f++) for (let k = 0; k < cols; k++) {
    const x = k * ww + ww * 0.22, y = f * 128 + 26, w = ww * 0.56, h = 80, lit = rnd() < 0.55;
    g.fillStyle = '#e9e2d0'; g.fillRect(x - 5, y - 5, w + 10, h + 12);   // white frame + sill
    g.fillStyle = lit ? '#ffcf7a' : '#1b2233'; g.fillRect(x, y, w, h);
    if (lit) { ge.fillStyle = rnd() < 0.3 ? '#ffb45a' : '#ffd38a'; ge.fillRect(x, y, w, h); g.fillStyle = 'rgba(120,60,20,0.35)'; g.fillRect(x, y + h * 0.55, w, h * 0.45); }
    g.fillStyle = '#e9e2d0'; g.fillRect(x + w / 2 - 2, y, 4, h); g.fillRect(x, y + h * 0.45, w, 4);
    g.fillStyle = '#2c4a3c'; g.fillRect(x - 14, y - 2, 9, h + 4); g.fillRect(x + w + 5, y - 2, 9, h + 4);   // shutters
  }
  const sy = 128 * floors; g.fillStyle = signCol; g.fillRect(0, sy, W, 34); g.fillStyle = '#f4ead2'; g.font = 'bold 22px Georgia, serif'; g.textAlign = 'center'; g.fillText(sign, W / 2, sy + 25);
  ge.fillStyle = '#3a2a10'; ge.fillRect(20, sy + 5, W - 40, 24);
  g.fillStyle = '#ffd890'; g.fillRect(16, sy + 46, W * 0.58, 100); ge.fillStyle = '#ffc870'; ge.fillRect(16, sy + 46, W * 0.58, 100);   // shop window, lit
  g.fillStyle = 'rgba(90,50,20,0.5)'; for (let i = 0; i < 6; i++) g.fillRect(26 + i * 22, sy + 110, 14, 30);   // goods on shelves
  g.fillStyle = '#4a2c1a'; g.fillRect(W * 0.7, sy + 40, W * 0.22, 120); g.fillStyle = '#d8b060'; g.fillRect(W * 0.86, sy + 100, 6, 6);   // door
  const t = new THREE.CanvasTexture(c), te = new THREE.CanvasTexture(e); t.colorSpace = te.colorSpace = THREE.SRGBColorSpace; return {t, te};
}

function stripes(a: string, b: string) { const [c, g] = cv(64, 8); for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? a : b; g.fillRect(i * 8, 0, 8, 8); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }

function clockTex() { const [c, g] = cv(256, 256); g.fillStyle = '#f6edd2'; g.beginPath(); g.arc(128, 128, 120, 0, 7); g.fill();
  g.strokeStyle = '#2a2014'; g.lineWidth = 8; g.stroke(); g.fillStyle = '#2a2014';
  for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; g.fillRect(128 + Math.sin(a) * 96 - 5, 128 - Math.cos(a) * 96 - 5, 10, 10); }
  g.beginPath(); g.arc(128, 128, 8, 0, 7); g.fill();   // hub (hands are separate meshes)
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }

function fogTex() { const [c, g] = cv(128, 128); const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,0.6)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, 128, 128); const t = new THREE.CanvasTexture(c); return t; }

type House = {x: number; z: number; ry: number; w: number; floors: number};
function ring(): House[] {   // narrow houses side by side around the square (faces point to the centre)
  const H: House[] = [], add = (x0: number, x1: number, z: number, ry: number, along: 'x' | 'z') => {
    for (let p = x0; p < x1 - 3;) { const w = 5 + Math.floor(rnd() * 3) * 1.2; const mid = p + w / 2; H.push(along === 'x' ? {x: mid, z, ry, w, floors: 2 + Math.floor(rnd() * 2)} : {x: z, z: mid, ry, w, floors: 2 + Math.floor(rnd() * 2)}); p += w; } };
  seed = 5; add(-34, 34, -10, 0, 'x'); add(-34, 34, 35, Math.PI, 'x'); add(-9.5, 35, -29, Math.PI / 2, 'z'); add(-9.5, 20, 29, -Math.PI / 2, 'z');
  return H;
}
const WALLS = ['#c9b48f', '#b8846a', '#d8c9a8', '#8f9fb0', '#c98f6a', '#a8b890', '#d0a080'], SIGNS = ['BAKERY', 'BOOKS', 'TOYS', 'CAFE', 'TAILOR', 'SWEETS', 'LAMPS', 'CLOCKS', 'TEA', 'FLOWERS'];
const SIGNC = ['#5a2a1a', '#1f3a2c', '#2a2a4a', '#6a3a14', '#3a1a2a'];

export const Plaza: React.FC<{t: number; fog?: number; day?: boolean; clockH?: number; clockM?: number; noSky?: boolean}> = ({t, fog = 1, day = false, clockH = 0, clockM = 0, noSky = false}) => {
  const built0: any = {};
  const built = useMemo(() => {
    const out: THREE.Object3D[] = [];
    // cobblestone ground
    const gm = new THREE.MeshStandardMaterial({map: tex('diff', true, 16), normalMap: tex('nor_gl', false, 16), roughnessMap: tex('rough', false, 16), roughness: 0.85, color: '#8a8698'});
    gm.normalScale.set(1.4, 1.4);
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(120, 100), gm); ground.rotation.x = -Math.PI / 2; ground.position.set(0, 0, 12.5); ground.receiveShadow = true; out.push(ground);
    // houses
    seed = 9;
    for (const h of ring()) {
      const wall = WALLS[Math.floor(rnd() * WALLS.length)], brick = rnd() < 0.4, cols = Math.max(2, Math.round(h.w / 2.2)), sign = SIGNS[Math.floor(rnd() * SIGNS.length)];
      const {t: ft, te} = facade(wall, brick, h.floors, cols, sign, SIGNC[Math.floor(rnd() * SIGNC.length)]);
      const hh = h.floors * 3.2 + 4, d = 8, g = new THREE.Group(); g.position.set(h.x, 0, h.z); g.rotation.y = h.ry;
      const side = new THREE.MeshStandardMaterial({color: wall, roughness: 0.9});
      const front = new THREE.MeshStandardMaterial({map: ft, emissiveMap: te, emissive: '#ffffff', emissiveIntensity: 1.1, roughness: 0.85});
      const box = new THREE.Mesh(new THREE.BoxGeometry(h.w, hh, d), [side, side, side, side, front, side]); box.position.set(0, hh / 2, -d / 2); box.castShadow = box.receiveShadow = true; g.add(box);
      const roofM = new THREE.MeshStandardMaterial({color: rnd() < 0.5 ? '#3a2a2e' : '#2e3442', roughness: 0.8});
      const roof = new THREE.Mesh(new THREE.CylinderGeometry(0.01, h.w * 0.72, 3.2, 4, 1), roofM); roof.rotation.y = Math.PI / 4; roof.scale.set(1, 1, d / h.w); roof.position.set(0, hh + 1.6, -d / 2); g.add(roof);
      const corn = new THREE.Mesh(new THREE.BoxGeometry(h.w + 0.3, 0.35, 0.5), new THREE.MeshStandardMaterial({color: '#e8e0cc', roughness: 0.7})); corn.position.set(0, hh - 0.1, 0.1); g.add(corn);
      if (rnd() < 0.7) { const aw = new THREE.Mesh(new THREE.BoxGeometry(h.w * 0.62, 0.12, 1.4), new THREE.MeshStandardMaterial({map: stripes(['#b8362e', '#2e6a4a', '#2e4a8a', '#c98a2a'][Math.floor(rnd() * 4)], '#f1e8d4'), roughness: 0.8}));
        aw.position.set(-h.w * 0.12, 3.5, 0.65); aw.rotation.x = 0.35; aw.castShadow = true; g.add(aw); }
      out.push(g);
    }
    // clock tower (north-west corner, seen behind the beast)
    const brickM = new THREE.MeshStandardMaterial({color: '#7a4a3a', roughness: 0.9}), stone = new THREE.MeshStandardMaterial({color: '#bdb39c', roughness: 0.9});
    const tw = new THREE.Group(); tw.position.set(-24, 0, -4);
    const shaft = new THREE.Mesh(new THREE.BoxGeometry(5, 22, 5), brickM); shaft.position.y = 11; shaft.castShadow = true; tw.add(shaft);
    for (const y of [6, 14, 22]) { const band = new THREE.Mesh(new THREE.BoxGeometry(5.4, 0.5, 5.4), stone); band.position.y = y; tw.add(band); }
    const cm = new THREE.MeshStandardMaterial({map: clockTex(), emissiveMap: clockTex(), emissive: '#ffe6b0', emissiveIntensity: 0.9});
    const handM = new THREE.MeshStandardMaterial({color: '#1c160e', roughness: 0.5, metalness: 0.4}), hands: {h: THREE.Group; m: THREE.Group}[] = [];
    for (let i = 0; i < 4; i++) { const face = new THREE.Group(); const a = i * Math.PI / 2; face.position.set(Math.sin(a) * 2.52, 19, Math.cos(a) * 2.52); face.rotation.y = a; tw.add(face);
      face.add(new THREE.Mesh(new THREE.CircleGeometry(1.8, 40), cm));
      const hh = new THREE.Group(), mh = new THREE.Group(); hh.position.z = 0.04; mh.position.z = 0.07; face.add(hh); face.add(mh);
      const hb = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.95, 0.04), handM); hb.position.y = 0.42; hh.add(hb);
      const mb = new THREE.Mesh(new THREE.BoxGeometry(0.1, 1.45, 0.04), handM); mb.position.y = 0.65; mh.add(mb); hands.push({h: hh, m: mh}); }
    const spire = new THREE.Mesh(new THREE.ConeGeometry(4, 8, 4), new THREE.MeshStandardMaterial({color: '#2e3a44', roughness: 0.6, metalness: 0.3})); spire.position.y = 26.5; spire.rotation.y = Math.PI / 4; tw.add(spire);
    out.push(tw); (built0 as any).cm = cm;
    // fountain
    const [fx, fz] = PLAZA.fountain, fn = new THREE.Group(); fn.position.set(fx, 0, fz);
    const basin = new THREE.Mesh(new THREE.CylinderGeometry(3.2, 3.4, 0.8, 40, 1, true), stone); basin.position.y = 0.4; fn.add(basin);
    const rim = new THREE.Mesh(new THREE.TorusGeometry(3.2, 0.22, 10, 48), stone); rim.rotation.x = Math.PI / 2; rim.position.y = 0.8; fn.add(rim);
    const water = new THREE.Mesh(new THREE.CircleGeometry(3.1, 40), new THREE.MeshStandardMaterial({color: '#1c3456', roughness: 0.05, metalness: 0.6, emissive: '#0c1a33', emissiveIntensity: 0.6}));
    water.rotation.x = -Math.PI / 2; water.position.y = 0.62; fn.add(water);
    const col = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.5, 2.6, 16), stone); col.position.y = 1.6; fn.add(col);
    const bowl = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 0.4, 0.4, 24), stone); bowl.position.y = 2.9; fn.add(bowl);
    out.push(fn);
    // lamp posts (black iron, glowing lantern)
    const iron = new THREE.MeshStandardMaterial({color: '#141619', roughness: 0.5, metalness: 0.6}), glow = new THREE.MeshStandardMaterial({color: '#ffe0a0', emissive: '#ffcf80', emissiveIntensity: 3.2});
    for (const [x, z] of PLAZA.lamps) { const lp = new THREE.Group(); lp.position.set(x, 0, z);
      const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.11, 4, 10), iron); pole.position.y = 2; pole.castShadow = true; lp.add(pole);
      const base = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.26, 0.5, 10), iron); base.position.y = 0.25; lp.add(base);
      const lan = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.14, 0.5, 6), glow); lan.position.y = 4.15; lp.add(lan);
      const cap = new THREE.Mesh(new THREE.ConeGeometry(0.32, 0.3, 6), iron); cap.position.y = 4.55; lp.add(cap); out.push(lp); }
    // benches
    for (const [x, z, ry] of [[12, 6.2, Math.PI], [-14, 6.0, Math.PI], [21, 15, -Math.PI / 2]] as [number, number, number][]) {
      const b = new THREE.Group(); b.position.set(x, 0, z); b.rotation.y = ry; const wood = new THREE.MeshStandardMaterial({color: '#6a4228', roughness: 0.8});
      const seat = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.08, 0.5), wood); seat.position.y = 0.48; b.add(seat);
      const back = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.5, 0.06), wood); back.position.set(0, 0.8, -0.24); b.add(back);
      for (const sx of [-0.95, 0.95]) { const leg = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.48, 0.45), iron); leg.position.set(sx, 0.24, 0); b.add(leg); }
      b.traverse((o) => { (o as THREE.Mesh).castShadow = true; }); out.push(b); }
    // low ground fog: flat soft sprites spread over the square
    const ft = fogTex(), fogs: {m: THREE.Mesh; x: number; z: number; ph: number}[] = []; seed = 21;
    for (let i = 0; i < 46; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(9 + rnd() * 8, 9 + rnd() * 8),
        new THREE.MeshBasicMaterial({map: ft, color: '#8fa2d8', transparent: true, opacity: 0.16, depthWrite: false}));
      m.rotation.x = -Math.PI / 2; const x = -30 + rnd() * 60, z = -6 + rnd() * 38; m.position.set(x, 0.25 + rnd() * 0.5, z); fogs.push({m, x, z, ph: rnd() * 6}); out.push(m); }
    return {out, fogs, hands, fronts: out.filter((o) => (o as THREE.Group).isGroup)};
  }, []);
  for (const f of built.fogs) { f.m.position.x = f.x + Math.sin(t * 0.15 + f.ph) * 1.5; (f.m.material as THREE.MeshBasicMaterial).opacity = (day ? 0 : 0.16) * fog; }
  for (const h of built.hands) { h.h.rotation.z = -clockH; h.m.rotation.z = -clockM; }   // radians clockwise from 12
  // day: windows / lanterns stop glowing
  for (const o of built.out) o.traverse((q) => { const raw = (q as THREE.Mesh).material as THREE.Material | THREE.Material[] | undefined; if (!raw) return;
    for (const m of (Array.isArray(raw) ? raw : [raw]) as THREE.MeshStandardMaterial[]) { if (!m || !m.userData || !(m as any).emissiveMap) continue;
      if (m.userData.base === undefined) m.userData.base = m.emissiveIntensity; m.emissiveIntensity = day ? m.userData.base * 0.08 : m.userData.base; } });
  return <>{!noSky && <SkyDome night={!day} p={[0, -20, 12.5]} />}{built.out.map((o, i) => <primitive key={i} object={o} />)}</>;
};
