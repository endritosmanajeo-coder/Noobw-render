# noobw-render

The animation pipeline for the **Noob W** YouTube Shorts channel. It renders with Blender (pip `bpy`) on a CPU, makes voices with Qwen3-TTS and builds the score with FluidSynth. Everything is free.

- `docs/PIPELINE.md`: how an episode is made, step by step, with the diagram.
- `docs/CHECKLIST.md`: the checklist every episode must pass before posting (automated plus human).
- `docs/INVESTIGATION-2026-12-20.md`: the Face Shop review, the confirmed bugs and the roadmap.
- `engine/`: shared code (`python3 -m engine captions|mblur|post|final|qa|finish <episode>`).
- `lib/`: the shared Blender library (characters, sets, lip-sync, post).
- `episodes/_template/episode.json`: start a new episode from this.
- Other folders hold one episode each. Older ones keep their original scripts unchanged.

Quick QA on any finished video:

    python3 -m engine.qa path/to/video.mp4
