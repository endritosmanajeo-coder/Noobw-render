"""Synced score for In This Town Ep1 (real sampled instruments via FluidR3 GM)."""
import pretty_midi as pm, json, subprocess
TL = json.load(open("timeline.json")); E = TL["ev"]; END = TL["end"]
BPM = 96; b = 60/BPM; M = pm.PrettyMIDI(initial_tempo=BPM)
def I(p, d=False): i = pm.Instrument(program=p, is_drum=d); M.instruments.append(i); return i
box, cel, pia, pizz, bass, strg, trem, choir, brass, hit, glk, tim, dr = I(10), I(8), I(0), I(45), I(33), I(48), I(44), I(52), I(61), I(55), I(9), I(47), I(0, True)
N = pm.note_name_to_number
def n(i, p, t, d, v):
    if t >= END-0.05: return
    i.notes.append(pm.Note(velocity=int(max(1, min(127, v))), pitch=N(p) if isinstance(p, str) else p, start=t, end=min(t+d, END)))
MIN_A = [("A5", 1), ("C6", 1), ("B5", .5), ("G#5", .5), ("A5", 1)]; MIN_B = [("A5", 1), ("C6", 1), ("E6", 1), ("D#6", 1)]
MAJ_A = [("A5", 1), ("C#6", 1), ("B5", .5), ("G#5", .5), ("A5", 1)]; MAJ_B = [("A5", 1), ("C#6", 1), ("E6", 1), ("A6", 1)]
def phrase(inst, ph, t0, sh=0, v=85, leg=0.92, t_end=1e9):
    t = t0
    for p, d in ph:
        if t >= t_end: break
        n(inst, N(p)+sh, t, d*b*leg, v); t += d*b
def bars(a, z): t = a; out = []
while_ = None
def grid(a, z, step):
    t = a; out = []
    while t < z-1e-6: out.append(t); t += step
    return out
PROG_MIN = [("A2", ["A3", "C4", "E4"]), ("F2", ["F3", "A3", "C4"]), ("C3", ["C4", "E4", "G4"]), ("E2", ["E3", "G#3", "B3"])]
PROG_MAJ = [("A2", ["A3", "C#4", "E4"]), ("F#2", ["F#3", "A3", "C#4"]), ("D3", ["D4", "F#4", "A4"]), ("E2", ["E3", "G#3", "B3"])]
# A: hook — music box lullaby, choir, heartbeat
for k, t0 in enumerate(grid(0, E["cold_end"], 4*b)):
    phrase(box, MIN_A if k % 2 == 0 else MIN_B, t0, 0, 80, t_end=E["cold_end"]); n(choir, "A3", t0, 4*b, 50); n(choir, "E4", t0, 4*b, 40); n(dr, 36, t0, .1, 70); n(dr, 36, t0+.25, .1, 45); n(dr, 36, t0+2*b, .1, 70); n(dr, 36, t0+2*b+.25, .1, 45)
# B: groove through Monday-Wednesday
A0, A1 = E["cold_end"], E["news"]
for k, t0 in enumerate(grid(A0, A1, 4*b)):
    root, ch = PROG_MIN[k % 4]
    for beat in range(4):
        tb = t0+beat*b
        n(dr, 36 if beat in (0, 2) else 38, tb, .1, 95 if beat in (0, 2) else 75)
        for s in range(2): n(dr, 42, tb+s*b/2, .05, 55)
        n(bass, root, tb, b*0.8, 85); n(pizz, ch[beat % 3], tb, b*0.4, 70); n(pizz, ch[(beat+1) % 3], tb+b/2, b*0.3, 55)
    if k % 2 == 1: phrase(box, MIN_A if k % 4 == 1 else MIN_B, t0, 0, 78, t_end=A1)
    for p in ch: n(strg, N(p)-12, t0, 4*b, 38)
for ev in ("red", "blue", "green"):  # a hit every time a color dies
    t = E[ev]+0.15
    for p in ("A2", "A3", "E4", "A4"): n(hit, p, t, 0.9, 115)
    n(tim, "A2", t, 1.0, 120); n(dr, 49, t, 1.2, 110)
# C: news — drums out, tremolo rising
for k, t0 in enumerate(grid(E["news"], E["yellow"], b/2)):
    n(trem, 57+k, t0, b/2, 50+k*2); n(trem, 64+k, t0, b/2, 45+k*2)
for t0 in grid(E["news"], E["yellow"], b): n(dr, 36, t0, .1, 80)
# D: chase
for k, t0 in enumerate(grid(E["yellow"], E["catch"], b/2)):
    n(dr, 36, t0, .08, 105); n(dr, 42, t0, .05, 70); n(dr, 42, t0+b/4, .05, 55)
    n(strg, ["A2", "A2", "A2", "A#2"][k % 4], t0, b/2*0.9, 95); n(strg, ["A3", "A3", "A3", "A#3"][k % 4], t0, b/2*0.9, 75)
    if k % 4 == 3: n(dr, [45, 47, 50][k % 3], t0, .1, 100)
    if k % 8 == 0: n(brass, "A3", t0, b*0.5, 100); n(brass, "E4", t0, b*0.5, 90)
# E: frozen — silence, ticking, one eerie note
n(choir, "E4", E["catch"], E["burst"]-E["catch"]-0.3, 35)
for t0 in grid(E["catch"]+0.3, E["orange"], 0.5): n(dr, 76, t0, .05, 60)
# F: burst — the motif in A major, full band
F0, F1 = E["burst"], E["tomorrow"]
n(dr, 49, F0, 1.5, 125); n(tim, "A2", F0, 1.2, 127)
for p in ("A2", "E3", "A3", "C#4", "E4", "A4"): n(hit, p, F0, 1.0, 110)
for k, t0 in enumerate(grid(F0, F1, 4*b)):
    root, ch = PROG_MAJ[k % 4]
    phrase(brass, MAJ_A if k % 2 == 0 else MAJ_B, t0, -12, 95, t_end=F1); phrase(glk, MAJ_A if k % 2 == 0 else MAJ_B, t0, 0, 80, t_end=F1)
    for p in ch: n(strg, p, t0, 4*b, 70)
    for beat in range(4):
        tb = t0+beat*b; n(dr, 36 if beat in (0, 2) else 38, tb, .1, 110); n(dr, 42, tb, .05, 70); n(dr, 42, tb+b/2, .05, 60); n(bass, root, tb, b*0.8, 95)
# G: cliffhanger — lullaby alone, slowing, unresolved
for k, t0 in enumerate(grid(F1, END-2.6, 4*b)): phrase(box, MIN_A if k % 2 == 0 else MIN_B, t0, 0, 70, leg=0.98, t_end=END-2.6)
n(box, "D#6", E["wait"]+0.1, 2.0, 70); n(choir, "D#4", E["wait"], 2.5, 40); n(tim, "A1", E["wait"]+0.1, 1.5, 90)
# end card: soft lullaby
for k, t0 in enumerate(grid(END-2.4, END, 4*b)): phrase(cel, MIN_A, t0, 0, 60, t_end=END)
M.write("music/score.mid")
subprocess.run("fluidsynth -ni -g 0.9 -r 44100 -F music/score_raw.wav assets/sf/GeneralUser-GS.sf2 music/score.mid", shell=True, capture_output=True)
subprocess.run("ffmpeg -y -loglevel error -i music/score_raw.wav -af 'aecho=0.8:0.5:70|140:0.22|0.12,highpass=f=30,loudnorm=I=-16:TP=-1.5' -ar 44100 -ac 1 music/score.wav", shell=True)
print("score ok", round(END, 1))
