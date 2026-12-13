// SHADOW BEAST (2026-12-13, Noob W shadow series): an ancient giant made of living darkness.
// Long thin body, very long arms with four long fingers, a narrow head with two warm gold eyes, a crown of thin spikes,
// faint glowing symbols on the chest, smoke drifting off the whole silhouette. Pose: kneeling, one hand flat on the ground.
// Local frame: faces +z, origin on the ground between the knees. Metres. Kneeling head height ~12 m.
import React, {useMemo} from 'react';
import * as THREE from 'three';

export type BeastP = {
  p: [number, number, number]; ry: number; t: number;
  rise?: number;      // 0 = sunk under the ground .. 1 = fully out (emergence)
  bow?: number;       // 0 = upright kneel .. 1 = head lowered to the boy
  eyes?: number;      // 0 closed .. 1 open
  headTurn?: number;  // radians, head yaw
  scale?: number;
};

type V = [number, number, number];
const BODY = '#06060b';
const v3 = (a: V) => new THREE.Vector3(...a);

/** a tapered limb between two points (cylinder with rounded ends) */
function limb(g: THREE.Group, m: THREE.Material, a: V, b: V, ra: number, rb: number) {
  const A = v3(a), B = v3(b), d = B.clone().sub(A), L = d.length();
  const c = new THREE.Mesh(new THREE.CylinderGeometry(rb, ra, L, 14, 1), m);
  c.position.copy(A).addScaledVector(d, 0.5); c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
  g.add(c);
  for (const [p, r] of [[A, ra], [B, rb]] as [THREE.Vector3, number][]) { const s = new THREE.Mesh(new THREE.SphereGeometry(r, 14, 10), m); s.position.copy(p); g.add(s); }
}

const SMOKE_TMP = new THREE.Vector3();
/** a soft round smoke puff texture */
function puffTex() {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d')!;
  const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,0.9)'); r.addColorStop(0.5, 'rgba(255,255,255,0.35)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, 128, 128); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

