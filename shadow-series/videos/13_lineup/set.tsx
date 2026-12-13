import React from 'react';
import * as THREE from 'three';
import {getInputProps} from 'remotion';
import type {Tod} from '../../engine/look/look';
import {useMats, type Mats} from '../../engine/kits/grocery/store';
import {Plaza, PLAZA} from '../../engine/kits/plaza/plaza';
import {KProps} from '../../engine/kits/plaza/props';
import {Roblox, type RobloxP, type RWho} from '../../engine/chars/roblox';
import type {Stage} from './stage';
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
export const useSetData = () => useMats();
type P = {d: Mats; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};
const OL = (() => { try { return +((getInputProps() as any)?.outline ?? 0.02); } catch { return 0.02; } })();
const CAST: [RWho, RobloxP['expr']][] = ((() => { try { return (getInputProps() as any)?.only; } catch { return null; } })() ?? 'grandpaw,youngpaw,blaze,noobw,skye,tank,dash').split(',').map((w: string) => [w as RWho, 'smile' as RobloxP['expr']]);
export const SetBefore: React.FC<P> = ({f}) => {
  const t = f / 30;
  return (<>
    <Plaza t={t} />
    <KProps items={[{n: 'stall-red', p: [-3.2, 0, 6.8], ry: 0.3}, {n: 'cart', p: [3.4, 0, 7.4], ry: -0.6}, {n: 'banner-green', p: [0.2, 0, 5.8]}, {n: 'lantern', p: [-1.8, 0, 7.6]}, {n: 'tree', p: [5.5, 0, 5.5], s: 3}]} />
    {CAST.map(([who, expr], i) => <Roblox key={who} c={{who, p: [CAST.length === 1 ? 0 : -2.85 + i * 0.95, 0, 10 + Math.abs(i - 3) * -0.25], ry: 0.25, t, expr: who === 'tank' ? 'angry' : who === 'blaze' || who === 'youngpaw' ? 'grin' : who === 'dash' ? 'laugh' : 'smile', outline: OL}} />)}
    {PLAZA.lamps.map(([x, z]) => <pointLight key={x + '_' + z} position={[x, 4.1, z]} intensity={26} distance={16} decay={1.6} color="#ffcf88" />)}
    <pointLight position={[0, 2.6, 13.5]} intensity={22} distance={9} decay={1.5} color="#ffe2c4" />
    <pointLight position={[-2, 2.2, 7.5]} intensity={10} distance={6} decay={1.5} color="#8fb0ff" />
  </>);
};
export const SetAfter: React.FC<P> = () => null;
