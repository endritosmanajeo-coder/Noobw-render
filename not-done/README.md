# Not Done: our own cutaway 3D engine (27 Dec 2026)

Draws cut-open machines with water inside. No GPU, no Blender: `engine.c` marches 16 rays at a time (AVX-512). About 1.2 s for one 1080 x 1920 picture on 2 cores.

- `./mk.sh` builds `libnd.so`. The paths point to /home/claude/p46.
- `python3 t.py name 1080 1920 4 cx=9 cy=8.5` draws one test picture into f/.
- `nd.py`: names of all values (camera, cut, water levels, flapper, float ball, gas ..) and the finish (glow, tone, grain).
- `flush.py sheet 0,1,2` shows moments of the flush, `flush.py go 0 192` draws them all. `flushsound.py` lays real CC0 recordings on it.
- `stills.py A B`: first step with the big words, and the cut-open toilet.

Shapes are distance functions in `map()`. 1 unit = 10 cm. Everything with z > cut is taken away, cut faces are orange. A pipe along any curve: see `trap2()`.
