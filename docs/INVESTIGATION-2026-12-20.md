# Investigation, 2026-12-20: Face Shop review and pipeline audit

**How the video was "watched":** I cannot play video with sound like a viewer. I extracted a frame every 0.5 s (151 frames on 7 contact sheets), plus 4 frames per second for the first 3 s. I also made a word-timed whisper transcript, an EBU R128 loudness report, a silence scan and a scene-cut list (42 cuts). Everything below comes from those, not from audience retention data. No retention graph was available for Face Shop, so none is invented here.

**Video:** `p7/out/noobw_face_shop.mp4`. 75.46 s, 1080x1920, 24 fps, AAC mono 44.1 kHz. −14.6 LUFS, LRA 2.5, true peak −1.1. 42 cuts, so one every 1.8 s.

## 1. Timestamped review

| Time | What happens | What works | What could improve |
|---|---|---|---|
| 0:00–0:01.7 | Noob W close-up in a pastel street. Face swaps smile → sunglasses → smirk while the narrator says "In this town, on your tenth birthday…" | Voice starts at 0.0 s. Bright, readable frame 1. Face swaps are a nice micro-tease. | Frame 1 is a calm character in a nice street; nothing is wrong yet. No rule text on screen. The "In this town" opener is now crowded in the niche. |
| 0:01.7–0:03.4 | Aerial over the street to the FACES shop: "…you get a new face." | The establishing shot works. | Low tension. Two seconds of scenery right when viewers decide to swipe. |
| 0:03.5–0:06.0 | Old faces on a gold shelf, one blank face: "Nobody asks where the old ones go." | First creepy idea, and the gold shelf looks good. | Should be frame 1. This is the hook image. |
| 0:06.5–0:09.5 | Calendar with the 14th circled, "TOMORROW", then Grandpa: "Stay away from that shop, Noob W." | Clear stakes and a warning from an elder. | The calendar shot is static. Grandpa's line has no close-up on his face. |
| 0:09.5–0:12.0 | Push-in on the "Happy 10th" photo (set-up for the ending), then **0:11.5–0:12.0 a nearly flat brown frame** | The photo plant pays off at 1:04. | **Bug:** the camera ends inside or against an object (sharpness 18–84 vs 600+ normal; QA flags it). |
| 0:12.5–0:21.5 | Lily and Noob walk; Lily wants the sparkly face; the cap kid brags "Bro, I got the cool one." | Fun kid banter, distinct characters, a low-angle hero shot. | Nine seconds with no threat. This is a likely drop zone. A hint of danger (a kid with a blank face in the background) would help. |
| 0:22–0:24 | FACES shop exterior: "Nobody has ever seen the Face Man." | Mystery line. | The shop exterior is a static, flat purple wall. |
| 0:24.5–0:30 | Dark interior; a black hand comes down from the ceiling; Lily gets her new face: "I love it!" | Best creepy visual so far, and good contrast with the cute line. | Dark and low-contrast at 0:24–25.5. The hand is small in frame at first. |
| 0:30–0:33 | Her old face goes into the wall slot and whispers "Happy!" | Strong idea. | Fine. |
| 0:33.5–0:35 | "Help me." (Lily's voice). Noob reacts. | Twist: this is the hook moment. | Noob's reaction is mild. A double-blink or push-in on his eyes would land it harder. |
| 0:35.5–0:39 | "Rule one: never open the back door." "So, obviously…" | Comedy beat and the rule. | The rule arrives at 0:35, half-way in. Rule stories put the rule in the first 2 s. 0:37.5–0:39 is the back of Noob's head. |
| 0:39.5–0:47 | Huge room; the old faces cover a giant; "Then they all opened their eyes." | Great concept and scale. | Top 40% of frame is empty grey ceiling; the wall is lit flat; Noob is tiny at 0:44. The eyes-open moment needs a cut to an extreme close-up and a hit. |
| 0:47.5–0:50.5 | "Run!", the shop opens like a shell, and the giant stands up | The giant reveal is the best image in the video. | 0:49.5 dark frame. The reveal could be teased in frame 1. |
| 0:51–0:55 | Face Man at the party: "Happy Face Day, everybody." The giant walks over town. | Ironic contrast. | Fine. |
| 0:55.5–1:01.5 | Noob hides behind bins; the giant finds him; "didn't take my face…" | Good chase beat. | Fine. |
| 1:02–1:07 | The giant gives him a face back: Grandpa's photo face, "my face!" | Pays off the photo plant. | The twist logic needs a second look to get. |
| 1:07.5–1:12.5 | "So I'm not turning 10 tomorrow?" "I already did." Aerial pull-out over town. | Big emotional twist. | The aerial view is small and unclear. |
| 1:12.5–1:15.5 | "So whose face am I wearing?" Close-up melts into a plain smiley. | Strong last line and a loop-ish end on a face. | No end question on screen; the comment prompt is implied, not asked. |

**The 16 evaluation points in short.**
- **Hook:** 6/10. Bright and voiced from 0.0 s, but the danger only starts at 0:03.5 and the rule at 0:35.
- **Pacing:** a cut every 1.8 s is good, but the story has a 9 s safe stretch (0:12.5–21.5).
- **Clarity:** good until the ending twist, which is ambitious and a little confusing.
- **Characters:** Noob W stays on model. Lily, the cap kid and Grandpa are distinct.
- **Monster:** an original giant made of faces. Strong, and it should be in the thumbnail and frame 1.
- **Camera:** varied, with low angles and aerials. 3 bad frames (wall, dark, back of head).
- **Lighting:** the outdoor scenes are clean. Interiors are dark and flat.
- **Audio:** loudness is on target, but the bed sits only 2.6 dB under the voice, the master is mono, and there is no near-silence before scares.
- **Captions:** readable word pops, sometimes sitting on faces in close-ups.
- **Ending:** a real twist, but no on-screen question.
- **Length:** 75 s is long for this structure. Cutting the walk and some establishing shots would bring it to about 55 s.
- **Loop:** partial.
- **Brand safety:** OK.
- **Kid-safety:** OK.
- **Originality:** high.
- **Reusability:** the face-giant concept is series-worthy.

## 2. Workflow assessment
See `PIPELINE.md` for the diagram. Before today there were 10 stages, each a copy-pasted script with a hard-coded `/home/claude/pNN` path. There was no shared configuration, no tests and no validation. `captions.py`, `final.sh`, `mblur.py`, `runpost.py` and `assemble_run.py` were about 90% the same in every episode. Only `shots.py`, `score.py`, the `mix.py` cues and the `voices.py` line table are really episode-specific.

## 3. Agent findings (condensed)
- **A/B, creative and retention:** the main problem is the swipe in the first second, not production quality. Viewers who stay watch most of the video (The Whistle: average 0:22–0:30 of 0:34), but about 65% swipe. The strongest image and the rule must be in frame 1.
- **C, Blender:** the library is solid (easing, shake, DOF, face cache). Problems:
  - cameras are keyed by hand in every shot (41 `cam_set` calls in Face Shop) with no framing helper, which causes the wall, dark and back-of-head frames;
  - the Standard view transform clips highlights;
  - the grandpa's beard hides his mouth;
  - captions are fixed at about 73% of frame height, where faces sit in close-ups;
  - lip-sync is duplicated inline without the anti-flicker pass.
- **D, audio:**
  - Face Shop's bed is only 2.6 dB under the voice;
  - The Whistle is "stereo" but its L/R correlation is 0.98 (effectively mono);
  - no voice EQ or compression;
  - box-shaped ducking with no attack or release.
- **E, pipeline:** hard-coded paths in 139 tracked files; the repo could not reproduce The Whistle (`harbor.py` was missing); README was out of date; no `.gitignore`; about 61 MB of `.glb` hair files tracked; 99 silent `except`/`|| true` sites.
- **F, growth:** keep the rule-story format but lead with the payoff image. Make one-word or short "rule" titles. Make series parts with cliffhangers. Publish live instead of scheduling: two scheduled uploads got 0 views and the live one got views at once. That is a correlation, not a proven cause.
- **G, QA:** there were no automated checks. The past failures are listed in section 4.

## 4. Confirmed bugs
1. **Stale frames.** `shots.py` (`use_overwrite=False`), `mblur.py` and `post.py` skip existing outputs, so re-renders keep old frames. **Fixed** in `engine/frames.py` (mtime and placeholder aware, redoes neighbours) and checked by QA.
2. **Frame gaps truncate the video.** ffmpeg image2 stops at the first gap and `-shortest` then cuts the audio. **Fixed:** `engine/final.py` refuses to encode, and QA fails.
3. **Captions/fx/mix keyed by literal line ids** (KeyError '15'). **Fixed** for captions: the end banner now starts at the last line. QA fails on any missing id; I reproduced the old bug and it is caught.
4. **Face Shop 0:11.5 flat frame and 0:49.5 dark frame.** Now flagged by the QA scan. The published video is left unchanged.
5. **The Whistle frame 1 is dark** (brightness 54/255). QA warns.
6. **Face Shop master is mono 44.1k with a hot bed.** The final encode now always outputs stereo 48k, and QA measures voice vs bed.
7. **Hard-coded fade start in the Face Shop `final.sh`** (72.05 vs 75.0). The engine computes it.
8. **`harbor.py` and The Whistle were missing from the repo.** Added.
9. **`fx.py` edits `out/pp` in place**, so a second run doubles the whips and flashes. Still open (see remaining work).

## 5. Possible issues (not verified)
- `voices.py` keeps a failed take when all 3 seeds fail. Current logs show no such case.
- `voices.py` skips a line whose wav exists, so an edited line keeps the old audio.
- The 4-sample FAST denoise may smear thin face lines on night sets.

## 6. Top 5 improvements, by impact × frequency ÷ (effort × risk)
1. **Hook-first structure:** frame 1 = payoff image + rule text, motion in 0.5 s. Highest impact, every episode, no code risk.
2. **Automated QA gate before every post.** Done (`engine/qa.py`).
3. **Shared engine** for captions, post, final and audio, replacing the copy-paste. Done; it reproduces The Whistle byte for byte.
4. **Audio clarity:** a voice chain, smooth ducking, real stereo beds, and a voice-vs-bed of at least 6 dB. Helpers done in `engine/audiomix.py`; episodes adopt them in their `mix.py`.
5. **A camera framing helper** that keeps faces in the upper third, plus a pre-render still check, plus the AgX view transform. Next. It touches the Blender library, so it needs a test render before it is adopted.

## 7. Architecture
`engine/` (shared, episode-agnostic) + `lib/` (Blender library) + one folder per episode with `episode.json` and its creative scripts. The stages talk only through files: `timing.json`, `cuts.json`, frame folders, `mix.wav`. That keeps each stage re-runnable and checkable.

## 8. Safe implementation plan (followed)
- Branch `improvement/noobw-production-quality` off main 392cd54. main was not touched.
- Small commits, in order: the QA tool, the library snapshot, The Whistle as published, the engine, the docs.
- No published episode was changed. The engine was proven on copies: byte-identical output, refusal on a gap, and stale-frame reprocessing.

## 9. What benefits every future episode
The QA gate, the episode manifest, the stale-safe post stages, the safe final encode, the audio helpers, the checklist, and the hook-first rule. Per-episode work drops to the creative scripts (`voices.py`, `shots.py`, `score.py`, `mix.py` cues, `fx.py` cues).

## Remaining work (not done today)
- Make `fx.py` idempotent: read from `out/pp`, write to `out/fx`, and point `final` at it.
- Add a `frame()` camera helper and auto still-check to `lib/studio.py`; switch to AgX after a test render.
- Move lip-sync to the single `lipsync.mouth_track` with anti-flicker; randomise blinks.
- Drive the `voices.py` / `assemble_run.py` line table from `episode.json` and fail hard on a voice take that failed every seed.
- Move the `.glb` hairs to Git LFS. External dependencies (FSRCNN model, sf2, `assets/audio`, `voice_roblox.sh`) are still outside the repo.
- Older episode folders still use their own scripts and absolute paths. Port them only if they are re-cut.
