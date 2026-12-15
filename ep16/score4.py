"""Dreamcore / old-Roblox-nostalgia ambient bed: soft pads, distant echoing music box, warm maj7 chords, no drums.
python3 score4.py [loop]"""
import pretty_midi as pm, json, subprocess, sys
LOOP = len(sys.argv) > 1 and sys.argv[1] == "loop"
BPM = 72; b = 60/BPM; bar = 4*b
if LOOP: END = 8*bar; E = {}
else: TL = json.load(open("timeline.json")); E = TL["ev"]; END = TL["end"]
M = pm.PrettyMIDI(initial_tempo=BPM)
def I(p): i = pm.Instrument(program=p); M.instruments.append(i); return i
pad, pad2, choir, box, cel, ep, bass, bowed = I(89), I(88), I(91), I(10), I(8), I(4), I(32), I(92)
N = pm.note_name_to_number
def n(i, p, t, d, v):
    if t >= END-0.01 or t < 0: return
    i.notes.append(pm.Note(velocity=int(max(1, min(127, v))), pitch=N(p) if isinstance(p, str) else p, start=t, end=min(t+d, END)))
# warm nostalgic maj7 loop: Fmaj7 - Em7 - Dm9 - Cmaj7(add9)
PROG = [("F2", ["F3", "A3", "C4", "E4"]), ("E2", ["E3", "G3", "B3", "D4"]), ("D2", ["D3", "F3", "A3", "E4"]), ("C2", ["C3", "E3", "G3", "B3", "D4"])]
MOT = [("E5", 0, 1.5), ("C5", 1.5, .5), ("A4", 2, 1), ("G4", 3, 1), ("A4", 4, 2), ("E5", 6, 1), ("D5", 7, 1),   # 2-bar distant melody (in beats)
       ("C5", 8, 1.5), ("B4", 9.5, .5), ("G4", 10, 2), ("E4", 12, 3)]
def bed(a, z, v=1.0, melody=True, bright=False):
    k = 0; t0 = a
    while t0 < z-1e-6:
        root, ch = PROG[k % 4]
        for p in ch: n(pad, p, t0, bar*1.02, int(52*v)); n(pad2, N(p)+12, t0+0.05, bar, int(30*v))
        n(bass, root, t0, bar*0.98, int(55*v)); n(choir, ch[1], t0, bar, int(28*v))
        for e in range(8):  # slow e-piano arpeggio, like a memory
            n(ep, ch[e % len(ch)], t0+e*b/2, b*0.9, int((44 if e % 2 == 0 else 32)*v))
        if melody:
            off = 0 if k % 2 == 0 else 8
            for p, st, ln in MOT:
                if off <= st < off+4 if False else off <= st < off+8 and st-off < 4:
                    pass
            for p, st, ln in MOT:
                if (k % 2 == 0 and st < 4) or (k % 2 == 1 and 4 <= st < 8) or False: pass
            seg = [m_ for m_ in MOT if (st0 := (k % 3)*4) <= m_[1] < st0+4]
            for p, st, ln in seg:
                tt = t0+(st-(k % 3)*4)*b; n(box, p, tt, ln*b, int(62*v));
                if bright: n(cel, N(p)+12, tt, ln*b*0.6, int(40*v))
        if k % 2 == 1: n(bowed, ch[-1], t0, bar*2, int(30*v))
        k += 1; t0 += bar
if LOOP: bed(0, END)
else:
    bed(0, E["news"])
    bed(E["news"], E["catch"], v=0.85, melody=False)
    for t in (E["red"], E["blue"], E["green"]): n(cel, "E6", t+0.1, 2.0, 70); n(cel, "B5", t+0.25, 2.0, 55)  # soft chime per lost colour
    for i_ in range(int((E["orange"]-E["catch"])/0.75)): n(box, "E5", E["catch"]+0.3+i_*0.75, 0.6, 38)  # one lonely note, like a stopped clock
    n(pad, "C4", E["catch"], E["orange"]-E["catch"], 40)
    bed(E["burst"], E["tomorrow"], v=1.1, bright=True)
    bed(E["tomorrow"], END, v=0.8)
tag = "dream_loop" if LOOP else "score4"; M.write(f"music/{tag}.mid")
subprocess.run(f"fluidsynth -ni -g 0.8 -r 44100 -F music/{tag}_raw.wav assets/sf/GeneralUser-GS.sf2 music/{tag}.mid", shell=True, capture_output=True)
# dreamy processing: tape wobble, chorus, long distant echoes, soft lowpass, faint vinyl hiss
af = ("vibrato=f=0.6:d=0.12,chorus=0.6:0.9:55|70:0.4|0.32:0.25|0.4:2|1.5,"
      "aecho=0.8:0.7:260|530|810:0.45|0.32|0.22,lowpass=f=6500,highpass=f=40,loudnorm=I=-16:TP=-1.5")
out = "music/in_this_town_dream_loop.mp3" if LOOP else "music/score.wav"
subprocess.run(f"ffmpeg -y -loglevel error -i music/{tag}_raw.wav -f lavfi -i 'anoisesrc=c=pink:a=0.006:d={END+2:.2f}' "
               f"-filter_complex \"[0:a]{af}[m];[1:a]lowpass=f=3000[h];[m][h]amix=inputs=2:normalize=0,afade=t=in:d=0.4\" "
               f"-ar 44100 {'-b:a 192k' if LOOP else '-ac 1'} -t {END:.3f} {out}", shell=True)
print("ok", out, round(END, 1))
