// INSIDE THE CLOCK TOWER (2026-12-13, Noob W Part 3): a tall brick shaft full of huge brass gears, a swinging pendulum, chains
// and the great bell, lit by warm shafts through slit windows. Built far from the square (origin TOWER_IN) so it never overlaps it.
import React, {useMemo} from 'react';
import * as THREE from 'three';

export const TOWER_IN: [number, number, number] = [300, 0, 0];

function gearGeo(r: number, teeth: number, w: number) {
  const s = new THREE.Shape(), n = teeth * 2;
  for (let i = 0; i <= n * 2; i++) { const a = (i / (n * 2)) * Math.PI * 2, out = Math.floor(i / 2) % 2 === 0, rr = out ? r : r * 0.88;
    const x = Math.cos(a) * rr, y = Math.sin(a) * rr; i === 0 ? s.moveTo(x, y) : s.lineTo(x, y); }
  const hole = new THREE.Path(); hole.absarc(0, 0, r * 0.18, 0, Math.PI * 2, true); s.holes.push(hole);
  for (let k = 0; k < 5; k++) { const a = (k / 5) * Math.PI * 2, h = new THREE.Path(); h.absarc(Math.cos(a) * r * 0.52, Math.sin(a) * r * 0.52, r * 0.2, 0, Math.PI * 2, true); s.holes.push(h); }
  const g = new THREE.ExtrudeGeometry(s, {depth: w, bevelEnabled: true, bevelThickness: 0.04, bevelSize: 0.04, bevelSegments: 1, curveSegments: 6}); g.translate(0, 0, -w / 2); return g;
}
function brickTex() {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d')!; g.fillStyle = '#6a3a2a'; g.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 16) for (let x = (y / 16) % 2 ? -16 : 0; x < 256; x += 32) { g.fillStyle = `hsl(${12 + Math.random() * 8},${35 + Math.random() * 15}%,${22 + Math.random() * 10}%)`; g.fillRect(x + 1, y + 1, 30, 14); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(10, 14); t.colorSpace = THREE.SRGBColorSpace; return t;
}
type Gear = {m: THREE.Mesh; speed: number};
/** spin = how fast the clockwork runs (1 = normal tick, 10+ = wild) ; t = seconds */
export const ClockTowerInside: React.FC<{t: number; spin: number; swing?: number}> = ({t, spin, swing = 1}) => {
  const built = useMemo(() => {
    const root = new THREE.Group(); root.position.set(...TOWER_IN); const gears: Gear[] = [];
    const wall = new THREE.Mesh(new THREE.CylinderGeometry(9, 9, 40, 40, 1, true), new THREE.MeshStandardMaterial({map: brickTex(), side: THREE.BackSide, roughness: 0.95}));
    wall.position.y = 20; wall.receiveShadow = true; root.add(wall);
    const floor = new THREE.Mesh(new THREE.CircleGeometry(9, 40), new THREE.MeshStandardMaterial({color: '#3a2a20', roughness: 0.9})); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; root.add(floor);
    const brass = new THREE.MeshStandardMaterial({color: '#b8862e', metalness: 0.85, roughness: 0.32}), iron = new THREE.MeshStandardMaterial({color: '#2a2622', metalness: 0.7, roughness: 0.45});
    const G: [number, number, number, number, number, THREE.Material][] = [   // x, y, z, radius, speed, material
      [-3.5, 6, -5.5, 3.2, 0.25, brass], [1.2, 8.5, -6, 2.0, -0.4, iron], [4.2, 5, -5.2, 2.6, 0.31, brass], [-1, 13, -6.4, 4.2, -0.19, brass],
      [5.5, 12, -4.5, 1.6, 0.5, iron], [-6, 11, -3, 2.2, -0.36, iron], [2.5, 17.5, -5.5, 3.0, 0.27, brass], [-4.5, 18, -5, 1.8, -0.45, brass]];
    for (const [x, y, z, r, sp, m] of G) { const g = new THREE.Mesh(gearGeo(r, Math.round(r * 7), 0.35), m); g.position.set(x, y, z); g.castShadow = true; g.receiveShadow = true; root.add(g); gears.push({m: g, speed: sp});
      const axle = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.18, 1.4, 12), iron); axle.rotation.x = Math.PI / 2; axle.position.set(x, y, z - 0.4); root.add(axle); }
    // the great bell + chains
    const bellPts = [[0, 0], [1.7, 0], [1.75, 0.2], [1.45, 0.6], [1.15, 1.6], [1.0, 2.6], [0.75, 3.0], [0.0, 3.1]].map(([a, b]) => new THREE.Vector2(a, b));
    const bell = new THREE.Mesh(new THREE.LatheGeometry(bellPts, 40), new THREE.MeshStandardMaterial({color: '#8c6a2e', metalness: 0.9, roughness: 0.28, side: THREE.DoubleSide}));
    bell.position.set(0, 24, -1.5); bell.castShadow = true; root.add(bell);
    for (const x of [-7.5, -6.5, 6.8, 7.6]) { const ch = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 30, 6), iron); ch.position.set(x, 15, -2 + (x > 0 ? 1 : -1)); root.add(ch); }
    // pendulum
    const pend = new THREE.Group(); pend.position.set(0, 21, -2.6); root.add(pend);
    const rod = new THREE.Mesh(new THREE.BoxGeometry(0.12, 15, 0.12), brass); rod.position.y = -7.5; pend.add(rod);
    const bob = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.1, 0.3, 30), brass); bob.rotation.x = Math.PI / 2; bob.position.y = -15; pend.add(bob);
    // wooden stairs spiralling up the wall
    const wood = new THREE.MeshStandardMaterial({color: '#5a3a22', roughness: 0.85});
    for (let i = 0; i < 40; i++) { const a = i * 0.32, st = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.18, 0.9), wood); st.position.set(Math.cos(a) * 7.6, 0.4 + i * 0.55, Math.sin(a) * 7.6); st.rotation.y = -a; st.castShadow = true; root.add(st); }
    // light shafts through slit windows (soft additive planes)
    const shaftM = new THREE.MeshBasicMaterial({color: '#ffd59a', transparent: true, opacity: 0.12, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide});
    for (const [y, a] of [[9, 0.9], [15, -0.6], [20, 2.4]] as [number, number][]) { const sh = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 22), shaftM); sh.position.set(Math.cos(a) * 4, y - 5, Math.sin(a) * 4); sh.rotation.set(0, -a, 0.7); root.add(sh); }
    const sun = new THREE.SpotLight('#ffcf8a', 400, 45, 0.5, 0.6, 1.2); sun.position.set(6, 28, 6); sun.target.position.set(-2, 6, -5); sun.castShadow = true; root.add(sun); root.add(sun.target);
    const fill = new THREE.PointLight('#ff9a4a', 60, 26, 1.4); fill.position.set(0, 6, 3); root.add(fill);
    return {root, gears, pend, bell};
  }, []);
  const ang = (sp: number) => sp * (t * 1.0 + Math.max(0, spin - 1) * t * 0.9);
  for (const g of built.gears) g.m.rotation.z = ang(g.speed) * (1 + spin * 0.6);
  built.pend.rotation.z = Math.sin(t * (1.6 + spin * 0.4)) * 0.35 * swing;
  built.bell.rotation.z = Math.sin(t * 7) * 0.02 * spin;
  return <primitive object={built.root} />;
};