/** glowing symbols painted on a transparent canvas (rings, ticks, a vertical rune line) */
function runeTex() {
  const c = document.createElement('canvas'); c.width = 256; c.height = 384; const g = c.getContext('2d')!;
  g.strokeStyle = '#ffc15a'; g.lineCap = 'round'; g.shadowColor = '#ffb040'; g.shadowBlur = 10;
  g.lineWidth = 7; g.beginPath(); g.arc(128, 150, 62, 0, Math.PI * 2); g.stroke();
  g.lineWidth = 4; g.beginPath(); g.arc(128, 150, 36, 0.4, Math.PI * 1.6); g.stroke();
  g.lineWidth = 6; g.beginPath(); g.moveTo(128, 220); g.lineTo(128, 360); g.stroke();
  for (let i = 0; i < 4; i++) { const y = 240 + i * 30, w = 30 - i * 5; g.beginPath(); g.moveTo(128 - w, y); g.lineTo(128 + w, y + 8); g.stroke(); }
  for (let i = 0; i < 6; i++) { const a = (i / 6) * Math.PI * 2; g.beginPath(); g.moveTo(128 + Math.cos(a) * 74, 150 + Math.sin(a) * 74); g.lineTo(128 + Math.cos(a) * 92, 150 + Math.sin(a) * 92); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

type Rig = {hands: THREE.Group[]; root: THREE.Group; torso: THREE.Group; head: THREE.Group; eyes: THREE.Mesh[]; eyeLight: THREE.PointLight; fingersR: THREE.Group[]; fingersL: THREE.Group[];
  smoke: {s: THREE.Sprite; base: THREE.Vector3; ph: number; sp: number; sz: number}[]; runes: THREE.MeshBasicMaterial};

function build(): Rig {
  const root = new THREE.Group();
  const m = new THREE.MeshStandardMaterial({color: BODY, roughness: 0.95, metalness: 0, emissive: '#120a22', emissiveIntensity: 0.35});
  // legs: left knee on the ground (kneeling), right foot planted with the knee up
  const legs = new THREE.Group(); root.add(legs);
  limb(legs, m, [-1.3, 4.0, -1.4], [-1.5, 0.55, 1.9], 0.95, 0.7);   // left thigh down to the knee on the ground
  limb(legs, m, [-1.5, 0.55, 1.9], [-1.6, 0.4, -3.0], 0.7, 0.45);  // left shin lying back
  limb(legs, m, [1.3, 4.0, -1.4], [2.3, 4.6, 2.6], 0.95, 0.7);     // right thigh forward to the raised knee
  limb(legs, m, [2.3, 4.6, 2.6], [2.4, 0.35, 2.9], 0.7, 0.5);      // right shin down to the foot
  const foot = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.6, 2.4), m); foot.position.set(2.4, 0.3, 3.5); legs.add(foot);
  // torso (pivots at the hips so it can bow forward)
  const torso = new THREE.Group(); torso.position.set(0, 4.0, -1.4); root.add(torso);
  const hips = new THREE.Mesh(new THREE.CylinderGeometry(1.7, 1.5, 1.6, 16), m); hips.position.y = 0.3; torso.add(hips);
  const chestG = new THREE.CylinderGeometry(2.7, 1.5, 6.4, 18, 4); chestG.scale(1, 1, 0.62);
  const chest = new THREE.Mesh(chestG, m); chest.position.y = 3.9; torso.add(chest);
  // ribs: a few raised ridges so the body is not a smooth tube
  for (let i = 0; i < 4; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(1.8 + i * 0.22, 0.09, 6, 30, Math.PI * 0.9), m); r.position.set(0, 2.6 + i * 0.85, 0.25); r.rotation.set(0, 0, Math.PI * 0.05 + Math.PI * 0.05); r.scale.set(1, 0.55, 0.62); torso.add(r); }
  // glowing runes on the chest
  const runes = new THREE.MeshBasicMaterial({map: runeTex(), transparent: true, depthWrite: false, toneMapped: false, color: new THREE.Color(1, 1, 1), opacity: 0.85});
  const rp = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 3.3), runes); rp.position.set(0, 4.3, 1.08); torso.add(rp);
  // shoulders + neck
  for (const sx of [-1, 1]) { const s = new THREE.Mesh(new THREE.SphereGeometry(1.35, 16, 12), m); s.position.set(sx * 3.0, 6.8, -0.1); s.scale.set(1, 0.85, 0.95); torso.add(s); }
  // spikes down the hunched back
  for (let i = 0; i < 6; i++) { const sp = new THREE.Mesh(new THREE.ConeGeometry(0.22, 1.1 + (i % 2) * 0.5, 8), m); sp.position.set(0, 2.2 + i * 0.95, -1.0 - Math.sin(i / 5 * Math.PI) * 0.35); sp.rotation.x = -1.1; torso.add(sp); }
  limb(torso, m, [0, 7.0, 0], [0, 8.2, 0.7], 0.75, 0.6);
  // head: narrow and long, tilted down; crown of thin spikes; eyes
  const head = new THREE.Group(); head.position.set(0, 8.3, 0.8); torso.add(head);
  const skull = new THREE.Mesh(new THREE.SphereGeometry(1.0, 20, 16), m); skull.scale.set(1.05, 1.45, 1.15); skull.position.set(0, 0.8, 0.2); head.add(skull);
  const jaw = new THREE.Mesh(new THREE.ConeGeometry(0.75, 1.6, 14), m); jaw.rotation.x = Math.PI; jaw.position.set(0, -0.2, 0.45); jaw.scale.set(1, 1, 0.8); head.add(jaw);
  for (let i = 0; i < 7; i++) { const a = -0.95 + (i / 6) * 1.9, h = 1.3 + (1 - Math.abs(a)) * 1.4;
    const sp = new THREE.Mesh(new THREE.ConeGeometry(0.2, h * 1.7, 8), m); sp.position.set(Math.sin(a) * 0.9, 1.9 + h * 0.6, -0.3 + Math.cos(a) * -0.15); sp.rotation.set(-0.35, 0, -a * 0.55); head.add(sp); }
  const eyeM = new THREE.MeshBasicMaterial({color: new THREE.Color('#ffc24d').multiplyScalar(4), toneMapped: false});
  const eyes: THREE.Mesh[] = [];
  for (const sx of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.2, 16, 10), eyeM); e.scale.set(1.6, 0.55, 0.4); e.position.set(sx * 0.42, 0.85, 1.32); e.rotation.z = sx * -0.25; head.add(e); eyes.push(e); }
  const eyeLight = new THREE.PointLight('#ffbe55', 30, 14, 1.6); eyeLight.position.set(0, 0.8, 2.2); head.add(eyeLight);
  // arms: right arm reaches down, hand flat on the ground in front; left forearm rests on the raised knee
  const fingersR: THREE.Group[] = [], fingersL: THREE.Group[] = [], hands: THREE.Group[] = [];
  const arm = (sx: number, el: V, wr: V, palmUp: boolean, out: THREE.Group[]) => {
    const sh: V = [sx * 3.1, 6.6, 0];
    limb(torso, m, sh, el, 0.8, 0.55); limb(torso, m, el, wr, 0.55, 0.42);
    const hand = new THREE.Group(); hand.position.set(...wr); torso.add(hand); hands.push(hand);
    const palm = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.35, 1.2), m); hand.add(palm);
    for (let i = 0; i < 4; i++) { const f = new THREE.Group(); f.position.set(-0.42 + i * 0.28, 0, 0.55); f.rotation.y = (-0.25 + i * 0.17) * sx; hand.add(f);
      const len = i === 0 || i === 3 ? 1.5 : 1.9;
      limb(f, m, [0, 0, 0], [0, 0, len * 0.55], 0.12, 0.1); const tip = new THREE.Group(); tip.position.set(0, 0, len * 0.55); f.add(tip);
      limb(tip, m, [0, 0, 0], [0, -0.15, len * 0.45], 0.1, 0.05); out.push(f); }
    if (palmUp) hand.rotation.x = 0.2;
  };
  // v2: BOTH hands flat on the ground far in front (a giant crouching on all fours). Wrists solved for the base bow (torso tilt ~0.39 rad):
  // world wrist (+-3.3, 0.3, 6.0 / 4.5) -> torso-local below. Palms are counter-rotated in pose() so they stay flat.
  arm(1, [4.4, 3.0, 4.6], [3.1, -0.61, 8.26], false, fingersR);
  arm(-1, [-4.5, 2.8, 3.8], [-3.6, -1.18, 6.87], false, fingersL);
  // smoke puffs around the silhouette
  const tex = puffTex(), smoke: Rig['smoke'] = [];
  let seed = 3; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  for (let i = 0; i < 120; i++) {
    const sm = new THREE.SpriteMaterial({map: tex, color: i % 5 === 0 ? '#2a1a44' : '#0b0912', transparent: true, depthWrite: false, opacity: 0.0});
    const s = new THREE.Sprite(sm); const low = i < 50, y = low ? rnd() * 2.5 : rnd() * 12.5, r = low ? 3 + rnd() * 5 : 2.2 + rnd() * 2.6 - y * 0.08, a = rnd() * Math.PI * 2;
    const base = new THREE.Vector3(Math.cos(a) * r, y, Math.sin(a) * r * 0.7 - 0.3); root.add(s);
    // 2026-12-13: puffs fade out near the camera so they never blank the frame
    s.onBeforeRender = (_r, _s, cam) => { const d = cam.position.distanceTo(s.getWorldPosition(SMOKE_TMP)) - s.scale.x * 0.5; sm.opacity = (s.userData.op ?? 0) * Math.min(1, Math.max(0, (d - 1.5) / 4)); };
    smoke.push({s, base, ph: rnd() * 10, sp: 0.25 + rnd() * 0.35, sz: (low ? 2.6 : 1.6) + rnd() * 2.4});
  }
  return {hands, root, torso, head, eyes, eyeLight, fingersR, fingersL, smoke, runes};
}

