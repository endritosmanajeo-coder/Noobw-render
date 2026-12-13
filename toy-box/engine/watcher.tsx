// THE NIGHT WATCHER (2026-12-13, our own design): a face the size of the sky. Two pale moon-eyes with cratered irises and
// vertical slit pupils, real eyelids that close like an eclipse, long lashes, a horizon-wide grin of glowing star-teeth,
// a body of layered night fog, and a hand of impossibly long thin fingers with faintly glowing knuckles.
import React, {useMemo} from 'react';
import * as THREE from 'three';

type V = [number, number, number];
export type WatcherP = {t: number; p?: V; scale?: number; blink?: number; look?: V; grin?: number; fog?: number; glow?: number; eyes?: 1 | 2 | 3};
export type HandP = {t: number; base: V; tip: V; curl?: number; scale?: number; glow?: number; skin?: string};

let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
function moonTex() {   // pale moon surface with craters; a pale-gold iris ring and a vertical slit pupil painted on top
  const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d')!;
  const bg = g.createRadialGradient(256, 256, 40, 256, 256, 300); bg.addColorStop(0, '#f4f1e6'); bg.addColorStop(1, '#bdb8a8'); g.fillStyle = bg; g.fillRect(0, 0, 512, 512);
  seed = 11; for (let i = 0; i < 70; i++) { const x = rnd() * 512, y = rnd() * 512, r = 4 + rnd() * 26;
    const cg = g.createRadialGradient(x - r * 0.2, y - r * 0.2, r * 0.1, x, y, r); cg.addColorStop(0, 'rgba(120,112,98,0.35)'); cg.addColorStop(0.8, 'rgba(150,142,126,0.25)'); cg.addColorStop(1, 'rgba(255,255,250,0.25)');
    g.fillStyle = cg; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
  // iris: thin cold-gold rings with radial fibres
  g.save(); g.translate(256, 256);
  for (let i = 0; i < 260; i++) { const a = i / 260 * Math.PI * 2; g.strokeStyle = `rgba(${150 + rnd() * 60},${130 + rnd() * 40},${60 + rnd() * 30},0.35)`; g.lineWidth = 1.5;
    g.beginPath(); g.moveTo(Math.cos(a) * 46, Math.sin(a) * 46); g.lineTo(Math.cos(a) * (95 + rnd() * 15), Math.sin(a) * (95 + rnd() * 15)); g.stroke(); }
  g.strokeStyle = 'rgba(60,48,20,0.7)'; g.lineWidth = 5; g.beginPath(); g.arc(0, 0, 108, 0, 7); g.stroke();
  // slit pupil
  g.fillStyle = '#050308'; g.beginPath(); g.ellipse(0, 0, 13, 92, 0, 0, Math.PI * 2); g.fill();
  g.restore();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
function puffTex() { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d')!;
  const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,0.9)'); r.addColorStop(0.5, 'rgba(255,255,255,0.35)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  return new THREE.CanvasTexture(c); }

type Eye = {g: THREE.Group; ball: THREE.Mesh; lidT: THREE.Mesh; lidB: THREE.Mesh; halo: THREE.Sprite};
function buildEye(R: number, tex: THREE.Texture, halo: THREE.Texture): Eye {
  const g = new THREE.Group();
  const ball = new THREE.Mesh(new THREE.SphereGeometry(R, 64, 48), new THREE.MeshBasicMaterial({map: tex}));
  ball.rotation.y = -Math.PI / 2; g.add(ball);   // texture centre faces +z
  const lidMat = new THREE.MeshStandardMaterial({color: '#07060d', roughness: 0.95, side: THREE.DoubleSide});
  const lidT = new THREE.Mesh(new THREE.SphereGeometry(R * 1.04, 48, 24, 0, Math.PI * 2, 0, Math.PI / 2), lidMat);
  const lidB = new THREE.Mesh(new THREE.SphereGeometry(R * 1.04, 48, 24, 0, Math.PI * 2, 0, Math.PI / 2), lidMat); lidB.rotation.x = Math.PI;
  g.add(lidT, lidB);
  // lashes: long thin dark spikes around the upper lid rim
  const lashMat = new THREE.MeshBasicMaterial({color: '#030206'});
  for (let i = 0; i < 26; i++) { const a = Math.PI * (0.1 + 0.8 * i / 25); const len = R * (0.5 + 0.35 * Math.sin(a));
    const m = new THREE.Mesh(new THREE.ConeGeometry(R * 0.025, len, 5), lashMat); const dir = new THREE.Vector3(Math.cos(a), Math.sin(a) * 1.1, 0.45).normalize();
    m.position.copy(dir.clone().multiplyScalar(R * 1.02 + len * 0.45)); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir); lidT.add(m); }
  const hs = new THREE.Sprite(new THREE.SpriteMaterial({map: halo, color: '#cfd8ff', transparent: true, opacity: 0.35, depthWrite: false, blending: THREE.AdditiveBlending}));
  hs.scale.setScalar(R * 4.2); g.add(hs);
  return {g, ball, lidT, lidB, halo: hs};
}

