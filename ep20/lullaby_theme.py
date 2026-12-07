"""Ep5 'last one awake' theme: a music-box lullaby (original melody) -> tense held night strings under the clock ticks -> midnight bell
-> silence -> warm sky-town swell (choir, strings, harp, celesta) on the same lullaby -> tender goodbye -> bright morning -> lone music box end."""
import pretty_midi as pm, subprocess, numpy as np, soundfile as sf, json, sys
E = json.load(open("music_cues.json"))
BPM = 72; b = 60/BPM; bar = 4*b
M = pm.PrettyMIDI(initial_tempo=BPM)
def I(p): i = pm.Instrument(program=p); M.instruments.append(i); return i
box, cel, harp, piano, strings, vln, cello, choir, bass, pad, glock, bells = I(10), I(8), I(46), I(0), I(48), I(40), I(42), I(52), I(43), I(89), I(9), I(14)
N = lambda p: p if isinstance(p, int) else pm.note_name_to_number(p)
def n(i, p, t, d, v):
    p = N(p) if isinstance(p, str) else p; i.notes.append(pm.Note(velocity=int(max(1, min(127, v))), pitch=p, start=t, end=t+d))
# F major lullaby: F - Dm - Bb - C | F - Am - Bb - C(sus->C)
PROG = [("F2", ["F4", "A4", "C5"]), ("D2", ["D4", "F4", "A4"]), ("Bb1", ["Bb3", "D4", "F4"]), ("C2", ["C4", "E4", "G4"]),
        ("F2", ["F4", "A4", "C5"]), ("A1", ["A3", "C4", "E4"]), ("Bb1", ["Bb3", "D4", "F4"]), ("C2", ["C4", "F4", "G4"])]
# melody per bar: (note, beat, length) — an original, simple rocking tune
MEL = [[("C5", 0, 1), ("A4", 1, 1), ("F4", 2, 2)], [("D5", 0, 1), ("C5", 1, 1), ("A4", 2, 2)], [("Bb4", 0, 1), ("A4", 1, 1), ("G4", 2, 1), ("F4", 3, 1)], [("G4", 0, 3), ("C5", 3, 1)],
       [("C5", 0, 1), ("A4", 1, 1), ("F4", 2, 2)], [("E5", 0, 1), ("C5", 1, 1), ("A4", 2, 2)], [("D5", 0, 1), ("C5", 1, 1), ("Bb4", 2, 1), ("G4", 3, 1)], [("F4", 0, 4)]]
def melody(inst, t, k, v, oct=0, legato=1.0):
    for p, bt, ln in MEL[k % 8]: n(inst, N(p)+12*oct, t+bt*b, ln*b*legato, v)
END = E["end"]; t = 0.0; k = 0
while t < END-3:
    root, ch = PROG[k % 8]
    sec = ("lull" if t < E["lights"] else "night" if t < E["strike"]-0.2 else "silence" if t < E["sky"]-0.5 else "sky" if t < E["gift"] else
           "bye" if t < E["back"] else "morning" if t < E["final"] else "end")
    if sec == "lull":  # music box carries the lullaby, harp rocking, soft pad
        melody(box, t, k, 62, 1); n(pad, ch[0], t, bar, 32); n(pad, ch[2], t, bar, 28)
        for j, p in enumerate([N(root)+12, ch[0], ch[1], ch[2]]): n(harp, p, t+j*b, 1.5*b, 40)
        if t > E["bed"]: n(cello, N(root)+12, t, bar, 38)
    if sec == "night":  # held, lonely strings; the music box slows to single notes
        n(strings, ch[0], t, bar, 36); n(strings, ch[2], t, bar, 32); n(bass, root, t, bar, 36)
        p, bt, ln = MEL[k % 8][0]; n(box, N(p)+12, t+bt*b, 2*b, 40)
    if sec == "sky":  # warm, big, the lullaby on violins over choir
        v = 78
        for p in ch: n(choir, N(p)+12, t, bar, v-14); n(strings, p, t, bar, v-18)
        n(bass, root, t, bar, v-20); n(cello, N(root)+12, t, bar, v-18); melody(vln, t, k, v, 1)
        for j, p in enumerate([ch[0], ch[1], ch[2], N(ch[0])+12, N(ch[1])+12, N(ch[2])+12]): n(harp, p, t+j*b/1.5, 2*b, 58)
        for j, p in enumerate([ch[0], ch[1], ch[2], N(ch[1])+12]): n(cel, N(p)+12, t+j*b, b, 42)
    if sec == "bye":  # tender: solo cello melody, harp, soft choir
        melody(cello, t, k, 68, -1); n(choir, N(ch[0])+12, t, bar, 40); n(choir, N(ch[2])+12, t, bar, 36)
        for j, p in enumerate([ch[0], ch[1], ch[2], N(ch[1])+12]): n(harp, p, t+j*b, 2*b, 48)
    if sec == "morning":  # bright: piano + glockenspiel lullaby, light pizzicato feel
        melody(glock, t, k, 60, 1, 0.5); melody(piano, t, k, 62, 0)
        for j in range(4): n(piano, N(ch[j % 3])-12 if j else N(root)+12, t+j*b, 0.8*b, 46)
        n(strings, ch[0], t, bar, 38)
    if sec == "end":  # alone again: the music box, slower, warm pad
        melody(box, t, k, 54, 1); n(pad, ch[0], t, bar, 30); n(pad, ch[1], t, bar, 26)
    t += bar; k += 1
for p in ("F3", "C4", "F4", "A4"): n(pad, p, t, 3, 34)
n(box, "F6", t, 2, 46)
# the midnight bell: tubular bells, low and long
for j in range(2): n(bells, "F3", E["strike"]+j*1.6, 3.0, 110-j*25); n(bells, "C4", E["strike"]+j*1.6, 3.0, 90-j*25)
M.write("music/lullaby.mid")
subprocess.run("fluidsynth -ni -g 0.7 -r 44100 -F music/lull_raw.wav ../ep16/assets/sf/GeneralUser-GS.sf2 music/lullaby.mid", shell=True, capture_output=True)
x, sr = sf.read("music/lull_raw.wav", dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
N_ = int((END+2)*sr); x = np.pad(x, (0, max(0, N_-len(x))))[:N_]
# fade into silence just before the bell, and a breath of silence after it
tt = np.arange(N_)/sr; g = np.ones(N_)
g *= np.clip((E["strike"]-0.1-tt)/0.8, 0, 1)+(tt >= E["strike"]-0.1)
x = x*g
L_ = int(3.2*sr); rng = np.random.default_rng(2); ir = rng.standard_normal(L_)*np.exp(-np.arange(L_)/sr/0.9); ir[:int(0.02*sr)] *= np.linspace(0, 1, int(0.02*sr)); ir /= np.abs(ir).sum()/16
sf.write("music/lull_dry.wav", x.astype(np.float32), sr); sf.write("music/hall_ir.wav", ir.astype(np.float32), sr)
subprocess.run("ffmpeg -y -loglevel error -i music/lull_dry.wav -i music/hall_ir.wav -filter_complex \"[0:a]asplit[d][w];[w][1:a]afir=dry=10:wet=10[r];[d][r]amix=inputs=2:weights='1 0.9',highpass=f=30,acompressor=threshold=-20dB:ratio=2:attack=40:release=400,loudnorm=I=-15:TP=-1.5,afade=t=in:d=0.4\" -ac 1 music/lullaby_theme.wav", shell=True)
print("ok", END)
