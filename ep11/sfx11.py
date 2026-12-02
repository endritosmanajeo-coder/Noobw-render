import numpy as np, soundfile as sf, mido, subprocess
from scipy.signal import butter, sosfilt
SR = 44100; rng = np.random.default_rng(11)
def t(d): return np.arange(int(SR*d))/SR
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def norm(x, p=.85): return x/(np.abs(x).max()+1e-9)*p
def knock(f): return (np.sin(2*np.pi*f*t(.18))+.6*np.sin(2*np.pi*f*2.7*t(.18))+bp(rng.standard_normal(int(SR*.18)), 400, 2500)*.8)*np.exp(-t(.18)*30)
gap = lambda d: np.zeros(int(SR*d))
S = {"tung3": np.concatenate([knock(220), gap(.17), knock(220), gap(.17), knock(240), gap(.25)]),
     "laseroff": np.sin(2*np.pi*np.cumsum(np.linspace(1200, 150, int(SR*.7)))/SR)*np.linspace(1, 0, int(SR*.7))*.6,
     "laseron": np.sin(2*np.pi*np.cumsum(np.linspace(150, 1200, int(SR*.4)))/SR)*.5,
     "alarm": np.concatenate([np.sign(np.sin(2*np.pi*f*t(.2)))*.3 for f in (880, 660)*4]),
     "chaching": np.concatenate([np.sin(2*np.pi*2093*t(.1))*np.exp(-t(.1)*10), sum(np.sin(2*np.pi*f*t(.6)) for f in (2637, 3136, 4186))*np.exp(-t(.6)*5)*.5])}
for k, v in S.items(): sf.write(f"audio/{k}.wav", norm(v).astype(np.float32), SR)
mid = mido.MidiFile(ticks_per_beat=480); B = 480; mid.tracks.append(mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(150))]))
def track(prog, ch, notes):
    tr = mido.MidiTrack(); mid.tracks.append(tr); tr.append(mido.Message("program_change", program=prog, channel=ch)); ev = []
    for st, du, n, v in notes: ev += [(int(st*B), 1, n, v), (int((st+du)*B), 0, n, 0)]
    ev.sort(key=lambda e: (e[0], e[1])); last = 0
    for tk, on, n, v in ev: tr.append(mido.Message("note_on" if on else "note_off", note=n, velocity=v, channel=ch, time=tk-last)); last = tk
# tarantella-ish in A minor, 12/8 feel (triplets), mandolin + accordion + tuba-ish bass + tambourine
mel = [76, 77, 76, 74, 72, 71, 72, 74, 76, 69, 69, 69, 74, 76, 74, 72, 71, 69, 71, 72, 74, 76, 76, 76]
ch = [(57, 60, 64), (52, 56, 59), (57, 60, 64), (50, 53, 57), (52, 56, 59), (57, 60, 64), (52, 56, 59), (57, 60, 64)]
md, ac, bs, dr = [], [], [], []
for rep in range(10):
    for bar in range(8):
        o = (rep*8+bar)*2.0
        for k in range(6): md.append((o+k/3, .3, mel[(bar*3+k) % 24], 95 if k % 3 == 0 else 70))
        c = ch[bar]; ac.append((o, 1.9, c[0], 60)); ac.append((o, 1.9, c[1], 55)); ac.append((o, 1.9, c[2], 55))
        bs.append((o, .6, c[0]-24, 110)); bs.append((o+1, .6, c[2]-24, 100))
        for k in range(6): dr.append((o+k/3, .1, 54, 90 if k % 3 == 0 else 55))
track(105, 0, md); track(21, 1, ac); track(58, 2, bs); track(0, 9, dr)
mid.save("audio/tarantella.mid")
subprocess.run(["fluidsynth", "-ni", "-g", "0.8", "-r", "44100", "-F", "audio/music_tarantella.wav", "/usr/share/sounds/sf2/FluidR3_GM.sf2", "audio/tarantella.mid"], check=True, capture_output=True)
print("ok")
