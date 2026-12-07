"""Ep4 sky-whale theme: celesta + harp magic, tender piano/strings, night suspense, huge choir/horn swell when the whale appears, tender goodbye, twinkling end. Real-instrument soundfont + synth whale song + hall reverb."""
import pretty_midi as pm, subprocess, numpy as np, soundfile as sf, json, sys
E = json.load(open("music_cues.json")) if len(sys.argv) > 1 else {"waitn": 22.0, "glow": 36.5, "whale": 39.0, "peak": 47.0, "bye": 51.0, "ride": 59.5, "after": 66.0, "end": 78.0}
BPM = 60; b = 1.0
M = pm.PrettyMIDI(initial_tempo=BPM)
def I(p, d=False): i = pm.Instrument(program=p, is_drum=d); M.instruments.append(i); return i
cel, harp, piano, strings, vln, cello, horn, choir, timp, bass, pad, glock = I(8), I(46), I(0), I(48), I(40), I(42), I(60), I(52), I(47), I(43), I(89), I(9)
N = pm.note_name_to_number
def n(i, p, t, d, v):
    p = N(p) if isinstance(p, str) else p; i.notes.append(pm.Note(velocity=int(max(1, min(127, v))), pitch=p, start=t, end=t+d))
# D major / B minor, dreamy: D - Bm - G - A | D - F#m - G - A(sus)
PROG = [("D2", ["D4", "F#4", "A4"]), ("B1", ["B3", "D4", "F#4"]), ("G1", ["G3", "B3", "D4"]), ("A1", ["A3", "C#4", "E4"]),
        ("D2", ["D4", "F#4", "A4"]), ("F#1", ["F#3", "A3", "C#4"]), ("G1", ["G3", "B3", "D4"]), ("A1", ["A3", "D4", "E4"])]
MEL = ["F#5", "E5", "D5", "A4", "B4", "C#5", "D5", "E5"]
bar = 4*b; END = E["end"]; t = 0.0; k = 0
while t < END-4:
    root, ch = PROG[k % 8]
    sec = "intro" if t < 14 else "tender" if t < E["waitn"] else "wait" if t < E["glow"] else "rise" if t < E["whale"] else "whale" if t < E["bye"] else "bye" if t < E["after"] else "end"
    if sec in ("intro", "end"):
        for j, p in enumerate([ch[0], ch[1], ch[2], N(ch[0])+12, N(ch[2])+12, N(ch[1])+12, N(ch[2])+12, N(ch[0])+24]):
            n(cel, p, t+j*b/2, b, 55 if sec == "intro" else 48)
        for j, p in enumerate([N(root)+12, ch[0], ch[1], ch[2]]): n(harp, p, t+j*b, 2*b, 50)
        n(pad, ch[0], t, bar, 40); n(pad, ch[2], t, bar, 36)
    if sec == "tender":
        for j in range(4): n(piano, ch[j % 3] if j else N(root)+12, t+j*b, 1.6*b, 48)
        n(strings, N(ch[1])+12, t, bar, 46); n(strings, ch[0], t, bar, 42); n(cello, root, t, bar, 55)
        n(vln, MEL[k % 8], t+b, 2.5*b, 62)
    if sec == "wait":  # night: sparse, held, a little lonely
        n(strings, ch[0], t, bar, 34); n(strings, ch[2], t, bar, 30); n(bass, root, t, bar, 40)
        n(cel, N(ch[2])+12, t+2.5*b, b, 36)
    if sec == "rise":  # shimmering tremolo build
        for j in range(16): n(strings, N(ch[j % 3])+12, t+j*b/4, b/4, 40+j*3)
        for j in range(8): n(glock, N(ch[j % 3])+24, t+j*b/2, b/2, 45+j*4)
        for j in range(16): n(timp, N(root)+12 if N(root) < 40 else N(root), t+j*b/4, b/4, 30+j*5)
    if sec == "whale":  # huge, warm, choir + horns, melody on violins
        v = 85 if t < E["peak"] else 95
        for p in ch: n(choir, N(p)+12, t, bar, v-10); n(strings, p, t, bar, v-15)
        n(horn, ch[0], t, bar, v-20); n(horn, ch[2], t, bar, v-25); n(bass, root, t, bar, v-15); n(cello, N(root)+12, t, bar, v-15)
        n(vln, N(MEL[k % 8])+12, t, 1.5*b, v); n(vln, N(MEL[(k+1) % 8])+12, t+1.5*b, 1.0*b, v-5); n(vln, N(MEL[(k+2) % 8])+12, t+2.5*b, 1.5*b, v)
        for j, p in enumerate([ch[0], ch[1], ch[2], N(ch[0])+12, N(ch[1])+12, N(ch[2])+12]): n(harp, p, t+j*b/1.5, 2*b, 70)
        if abs(t-E["whale"]) < 2.1: n(timp, N(root)+12, t, 2*b, 110)
    if sec == "bye":  # tender goodbye: solo violin + cello, harp, soft choir
        n(vln, MEL[(k+3) % 8], t, 2*b, 72); n(vln, MEL[(k+4) % 8], t+2*b, 2*b, 68); n(cello, root, t, bar, 60)
        for j, p in enumerate([ch[0], ch[1], ch[2], N(ch[1])+12]): n(harp, p, t+j*b, 2*b, 52)
        for p in ch: n(choir, N(p)+12, t, bar, 45)
    t += bar; k += 1
