# Noob W — asset library (added 20 Dec 2026)

Workspace paths `/home/claude/assets/{mocap,facekit,vfx,gpt3d}` are symlinks to these folders.

| Folder | What | Source / licence | Code |
|---|---|---|---|
| `mocap/` | 45 BVH motion clips (crying, scared, sad/depressed walks, old man, joy, comforting, protecting a child, holding hands, wave, bow, walk, run...) + `INDEX.txt` (all 2,500 CMU motion names) + `READMEFIRST.txt` | CMU Graphics Lab Motion Capture Database, BVH conversion by B. Hahne (cgspeed). Free for all uses, incl. commercial; don't resell the data itself. Copied from github.com/sfd158/cmu-mocap. | `lib/mocap.py` |
| `facekit/src/` | GPT 6.3 Pro face sheets (eyes, mouths, extras, old, kit2 = lashes + lipstick), fabrics, town textures, skies, VFX, magic, far town | Made by the channel owner with GPT (our own assets) | `lib/facekit.py` (`FK.build()` slices them into `facekit/<sheet>/`) |
| `facekit/seamless/` | The 8 textures, all truly seamless (flower fabric rebuilt by Claude with whole flowers; stone = GPT redo SandyCobbles, passes the 3x3 seam test) | derived from the above | box-projected image materials |
| `vfx/` | Sliced effect sprites (fire, smoke, sparks, dust, explosion, steam, sparkle, ring, rays, heart), `fire_loop/0-7.png` (one flame, smooth loop), `m00-m15` magic swirl / tear splash / dust puff sequences | GPT sheets, sliced/derived by Claude | `lib/gptkit.py` `billboard()` |
| `gpt3d/hair` | 8 hair/hat GLBs (head = cylinder r 0.3125, scale x1.984 onto our head) | GPT Pro | `GK.hair()` |
| `gpt3d/props` | round glasses, W cane | GPT Pro | `GK.glasses()`, `GK.prop()` |
| `gpt3d/wardrobe` | 15 clothing GLBs fitted to our rig (torso / sleeve / leg / shoe pieces) | GPT Pro | `GK.wear()`, `GK.outfit(ch, pieces, skin=)` |
| `gpt3d/village` | 19 hillside village GLBs + `Placement.txt` | GPT Pro | `GK.village()` |
| `gpt3d/creatures` | 4 jointed creatures (the_cushion, gripper, the_gulp, pocket_parent + baby) + `Pivots.csv`, `Readme.txt` | GPT Pro | `GK.creature()` (keeps the parts). GPT's `CushionStretch.py` helper was not used or stored. |
| `orch/` | 283 real orchestra samples as FLAC named by MIDI note (`<inst>/<midi>_v<layer>_rr<n>.flac`): violin / viola / cello sections + solo double bass (sustained vibrato), violin + cello tremolo, violin pizzicato, harp, upright piano; `index.json` = measured pitch (cents) + level per sample | **VSCO 2 Community Edition** by Versilian Studios (Sam Gossner, Simon Dalzell / Ivy Audio), **CC0**: any use incl. commercial; don't sell the samples themselves. Credit line for descriptions: *Orchestra samples: VSCO 2 Community Edition by Versilian Studios (CC0)*. Imported from github.com/sgossner/VSCO-2-CE by `upgrade-tests/orch_import.py`. | `lib/orch.py` (`Score`, `note`, `expr`, hall reverb, bus compressor) |

Upgrade test scripts (renders of everything above) are in `upgrade-tests/`.
