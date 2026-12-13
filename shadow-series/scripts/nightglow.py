"""'Nightglow Square' — original dreamy/nostalgic Roblox-story bed for the Noob W shadow series. E major / C# minor, 80 BPM, 24 bars = 72 s.
Music box + soft electric piano + warm pad + soft strings + celesta + round bass, big hall reverb, a little tape wobble. All notes written here."""
import pretty_midi as pm, numpy as np, subprocess, soundfile as sf, pyloudnorm as pyln
from scipy.signal import fftconvolve, butter, sosfilt
SF = "/usr/share/sounds/sf3/MuseScore_General.sf3"; BPM = 80; B = 60 / BPM; SR = 44100
NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
def n(s): return 12 * (int(s[-1]) + 1) + NAMES.index(s[:-1])
CH = {"E": ("E2", ["B3", "D#4", "E4", "G#4"]), "C#m": ("C#2", ["G#3", "B3", "C#4", "E4"]), "A": ("A1", ["G#3", "A3", "C#4", "E4"]),
      "B": ("B1", ["A3", "B3", "D#4", "F#4"]), "G#m": ("G#1", ["F#3", "G#3", "B3", "D#4"]), "F#m": ("F#2", ["E3", "F#3", "A3", "C#4"])}
PROG = ["E", "C#m", "A", "B"] * 2 + ["E", "G#m", "A", "B", "C#m", "G#m", "A", "B"] + ["E", "C#m", "A", "B"] * 2
MA = [(0, "B5", .5), (.5, "G#5", .5), (1, "E5", 1), (2, "F#5", .5), (2.5, "G#5", 1.5)]
MB = [(0, "C#6", .5), (.5, "B5", .5), (1, "G#5", 1), (2, "E5", .5), (2.5, "F#5", 1.5)]
MC = [(0, "A5", .5), (.5, "G#5", .5), (1, "F#5", .5), (1.5, "E5", .5), (2, "C#5", 1), (3, "E5", 1)]
MD = [(0, "D#5", .5), (.5, "E5", .5), (1, "F#5", 1), (2, "B5", 2)]
MEL = [MA, MB, MC, MD]
def inst(prog, name): return pm.Instrument(program=prog, name=name)
tracks = {"box": inst(10, "box"), "ep": inst(4, "ep"), "pad": inst(89, "pad"), "str": inst(49, "str"), "cel": inst(8, "cel"), "bass": inst(32, "bass")}
def note(tr, p, t0, d, v): tracks[tr].notes.append(pm.Note(velocity=int(v), pitch=p, start=t0, end=t0 + d))
for bi, c in enumerate(PROG):
    t = bi * 4 * B; root, voic = CH[c]; sec = "intro" if bi < 4 else "A" if bi < 12 else "B" if bi < 20 else "outro"
    note("pad", n(root) + 12, t, 4 * B, 48 if sec in ("intro", "outro") else 58); [note("pad", n(v), t, 4 * B, 44) for v in voic[:3]]
    if sec != "intro" and bi < 22:
        for k, v in enumerate(voic): note("ep", n(v), t + k * 0.04, 1.6 * B, 52)           # soft rolled chord on 1
        for k, v in enumerate(voic[1:]): note("ep", n(v), t + 2.5 * B + k * 0.03, 1.2 * B, 40)   # echo on the and of 3
        note("bass", n(root), t, 1.8 * B, 70); note("bass", n(root) + (7 if c != "B" else 5), t + 2.5 * B, 1.3 * B, 58)
    if sec == "B":
        [note("str", n(v) - 12, t, 4 * B, 50) for v in voic[:3]]
        if bi % 2 == 1: [note("cel", n(p) + 12, t + o * B, d * B, 46) for o, p, d in MEL[(bi + 2) % 4]]   # celesta answers an octave up
    if sec != "outro" or bi < 23:
        m = MEL[bi % 4] if sec != "intro" or bi >= 2 else MEL[bi % 4][:3]
        for o, p, d in m: note("box", n(p), t + o * B, d * B * 1.4, 70 if sec == "B" else 62)
def render(tr):
    mid = pm.PrettyMIDI(initial_tempo=BPM); mid.instruments.append(tracks[tr]); mid.write(f"ng_{tr}.mid")
    subprocess.run(["fluidsynth", "-ni", "-g", "0.8", "-r", str(SR), "-F", f"ng_{tr}.wav", SF, f"ng_{tr}.mid"], check=True, capture_output=True)
    a, _ = sf.read(f"ng_{tr}.wav"); return a.mean(1) if a.ndim > 1 else a
GAIN = {"box": 0.85, "ep": 0.7, "pad": 0.55, "str": 0.5, "cel": 0.45, "bass": 0.75}
L = int(74 * SR); dry = np.zeros(L)
for tr in tracks:
    a = render(tr)[:L]; dry[:len(a)] += a * GAIN[tr]
# hall reverb (decaying noise IR, darker tail) + gentle tape wobble + warm low-pass
rng = np.random.default_rng(3); ir_t = np.arange(int(3.2 * SR)) / SR
ir = rng.standard_normal(len(ir_t)) * np.exp(-ir_t / 0.9); ir = sosfilt(butter(2, 5000, "low", fs=SR, output="sos"), ir); ir /= np.abs(ir).sum() / 40
wet = fftconvolve(dry, ir)[:L]
mix = dry * 0.75 + wet * 0.55
idx = np.arange(L) + 0.0012 * SR * np.sin(2 * np.pi * 0.35 * np.arange(L) / SR); mix = np.interp(idx, np.arange(L), mix)   # wow
mix = sosfilt(butter(2, 9000, "low", fs=SR, output="sos"), mix)
fi, fo = int(1.0 * SR), int(3.0 * SR); mix[:fi] *= np.linspace(0, 1, fi); mix[-fo:] *= np.linspace(1, 0, fo)
meter = pyln.Meter(SR); mix = pyln.normalize.loudness(mix, meter.integrated_loudness(mix), -16.0); mix /= max(1, np.abs(mix).max() / 0.95)
sf.write("nightglow_square.wav", mix, SR); subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "nightglow_square.wav", "-b:a", "192k", "nightglow_square.mp3"])
print("ok", round(L / SR, 1))
