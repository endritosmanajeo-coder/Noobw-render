// GIANT CASTING (2026-12-13): our own huge creepy daylight monsters. Rules: too tall, too thin, almost human, built from
// something ordinary (a crossing guard, a house, a kite, a mother), wrong joints, smiles with no eyes.
import React, {useMemo} from 'react';
import * as THREE from 'three';
type V = [number, number, number];
const V3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
let seed = 1; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
function limb(parent: THREE.Object3D, mat: THREE.Material, a: THREE.Vector3, b: THREE.Vector3, r0: number, r1: number, joint = true) {
  const len = a.distanceTo(b); const m = new THREE.Mesh(new THREE.CylinderGeometry(r1, r0, len, 12), mat);
  m.position.copy(a.clone().add(b).multiplyScalar(0.5)); m.quaternion.setFromUnitVectors(V3(0, 1, 0), b.clone().sub(a).normalize()); parent.add(m);
  if (joint) { const j = new THREE.Mesh(new THREE.SphereGeometry(r1 * 1.25, 12, 10), mat); j.position.copy(b); parent.add(j); }
  return m;
}
function canvasTex(w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
function smile(g: CanvasRenderingContext2D, cx: number, cy: number, w: number, h: number, teeth: number) {
  g.fillStyle = '#120a0e'; g.beginPath(); g.moveTo(cx - w, cy); g.quadraticCurveTo(cx, cy + h * 2.2, cx + w, cy); g.quadraticCurveTo(cx, cy + h * 1.1, cx - w, cy); g.fill();
  g.fillStyle = '#f4efe2'; for (let i = 0; i < teeth; i++) { const k = (i + 0.5) / teeth, x = cx - w + 2 * w * k, y = cy + h * 1.15 * 4 * k * (1 - k) * 0.55;
    g.beginPath(); g.moveTo(x - w / teeth * 0.9, y); g.lineTo(x + w / teeth * 0.9, y); g.lineTo(x, y + h * 0.5); g.closePath(); g.fill(); } }
const SIL = new THREE.MeshBasicMaterial({color: '#07050b'});
/** silhouette mode: everything pure black except parts marked userData.glow (eyes, smiles, windows) */
export const silify = (root: THREE.Object3D) => root.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh && !m.userData.glow) m.material = SIL; });
const glow = <T extends THREE.Object3D>(o: T) => { o.userData.glow = true; return o; };
const noFog = (root: THREE.Object3D) => root.traverse((o) => { const m = (o as THREE.Mesh).material as THREE.Material | undefined; if (m) (m as any).fog = false; });

