# The living comic: "Before Marvel" and "Battleworld" (27 Dec 2026)

## Status
- **Film 1, "Before Marvel" (49.5 s): finished, sent 27 Dec 11:36.** Five heroes from 1939 to 1941 with the same names as Marvel's.
- **Film "Battleworld" (44.5 s): finished, sent 27 Dec 12:57.** What Doom built after Doomsday, told with our own pictures.
- **Film "The Spider Queen" (about 45 s): two thirds ready.** Script, voice text (cut2.py), all old-page shots (E02, E04, E06, E08, E10, E12) and the 3D shots E01, E07, E13, E14 exist. Missing: E03 lab, E05 door, E09 police chief, E11 the boy, voice recording, sound.

## What the owner wants
Marvel, Avengers, after Doomsday, Battleworld, "the real new Avengers". No cute stuff. He does not want to record or install things.

## What we can and can't do (told him openly)
- Marvel's heroes, costumes, comic pages and film pictures are not drawn, animated or copied by us, also not when another tool (ChatGPT) made the pictures. Talking about Marvel (names, story, dates) is fine.
- Free heroes from 1939 to 1941 in our own design are fine (pages from archive.org).
- Places without Marvel figures are fine: planets, the wall, the sun, the throne. He may make such pictures in ChatGPT (prompts were sent 27 Dec) and we animate them.
- Way to show the REAL ones, legal: YouTube's own Remix button (Share, Remix, Cut) takes up to 5 seconds from another public YouTube video if the owner allows it. He must check in his app if Marvel's own trailer has it. Not tested if his app lets him add our film from the gallery after the cut. Keep the whole Short under 60 seconds.
- Second way: he records the phone game MARVEL Future Fight himself (Netmarble allows gameplay videos).

## Battleworld: facts used (comic Secret Wars, 2015)
Doom saves pieces of dead worlds and makes one planet of 41 lands; nobody remembers; crossing a border is forbidden; the police are an army of Thors; the wall in the south (the Shield) keeps zombies out and is Ben Grimm, the Thing; the sun is Johnny Storm, the Human Torch, punished because he stood up against Doom; a few survivors in life rafts. Film Avengers: Secret Wars: 17 December 2027. The film Doomsday ends with Doom making Battleworld (spoiler sign at the start of our Short).

## Texts
- Before Marvel: "Doctor Doom existed BEFORE Marvel?! 😳 (1940)"
- Battleworld: "Battleworld explained: even the SUN is alive 😨"; pinned comment: which piece would you live in, A neon city, B volcano, C castle, D jungle.
- Channel: The Little Picture (big stories, little cartoons), 18:00.

## The engine (repo noobw-render, branch improvement/noobw-production-quality, folder before-marvel/)
Real 3D (Blender, one sun) drawn by our own code like a modern printed comic: hard tones, dots, hatching, ink lines, coloured rim light. 1080x1920, characters on twos, 2D camera on ones, 3 to 7 s a drawing.
- ink.py drawing, bodies.py + heroes.py people, thor / panther / spider / doom / robot, letters.py lettering, pages.py old pages
- bw.py, bw2.py, bw3.py Battleworld shots. New reusable things: planet of pieces, falling second Earth, picture that shatters like glass, living wall with stone eyelids, sun with a face and flames, herd of 170 figures (instances), zombies (kid safe), throne hall, two worlds with a border of light, neon city, castle meadow
- sound.py (film 1) and sound4.py (Battleworld): orchestra, organ, effects, mix with the voice always 7 to 8 dB in front, -14 LUFS
- cut4.py + final4.py: timeline, subtitles, film. Start: bw.py go W01 ..., sound4.py mus fx mix, final4.py go NAME.mp4 mix4.wav
- A whole 44 s film takes about 1 hour of drawing with two processes.

## More facts for later films
Spider Queen (The Eagle 2, 1941; Marvel used her as a villain in 1993), Iron Man (Smash Comics 1, 1939), Thor (Weird Comics 1 to 5, 1940), Black Panther (Stars and Stripes 3, 1941, one story), Dr. Doom (Science Comics 1, 1940, shrinks Jan and Wanda), Daredevil (Silver Streak 6, 1940), Doctor Strange (Thrilling Comics 1, 1940).
Pages: archive.org ids weird-comics-004, eag2p00fc-hag2, SmashComics001, StarsAndStripes003_930. Never use panels with racist drawings, nazis or guns at people.
