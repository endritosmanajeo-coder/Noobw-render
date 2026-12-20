# Episode quality checklist

Run it on every episode before it goes to YouTube. Part A is a machine check: `python3 -m engine qa <episode>` must end in `OK`. Part B is a human check, about 3 minutes with the video on your phone, sound on.

## A. Technical (pass/fail, automated by `engine/qa.py`)

| Check | Pass rule | Why it is here |
|---|---|---|
| Format | 1080x1920, 24 fps, yuv420p, H.264 + AAC | Shorts spec |
| Duration | under 180 s (warning outside 25–75 s) | 3-minute limit; our retention sweet spot |
| Frames | frame 0 to N-1 all present, none under 2 KB, count = timing end × fps | cloud restarts left gaps; placeholders |
| Stale frames | no frame older than timing.json/cuts.json | resumed renders reused old cuts |
| Black / no-subject / frozen | none, or each one intended | Face Shop 0:11.5 brown wall; 0:49.5 dark |
| A/V length | video and audio within 0.25 s | `-shortest` truncation |
| Loudness | −14 ±1.5 LUFS, true peak ≤ −1 dBTP | platform normalisation |
| Voice vs bed | speech at least 6 dB above the gaps | Face Shop measured only 2.6 dB |
| Audio | stereo, 48 kHz (warning otherwise) | Face Shop shipped mono 44.1k |
| Hook audio | sound by 0.3 s, no dead air over 1.2 s | swipe happens in the first second |
| Hook frame | frame 1 mean brightness ≥ 70, contrast ≥ 35 | The Whistle frame 1 = 54 (dark) |
| Line ids | every `L(n)` / `lines['NN']` in the scripts exists | KeyError '15' |
| Captions | events inside the video, positive length, font installed | libass silently swaps fonts |
| Speech rate | ≤ 3.6 words/s | captions unreadable above that |

## B. Creative review (human, yes/no; fix every "no" or write down why)

**First 2 seconds (decides 65% of viewers)**
1. Frame 1 is the most shocking or curious image in the episode, not establishing scenery.
2. The rule or the danger is readable as big text within 1 s, and it is a physical thing the viewer can feel ("don't look up", "never open the back door").
3. Noob W is on screen and readable (face at least about 20% of frame width).
4. Something moves or changes in the first 0.5 s (eyes snap open, a push-in, a hit).

**Every 3 seconds**
5. A new picture: a cut, a reveal or a big camera move. No shot holds more than about 3 s without a change.
6. A new question or escalation in the words at least every 2 lines.
7. No frame where the camera is inside or against an object, or where the subject is behind someone's head.

**Characters**
8. Noob W: yellow bald head, orange headphones, blue tee with white W, green pants. He drives the story.
9. Faces are visible when someone talks: no beard, hair or caption on the mouth or eyes.
10. A new world, new side characters and a new original monster compared with the last 3 episodes.

**Sound**
11. The voice is clear over the music in every line (listen at low phone volume).
12. A sound effect on every cut or reveal; one moment of near-silence before the scare.

**Ending**
13. The last line twists or reframes the story, and the last frame loops into frame 1 or asks the viewer something.
14. The end question is one the viewer can answer in one word in the comments.

**Safety and brand**
15. Kid-safe; no gore. No Roblox or other brand logos, no copyrighted music or characters.
16. Title = the rule, under about 50 characters; description and pinned comment ready.