export const NightWatcher: React.FC<{w: WatcherP}> = ({w}) => {
  const b = useMemo(() => {
    const root = new THREE.Group(); const tex = moonTex(), puff = puffTex();
    const R = 16; const eyes = [buildEye(R, tex, puff), buildEye(R, tex, puff), buildEye(R * 0.8, tex, puff)];
    eyes[0].g.position.set(-46, 0, 0); eyes[1].g.position.set(46, 6, 0); eyes[2].g.position.set(0, 42, -6); eyes.forEach((e) => root.add(e.g));
    // the grin: a wide dark crescent lined with glowing star-teeth
    const grin = new THREE.Group(); root.add(grin);
    const pts: THREE.Vector3[] = []; for (let i = 0; i <= 60; i++) { const k = i / 60, x = (k - 0.5) * 240; pts.push(new THREE.Vector3(x, -62 + 0.0016 * x * x * 1.0 + Math.sin(k * 9) * 0.6, 4)); }
    const toothMat = new THREE.MeshBasicMaterial({color: '#f3f0ff'}); const teeth: THREE.Mesh[] = [];
    seed = 4; for (let i = 0; i < 46; i++) { const k = (i + 0.5) / 46, x = (k - 0.5) * 230, y = -62 + 0.0016 * x * x; const h = 5 + rnd() * 9 * (1 - Math.abs(k - 0.5));
      for (const s of [1, -1]) { const m = new THREE.Mesh(new THREE.ConeGeometry(1.3 + rnd() * 0.9, h, 4), toothMat); m.position.set(x, y + s * (3.2 + h / 2), 5); m.rotation.z = s > 0 ? Math.PI : 0; grin.add(m); teeth.push(m); } }
    const lip = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 120, 3.2, 8, false), new THREE.MeshBasicMaterial({color: '#020104'})); grin.add(lip);
    const glowS = new THREE.Sprite(new THREE.SpriteMaterial({map: puff, color: '#9fb4ff', transparent: true, opacity: 0.12, depthWrite: false, blending: THREE.AdditiveBlending})); glowS.scale.set(280, 40, 1); glowS.position.set(0, -52, 2); grin.add(glowS);
    // the head/body: layered night fog that swallows the edges
    const fogs: {s: THREE.Sprite; base: THREE.Vector3; ph: number}[] = []; seed = 9;
    for (let i = 0; i < 90; i++) { const a = rnd() * Math.PI * 2, r = 40 + rnd() * 140; const s = new THREE.Sprite(new THREE.SpriteMaterial({map: puff, color: i % 4 ? '#0a0818' : '#1b1240', transparent: true, opacity: 0.55, depthWrite: false}));
      const base = new THREE.Vector3(Math.cos(a) * r * 1.3, Math.sin(a) * r * 0.75 - 10, -20 - rnd() * 30); s.position.copy(base); s.scale.setScalar(60 + rnd() * 90); root.add(s); fogs.push({s, base, ph: rnd() * 6}); }
    root.traverse((o) => { const m = (o as THREE.Mesh).material as THREE.Material | THREE.Material[] | undefined; if (m) (Array.isArray(m) ? m : [m]).forEach((x) => { (x as any).fog = false; }); });
    return {root, eyes, grin, teeth, fogs};
  }, []);
  const t = w.t, sc = w.scale ?? 1, blink = w.blink ?? 0, nEyes = w.eyes ?? 2;
  b.root.position.set(...(w.p ?? [0, 80, -200])); b.root.scale.setScalar(sc);
  b.eyes.forEach((e, i) => { e.g.visible = i < nEyes; const close = Math.min(1, Math.max(0, i === 2 ? 1 - (w.glow ?? 1) + blink : blink));
    e.lidT.rotation.x = -Math.PI / 2 * (1 - close) - 0.12; e.lidB.rotation.x = Math.PI + Math.PI / 2 * (1 - close) + 0.12;
    if (w.look) { const tgt = new THREE.Vector3(...w.look); e.ball.parent!.updateMatrixWorld(); const local = e.g.worldToLocal(tgt.clone()).normalize();
      e.ball.rotation.set(-Math.asin(local.y) * 0.9, -Math.PI / 2 + Math.atan2(local.x, local.z) * 0.9, 0); }
    (e.halo.material as THREE.SpriteMaterial).opacity = 0.35 * (1 - close) * (w.glow ?? 1); });
  b.grin.visible = (w.grin ?? 1) > 0.01; b.grin.scale.y = 0.4 + 0.6 * (w.grin ?? 1);
  b.teeth.forEach((m, i) => { (m.material as THREE.MeshBasicMaterial).color.setScalar(0.75 + 0.25 * Math.sin(t * 2 + i)); });
  b.fogs.forEach((f) => { f.s.position.set(f.base.x + Math.sin(t * 0.08 + f.ph) * 8, f.base.y + Math.cos(t * 0.06 + f.ph) * 5, f.base.z); (f.s.material as THREE.SpriteMaterial).opacity = 0.55 * (w.fog ?? 1); });
  return <primitive object={b.root} />;
};

