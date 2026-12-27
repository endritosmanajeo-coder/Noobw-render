# BEFORE MARVEL: the living comic (made 27 Dec 2026)

## What it is
Shorts about superheroes from 1939 to 1941 that have the same names or ideas as Marvel heroes, 20 years earlier. The old comics are public domain (free for everybody), so we may show the real pages, animate them and rebuild the heroes in our own modern look.
Every hero: real old page as proof, then our modern version, then the two years ("AUG 1939" / "MARVEL: 1963").

## Why this and not Marvel itself
Marvel's own heroes, costumes, comic pages and film pictures are not drawn, copied or used by us. Talking about them (names, years, story) is fine. The owner knows this (27 Dec). A legal way to show the REAL new ones: he records a Marvel phone game himself (MARVEL Future Fight has the Doomsday suits since 22 Dec 2026; Netmarble's creator rules allow gameplay videos on YouTube with ad money, with a note that the video is not official). If he sends a recording, it goes in as "NOW" next to "1940".

## Facts, checked
- Spider Queen (Shannon Kane), The Eagle #2, Fox, Sept 1941: spider-web fluid, bracelets, "strong enough to swing on". Only 3 stories (#2 to #4, last Jan 1942). Marvel used her in 1993 (Invaders vol. 2) as a villain. Spider-Man: Aug 1962.
- Iron Man: "Hugh Hazzard and his Iron Man", Smash Comics #1, Quality, Aug 1939: a steel robot, the hero climbs inside. Marvel: March 1963.
- Thor: Weird Comics #1 to #5, Fox, from April 1940: weak blond man gets the power through the hammer, the hammer comes back after a throw (real panel in #4). Marvel: Aug 1962.
- Black Panther: Stars and Stripes Comics #3, Centaur, July 1941: one single appearance. Marvel: July 1966.
- Dr. Doom: Science Comics #1, Fox, Feb 1940: mad scientist, shrinks Jan (a man) and Wanda to insect size. Marvel: July 1962. Pages not found yet (not on archive.org under that name).
- More for later: Daredevil (Silver Streak Comics #6/#7, Lev Gleason, 1940), Doctor Strange (Thrilling Comics #1, Nedor, 1940), Minimidget (first shrinking hero, Centaur 1939), The Arrow (first archer hero, Centaur 1938), a second Dr. Doom (Yankee Comics #1, Chesler, 1941).

## Where the pages come from
archive.org (reachable from the workspace): weird-comics-004, eag2p00fc-hag2 (The Eagle 2), SmashComics001, StarsAndStripes003_930, Yankee_Comics_001, SilverStreakComics007, Fantastic Comics (fantastic-01-63, scan50 ...). comicbookplus.com and digitalcomicmuseum.com have everything but can't be reached from here. Never use: panels with racist drawings, nazis, guns at people, the "Webcomic Universe" page.

## The look: "living comic" (ink.py)
Real 3D (Blender, only one sun, no bounces, 4 samples) drawn by our own code like a modern printed comic: 3 flat tones, dots, hatching that follows the form, ink lines, coloured rim light, big blacks, paper print. Clean, crisp 1080x1920, about 5 s per drawing when the machine is free. Characters move on twos (12 drawings a second), the 2D camera on ones (24).
Files (repo folder before-marvel/): ink.py (engine), bodies.py (MakeHuman bodies, poses by directions, fists, mocap), heroes.py (muscles, hair, hammer, clouds, costumes with sharp borders), thor.py, panther.py, spider.py, doom.py (also Jan, Wanda, the spider), robot.py (Iron Man 1939), letters.py (comic lettering, name cards, subtitles), pages.py (old pages in 2.5D), *_shots.py, cut.py (timeline), final.py (film), sound.py (music, sounds, mix).
Lessons: name cards never over the face; first picture = the strongest close up, no white flash; render jobs one or two at a time (memory 8 GB); voice model never at the same time as rendering.

## Episodes
1. "Marvel did NOT invent Doctor Doom" (49.5 s): all five heroes. Made 27 Dec 2026.
2. Idea, ready to write: the full story of the Spider Queen (husband's "useless" web fluid, bracelets, crooked police chief, 3 stories, forgotten, then Marvel makes her the villain in 1993).
3. Thor 1940. 4. Iron Man 1939 against the gorilla. 5. The Black Panther with one story.