# final chord: D major, twinkling
for p in ("D3", "A3", "D4", "F#4", "A4"): n(strings, p, t, 4, 50); n(choir, N(p)+12, t, 4, 40)
for j, p in enumerate(("D6", "A5", "F#5", "D5")): n(cel, p, t+j*0.5, 2, 45)
M.write("music/whale.mid")
subprocess.run("fluidsynth -ni -g 0.7 -r 44100 -F music/whale_raw.wav ../ep16/assets/sf/GeneralUser-GS.sf2 music/whale.mid", shell=True, capture_output=True)
x, sr = sf.read("music/whale_raw.wav", dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
N_ = int((END+2)*sr); x = np.pad(x, (0, max(0, N_-len(x))))[:N_]
# whale song: low gliding moans with vibrato during the whale section
tt = np.arange(N_)/sr; song = np.zeros(N_, np.float32)
for c0, f0, f1, dur in ((E["glow"]+0.5, 110, 165, 3.0), (E["whale"]+1.0, 140, 92, 3.5), (E["peak"]-1.5, 98, 196, 3.2), (E["bye"]+3.0, 150, 110, 3.0), (E["ride"]+1.0, 120, 220, 4.0)):
    m_ = (tt >= c0) & (tt < c0+dur); u = (tt[m_]-c0)/dur
    f = f0+(f1-f0)*(0.5-0.5*np.cos(np.pi*u)); ph = 2*np.pi*np.cumsum(f*(1+0.012*np.sin(2*np.pi*5*tt[m_])))/sr
    env = np.sin(np.pi*u)**1.5; song[m_] += (0.5*np.sin(ph)+0.25*np.sin(2*ph)+0.12*np.sin(3*ph))*env*0.35
x = x+song
L = int(3.6*sr); rng = np.random.default_rng(2); ir = rng.standard_normal(L)*np.exp(-np.arange(L)/sr/1.0); ir[:int(0.02*sr)] *= np.linspace(0, 1, int(0.02*sr)); ir /= np.abs(ir).sum()/16
wet = np.convolve(x, ir)[:N_] if False else None
sf.write("music/whale_dry.wav", x.astype(np.float32), sr); sf.write("music/hall_ir.wav", ir.astype(np.float32), sr)
subprocess.run("ffmpeg -y -loglevel error -i music/whale_dry.wav -i music/hall_ir.wav -filter_complex \"[0:a]asplit[d][w];[w][1:a]afir=dry=10:wet=10[r];[d][r]amix=inputs=2:weights='1 0.85',highpass=f=30,acompressor=threshold=-20dB:ratio=2:attack=40:release=400,loudnorm=I=-15:TP=-1.5,afade=t=in:d=0.4\" -ac 1 music/whale_theme.wav", shell=True)
subprocess.run(f"ffmpeg -y -loglevel error -i music/whale_theme.wav -t {END} -b:a 192k music/whale_theme.mp3", shell=True)
print("ok", END)
