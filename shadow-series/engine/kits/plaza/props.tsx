// CC0 props from Kenney's Fantasy Town Kit 2.0 (public/plaza/kenney, license in kenney_LICENSE.txt): market stalls, carts, banners,
// lanterns, trees, fences. Loaded once at import (PRELOADS waits for them), then cloned per placement.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {staticFile} from 'remotion';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {PRELOADS} from '../../core/preload';

export type PropName = 'cart' | 'stall' | 'stall-red' | 'stall-green' | 'stall-bench' | 'stall-stool' | 'banner-red' | 'banner-green' | 'lantern'
  | 'tree' | 'tree-high' | 'tree-crooked' | 'fence' | 'fence-broken' | 'wheel' | 'rock-large' | 'hedge' | 'poles';
const NAMES: PropName[] = ['cart', 'stall', 'stall-red', 'stall-green', 'stall-bench', 'stall-stool', 'banner-red', 'banner-green', 'lantern',
  'tree', 'tree-high', 'tree-crooked', 'fence', 'fence-broken', 'wheel', 'rock-large', 'hedge', 'poles'];
const LOADED: Partial<Record<PropName, THREE.Group>> = {};
if (typeof document !== 'undefined') {
  const loader = new GLTFLoader();
  for (const n of NAMES) PRELOADS.push(new Promise<void>((res) => loader.load(staticFile(`plaza/kenney/${n}.glb`), (g) => {
    g.scene.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) { m.castShadow = true; m.receiveShadow = true;
      const mt = m.material as THREE.MeshStandardMaterial; if (mt.map) { mt.map.colorSpace = THREE.SRGBColorSpace; mt.map.magFilter = THREE.NearestFilter; } mt.roughness = 0.85; } });
    LOADED[n] = g.scene; res(); }, undefined, () => res())));
}
export type PropAt = {n: PropName; p: [number, number, number]; ry?: number; s?: number};
/** place CC0 props; s = scale (Kenney units are ~1 m tiles; our characters are ~1.3 m tall, so 2.2 reads well) */
export const KProps: React.FC<{items: PropAt[]}> = ({items}) => {
  const objs = useMemo(() => items.map((it) => { const src = LOADED[it.n]; if (!src) return null; const c = src.clone(true);
    c.position.set(...it.p); c.rotation.y = it.ry ?? 0; c.scale.setScalar(it.s ?? 2.2); return c; }), [items]);
  return <>{objs.map((o, i) => o && <primitive key={i} object={o} />)}</>;
};
