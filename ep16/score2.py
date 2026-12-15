"""Upbeat storytelling score (136 BPM, plucky, claps/hats) synced to the timeline. Same story beats, brighter style."""
import pretty_midi as pm, json, subprocess, sys
TL = json.load(open("timeline.json")); E = TL["ev"]; END = TL["end"]
BPM = 140; b = 60/BPM; M = pm.PrettyMIDI(initial_tempo=BPM)
def I(p, d=False): i = pm.Instrument(program=p, is_drum=d); M.instruments.append(i); return i
pizz, mar, kal, glk, bass, strg, hit, tim, dr, bell = I(45), I(12), I(108), I(9), I(38), I(48), I(55), I(47), I(0, True), I(14)
N = pm.note_name_to_number
def n(i, p, t, d, v):
    if t >= END-0.02 or t < 0: return
    i.notes.append(pm.Note(velocity=int(max(1, min(127, v))), pitch=N(p) if isinstance(p, str) else p, start=t, end=min(t+d, END)))
def grid(a, z, step):
    t = a; out = []
    while t < z-1e-6: out.append(t); t += step
    return out
MIN = [("F#2", ["F#4", "A4", "C#5"]), ("D2", ["D4", "F#4", "A4"]), ("A1", ["A3", "C#4", "E4"]), ("C#2", ["C#4", "E#4", "G#4"])]
MAJ = [("D2", ["D4", "F#4", "A4"]), ("A1", ["A3", "C#4", "E4"]), ("B1", ["B3", "D4", "F#4"]), ("G2", ["G4", "B4", "D5"])]
HOOKM = ["F#5", "A5", "C#6", "A5", "G#5", "E5", "F#5", None]  # 8 eighths: the catchy motif
HOOKJ = ["F#5", "A5", "D6", "A5", "B5", "A5", "F#5", None]
def section(a, z, prog, motif, drums=True, dense=1.0, v=1.0):
    for k, t0 in enumerate(grid(a, z, 4*b)):
        root, ch = prog[k % 4]
        for e in range(8):  # plucky arpeggio in eighths
            te = t0+e*b/2
            if te >= z: break
            n(pizz, ch[[0, 1, 2, 1, 0, 2, 1, 2][e]], te, b*0.35, int(78*v)); n(mar, ch[[2, 0, 1, 2, 1, 0, 2, 1][e]], te+b/4, b*0.2, int(45*v*dense))
            if motif[e] and k % 2 == 1: n(kal, motif[e], te, b*0.45, int(88*v))
        for beat in range(4):
            tb = t0+beat*b
            if tb >= z: break
            n(bass, root, tb, b*0.6, int(92*v))
            if drums:  # jersey-club bounce: syncopated kicks + claps on 2/4
                for off in ((0, 0.75) if beat in (0, 2) else (0.5,)): n(dr, 36, tb+off*b, .1, int(108*v))
                if beat in (1, 3): n(dr, 39, tb, .1, int(98*v)); n(dr, 38, tb, .08, int(55*v))
                if beat == 3 and k % 2 == 1: [n(dr, 39, tb+b*q/3, .05, int(80*v)) for q in (1, 2)]
                for s in range(4 if dense > 0.6 else 2): n(dr, 42, tb+s*b/(4 if dense > 0.6 else 2), .04, int((62 if s % 2 == 0 else 40)*v))
# 0: hook — motif alone with sparse beat
section(0, E["cold_end"], MIN, HOOKM, drums=True, dense=0.4, v=0.85)
for t0 in grid(0, E["cold_end"], 4*b): n(bell, "F#5", t0, 2*b, 55)
# 1: story groove
section(E["cold_end"], E["news"], MIN, HOOKM)
for ev in ("red", "blue", "green"):  # stinger per lost colour
    t = E[ev]+0.12
    for p in ("F#2", "F#3", "C#4", "F#4"): n(hit, p, t, 0.6, 110)
    n(dr, 49, t, 1.0, 100); n(glk, "C#6", t+0.05, 0.4, 70)
# 2: news + midnight — beat drops to half, low strings, ticking
for t0 in grid(E["news"], E["catch"], b):
    n(dr, 36, t0, .1, 90); n(dr, 42, t0+b/2, .04, 50)
for k, t0 in enumerate(grid(E["news"], E["catch"], 2*b)): n(strg, ["F#2", "F#2", "G2", "F#2"][k % 4], t0, 2*b*0.95, 80); n(pizz, "F#3", t0, b*0.3, 70)
for t0 in grid(E["yellow"], E["catch"], b/2): n(dr, 42, t0, .04, 70)  # chase hats
# 3: frozen — near silence, a ticking clock
for t0 in grid(E["catch"]+0.2, E["orange"], 0.5): n(dr, 76, t0, .05, 55)
n(strg, "C#3", E["catch"], E["orange"]-E["catch"], 40)
# 4: burst — same motif, major, full energy
F0, F1 = E["burst"], E["tomorrow"]
n(dr, 49, F0, 1.2, 120); n(tim, "D2", F0, 1.0, 120)
for p in ("D3", "A3", "D4", "F#4"): n(hit, p, F0, 0.8, 110)
section(F0, F1, MAJ, HOOKJ, v=1.05)
for t0 in grid(F0, F1, 4*b): n(strg, "D4", t0, 4*b, 55); n(strg, "A4", t0, 4*b, 50)
# 5: cliffhanger — motif slows on bells, no drums
for k, t0 in enumerate(grid(F1, END-2.6, b)):
    nt = HOOKM[k % 7]
    if nt: n(bell, nt, t0, b*0.9, 60)
n(hit, "F#2", E["wait"]+0.1, 0.8, 100); n(tim, "F#1", E["wait"]+0.1, 1.2, 100)
# end card: light groove so it loops back into the hook
section(END-2.4, END, MIN, HOOKM, dense=0.4, v=0.75)
M.write("music/score2.mid")
sf2 = "assets/sf/GeneralUser-GS.sf2"
subprocess.run(f"fluidsynth -ni -g 0.9 -r 44100 -F music/score2_raw.wav {sf2} music/score2.mid", shell=True, capture_output=True)
subprocess.run("ffmpeg -y -loglevel error -i music/score2_raw.wav -af 'highpass=f=35,loudnorm=I=-16:TP=-1.5' -ar 44100 -ac 1 music/score.wav", shell=True)
print("score2 ok", round(END, 1))
