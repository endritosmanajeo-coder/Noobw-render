# Look and speed report, 21 Dec 2026

Tested on one small scene (old Noob in a bedroom corner), not in your bedroom. Seconds are CPU time over 2 cores on a busy machine; 720x1280 values are scaled from a 45% crop.

## Adopt now, best first

**1. Cycles:** 6 samples if your 4-sample frame takes under 15 s, else 4; prefilter ACCURATE, quality HIGH, albedo + normal, fast GI off, light tree on, bounces 4/1/1, fixed seed, indirect clamp 4.0 (never varied).

Samples | s/frame | PSNR to clean frame | flicker between seeds
-|-|-|-
4, FAST | 12 | 37.7 | 3.6
4, ACCURATE | 20 | 39.8 | 2.7
8, FAST | 24 | 39.7 | 2.8
8, ACCURATE | 32 | 41.7 | 2.1

6 samples is interpolated: 26 s here, 1.3x the time of 4. In stills all rows look nearly alike (`cmp_denoise.jpg`).

**2. `calm()` before the blur:** blends flow-aligned neighbour frames. Flicker fell 20-35% on four shots of the mirror episode, 0.12 s per 540x960 frame. No ghosting in the one frame I viewed.

**3. `Upscaler()`:** [realesr-animevideov3](https://github.com/xinntao/Real-ESRGAN), BSD-3-Clause. Cleaner outlines than FSRCNN, but it paints over fine cloth (`cmp_upscale.jpg`). 540x960 to 1080x1920: 0.9 s, FSRCNN 0.5-0.8 s. From 720x1280: about 1.6 s (scaled), look not checked. No moving test.

**4. `SC.update_tag()`** after changing Cycles settings between frames. Without it Blender silently kept the old sample count.

**5. Colour:** keep PBR Neutral; its look "Medium High Contrast" adds about 6% saturation (`cmp_look.jpg`).

**6. Face light:** `use_shadow=False`, linked to the characters. Raised arms darkened the face without it.

**7. Textures:** 12 CC0 Poly Haven sets (wood, linen, velvet, tweed, plaster, carpet) in `cc0/`, from npm [fitout-assets](https://registry.npmjs.org/fitout-assets/-/fitout-assets-1.2.0.tgz). No quilt or fluffy rug.

**8. Motion, frames at 24 fps:** wind-up 4, move 3, overshoot 2, settle 5. Take: squash 6, pop 2, hold 10. Double take: 33 in all. Tremble on twos. My own craft values. [Brian LeMay](https://www.brianlemay.com/Pages/animationschool/animation/lipsyncbook/timing.html): freeze a pose for 6 or more, give a new expression 16-18.

## Skip

- **Fast GI in this bedroom.** It cut sampling time 34-50%; my still showed only darker, bluer undersides (`cmp_fast_gi.jpg`). But its bounce light comes from the world, and `bedroom.sky()` lights camera rays only, so shadows should turn black (read from the code, not rendered). For a new set: AO distance 3.0, world `#6f8fd8` at 0.45. `#5b63d6` at 0.55 turned white cloth purple.
- **BALANCED:** about 5 s faster, 1.1-1.3 dB worse.
- **Light tree off:** 14% faster, 1.2 dB noisier before denoising.
- **general-x4v3:** bright halos, 1.6 s.
- **Intel denoiser 3 (temporal):** no release tag on GitHub yet.
- **Fixed seed as a flicker cure:** it only helps while the camera is locked ([Blender Studio](https://studio.blender.org/blog/denoising-sprite-fright)).

Not judged: `depth_cool`, `back_blur`, depth of field after denoising, edge wear.

## Side effect

At 21:42 my upscaler test used up the memory and the kernel stopped a `voices.py gen` run. All seven final voices are newer. `Upscaler` memory use is not measured: never run it beside a voice job.
