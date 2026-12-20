# Import the VSCO 2 CE (CC0) samples we use into assets/orch as FLAC, named by MIDI note, onset-trimmed, with a pitch/level index.
import soundfile as sf, numpy as np, librosa, glob, os, re, json, sys, warnings; warnings.filterwarnings('ignore')
SRC = sys.argv[1]; DST = '/home/claude/noobw-render/assets/orch'
PC = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}
def nm(s, add): m = re.match(r'([A-G]#?)(-?\d)', s); return 12 * (int(m[2]) + add) + PC[m[1]]
SETS = {  # key: (folder, regex -> (note, layer, rr), octave add: 2 = 'A3 is 440 Hz' naming, 1 = scientific)
    'vln_sus': ('Strings/Violin Section/susVib', r'_susVib_([A-G]#?-?\d)_v(\d)()', 2),
    'vla_sus': ('Strings/Viola Section/susvib', r'_susvib_([A-G]#?-?\d)_v(\d)_(\d)', 2),
    'vc_sus': ('Strings/Cello Section/susvib', r'susvib_([A-G]#?-?\d)_v(\d)_(\d)', 2),
    'cb_sus': ('Strings/Solo Contrabass/SusVib', r'_SusVib_([A-G]#?-?\d)_v(\d)_rr(\d)', 2),
    'vln_trem': ('Strings/Violin Section/Trem', r'_Trem_([A-G]#?-?\d)_v(\d)()', 2),
    'vc_trem': ('Strings/Cello Section/trem', r'trem_([A-G]#?-?\d)_v(\d)_(\d)', 2),
    'vln_pizz': ('Strings/Violin Section/Pizz', r'_Pizz_([A-G]#?-?\d)_v(\d)_rr(\d)', 2),
    'harp': ('Strings/Harp', r'KSHarp_([A-G]#?-?\d)_(mp|mf|f)()', 1),
    'piano': ('Keys/Upright Piano', r'Player_dyn(\d)_rr(\d)_(\d+)', None),
}
index = {}
for key, (folder, rx, add) in SETS.items():
    os.makedirs(f'{DST}/{key}', exist_ok=True); rows = []
    for f in sorted(glob.glob(f'{SRC}/{folder}/*.wav')):
        m = re.search(rx, os.path.basename(f))
        if not m: print('skip', f); continue
        if key == 'piano': layer, rr, midi = int(m[1]), int(m[2]), 21 + 2 * int(m[3])
        elif key == 'harp': midi, layer, rr = nm(m[1], add), {'mp': 1, 'mf': 2, 'f': 3}[m[2]], 1
        else: midi, layer, rr = nm(m[1], add), int(m[2]), int(m[3] or 1)
        a, sr = sf.read(f, dtype='float32'); a = a if a.ndim == 2 else np.stack([a, a], 1)
        env = np.abs(a).max(1); on = int(np.argmax(env > max(0.002, env.max() * 0.01))); a = a[max(0, on - int(0.004 * sr)):]
        tail = np.where(env[::-1] > env.max() * 0.001)[0]; a = a[:len(a) - max(0, (tail[0] if len(tail) else 0) - int(0.05 * sr))]
        mono = a.mean(1); f0 = 440 * 2 ** ((midi - 69) / 12); i = int(len(mono) * (0.08 if key in ('vln_pizz', 'harp', 'piano') else 0.35)); seg = mono[i:i + int(0.6 * sr)]
        try: est = float(np.median(librosa.yin(seg, fmin=f0 / 1.35, fmax=min(f0 * 1.35, sr / 4), sr=sr, frame_length=4096 if f0 > 60 else 8192))); cents = round(1200 * np.log2(est / f0), 1)
        except Exception: cents = None
        rms = float(np.sqrt(np.mean(mono[:int(2 * sr)] ** 2))); out = f'{key}/{midi:03d}_v{layer}_rr{rr}.flac'
        sf.write(f'{DST}/{out}', a, sr, subtype='PCM_16'); rows.append(dict(file=out, midi=midi, layer=layer, rr=rr, cents=cents, rms=round(rms, 4), len=round(len(a) / sr, 2), src=os.path.basename(f)))
    index[key] = rows; c = [r['cents'] for r in rows if r['cents'] is not None]
    print(f"{key}: {len(rows)} samples, notes {min(r['midi'] for r in rows)}-{max(r['midi'] for r in rows)}, layers {sorted(set(r['layer'] for r in rows))}, "
          f"cents median {np.median(c):.0f} worst {max(c, key=abs):.0f}, rms by layer {[(l, round(np.mean([r['rms'] for r in rows if r['layer'] == l]), 3)) for l in sorted(set(r['layer'] for r in rows))]}")
json.dump(index, open(f'{DST}/index.json', 'w'), indent=1)
