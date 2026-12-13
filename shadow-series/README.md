# Noob W: Shadow series (Parts 2-4)

Made with the animated-shorts kit (Remotion + Three.js), CPU only. Our own cast and worlds.

- `engine/chars/roblox.tsx`: Noob W + our cast (grandpaw, youngpaw, blaze, skye, tank, dash), toon `outline`, `noShadow`, `silhouette` (Shadow World look).
- `engine/kits/shadow/beast.tsx`: the shadow beast, its ground-shadow decal, running shadows.
- `engine/kits/plaza/`: our old-town square, Kenney CC0 props, clock-tower interior.
- `videos/`: story folders (12 = Part 2, 14 = Part 3, 15 = Part 4 Shadow World, 13 = cast lineup).
- `scripts/pN/`: Qwen3-TTS voices, assembly + whisper timings, timeline generator, sound mix.
- `public/plaza/`: textures (Poly Haven cobblestone, CC0) and Kenney Fantasy Town GLBs (CC0, licence included).

Copy `engine/*` and `videos/*` into the kit's `src/`, `public/plaza` into its `public/`, then
`VIDEO=15_shadow_p4 npx remotion render src/index.ts Preview out/p4.mp4 --gl=swangle`.