/** four impossibly long thin fingers + a thumb, reaching from the sky; knuckles glow faintly */
export const WatcherHand: React.FC<{h: HandP}> = ({h}) => {
  const b = useMemo(() => {
    const root = new THREE.Group(); const human = !!h.skin; const skin = new THREE.MeshStandardMaterial(human ? {color: h.skin, roughness: 0.7} : {color: '#0c0a16', roughness: 0.6, metalness: 0.1, emissive: '#120a26', emissiveIntensity: 0.6});
    const knuck = human ? new THREE.MeshStandardMaterial({color: h.skin, roughness: 0.7}) : new THREE.MeshBasicMaterial({color: '#b8a8ff'}); const fingers: {segs: THREE.Group[]}[] = [];
    const palm = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), skin); palm.scale.set(9, 4, 14); root.add(palm);
    for (let f = 0; f < 5; f++) { const segs: THREE.Group[] = []; let parent: THREE.Object3D = root; const thumb = f === 4;
      const L = thumb ? [9, 8, 7] : [16, 14, 12, 9];
      L.forEach((len, k) => { const g = new THREE.Group(); if (k === 0) g.position.set(thumb ? 8 : -5.5 + f * 3.7, 0, thumb ? 2 : 13); else g.position.set(0, 0, L[k - 1]);
        const r0 = (thumb ? 1.3 : 1.15) * (1 - k * 0.18), m = new THREE.Mesh(new THREE.CylinderGeometry(r0 * 0.8, r0, len, 10), skin); m.rotation.x = Math.PI / 2; m.position.z = len / 2; g.add(m);
        const kn = new THREE.Mesh(new THREE.SphereGeometry(r0 * 1.15, 12, 10), skin); g.add(kn);
        const dot = new THREE.Mesh(new THREE.SphereGeometry(r0 * 0.35, 8, 6), knuck); dot.position.set(0, r0 * 0.95, 0); g.add(dot);
        if (k === L.length - 1) { const nail = new THREE.Mesh(new THREE.ConeGeometry(r0 * 0.7, 4, 6), new THREE.MeshStandardMaterial({color: '#1c1830', roughness: 0.3})); nail.rotation.x = Math.PI / 2; nail.position.z = len + 1.8; g.add(nail); }
        parent.add(g); parent = g; segs.push(g); });
      fingers.push({segs}); }
    root.traverse((o) => { const m = (o as THREE.Mesh).material as THREE.Material | undefined; if (m) (m as any).fog = false; });
    return {root, fingers};
  }, [h.skin]);
  const curl = h.curl ?? 0.25; const base = new THREE.Vector3(...h.base), tip = new THREE.Vector3(...h.tip);
  b.root.position.copy(base); b.root.scale.setScalar(h.scale ?? 1); b.root.lookAt(tip);
  b.fingers.forEach((f, i) => f.segs.forEach((g, k) => { g.rotation.x = curl * (0.35 + k * 0.25) + Math.sin(h.t * 0.9 + i * 0.8 + k) * 0.05; if (k === 0 && i < 4) g.rotation.y = (i - 1.5) * 0.12; }));
  return <primitive object={b.root} />;
};

