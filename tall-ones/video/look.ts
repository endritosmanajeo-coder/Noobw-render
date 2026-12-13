// 17 THE TALL ONES: golden hour -> TV -> golden -> next morning -> evening -> morning -> night -> sunset at the edge -> night
import type {Tod} from '../../engine/look/look';
export const TOD: [number, Tod][] = [[0, 'golden'], [5.347, 'rbxday'], [9.245, 'golden'], [23.558, 'rbxday'], [38.041, 'golden'], [47.987, 'golden'], [55.702, 'rbxday'], [60.13, 'rbxnight'], [63.709, 'golden'], [80.989, 'rbxnight']];
export const INTERIOR = {shots: [] as string[], centre: [0, 0] as [number, number], pool: [0, 0, 0] as [number, number, number], lamp: [0, 2.3, 0] as [number, number, number], lampPt: [0, 2.25, 0] as [number, number, number], cool: [0, 2.2, 0] as [number, number, number], warm: [0, 2.7, 0] as [number, number, number]};
export const MOOD = (_f: number) => 0;