/** 1. THE CROSSING GUARD: 55 m, yellow raincoat, legs that bend backwards, a STOP sign, a face that is only a smile */
export const CrossingGuard: React.FC<{t: number; p: V; ry?: number; tilt?: number; sil?: boolean}> = ({t, p, ry = 0, tilt = 0, sil = false}) => {
  const b = useMemo(() => {
    const root = new THREE.Group(); const coat = new THREE.MeshStandardMaterial({color: '#e8c21c', roughness: 0.45}); const skin = new THREE.MeshStandardMaterial({color: '#d9cfc4', roughness: 0.8});
    const dark = new THREE.MeshStandardMaterial({color: '#1d1b22', roughness: 0.9});
    for (const s of [-1, 1]) { limb(root, dark, V3(s * 3, 30, 0), V3(s * 4, 17, 6), 1.6, 1.1); limb(root, dark, V3(s * 4, 17, 6), V3(s * 4, 4, -3), 1.1, 0.8); limb(root, dark, V3(s * 4, 4, -3), V3(s * 4, 0.6, 3), 0.8, 0.7); }
    const body = new THREE.Mesh(new THREE.CylinderGeometry(3.2, 7.5, 24, 16), coat); body.position.y = 40; root.add(body);
    const head = new THREE.Group(); head.position.set(0, 55, 1); root.add(head);
    const hood = new THREE.Mesh(new THREE.SphereGeometry(4.6, 24, 18, 0, Math.PI * 2, 0, Math.PI * 0.62), coat); hood.position.z = -0.6; head.add(hood);
    const face = new THREE.Mesh(new THREE.SphereGeometry(3.8, 32, 24), new THREE.MeshStandardMaterial({roughness: 0.7, map: canvasTex(512, 256, (g) => { g.fillStyle = '#e3d9cd'; g.fillRect(0, 0, 512, 256); smile(g, 256, 120, 120, 34, 16); })}));
    face.rotation.y = -Math.PI / 2; face.scale.set(1, 1.25, 1); head.add(glow(face));
    for (const s of [-1, 1]) { limb(root, coat, V3(s * 3.5, 50, 0), V3(s * 6, 36, 3), 1.2, 0.9); limb(root, skin, V3(s * 6, 36, 3), V3(s * 5, 20, 5), 0.8, 0.6);
      for (let f = 0; f < 4; f++) limb(root, skin, V3(s * 5, 20, 5), V3(s * (5 + (f - 1.5) * 0.7), 14 - f * 0.4, 5.5), 0.25, 0.15); }
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 30, 8), new THREE.MeshStandardMaterial({color: '#9aa0a8', metalness: 0.7, roughness: 0.3})); pole.position.set(6, 27, 5.2); root.add(pole);
    const sign = new THREE.Mesh(new THREE.CylinderGeometry(5, 5, 0.4, 8), [new THREE.MeshStandardMaterial({color: '#c21d1d'}), new THREE.MeshStandardMaterial({color: '#c21d1d', map: canvasTex(256, 256, (g) => { g.fillStyle = '#c21d1d'; g.fillRect(0, 0, 256, 256); g.fillStyle = '#fff'; g.font = 'bold 72px sans-serif'; g.textAlign = 'center'; g.fillText('STOP', 128, 152); })}), new THREE.MeshStandardMaterial({color: '#c21d1d'})]);
    sign.rotation.set(Math.PI / 2, 0, Math.PI / 8); sign.position.set(6, 44, 5.6); root.add(sign);
    if (sil) silify(root); noFog(root); return {root, head};
  }, [sil]);
  b.root.position.set(...p); b.root.rotation.y = ry; b.head.rotation.z = tilt + Math.sin(t * 0.4) * 0.03;
  return <primitive object={b.root} />;
};

/** 2. THE TALL HOUSE: an ordinary house whose windows watch you, standing on four impossibly long human legs */
export const TallHouse: React.FC<{t: number; p: V; ry?: number; look?: number; sil?: boolean}> = ({t, p, ry = 0, look = 0, sil = false}) => {
  const b = useMemo(() => {
    const root = new THREE.Group(); const skin = new THREE.MeshStandardMaterial({color: '#cdb8a6', roughness: 0.75});
    for (const [x, z] of [[-4, -3], [4, -3], [-4, 3], [4, 3]]) { const knee = V3(x * 1.9, 20, z * 1.6);
      limb(root, skin, V3(x, 34, z), knee, 1.1, 0.8); limb(root, skin, knee, V3(x * 1.4, 1.2, z * 1.3), 0.8, 0.55);
      const foot = new THREE.Mesh(new THREE.SphereGeometry(1, 12, 8), skin); foot.scale.set(1.1, 0.5, 2.2); foot.position.set(x * 1.4, 0.6, z * 1.3 + 1); root.add(foot); }
    const house = new THREE.Group(); house.position.y = 40; root.add(house);
    const wall = new THREE.MeshStandardMaterial({color: '#b9c3c9', roughness: 0.85}); const box = new THREE.Mesh(new THREE.BoxGeometry(14, 11, 10), wall); house.add(box);
    const roof = new THREE.Mesh(new THREE.ConeGeometry(11, 7, 4), new THREE.MeshStandardMaterial({color: '#5a3a33', roughness: 0.8})); roof.rotation.y = Math.PI / 4; roof.position.y = 9; house.add(roof);
    const chim = new THREE.Mesh(new THREE.BoxGeometry(1.6, 5, 1.6), new THREE.MeshStandardMaterial({color: '#6b4a3e'})); chim.position.set(3.5, 10, -1); house.add(chim);
    const eyes: THREE.Mesh[] = [];
    for (const s of [-1, 1]) { const frame = new THREE.Mesh(new THREE.BoxGeometry(4, 3.4, 0.5), new THREE.MeshStandardMaterial({color: '#f4f2ee'})); frame.position.set(s * 3.5, 1.8, 5.05); house.add(frame);
      const pane = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 2.8), new THREE.MeshBasicMaterial({color: '#f1e6b8'})); pane.position.set(s * 3.5, 1.8, 5.32); house.add(glow(pane));
      const pupil = new THREE.Mesh(new THREE.CircleGeometry(0.75, 24), new THREE.MeshBasicMaterial({color: '#0a0608'})); pupil.position.set(s * 3.5, 1.6, 5.34); house.add(glow(pupil)); eyes.push(pupil); }
    const door = new THREE.Mesh(new THREE.PlaneGeometry(4.6, 3.6), new THREE.MeshBasicMaterial({map: canvasTex(256, 200, (g) => { g.fillStyle = '#3a2620'; g.fillRect(0, 0, 256, 200); smile(g, 128, 40, 110, 40, 12); })}));
    door.position.set(0, -3.4, 5.33); house.add(door);
    if (sil) silify(root); noFog(root); return {root, house, eyes};
  }, [sil]);
  b.root.position.set(...p); b.root.rotation.y = ry; b.house.rotation.z = Math.sin(t * 0.7) * 0.02; b.eyes.forEach((e, i) => { e.position.x = (i ? 1 : -1) * 3.5 + look * 1.1; });
  return <primitive object={b.root} />;
};

