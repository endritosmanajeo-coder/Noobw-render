"""Ep6 '3 AM knock' theme: a slow, slightly detuned music-box lullaby in A minor over a cold drone; total silence before the
knocks; a low pulse + held strings at the door; a dissonant stab at the mom reveal; a high string cluster at the M reveal; a lone
music box at the end."""
import pretty_midi as pm, subprocess, numpy as np, soundfile as sf, json
E = json.load(open("music_cues.json"))
BPM = 56; b = 60/BPM; bar = 4*b
M = pm.PrettyMIDI(initial_tempo=BPM)
def I(p): i = pm.Instrument(program=p); M.instruments.append(i); return i
box, box2, cel, strings, cello, bass, pad, choir, brass, timp = I(10), I(10), I(8), I(48), I(42), I(43), I(94), I(52), I(61), I(47)
N = lambda p: p if isinstance(p, int) else pm.note_name_to_number(p)
def n(i, p, t, d, v): i.notes.append(pm.Note(velocity=int(max(1, min(127, v))), pitch=N(p), start=t, end=t+d))
PROG = [("A1", ["A3", "C4", "E4"]), ("F1", ["F3", "A3", "C4"]), ("D2", ["D3", "F3", "A3"]), ("E1", ["E3", "G#3", "B3"])]
MEL = [[("E5", 0, 1), ("C5", 1, 1), ("A4", 2, 2)], [("F5", 0, 1), ("E5", 1, 1), ("C5", 2, 2)], [("D5", 0, 1), ("F5", 1, 1), ("E5", 2, 1), ("D5", 3, 1)], [("B4", 0, 3), ("E5", 3, 1)]]
def melody(inst, t, k, v, oct=0, slow=1.0):
    for p, bt, ln in MEL[k % 4]: n(inst, N(p)+12*oct, t+bt*b*slow, ln*b*slow*0.9, v)
t = 0.0; k = 0; END = E["end"]
while t < END-2:
    root, ch = PROG[k % 4]
    if t < E["sleep"]:  # the lullaby, music box doubled a hair out of tune (box2 is pitch-bent below)
        melody(box, t, k, 60, 1); melody(box2, t+0.012, k, 38, 1); n(pad, ch[0], t, bar, 30); n(pad, ch[2], t, bar, 26); n(bass, N(root)+12, t, bar, 30)
    elif t < E["knock"]-0.1:  # the hush: one high note, then nothing
        if t < E["sleep"]+bar: n(cel, N(ch[2])+24, t+b, 2*b, 34)
    elif t < E["turn"]:  # at the door: low pulse, held tense strings
        for j in range(4): n(timp, N(root)+12 if N(root) < 40 else N(root), t+j*b, 0.3*b, 46+j*3)
        n(strings, ch[0], t, bar, 40); n(strings, N(ch[0])+1, t, bar, 30); n(cello, root, t, bar, 44)
    elif t < E["reveal"]:  # after the turn: everything high, thin and wrong
        n(strings, N(ch[2])+12, t, bar, 44); n(strings, N(ch[2])+13, t, bar, 36); n(choir, N(ch[0])+12, t, bar, 34); n(bass, root, t, bar, 40)
        p, bt, ln = MEL[k % 4][0]; n(box, N(p)+12, t+bt*b, 2*b, 44)
    else:  # the end: the lullaby again, slower, alone
        melody(box, t, k, 52, 1, 1.0); melody(box2, t+0.015, k, 30, 1, 1.0); n(pad, ch[0], t, bar, 26)
    t += bar; k += 1
# stabs
for p in ("A2", "D#3", "A3", "D#4", "G#4"): n(brass, p, E["turn"]+0.05, 1.8, 105); n(strings, N(p)+12, E["turn"]+0.05, 2.2, 95)
for p in ("E6", "F6", "F#6", "G6"): n(strings, p, E["reveal"]+0.9, 3.5, 70)
M.instruments[1].pitch_bends.append(pm.PitchBend(pitch=-260, time=0.0))   # box2: ~ a quarter tone flat -> uneasy chorus
M.write("music/creepy.mid")
subprocess.run("fluidsynth -ni -g 0.7 -r 44100 -F music/creepy_raw.wav ../ep16/assets/sf/GeneralUser-GS.sf2 music/creepy.mid", shell=True, capture_output=True)
x, sr = sf.read("music/creepy_raw.wav", dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
N_ = int((END+2)*sr); x = np.pad(x, (0, max(0, N_-len(x))))[:N_]
tt = np.arange(N_)/sr
drone = (0.05*np.sin(2*np.pi*55*tt)+0.03*np.sin(2*np.pi*55.4*tt)+0.02*np.sin(2*np.pi*82.6*tt))*(1-0.85*((tt > E["sleep"]) & (tt < E["knock"])))
x = x+drone.astype(np.float32)
g = np.ones(N_); hush = (tt > E["knock"]-0.4) & (tt < E["knock"]+1.6); g[hush] = 0.0   # dead silence around the knocks
x = x*np.convolve(g, np.ones(2000)/2000, "same")
L_ = int(3.0*sr); rng = np.random.default_rng(3); ir = rng.standard_normal(L_)*np.exp(-np.arange(L_)/sr/1.1); ir[:int(0.02*sr)] *= np.linspace(0, 1, int(0.02*sr)); ir /= np.abs(ir).sum()/16
sf.write("music/creepy_dry.wav", x.astype(np.float32), sr); sf.write("music/hall_ir.wav", ir.astype(np.float32), sr)
subprocess.run("ffmpeg -y -loglevel error -i music/creepy_dry.wav -i music/hall_ir.wav -filter_complex \"[0:a]asplit[d][w];[w][1:a]afir=dry=10:wet=10[r];[d][r]amix=inputs=2:weights='1 1.0',highpass=f=30,acompressor=threshold=-20dB:ratio=2:attack=40:release=400,loudnorm=I=-16:TP=-1.5\" -ac 1 music/creepy_theme.wav", shell=True)
print("ok", END)
