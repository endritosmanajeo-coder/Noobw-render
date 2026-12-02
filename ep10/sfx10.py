import numpy as np, soundfile as sf, mido, subprocess
from scipy.signal import butter, sosfilt
SR = 44100; rng = np.random.default_rng(10)
def t(d): return np.arange(int(SR*d))/SR
def lp(x, hi): return sosfilt(butter(2, hi, "lowpass", fs=SR, output="sos"), x)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def norm(x, p=.85): return x/(np.abs(x).max()+1e-9)*p
x = t(1.6); f = 60+140*np.clip(x/1.2, 0, 1)**0.7; ph = np.cumsum(f)/SR*2*np.pi
S = {"rev": (np.sign(np.sin(ph))*.5+np.sin(2*ph)*.3+lp(rng.standard_normal(len(x)), 900)*.3)*np.minimum(1, x*8)*np.minimum(1, (1.6-x)*4),
     "heli": lp(rng.standard_normal(int(SR*6)), 500)*(0.35+0.65*(np.sin(2*np.pi*11*t(6)) > 0.6)),
     "splash": bp(rng.standard_normal(int(SR*1.4)), 300, 6000)*np.exp(-t(1.4)*3)*np.minimum(1, t(1.4)*60)+lp(rng.standard_normal(int(SR*1.4)), 200)*np.exp(-t(1.4)*6)*2,
     "bell": sum(np.sin(2*np.pi*fr*t(.9))*np.exp(-t(.9)*a) for fr, a in ((2400, 4), (3500, 6), (5100, 8)))*.5,
     "phone": np.concatenate([np.sin(2*np.pi*1320*t(.08)), np.zeros(int(SR*.05)), np.sin(2*np.pi*1760*t(.12))])*.6,
     "star": np.sin(2*np.pi*np.cumsum(np.linspace(600, 1400, int(SR*.18)))/SR)*np.exp(-t(.18)*5)}
S["siren"] = np.sin(2*np.pi*np.cumsum(750+250*np.sign(np.sin(2*np.pi*1.4*t(6))))/SR)*.5+np.sin(2*np.pi*np.cumsum(1050+250*np.sign(np.sin(2*np.pi*1.4*t(6)+1)))/SR)*.3
for k, v in S.items(): sf.write(f"audio/{k}.wav", norm(v).astype(np.float32), SR)
# synthwave track: 112 bpm, Am F C G, 16 bars
mid = mido.MidiFile(ticks_per_beat=480); B = 480; mid.tracks.append(mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(112))]))
def track(prog, ch, notes):
    tr = mido.MidiTrack(); mid.tracks.append(tr); tr.append(mido.Message("program_change", program=prog, channel=ch)); ev = []
    for st, du, n, v in notes: ev += [(int(st*B), 1, n, v), (int((st+du)*B), 0, n, 0)]
    ev.sort(key=lambda e: (e[0], e[1])); last = 0
    for tk, on, n, v in ev: tr.append(mido.Message("note_on" if on else "note_off", note=n, velocity=v, channel=ch, time=tk-last)); last = tk
CH = [(45, (57, 60, 64)), (41, (53, 57, 60)), (48, (55, 60, 64)), (43, (55, 59, 62))]
bs, pd, ld, dr, ar = [], [], [], [], []
mel = [76, 74, 72, 74, 76, 79, 76, 74, 72, 69, 72, 74, 72, 71, 67, 71]
for bar in range(16):
    o = bar*4; root, ch = CH[bar % 4]
    for k in range(8): bs.append((o+k*.5, .4, root-12 if k % 2 == 0 else root, 105))
    for n in ch: pd.append((o, 4, n, 55))
    for k in range(8): ar.append((o+k*.5, .35, ch[k % 3]+12, 50))
    for s in (0, 2): dr.append((o+s, .2, 36, 120))
    for s in (1, 3): dr.append((o+s, .2, 38, 115)); dr.append((o+s, .2, 39, 80))
    for k in range(8): dr.append((o+k*.5, .1, 42, 75))
    if bar >= 4:
        for i in range(4): n = mel[(bar*4+i) % 16]; ld.append((o+i, .9, n, 90))
track(38, 0, bs); track(89, 1, pd); track(81, 2, ld); track(9 if False else 0, 9, dr); track(87, 3, ar)
mid.save("audio/synthwave.mid")
subprocess.run(["fluidsynth", "-ni", "-g", "0.8", "-r", "44100", "-F", "audio/music_synthwave.wav", "/usr/share/sounds/sf2/FluidR3_GM.sf2", "audio/synthwave.mid"], check=True, capture_output=True)
print("ok")