/** 3. THE KITE: a paper face as big as a field, flying on a string a child is still holding; its tail is a chain of small hands */
export const GiantKite: React.FC<{t: number; p: V; anchor: V; sil?: boolean}> = ({t, p, anchor, sil = false}) => {
  const b = useMemo(() => {
    const root = new THREE.Group();
    const shape = new THREE.Shape(); shape.moveTo(0, 16); shape.lineTo(11, 0); shape.lineTo(0, -20); shape.lineTo(-11, 0); shape.closePath();
    const tex = canvasTex(512, 512, (g) => { g.fillStyle = '#efe6d2'; g.fillRect(0, 0, 512, 512); g.strokeStyle = 'rgba(120,80,60,0.35)'; g.lineWidth = 4; g.beginPath(); g.moveTo(256, 0); g.lineTo(256, 512); g.moveTo(0, 230); g.lineTo(512, 230); g.stroke();
      g.fillStyle = '#100a0c'; g.beginPath(); g.ellipse(190, 190, 26, 36, 0, 0, 7); g.ellipse(322, 190, 26, 36, 0, 0, 7); g.fill(); smile(g, 256, 290, 150, 44, 18);
      g.strokeStyle = '#7a2a2a'; g.lineWidth = 3; for (let i = 0; i < 14; i++) { g.beginPath(); g.moveTo(120 + i * 20, 330); g.lineTo(124 + i * 20, 344); g.stroke(); } });
    const geo = new THREE.ShapeGeometry(shape); const uv = geo.attributes.uv; const pos = geo.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, (pos.getX(i) + 11) / 22, (pos.getY(i) + 20) / 36);
    const kite = glow(new THREE.Mesh(geo, new THREE.MeshStandardMaterial({map: tex, side: THREE.DoubleSide, roughness: 0.9}))); root.add(kite);
    const skin = new THREE.MeshStandardMaterial({color: '#d6c6b6', roughness: 0.8}); const tail: THREE.Group[] = [];
    for (let i = 0; i < 12; i++) { const g = new THREE.Group(); const palm = new THREE.Mesh(new THREE.SphereGeometry(0.9, 10, 8), skin); palm.scale.set(1, 1.2, 0.4); g.add(palm);
      for (let f = 0; f < 4; f++) { const fi = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.18, 1.4, 6), skin); fi.position.set((f - 1.5) * 0.42, -1.4, 0); g.add(fi); } root.add(g); tail.push(g); }
    const line = new THREE.Line(new THREE.BufferGeometry().setFromPoints([V3(0, 0, 0), V3(0, 0, 0)]), new THREE.LineBasicMaterial({color: '#f6f6f6'})); root.add(line);
    if (sil) silify(root); noFog(root); return {root, kite, tail, line};
  }, [sil]);
  const P = V3(...p); b.kite.position.copy(P); b.kite.rotation.set(-0.2 + Math.sin(t * 0.9) * 0.05, 0, Math.sin(t * 0.6) * 0.12);
  b.tail.forEach((g, i) => { g.position.set(P.x + Math.sin(t * 1.4 - i * 0.6) * (1 + i * 0.5), P.y - 20 - i * 3.2, P.z - i * 0.6); g.rotation.z = Math.sin(t * 2 - i) * 0.4; });
  b.line.geometry.setFromPoints([P.clone().add(V3(0, -20, 0)), V3(...anchor)]);
  return <primitive object={b.root} />;
};

