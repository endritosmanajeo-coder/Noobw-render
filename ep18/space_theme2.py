"""Space theme v2: no organ. Felt piano clock, harp, strings, solo cello, French horns, soft choir, celesta stars, timpani swells. Real hall reverb (synthetic IR). ~64 s."""
import pretty_midi as pm, subprocess, numpy as np, soundfile as sf
BPM = 60; b = 60/BPM; bar = 4*b
M = pm.PrettyMIDI(initial_tempo=BPM)
def I(p, d=False): i = pm.Instrument(program=p, is_drum=d); M.instruments.append(i); return i
piano, harp, vln, vla, cello, horn, choir, cel, timp, bass, dr = I(0), I(46), I(48), I(49), I(42), I(60), I(52), I(8), I(47), I(43), I(0, True)
N = pm.note_name_to_number
def n(i, p, t, d, v):
    p = N(p) if isinstance(p, str) else p
    i.notes.append(pm.Note(velocity=int(max(1, min(127, v))), pitch=p, start=t, end=t+d))
# A minor, longing: Am(add9) Fmaj7 C Em | F G Am Esus-E
PROG = [("A1", ["A3", "B3", "E4"]), ("F1", ["F3", "A3", "E4"]), ("C2", ["C4", "E4", "G4"]), ("E1", ["E3", "G3", "B3"]),
        ("F1", ["F3", "A3", "C4"]), ("G1", ["G3", "B3", "D4"]), ("A1", ["A3", "C4", "E4"]), ("E1", ["E3", "G#3", "B3"])]
MEL = [["E5", None, "D5", "C5"], ["C5", None, "B4", "A4"], ["G4", None, "A4", "B4"], ["B4", None, None, None],
       ["A4", "C5", "F5", "E5"], ["D5", None, "B4", "G4"], ["C5", "B4", "A4", "E5"], ["E5", None, None, "G#4"]]
BARS = 16; END = BARS*bar
for k in range(BARS):
    t0 = k*bar; root, ch = PROG[k % 8]; g = k/15
    sec = 0 if k < 4 else 1 if k < 8 else 2 if k < 12 else 3
    # felt piano clock: rocking 8ths, soft, upper sparkle note on beat 4
    pv = [46, 50, 54, 60][sec]
    for e in range(8):
        n(piano, ch[0] if e % 2 == 0 else ch[2], t0+e*b/2, b*0.9, pv-(4 if e % 2 else 0))
    n(piano, N(ch[1])+12, t0+3.5*b, b, pv-6)
    if sec < 3: [n(dr, 37, t0+e*b, 0.03, 30) for e in range(4)]  # soft side-stick tick like a clock
    # celesta stars (sparse, random-ish but fixed)
    if k % 2 == 1 or sec == 0:
        for j, e in enumerate((1.25, 2.75)): n(cel, N(ch[(k+j) % 3])+24, t0+e*b, b, 42)
    # low strings + contrabass from section 1
    if sec >= 1:
        n(bass, root, t0, bar, 55+15*sec)
        for p in ch: n(vla, N(p)+12, t0, bar, 38+14*sec)
        # harp arpeggio up
        for j, p in enumerate([ch[0], ch[1], ch[2], N(ch[0])+12, N(ch[1])+12, N(ch[2])+12]):
            n(harp, p, t0+j*b/3, bar-j*b/3, 50+8*sec)
    # solo cello sings the melody in section 1, violins take it up an octave in 2-3
    for e, m in enumerate(MEL[k % 8]):
        if m is None: continue
        dur = b
        while e+int(dur/b) < 4 and MEL[k % 8][e+int(dur/b)] is None: dur += b
        if sec == 1: n(cello, N(m)-12, t0+e*b, dur*0.98, 78)
        if sec >= 2: n(vln, N(m)+(12 if sec == 3 else 0), t0+e*b, dur*0.98, 70+12*(sec-2)); n(cello, N(m)-12, t0+e*b, dur*0.98, 70)
    # horns + choir from section 2, timpani swell into climax
    if sec >= 2:
        n(horn, N(ch[0]), t0, bar, 50+18*(sec-2)); n(horn, N(ch[2]), t0, bar, 46+18*(sec-2))
        for p in ch: n(choir, N(p)+12, t0, bar, 42+20*(sec-2))
    if k in (7, 11):
        for r in range(16): n(timp, root if N(root) > 40 else N(root)+12, t0+r*b/4, b/4, 30+r*5)
    if k == 12: n(timp, N(root)+12, t0, 2*b, 115)
# ending: everything falls away, lone piano + choir, lifts to A major (hope)
t = END
for p in ("A3", "C#4", "E4", "A4"): n(piano, p, t, 6*b, 58)
n(piano, "E5", t+2*b, 4*b, 46); n(cel, "A6", t+3*b, 3*b, 40)
for p in ("A4", "C#5", "E5"): n(choir, p, t, 6*b, 52); n(vla, N(p)-12, t, 6*b, 40)
n(bass, "A1", t, 6*b, 50)
M.write("music/space2.mid")
subprocess.run("fluidsynth -ni -g 0.7 -r 44100 -F music/space2_raw.wav ../ep16/assets/sf/GeneralUser-GS.sf2 music/space2.mid", shell=True, capture_output=True)
# hall reverb: stereo exponential-decay noise IR (3.2 s)
sr = 44100; L = int(3.2*sr); t = np.arange(L)/sr
rng = np.random.default_rng(1)
ir = np.stack([rng.standard_normal(L), rng.standard_normal(L)], 1)*np.exp(-t/0.75)[:, None]
ir[:int(0.02*sr)] *= np.linspace(0, 1, int(0.02*sr))[:, None]
ir /= np.abs(ir).sum(0).max()/18
sf.write("music/hall_ir.wav", ir.astype(np.float32), sr)
subprocess.run("ffmpeg -y -loglevel error -i music/space2_raw.wav -i music/hall_ir.wav -filter_complex "
               "\"[0:a]asplit[d][w];[w][1:a]afir=dry=10:wet=10[r];[d][r]amix=inputs=2:weights='1 0.9'[m];"
               "[m]highpass=f=28,lowpass=f=12000,acompressor=threshold=-20dB:ratio=2:attack=40:release=400,"
               "loudnorm=I=-14:TP=-1.5,afade=t=in:d=0.5,afade=t=out:st=66:d=4\" -b:a 192k music/space_theme_v2.mp3", shell=True)
print("ok", END+6*b)
