# Part 4 progress (Shadow World)
Plan: see chat / project doc. Story id 15_shadow_p4.
- [x] Script (voices.py, 15 lines)
- [ ] Voices (running: /home/claude/p4/voices.py -> v/raw_*.wav)
- [ ] Narrator pitch trick + assemble + whisper timings (copy /home/claude/p3/assemble.py, mktimeline.py)
- [x] Engine: silhouette option (RobloxP.silhouette = rim colour, tested OK) in chars/roblox.tsx (black body, rim glow, white eyes)
- [ ] Set: upside-down town + hanging tower (purple TOD), flat people decals, chained beast, stairs, bell
- [ ] Stills per shot, fix, full render, reverse effect in post, 0.5 s check, mix, deliver + copy text
- [x] Story folder src/videos/15_shadow_p4 written (takes.ts, look.ts, set.tsx: HangingTown, Chains, Flat, silhouette crowd, tower bell)
- [x] /home/claude/p4/assemble.py + mktimeline.py ready (run after voices: process -> python3 assemble.py && python3 mktimeline.py)
- [x] Voices + timeline done (52.97 s, 1589 frames). Stills checked and fixed.
- [ ] Full render running -> code/out/p4_silent.mp4 (log /tmp/p4render.log). If it died, restart same command (VIDEO=15_shadow_p4 npx remotion render ... --muted).
- [ ] Then: mix (adapt /home/claude/p3/mix.py to p4 shots), post (purple tint on Shadow World shots 0..R.noon and R.bell..end; quick reverse/white flash at R.back), 0.5 s check sheet, upscale 1080x1920, crf 22, deliver.