/** 4. THE TALL MOTHER: a woman in a grey nightgown as tall as the church, arms down to the ground, head tilted all the way sideways, hair over the face, one eye showing */
export const TallMother: React.FC<{t: number; p: V; ry?: number; tilt?: number; sil?: boolean}> = ({t, p, ry = 0, tilt = 1.45, sil = false}) => {
  const b = useMemo(() => {
    const root = new THREE.Group(); const gown = new THREE.MeshStandardMaterial({color: '#9fa3a8', roughness: 0.95, side: THREE.DoubleSide}); const skin = new THREE.MeshStandardMaterial({color: '#e2d8d0', roughness: 0.7});
    const pts = [[0.1, 0], [7, 0], [6.2, 8], [4.2, 22], [3.2, 34], [3.6, 40], [2.2, 44], [0, 44.5]].map(([a, c]) => new THREE.Vector2(a, c));
    const body = new THREE.Mesh(new THREE.LatheGeometry(pts, 32), gown); root.add(body);
    for (const s of [-1, 1]) { limb(root, skin, V3(s * 3.4, 41, 0), V3(s * 5.5, 24, 1.5), 0.8, 0.6); limb(root, skin, V3(s * 5.5, 24, 1.5), V3(s * 6, 5, 3), 0.6, 0.45);
      for (let f = 0; f < 4; f++) limb(root, skin, V3(s * 6, 5, 3), V3(s * (6 + (f - 1.5) * 0.6), 0.3, 3.8), 0.16, 0.1); }
    const neck = new THREE.Group(); neck.position.set(0, 44.5, 0); root.add(neck);
    limb(neck, skin, V3(0, 0, 0), V3(0, 5, 0.4), 0.8, 0.7);
    const head = new THREE.Group(); head.position.set(0, 7.5, 0.6); neck.add(head);
    const skull = new THREE.Mesh(new THREE.SphereGeometry(2.6, 24, 18), skin); skull.scale.set(0.9, 1.15, 0.95); head.add(skull);
    const eye = new THREE.Mesh(new THREE.SphereGeometry(0.42, 16, 12), new THREE.MeshBasicMaterial({color: '#f6f2e8'})); eye.position.set(0.9, 0.5, 2.2); head.add(glow(eye));
    const pup = new THREE.Mesh(new THREE.SphereGeometry(0.2, 12, 10), new THREE.MeshBasicMaterial({color: '#050305'})); pup.position.set(0.95, 0.5, 2.55); head.add(pup);
    const hairM = new THREE.MeshStandardMaterial({color: '#0b090c', roughness: 0.6}); seed = 5;
    for (let i = 0; i < 70; i++) { const a = rnd() * Math.PI * 2, len = 9 + rnd() * 10; const st = V3(Math.cos(a) * 2.2, 2.2, Math.sin(a) * 2.0);
      if (Math.sin(a) > 0.2 && Math.cos(a) > 0.1 && i % 3) continue;   // a gap where the one eye looks out
      limb(head, hairM, st, st.clone().add(V3(Math.cos(a) * 0.8, -len, Math.sin(a) * 0.8 + 0.6)), 0.22, 0.12, false); }
    if (sil) silify(root); noFog(root); return {root, neck, head};
  }, [sil]);
  b.root.position.set(...p); b.root.rotation.y = ry; b.neck.rotation.z = 0.12; b.head.rotation.z = tilt + Math.sin(t * 0.5) * 0.04;
  return <primitive object={b.root} />;
};
