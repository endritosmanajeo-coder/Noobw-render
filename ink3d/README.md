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
