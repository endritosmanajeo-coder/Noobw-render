// PHOTO WORLD (2026-12-13): a real 360° photo (Poly Haven, CC0) as the world around the camera, plus an invisible ground
// that only catches shadows, so our 3D creatures stand on the real grass. The photo sphere follows the camera (no parallax).
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {staticFile} from 'remotion';
import {preloadImage} from '../../core/preload';
const IMG: Record<string, HTMLImageElement> = typeof document !== 'undefined' ? {meadow: preloadImage(staticFile('field/meadow.jpg')), sky: preloadImage(staticFile('field/sky.jpg'))} : {};
export const PhotoWorld: React.FC<{cam: THREE.Vector3; name?: 'meadow' | 'sky'; rot?: number; tint?: string; shadow?: number}> = ({cam, name = 'meadow', rot = 0, tint = '#ffffff', shadow = 0.45}) => {
  const b = useMemo(() => {
    const t = new THREE.Texture(IMG[name]); t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true;
    const sphere = new THREE.Mesh(new THREE.SphereGeometry(380, 64, 32), new THREE.MeshBasicMaterial({map: t, side: THREE.BackSide, fog: false, toneMapped: false, color: tint}));
    sphere.scale.x = -1; sphere.renderOrder = -10;
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(800, 800), new THREE.ShadowMaterial({opacity: shadow})); ground.rotation.x = -Math.PI / 2; ground.position.y = 0.01; ground.receiveShadow = true;
    return {sphere, ground};
  }, [name, tint, shadow]);
  b.sphere.position.copy(cam); b.sphere.rotation.y = rot;
  return <><primitive object={b.sphere} /><primitive object={b.ground} /></>;
};

/** DUSK SKY (2026-12-13): a big painted gradient sky, orange at the horizon to deep violet overhead, a low swollen sun,
 *  so anything tall between the camera and the sun reads as a black silhouette. k: 0 = golden hour, 1 = late dusk. */
export const DuskSky: React.FC<{k?: number; sunAz?: number}> = ({k = 0.5, sunAz = 0}) => {
  const b = useMemo(() => {
    const c = document.createElement('canvas'); c.width = 16; c.height = 512; const g = c.getContext('2d')!;
    const gr = g.createLinearGradient(0, 0, 0, 512);
    const A = k < 0.5 ? ['#3b2d6b', '#9a5c9c', '#ff9d5c', '#ffd08a'] : ['#140f33', '#4a2a6b', '#d4556a', '#ff8a4a'];
    gr.addColorStop(0, A[0]); gr.addColorStop(0.32, A[1]); gr.addColorStop(0.47, A[2]); gr.addColorStop(0.5, A[3]); gr.addColorStop(0.56, '#6a4a5a'); gr.addColorStop(1, '#2a2030');
    g.fillStyle = gr; g.fillRect(0, 0, 16, 512);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    const sky = new THREE.Mesh(new THREE.SphereGeometry(400, 48, 32), new THREE.MeshBasicMaterial({map: t, side: THREE.BackSide, fog: false, toneMapped: false}));
    const sc = document.createElement('canvas'); sc.width = sc.height = 128; const sg = sc.getContext('2d')!; const r = sg.createRadialGradient(64, 64, 0, 64, 64, 64);
    r.addColorStop(0, 'rgba(255,240,200,1)'); r.addColorStop(0.18, 'rgba(255,200,120,0.95)'); r.addColorStop(0.4, 'rgba(255,140,80,0.35)'); r.addColorStop(1, 'rgba(255,120,80,0)'); sg.fillStyle = r; sg.fillRect(0, 0, 128, 128);
    const sun = new THREE.Sprite(new THREE.SpriteMaterial({map: new THREE.CanvasTexture(sc), fog: false, depthWrite: false, toneMapped: false, transparent: true}));
    sun.scale.setScalar(150); return {sky, sun};
  }, [k]);
  b.sky.position.set(0, -20, 12.5); b.sun.position.set(Math.sin(sunAz) * 360, 18, 12.5 - Math.cos(sunAz) * 360);
  return <><primitive object={b.sky} /><primitive object={b.sun} /></>;
};
