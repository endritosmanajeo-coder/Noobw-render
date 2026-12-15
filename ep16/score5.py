"""Dreamcore lo-fi beat with real sampled instruments: felt piano, nylon guitar, music box, strings, soft drums. python3 score5.py [loop]"""
import pretty_midi as pm, json, subprocess, sys
LOOP = len(sys.argv) > 1 and sys.argv[1] == "loop"
BPM = 84; b = 60/BPM; bar = 4*b; s16 = b/4
if LOOP: END = 8*bar; E = {}
else: TL = json.load(open("timeline.json")); E = TL["ev"]; END = TL["end"]
M = pm.PrettyMIDI(initial_tempo=BPM)
def I(p, d=False): i = pm.Instrument(program=p, is_drum=d); M.instruments.append(i); return i
piano, gtr, box, strings, pad, bass, dr, cel = I(0), I(24), I(10), I(49), I(89), I(33), I(0, True), I(8)
N = pm.note_name_to_number
def n(i, p, t, d, v):
    if t >= END-0.01 or t < 0: return
    i.notes.append(pm.Note(velocity=int(max(1, min(127, v))), pitch=N(p) if isinstance(p, str) else p, start=t, end=min(t+d, END)))
PROG = [("F2", ["F3", "A3", "C4", "E4"]), ("E2", ["E3", "G3", "B3", "D4"]), ("D2", ["D3", "F3", "A3", "C4"]), ("C2", ["C3", "E3", "G3", "B3"])]
HOOK = [[("E5", 0, 1), ("C5", 1, .5), ("A4", 1.5, 1.5), ("G4", 3, 1)], [("A4", 0, 1), ("E5", 1, 1), ("D5", 2, 2)],
        [("C5", 0, 1), ("B4", 1, .5), ("G4", 1.5, 1.5), ("E4", 3, 1)], [("G4", 0, 1), ("A4", 1, 1), ("C5", 2, 2)]]
def beat_bar(t0, v=1.0, k=0):
    for st in (0, 10): n(dr, 36, t0+st*s16, .1, int(78*v))                       # soft kick
    if k % 2: n(dr, 36, t0+7*s16, .1, int(55*v))
    for st in (4, 12): n(dr, 37, t0+st*s16, .08, int(70*v)); n(dr, 39, t0+st*s16+0.012, .05, int(38*v))  # rimshot + soft clap
    for st in range(0, 16, 2): n(dr, 42, t0+st*s16+(0.018 if st % 4 else 0), .03, int((40 if st % 4 == 0 else 26)*v))  # swung hats
    n(dr, 70, t0+14*s16, .04, int(30*v))
def section(a, z, drums=True, melody=True, v=1.0, bright=False):
    k = 0; t0 = a
    while t0 < z-1e-6:
        root, ch = PROG[k % 4]
        for j, p in enumerate(ch): n(piano, p, t0+j*0.025, bar*0.95, int((58 if j == 0 else 48)*v))   # rolled felt-piano chord
        for st in (2, 6, 9, 13): n(piano, ch[(st//3) % len(ch)], t0+st*s16, s16*2, int(36*v))         # little piano answers
        for e, st in enumerate((0, 3, 6, 8, 11, 14)): n(gtr, ch[e % len(ch)], t0+st*s16, s16*3, int(50*v))  # nylon guitar pattern
        n(bass, root, t0, b*1.8, int(70*v)); n(bass, root, t0+2.5*b, b*1.2, int(58*v))
        n(strings, ch[1], t0, bar, int(34*v)); n(pad, ch[-1], t0, bar, int(30*v))
        if melody:
            for p, st, ln in HOOK[k % 4]: n(box, p, t0+st*b, ln*b, int(64*v)); (n(cel, N(p)+12, t0+st*b, ln*b*0.5, int(35*v)) if bright else None)
        if drums: beat_bar(t0, v, k)
        k += 1; t0 += bar
if LOOP: section(0, END)
else:
    section(0, E["cold_end"], drums=False)
    section(E["cold_end"], E["news"])
    section(E["news"], E["catch"], drums=True, melody=False, v=0.8)
    for t in (E["red"], E["blue"], E["green"]): n(cel, "E6", t+0.1, 2.0, 70); n(cel, "B5", t+0.3, 2.0, 55)
    for i_ in range(int((E["orange"]-E["catch"])/0.7)): n(box, "E5", E["catch"]+0.3+i_*0.7, 0.6, 40)
    section(E["burst"], E["tomorrow"], v=1.05, bright=True)
    section(E["tomorrow"], END, drums=False, v=0.8)
tag = "dreambeat_loop" if LOOP else "score5"; M.write(f"music/{tag}.mid")
subprocess.run(f"fluidsynth -ni -g 0.85 -r 44100 -F music/{tag}_raw.wav assets/sf/GeneralUser-GS.sf2 music/{tag}.mid", shell=True, capture_output=True)
af = ("vibrato=f=0.5:d=0.08,aecho=0.8:0.6:220|470:0.3|0.18,lowpass=f=7500,highpass=f=35,"
      "acompressor=threshold=-20dB:ratio=2.5:attack=15:release=150,loudnorm=I=-14:TP=-1.5")
out = "music/in_this_town_dreamcore_beat.mp3" if LOOP else "music/score.wav"
subprocess.run(f"ffmpeg -y -loglevel error -i music/{tag}_raw.wav -f lavfi -i 'anoisesrc=c=pink:a=0.005:d={END+2:.2f}' "
               f"-filter_complex \"[0:a]{af}[m];[1:a]lowpass=f=2500[h];[m][h]amix=inputs=2:normalize=0\" -ar 44100 {'-b:a 192k' if LOOP else '-ac 1'} -t {END:.3f} {out}", shell=True)
print("ok", out, round(END, 1))
