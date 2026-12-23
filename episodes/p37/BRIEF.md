# NEVER PULL THE ROPE (p37) - brief for every helper (read completely, then start)

We make a 34 s vertical horror-comedy Short for the YouTube channel "Noob W" (kids and teens, so NO blood, gore, weapons, swearing). The owner wants a masterpiece: fully cinematic, a crazy rule, and the hugest, creepiest monster we ever had. He watches on a phone and sees every lazy detail. Quality beats speed.

## Story
Every night black ropes hang down from the clouds all over a small town, each one has a red tag: DO NOT PULL. Noob W pulls one. Something above the clouds says "...Ow." The ropes are its HAIR.
The giant (we call it the Hanger): its head is 95 units high (Noob W is 4.2, a house 20 to 30), it is above the clouds, pale wet grey skin stretched over bones, a real human face that is stretched wrong, very long wet black hair, fingers longer than a bus.

| shot | s | what we see |
|---|---|---|
| s1 | 2.2 | HOOK. First picture: lightning inside the clouds shows for a blink the huge head above the town. Noob W, tiny, wet street, ropes everywhere. He pulls. "...Ow." |
| s2 | 2.3 | Very close: the rope is made of wet hair, it drips. Noob W whispers "Is this... HAIR?" |
| s3 | 3.2 | The camera flies up along the rope, past roofs, through the clouds, out on top: moon, a sea of clouds, the giant head from behind, all the ropes grow out of it |
| s4 | 1.7 | The eye opens, extreme close-up, the pupil becomes a pinprick |
| s5 | 2.8 | Street: all ropes get dragged sideways, all lights go out one by one towards us. Dad at a window: "You PULLED it?!" The shutter closes |
| s6 | 3.0 | Fingers as thick as a car come through the clouds and land on the roofs. TOK. TOK. TOK. Tiles fly |
| s7 | 3.4 | One finger feels its way along the street, bends a street lamp, stops right in front of Noob W's nose. Silence. A drop falls. It moves away |
| s8 | 1.5 | Noob W has a hiccup: "hic!" The finger snaps back |
| s9 | 3.9 | The hair comes down like a curtain behind him, inside the dark hair the giant face: "Who... pulled... my... hair?" |
| s10 | 2.4 | Noob W shakes, looks around, looks at US, slowly points at the camera: "...Them." |
| s11 | 1.8 | The eye rolls and looks at US: "You?" |
| s12 | 3.8 | The hand closes around the camera and lifts us up, the town gets tiny, through the clouds, above them its whole body in the moonlight |
| s13 | 1.6 | The mouth opens, everything black, then the film starts again (perfect loop) |

Exact times: `/home/claude/p37/build/timeline.json` (made by `tl.py`; it will still change a little: always read the times from the file, never type them into your code).

## World numbers
- Blender 5.3.1 as Python module (`import bpy`), Cycles CPU, picture 720x1280, 24 fps. z is up. 1 unit = about 25 cm.
- The street runs along +y (from -30 to 118) in the middle at x = 0, road half width 7.2, pavements to 11.3, house fronts at x = -11.3 and +11.3, houses 13 deep. Hills behind (`bigtown.ground(x, y)`).
- Clouds: a layer from z = 165 to 215. Ropes hang from z = 190 and more, down to 1.5 to 6 units above the ground, about 170 pieces, in the street and gardens, never through a house.
- Resting head of the giant: middle of the skull at (0, 60, 262), it looks to -y and down. Scale: 8 world units = 1 sculpture unit (see `bl/colossus.py`).
- Direction to the moon: normalised (-.35, .80, .48), light colour (.62, .76, 1.0). Look: cold blue-green night, warm orange lamps and windows, bright enough for a phone in daylight (average picture brightness 60 to 90 of 255, never mud).

## Code we already have (read what you need, do not change old files)
`/home/claude/bl/`: `toon.py` (Noob W and the family), `face3d.py` (solid faces), `family.py`, `studio.py` (reset_scene, make_cam, light), `bigtown.py` + `townprops.py` (town, houses, props), `breaker.py` (things that break), `furry.py` (hair curves), `winter.py`, `orch.py` (real orchestra samples), `touch.py` (collision checker), `stream.py` (finishing). A complete episode as example: `/home/claude/p36/` (`shots.py`, `sound36.py`, `voices.py`).
Style of the old code is dense; yours may be more readable. Start every file with 3 to 6 comment lines: what it is, how to use it.

## Rules of the machine (important, five of us share it)
- 2 CPU cores, 8 GB memory. EVERY command that computes for more than about 8 seconds (render, voices, C benchmark) must run as `nice -n 5 flock /home/claude/p37/cpu.lock <command>`; hold the lock at most 3 minutes at a time. Never two heavy commands at once. No background jobs left running when you finish.
- Disk: only about 580 MB free for everybody. Use at most 50 MB on disk; temporary files go to `/dev/shm/p37/<your name>/` (at most 400 MB, delete them at the end). Never delete anything you did not create.
- Test pictures small: 360x640, 4 to 8 samples with denoiser; only the last proof at 720x1280.
- Hot loops in C (gcc -O3 -march=native -ffast-math -fopenmp, called with ctypes, see `bl/sculpt.py` + `bl/sculpt.c`), not in Python.
- Write only your own files (named in your job). No git, no messages to the owner, no paid services or connectors, no logins, no keys or tokens. Never open files in `/home/claude/kaggle` or `/home/claude/modal`. pip packages from PyPI are fine. Only CC0 sounds or textures from outside, write the source down.
- Everything original: no known characters, no brands, no Roblox.
- LOOK at your pictures (Read tool) and be strict: fix what looks cheap, then look again. Physics must look right: weight, delay, no things going through each other.
- Your last message to me: at most 200 words. What works, how to call it (a short code example), how long one picture takes, path of your best proof picture, what is not good yet. Be honest.
