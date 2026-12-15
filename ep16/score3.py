"""Original playful electronic story bed, 116 BPM: hook from bar 1, bouncy groove, plucks, warm synth bass, subtle pad. Synced stingers.
Usage: python3 score3.py [loop]  -> 'loop' renders a standalone seamless 8-bar loop."""
import pretty_midi as pm, json, subprocess, sys
LOOP = len(sys.argv) > 1 and sys.argv[1] == "loop"
BPM = 116; b = 60/BPM; bar = 4*b
if LOOP: END = 16*bar; E = {}
else: TL = json.load(open("timeline.json")); E = TL["ev"]; END = TL["end"]
M = pm.PrettyMIDI(initial_tempo=BPM)
def I(p, d=False): i = pm.Instrument(program=p, is_drum=d); M.instruments.append(i); return i
lead, pluck, xylo, bass, pad, sparkle, dr, hit = I(80), I(46), I(13), I(38), I(89), I(108), I(0, True), I(55)
N = pm.note_name_to_number
def n(i, p, t, d, v):
    if t >= END-0.01 or t < 0: return
    i.notes.append(pm.Note(velocity=int(max(1, min(127, v))), pitch=N(p) if isinstance(p, str) else p, start=t, end=min(t+d, END)))
# progression (E minor, quirky): Em - C - G - D/F#  | motif = 2 bars, 16 sixteenths each
PROG = [("E2", ["E4", "G4", "B4"]), ("C2", ["C4", "E4", "G4"]), ("G1", ["G3", "B3", "D4"]), ("D2", ["D4", "F#4", "A4"])]
MOTIF = [("E5", 0, 1), ("G5", 2, 1), ("B5", 3, 1), ("A5", 5, 1), ("G5", 6, 2), ("E5", 8, 1), ("D5", 10, 1), ("E5", 11, 3),   # bar A
         ("E5", 16, 1), ("G5", 18, 1), ("B5", 19, 1), ("D6", 21, 1), ("C6", 22, 2), ("B5", 24, 1), ("A5", 26, 1), ("G5", 27, 3)]  # bar B
s16 = b/4
def groove(a, z, drums=True, melody=True, v=1.0):
    k = 0; t0 = a
    while t0 < z-1e-6:
        root, ch = PROG[k % 4]
        # bass: bouncy offbeat pattern
        for st, ln in ((0, 2), (3, 1), (6, 2), (8, 1), (10, 2), (14, 1)): n(bass, root if st != 10 else N(root)+7, t0+st*s16, ln*s16*0.9, int(98*v))
        # plucks: 16th arpeggio, accented
        for st in range(16):
            if st in (1, 5, 9, 13) or st % 2 == 0: n(pluck, ch[st % 3], t0+st*s16, s16*0.8, int((70 if st % 4 == 0 else 50)*v))
        n(pad, ch[0], t0, bar, int(40*v)); n(pad, ch[2], t0, bar, int(34*v))
        if melody:
            off = 0 if k % 2 == 0 else 16
            for p, st, ln in MOTIF:
                if off <= st < off+16:
                    tt = t0+(st-off)*s16; n(lead, p, tt, ln*s16*0.85, int(78*v)); n(xylo, p, tt, s16*0.6, int(55*v))
        if drums:
            for beat in range(4):
                tb = t0+beat*b; n(dr, 36, tb, .1, int((112 if beat in (0, 2) else 95)*v))
                if beat in (1, 3): n(dr, 39, tb, .1, int(100*v)); n(dr, 40, tb, .08, int(45*v))
                for q in range(4): n(dr, 42 if q != 2 else 44, tb+q*s16, .04, int((60 if q % 2 == 0 else 38)*v))
                n(dr, 70, tb+2*s16, .05, int(35*v))  # shaker
            if k % 4 == 3:  # little fill into the next phrase
                for q in range(4): n(dr, 39, t0+3*b+q*s16, .04, int((60+q*12)*v))
        if k % 2 == 1: n(sparkle, ch[2]+(12 if isinstance(ch[2], int) else 0) if False else ch[2], t0+3.5*b, b*0.4, int(45*v))
        k += 1; t0 += bar
if LOOP:
    groove(0, END)
else:
    # one consistent groove, gently thinned in the tense middle, silent beat at the frozen moment
    groove(0, E["news"])
    groove(E["news"]-((E["news"]) % bar), E["catch"], drums=True, melody=False, v=0.85) if False else groove(E["news"], E["catch"], melody=False, v=0.85)
    for t0 in [E["catch"]+0.2+0.5*i for i in range(int((E["orange"]-E["catch"])/0.5))]: n(dr, 76, t0, .05, 50)
    n(pad, "B3", E["catch"], E["orange"]-E["catch"], 45)
    for ev in ("red", "blue", "green", "burst"):
        t = E[ev]+0.1
        for p in ("E3", "B3", "E4"): n(hit, p, t, 0.5, 105)
        n(dr, 49, t, 1.0, 105)
    groove(E["burst"], E["tomorrow"], v=1.08)
    groove(E["tomorrow"], END-2.6, drums=False, v=0.8)
    groove(END-2.6, END, v=0.95)  # ends on the groove, loops back into the hook
tag = "loop" if LOOP else "score3"
M.write(f"music/{tag}.mid")
subprocess.run(f"fluidsynth -ni -g 0.85 -r 44100 -F music/{tag}_raw.wav assets/sf/GeneralUser-GS.sf2 music/{tag}.mid", shell=True, capture_output=True)
out = "music/in_this_town_bed_loop.mp3" if LOOP else "music/score.wav"
af = "'highpass=f=30,acompressor=threshold=-18dB:ratio=3:attack=10:release=120,loudnorm=I=-14:TP=-1.5'"
subprocess.run(f"ffmpeg -y -loglevel error -i music/{tag}_raw.wav -af {af} -ar 44100 {'-b:a 192k' if LOOP else '-ac 1'} -t {END:.3f} {out}", shell=True)
print("ok", out, round(END, 1))
