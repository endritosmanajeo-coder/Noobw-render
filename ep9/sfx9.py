import numpy as np, soundfile as sf, mido, subprocess
from scipy.signal import butter, sosfilt
SR = 44100; rng = np.random.default_rng(9)
def t(d): return np.arange(int(SR*d))/SR
def lp(x, hi): return sosfilt(butter(2, hi, "lowpass", fs=SR, output="sos"), x)
def norm(x, p=.85): return x/(np.abs(x).max()+1e-9)*p
flap = lp(rng.standard_normal(int(SR*.35)), 700)*np.sin(np.pi*t(.35)/.35)**2
S = {"flap": np.concatenate([flap, np.zeros(int(SR*.12)), flap*.8, np.zeros(int(SR*.12)), flap*.6]),
     "swoop": lp(rng.standard_normal(int(SR*1.2)), 1200)*np.sin(np.pi*t(1.2)/1.2)**1.5*(0.6+0.4*np.sin(2*np.pi*3*t(1.2))),
     "freeze": sum(np.sin(2*np.pi*f*t(1.0))*np.exp(-t(1.0)*3) for f in (1568, 2093, 2637))*.4,
     "redeye": np.concatenate([np.sin(2*np.pi*np.cumsum(np.linspace(200, 900, int(SR*.5)))/SR)*np.linspace(.2, 1, int(SR*.5)), lp(rng.standard_normal(int(SR*.4)), 3000)*np.exp(-t(.4)*6)])}
for k, v in S.items(): sf.write(f"audio/{k}.wav", norm(v).astype(np.float32), SR)
# griddy trap beat, 140 bpm, 4 bars
mid = mido.MidiFile(ticks_per_beat=480); B = 480; mid.tracks.append(mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(140))]))
def track(prog, ch, notes):
    tr = mido.MidiTrack(); mid.tracks.append(tr); tr.append(mido.Message("program_change", program=prog, channel=ch)); ev = []
    for st, du, n, v in notes: ev += [(int(st*B), 1, n, v), (int((st+du)*B), 0, n, 0)]
    ev.sort(key=lambda e: (e[0], e[1])); last = 0
    for tk, on, n, v in ev: tr.append(mido.Message("note_on" if on else "note_off", note=n, velocity=v, channel=ch, time=tk-last)); last = tk
dr, bs, ld = [], [], []
for bar in range(4):
    o = bar*4
    for s in (0, 1.5, 2.75): dr.append((o+s, .2, 36, 120))
    for s in (1, 3): dr.append((o+s, .2, 39, 110))
    for k in range(16): dr.append((o+k*.25, .1, 42, 70 if k % 2 else 95))
    if bar % 2: dr += [(o+3.5+k*.0833, .05, 42, 80) for k in range(6)]
    root = (33, 33, 36, 31)[bar]; bs += [(o, 1.4, root, 115), (o+1.5, 1.2, root, 105), (o+2.75, 1.1, root+12 if bar == 3 else root, 110)]
    for i, n in enumerate((69, 72, 76, 72, 69, 67, 69, 64)): ld.append((o+i*.5, .4, n+12, 70))
track(0, 9, dr); track(38, 1, bs); track(80, 2, ld)
mid.save("audio/griddy.mid")
subprocess.run(["fluidsynth", "-ni", "-g", "0.9", "-r", "44100", "-F", "audio/music_griddy.wav", "/usr/share/sounds/sf2/FluidR3_GM.sf2", "audio/griddy.mid"], check=True, capture_output=True)
print("ok")
