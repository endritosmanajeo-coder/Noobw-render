# The Face Shop (Noob W, Blender studio, 2026-12-13)
"In this town, on your tenth birthday, you get a new face. Nobody asks where the old ones go."
72 s, 41 shots, all animation is code (shots.py) on top of blender/studio (studio.py = characters/faces/camera/ink, sets.py = town/shop/giant).
Pipeline: voices.py (Qwen3-TTS) -> assemble.py (timing.json) -> shots.py stills/render -> mix.py -> captions.py -> final.sh
