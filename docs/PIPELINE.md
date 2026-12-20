# Noob W production pipeline

Everything runs on a 2-core CPU with no GPU, using only free tools: Blender 5.3 via pip `bpy`, Qwen3-TTS, faster-whisper, FluidSynth with GeneralUser GS, OpenCV, and ffmpeg.

```
script lines (voices.py)
   │  Qwen3-TTS VoiceDesign, 3 seeds, whisper word check
   ▼
v/raw_XX.wav ──► assemble_run.py ──► build/voice.wav + build/timing.json  (lines, words, end)
                                         │
             ┌───────────────────────────┼──────────────────────────────┐
             ▼                           ▼                              ▼
     score.py → build/score.wav    shots.py (Blender, 540x960,      captions:  python3 -m engine captions EP
     mix.py   → build/mix.wav        4 spp + OIDN) → out/fr/        (episode.json → build/captions.ass)
     (engine.audiomix helpers)       + build/cuts.json
                                         │
                       python3 -m engine mblur EP   out/fr → out/mb   (optical-flow blur, stale-safe)
                       python3 -m engine post  EP   out/mb → out/pp   (bloom, grade, FSRCNN x2 → 1080x1920)
                       fx.py (episode-specific whips/flashes on out/pp)
                                         │
                       python3 -m engine final EP   → out/<output>.mp4  (refuses on missing frames)
                       python3 -m engine qa    EP   → build/qa.json, build/qa_hook.jpg   (must say OK)
```

## Folder layout

- `engine/`: shared, tested code. Episodes import it; nothing in it names an episode.
- `lib/`: the shared Blender library (characters, sets, lip-sync, post). This is a snapshot of `/home/claude/bl`.
- `episodes/_template/episode.json`: copy this for each new episode.
- `<episode>/`: the episode's own `voices.py`, `shots.py`, `score.py`, `mix.py`, `fx.py` and `episode.json`.
- `docs/`: this file, `CHECKLIST.md`, and the investigation reports.

## Making the next episode

1. Make an episode folder and copy `episodes/_template/episode.json` into it. Fill in id, output, speakers, keywords, hook text and end question.
2. Write `voices.py` (the line table) and run it, then `assemble_run.py`.
3. Run `score.py` and `mix.py`. Use `engine.audiomix.voice_chain` / `duck` / `stereo_bed` and check `balance()` is at least 6 dB.
4. `shots.py stills` (FAST=1), and look at every still. Then `shots.py render a b` in chunks.
5. `python3 -m engine mblur EP` and `python3 -m engine post EP`. Re-running only touches frames that changed.
6. Run `fx.py` if the episode has whips or flashes.
7. `python3 -m engine finish EP` does captions, final and QA. Fix every FAIL, read every WARN, and open `build/qa_hook.jpg`.
8. Go through Part B of `docs/CHECKLIST.md` on your phone, then post.

## Proof the engine reproduces the old pipeline

On 2026-12-20 the engine rebuilt The Whistle from its published frames and mix. The captions came out identical line for line to the hand-written `captions.ass`. The MP4 came out byte-identical to the published file (md5 `1f8d27c1a987…`). The engine `finish` stage took 43.5 s.
