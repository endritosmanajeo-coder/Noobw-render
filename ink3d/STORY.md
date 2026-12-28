# New channel: "What If You..." stories with our own hero (started 27 Dec 2026)

**His wish (27 Dec 21:53):** long 16:9 videos in the kind of @mikoif (narrated "What If You...", a real story, drama), "with our very own character". Later the same night: more epic, more 3D, amazing fights, "2.5D in a 3D world with ink and lot of details", no costume and no disguise, "just let it be cool", moves nobody has ever seen, best story, best camera. Name and logo of the channel: later, not decided. Miko's mascot is never copied.

## Film 1: What If You Didn't Sleep for 3 Years? (8 min 14 s, 176 scenes)
You are sixteen and look after your little sister Mimi. Every night you fall asleep on page four of her book, The Winter Bear. An old clock gives you the night ("Take the night"). At three in the morning creatures come, you learn to fight, you win for three years. But they were your sleep, and every night you beat them they went to the next bed. On the back of the clock: "Someone who loves you will sleep it for you." 8 hours x 365 nights x 3 years = 8,760 hours = exactly 365 days: Mimi will sleep a whole year. So you turn the key back, take the tape off your hands and hug the big one. You sleep the year yourself. Mimi learns to read and reads to you, one page more every season. Page five: the bear opens his eyes, and you open yours. Last picture: the big one keeps watch next to the moon. Question: what would you do with 8 more hours every day?

**Hidden clue:** at 1:17 half of the sentence can already be read on the back of the clock.
**Three moves of our own:** The Extra Hour (the world stops, he eats a sandwich, turns ten of them around, gives the hour back), The Mirror Dive (into a puddle, under the roof upside down, out under the chin), Three of Him (he and himself from some seconds ago).
**Music idea:** one tune of 8 bars, four pages = four bars. It always stops after bar four, until page five is read. Bar eight comes when he opens his eyes, the whole tune only at the very end.

## The people
Hero (16, black spiky hair with a white streak, white jacket with red stripes and a moon with a flash, red scarf, taped hands), without the power: "kid" in a grey-blue hoodie. Mimi (6, two buns, yellow pajama). Mo (night guard, once a boxer). Mom. The doctor. The creatures of the night: made of stars, narrow eyes while we think they are monsters, big round eyes when we know better.

## The engine (all our own, no GPU, no Blender)
Private repo noobw-render, branch improvement/noobw-production-quality, folder `ink3d/` (README inside). Working folder in the session: /home/claude/p48. Speed: about 2.5 pictures a second with two processes, so 8 minutes of film take about 80 minutes. Real human movements: CMU Motion Capture Database (free). Orchestra: VSCO 2 Community Edition (CC0). Voices: our Qwen3 voices, storyteller = ref_N, Mimi = ref_M, Mo = ref_O, doctor = ref_K. No ElevenLabs.

Order for a new film: script (voice/lines) -> record -> hear.py (every word) -> timeline.py -> scenes (`film.py look`) -> `film.py render` -> score.py -> ffx.py -> mixdown.py -> hearmix.py (every word in the mix) -> finish.py -> thumb.py.

## Lessons
- Check characters inside things from close up: his finger stuck through the book cover for hours before I saw it.
- State that stays between scenes (eyes, colours, open hands) is reset at the start of every scene.
- Friendly or scary is only the eyes: two narrow cuts or two round ovals.
- Never run the voice maker, the mixer and two film processes together (8 GB).