function pose(r: Rig, b: BeastP) {
  const t = b.t, rise = b.rise ?? 1, bow = b.bow ?? 1, eyes = b.eyes ?? 1, sc = b.scale ?? 1;
  r.root.position.set(b.p[0], b.p[1] - (1 - rise) * 15 * sc, b.p[2]); r.root.rotation.set(0, b.ry, 0); r.root.scale.setScalar(sc);
  const breathe = Math.sin(t * 1.3) * 0.02;
  r.torso.rotation.x = 0.12 + bow * 0.32 + breathe; r.torso.scale.set(1 + breathe * 0.6, 1, 1 + breathe * 0.6);
  r.head.rotation.set(0.25 + bow * 0.35 + Math.sin(t * 0.7) * 0.03, (b.headTurn ?? 0) + Math.sin(t * 0.45) * 0.06, Math.sin(t * 0.37) * 0.04);
  for (const e of r.eyes) e.scale.y = 0.55 * Math.max(0.04, eyes);
  r.eyeLight.intensity = 30 * eyes;
  r.fingersR.forEach((f, i) => { f.rotation.x = 0.1 + Math.sin(t * 2.1 + i * 1.3) * 0.08; });
  r.fingersL.forEach((f, i) => { f.rotation.x = 0.35 + Math.sin(t * 1.7 + i) * 0.12; });
  r.runes.opacity = (0.55 + 0.3 * Math.sin(t * 1.9)) * eyes;
  for (const p of r.smoke) { const k = ((t * p.sp + p.ph) % 3) / 3;   // each puff drifts up and fades in a 3-unit loop
    p.s.position.set(p.base.x * (1 + k * 0.25), p.base.y + k * 2.2, p.base.z * (1 + k * 0.25)); p.s.scale.setScalar(p.sz * (0.7 + k * 0.9));
    p.s.userData.op = 0.8 * Math.sin(k * Math.PI) * rise; }
  for (const h of r.hands) h.rotation.x = -r.torso.rotation.x;   // palms stay flat on the ground
}

export const ShadowBeast: React.FC<{b: BeastP}> = ({b}) => {
  const rig = useMemo(() => build(), []);
  pose(rig, b);
  return <primitive object={rig.root} />;
};