// ======================================================================================================
// THE MOUNTAIN (day version, 2026-12-13): a crouching giant the size of a mountain behind the town, hazy blue with distance,
// rocky skin with snow on its shoulders and pines on its back, knees up by its ears, impossibly long thin arms resting
// on the ground, and a pale mask-like face with a thin smile. Everyone in town says it's just a mountain.
export type MountainP = {t: number; p?: V; ry?: number; scale?: number; awake?: number; smile?: number; lean?: number; reach?: number; haze?: string};
function rockGeo(r: number, sx: number, sy: number, sz: number, s0: number) {
  const g = new THREE.IcosahedronGeometry(r, 4); const p = g.attributes.position; seed = s0; const col = new Float32Array(p.count * 3); const v = new THREE.Vector3();
  const noise = (x: number, y: number, z: number) => Math.sin(x * 0.21 + s0) * Math.cos(y * 0.17) * 0.5 + Math.sin(z * 0.13 + x * 0.07) * 0.35 + Math.sin(y * 0.5 + z * 0.4) * 0.15;
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const n = noise(v.x, v.y, v.z); v.multiplyScalar(1 + n * 0.14); v.set(v.x * sx, v.y * sy, v.z * sz); p.setXYZ(i, v.x, v.y, v.z); }
  g.computeVertexNormals(); const nr = g.attributes.normal;
  for (let i = 0; i < p.count; i++) { const up = nr.getY(i), y = p.getY(i) / (r * sy); const snow = up > 0.55 && y > 0.15 ? 1 : 0;
    const base = new THREE.Color(snow ? '#eef3fa' : '#5f6f86').lerp(new THREE.Color('#4a5568'), snow ? 0 : Math.max(0, -up) * 0.5); col[i * 3] = base.r; col[i * 3 + 1] = base.g; col[i * 3 + 2] = base.b; }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); return g;
}
function maskTex(open: boolean) {
  const c = document.createElement('canvas'); c.width = 512; c.height = 640; const g = c.getContext('2d')!;
  const gr = g.createRadialGradient(256, 280, 40, 256, 320, 330); gr.addColorStop(0, '#f6f2ea'); gr.addColorStop(1, '#c9c2b4'); g.fillStyle = gr;
  g.beginPath(); g.ellipse(256, 320, 230, 300, 0, 0, Math.PI * 2); g.fill();
  g.strokeStyle = 'rgba(90,80,70,0.25)'; g.lineWidth = 3; for (let i = 0; i < 9; i++) { g.beginPath(); g.moveTo(120 + i * 30, 70 + (i % 3) * 20); g.quadraticCurveTo(140 + i * 28, 140, 110 + i * 33, 190 + (i % 2) * 30); g.stroke(); }   // cracks
  for (const ex of [160, 352]) { if (open) { g.fillStyle = '#0a0810'; g.beginPath(); g.ellipse(ex, 270, 62, 40, 0, 0, Math.PI * 2); g.fill();
      g.fillStyle = '#f0e7c8'; g.beginPath(); g.ellipse(ex, 270, 30, 30, 0, 0, Math.PI * 2); g.fill(); g.fillStyle = '#050308'; g.beginPath(); g.ellipse(ex, 270, 6, 26, 0, 0, Math.PI * 2); g.fill(); }
    else { g.strokeStyle = '#151019'; g.lineWidth = 9; g.beginPath(); g.arc(ex, 250, 55, Math.PI * 0.18, Math.PI * 0.82); g.stroke(); } }
  // the thin, too-wide smile
  g.strokeStyle = '#120d16'; g.lineWidth = 8; g.beginPath(); g.moveTo(70, 430); g.quadraticCurveTo(256, 560, 442, 430); g.stroke();
  g.fillStyle = '#f9f7f2'; for (let i = 0; i < 22; i++) { const k = (i + 0.5) / 22, x = 70 + k * 372, y = 430 + 4 * 130 * k * (1 - k) * 0.95; g.beginPath(); g.moveTo(x - 7, y - 3); g.lineTo(x + 7, y - 3); g.lineTo(x, y + 14); g.closePath(); g.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
export const MountainGiant: React.FC<{m: MountainP}> = ({m}) => {
  const b = useMemo(() => {
    const root = new THREE.Group(); const rock = new THREE.MeshStandardMaterial({vertexColors: true, roughness: 1, flatShading: true});
    const add = (geo: THREE.BufferGeometry, x: number, y: number, z: number, parent: THREE.Object3D = root) => { const o = new THREE.Mesh(geo, rock); o.position.set(x, y, z); parent.add(o); return o; };
    const body = new THREE.Group(); root.add(body);
    add(rockGeo(40, 1.25, 1.0, 0.85, 3), 0, 62, -10, body);           // hunched back
    add(rockGeo(22, 1.0, 0.8, 0.9, 5), -38, 78, 4, body); add(rockGeo(22, 1.0, 0.8, 0.9, 6), 38, 78, 4, body);   // shoulders
    add(rockGeo(20, 0.9, 1.7, 0.9, 8), -46, 52, 26, body); add(rockGeo(20, 0.9, 1.7, 0.9, 9), 46, 52, 26, body); // knees up by the ears
    add(rockGeo(26, 1.4, 0.5, 1.2, 12), 0, 12, 0, body);              // haunches on the ground
    const head = new THREE.Group(); head.position.set(0, 92, 24); body.add(head);
    add(rockGeo(18, 1.0, 1.15, 0.95, 14), 0, 0, 0, head);
    const maskO = maskTex(true), maskC = maskTex(false);
    const mask = new THREE.Mesh(new THREE.SphereGeometry(17, 40, 30, Math.PI / 2 - Math.PI * 0.32, Math.PI * 0.64, Math.PI * 0.12, Math.PI * 0.72), new THREE.MeshStandardMaterial({map: maskC, roughness: 0.55}));
    mask.position.set(0, 0, 3.2); mask.scale.set(1, 1.15, 1); head.add(mask);
    // long thin arms: shoulder -> elbow (high) -> wrist on the ground, with spidery fingers spread on the fields
    const arms: {up: THREE.Mesh; lo: THREE.Mesh; fingers: THREE.Mesh[]; side: number}[] = [];
    for (const side of [-1, 1]) { const up = add(rockGeo(5, 1, 9, 1, 20 + side), 0, 0, 0, body), lo = add(rockGeo(4, 1, 11, 1, 30 + side), 0, 0, 0, body); const fingers: THREE.Mesh[] = [];
      for (let f = 0; f < 5; f++) fingers.push(add(rockGeo(1.6, 1, 11, 1, 40 + f), 0, 0, 0, body)); arms.push({up, lo, fingers, side}); }
    // pines on the back and a few birds that never come close
    const pine = new THREE.MeshStandardMaterial({color: '#3d5a52', roughness: 1, flatShading: true}); seed = 2;
    for (let i = 0; i < 60; i++) { const a = rnd() * Math.PI - Math.PI / 2, y = 70 + rnd() * 34; const tr = new THREE.Mesh(new THREE.ConeGeometry(1.8, 7 + rnd() * 4, 6), pine);
      tr.position.set(Math.sin(a) * 46, y, -10 - Math.cos(a) * 30 + 10); body.add(tr); }
    root.traverse((o) => { const mm = (o as THREE.Mesh).material as THREE.Material | undefined; if (mm) (mm as any).fog = false; });
    return {root, body, head, mask, maskO, maskC, arms};
  }, []);
  const t = m.t, awake = m.awake ?? 0, lean = m.lean ?? 0, reach = m.reach ?? 0;
  b.root.position.set(...(m.p ?? [0, 0, -240])); b.root.rotation.y = m.ry ?? 0; b.root.scale.setScalar(m.scale ?? 1);
  b.body.rotation.x = lean * 0.35 + Math.sin(t * 0.25) * 0.004;
  b.head.rotation.set(-0.15 + awake * 0.2, Math.sin(t * 0.13) * 0.02 * awake, awake * 0.12 * Math.sin(t * 0.4));
  (b.mask.material as THREE.MeshStandardMaterial).map = awake > 0.5 ? b.maskO : b.maskC;
  const V3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
  const seg = (o: THREE.Object3D, a: THREE.Vector3, c: THREE.Vector3, len: number) => { o.position.copy(a.clone().add(c).multiplyScalar(0.5)); o.quaternion.setFromUnitVectors(V3(0, 1, 0), c.clone().sub(a).normalize()); o.scale.set(1, a.distanceTo(c) / len, 1); };
  for (const a of b.arms) { const sh = V3(a.side * 44, 84, 10), wr = V3(a.side * (30 - reach * 10), 2 + reach * 30, 70 + reach * 90), el = V3(a.side * 70, 110 + reach * 10, 40 + reach * 30);
    seg(a.up, sh, el, 90); seg(a.lo, el, wr, 88);
    a.fingers.forEach((f, i) => { const sp = (i - 2) * 0.32 + a.side * 0.2, tip = wr.clone().add(V3(Math.sin(sp) * 34, -1 + reach * 6, Math.cos(sp) * 34)); seg(f, wr, tip, 22); }); }
  return <primitive object={b.root} />;
};
