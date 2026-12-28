# ink3d - our own 3D ink engine (28 Dec 2026)
Comic look in 3D, made by our own code. No Blender, no GPU. First film: "What If You Didn't Sleep for 3 Years?" (8 min 14 s, 176 scenes).

| file | what it does |
|---|---|
| ink.c / ink.py | the renderer: ink outlines, pen shading, print dots, puddles, shadows, faces, scarf, sky, city |
| model.py / people.py | bodies: hero, kid, Mimi, Mo, mom, doctor, creatures of the night. Poses, hands that hold things |
| rooms.py / fight.py | bedroom, kitchen, school, museum, street, roof |
| fx.py | hits, splashes, stars, dust, aura, cracks |
| f1.py ... f5.py | the scenes of the film. `python3 film.py list`, `look a b out.jpg .3,.8`, `render k n [a-b]` |
| voice/lines48.py | the script. timeline.py puts the voice into the film, hear.py checks every word |
| score.py | the music: one tune (the winter bear, 8 bars) |
| ffx.py, mixdown.py | sound effects and the mix |
| thumb.py | the thumbnail |

Needs: movements from the CMU Motion Capture Database (`get.sh NAME`), our orchestra (assets/orch), p44/sound4.py for the sound tools, p47 (toon.py, kit.py, sets.py, cast.py) on the path.

## Shorts out of the long film (upright, subtitles in the picture)

- `vert.py`: the same scenes with new cameras for 1080x1920. `CUT` is the list: scene, first and last picture, how much wider/further/higher, an own camera or an own version of the scene. `python3 vert.py look out.jpg .1,.5,.9 0,1,2` for a sheet, `python3 vert.py render k n` for the pictures (`vg/`).
- Subtitles come from `words.json` and `times.json`: at most three words, the spoken word is yellow, left of the YouTube buttons and above the title.
- `short_mix.py`: voice, music and effects moved to the times of the Short, with a new opening and a new ending. Writes `short.wav`.
- `short_join.py out.mp4`: joins everything.
- Rule learned: the big hit goes between two words, and nothing holds it back there. The first subtitle is on the first picture.
- Fixed in `ink.py`: picture 0 of every motion recording is the actor with his arms out. It is never shown any more. (In the published film it flashes for one picture at the start of the walking scenes.)