/** the boy's shadow on the ground, shaped like the beast (flat silhouette with two gold dots for eyes).
 *  p = the boy's feet, dir = yaw the shadow points to (away from the light), len = length in metres */
export const BeastShadowDecal: React.FC<{p: [number, number, number]; dir: number; len: number; eyes?: number; opacity?: number}> = ({p, dir, len, eyes = 1, opacity = 0.92}) => {
  const geo = useMemo(() => {
    const s = new THREE.Shape(); const P: [number, number][] = [[-0.12, 0], [-0.35, 0.18], [-0.55, 0.42], [-1.05, 0.38], [-1.25, 0.62], [-0.75, 0.6], [-0.5, 0.66],
      [-0.42, 0.8], [-0.3, 0.86], [-0.34, 0.97], [-0.2, 0.92], [-0.12, 1.02], [0, 0.94], [0.12, 1.02], [0.2, 0.92], [0.34, 0.97], [0.3, 0.86], [0.42, 0.8],
      [0.5, 0.66], [0.75, 0.6], [1.25, 0.62], [1.05, 0.38], [0.55, 0.42], [0.35, 0.18], [0.12, 0]];
    s.moveTo(P[0][0], P[0][1]); for (const q of P.slice(1)) s.lineTo(q[0], q[1]); s.closePath();
    const g = new THREE.ShapeGeometry(s, 4); g.rotateX(-Math.PI / 2); g.scale(1, 1, -1); return g;   // lies flat, grows along +z
  }, []);
  const mat = useMemo(() => new THREE.MeshBasicMaterial({color: '#05040a', transparent: true, opacity, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2}), [opacity]);
  const eye = useMemo(() => new THREE.MeshBasicMaterial({color: new THREE.Color('#ffc24d').multiplyScalar(3), toneMapped: false}), []);
  const glowM = useMemo(() => new THREE.MeshBasicMaterial({color: new THREE.Color('#7a4cff').multiplyScalar(1.6), transparent: true, opacity: 0.35, depthWrite: false, toneMapped: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -1}), []);
  return (<group position={[p[0], p[1] + 0.03, p[2]]} rotation={[0, dir, 0]} scale={[len * 0.8, 1, len]}>
    <mesh geometry={geo} scale={[1.05, 1, 1.025]} position={[0, -0.005, -0.01]} material={glowM} renderOrder={1} />
    <mesh geometry={geo} material={mat} renderOrder={2} position={[0, 0.004, 0]} />
    {[-0.07, 0.07].map((x) => <mesh key={x} position={[x, 0.01, 0.86]} rotation={[-Math.PI / 2, 0, 0]} scale={[1.6, eyes * 0.6 + 0.02, 1]} material={eye} renderOrder={3}><circleGeometry args={[0.03, 12]} /></mesh>)}
  </group>);
};

/** a person's shadow that peels off and RUNS away across the ground (Part 3). Flat silhouette lying along +z from the feet;
 *  k = 0 attached .. 1+ running (distance grows), legs flicker while running. crest = Blaze's spiky hair. */
export const RunningShadow: React.FC<{p: [number, number, number]; dir: number; len: number; k: number; t: number; crest?: boolean}> = ({p, dir, len, k, t, crest}) => {
  const geo = useMemo(() => {
    const s = new THREE.Shape(); const P: [number, number][] = [[-0.12, 0], [-0.13, 0.45], [-0.22, 0.47], [-0.24, 0.8], [-0.1, 0.82], [-0.12, 0.88], [-0.11, 1.0],
      [0.11, 1.0], [0.12, 0.88], [0.1, 0.82], [0.24, 0.8], [0.22, 0.47], [0.13, 0.45], [0.12, 0], [0.02, 0], [0.0, 0.4], [-0.02, 0]];
    if (crest) P.splice(7, 0, [-0.05, 1.1], [0, 1.0], [0.05, 1.12]);
    s.moveTo(P[0][0], P[0][1]); for (const q of P.slice(1)) s.lineTo(q[0], q[1]); s.closePath();
    const g = new THREE.ShapeGeometry(s, 2); g.rotateX(-Math.PI / 2); g.scale(1, 1, -1); return g;
  }, [crest]);
  const mat = useMemo(() => new THREE.MeshBasicMaterial({color: '#05040a', transparent: true, opacity: 0.92, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2}), []);
  const run = Math.max(0, k), dist = run * run * 2.5 + run * 4, flick = run > 0 ? 1 + 0.18 * Math.sin(t * 28) : 1;
  const x = p[0] + Math.sin(dir) * dist, z = p[2] + Math.cos(dir) * dist;
  return <mesh geometry={geo} material={mat} position={[x, p[1] + 0.025, z]} rotation={[0, dir, 0]} scale={[len * 0.9 * flick, 1, len * (1 + Math.min(run, 1) * 0.15)]} renderOrder={2} />;
};
