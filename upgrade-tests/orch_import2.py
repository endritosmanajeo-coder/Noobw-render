# orch_import2.py: adds real BRASS, WINDS and DRUMS (VSCO 2 CE, CC0, github.com/sgossner/VSCO-2-CE) to assets/orch. Downloads one recording at a time, keeps it as a short FLAC, deletes the download.
#   python3 orch_import2.py /home/claude/sgossner/tree.txt COMMIT      (tree.txt = git ls-tree -r --name-only HEAD)
import sys, os, re, json, subprocess, urllib.parse, warnings; warnings.filterwarnings('ignore')
import numpy as np, soundfile as sf, librosa
TREE = [l.strip() for l in open(sys.argv[1])]; REV = sys.argv[2]; DST = '/home/claude/noobw-render/assets/orch'; TMP = '/home/claude/sgossner/tmp'; os.makedirs(TMP, exist_ok=True)
PC = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}
SETS = {  # key: folder, regex (note, layer, rr), layers kept, seconds kept
    'hrn_sus': ('Brass/F Horn/sus', r'_sus_([A-G]#?-?\d)_v(\d)_(\d)', (2, 3, 4), 3.4), 'hrn_stac': ('Brass/F Horn/stac', r'_([A-G]#?-?\d)_v(\d)_rr(\d)', (3, 4), 1.2),
    'tbn_sus': ('Brass/Tenor Trombone/sus', r'_sus_([A-G]#?-?\d)_v(\d)_(\d)', (2, 3), 3.4), 'tbn_stac': ('Brass/Tenor Trombone/stac', r'_stac_([A-G]#?-?\d)_v(\d)_r+(\d)', (3, 4), 1.2),
    'tpt_sus': ('Brass/Trumpet/sus', r'_sus_([A-G]#?-?\d)_v(\d)_rr(\d)', (1, 3), 3.2), 'tpt_stac': ('Brass/Trumpet/stac', r'_stac_([A-G]#?-?\d)_v(\d)_rr(\d)', (2, 3), 1.0),
    'tuba_sus': ('Brass/Tuba/sus', r'_sus_([A-G]#?-?\d)_v(\d)_rr(\d)', (2, 3), 3.0), 'bsn_stac': ('Woodwinds/Bassoon/stac', r'_([A-G]#?-?\d)_v(\d)_rr(\d)', (2,), .8), 'fl_sus': ('Woodwinds/Flute/susvib', r'_susvib_([A-G]#?-?\d)_v(\d)_(\d)', (1,), 3.4),
    'cl_stac': ('Woodwinds/Clarinet/stac', r'_stac_([A-G]#?-?\d)_v(\d)_rr(\d)', (2, 3), .8), 'glock': ('Percussion/Glock', r'_([A-G]#?\d)()()\.', None, 3.0), 'xylo': ('Percussion/Xylo', r'_([A-G]#?\d)_ff_()()', None, 1.2)}
HITS = {'timp': r'^Percussion/Timpani/Timpani\d_Hit_v[34]_rr\d', 'timp_roll': r'^Percussion/Timpani/Rolls/.*v[45]', 'crash': r'Cymbals/clash/crash_hit_(ff|fff)_loose', 'susp': r'Cymbals/susp/susp_hit_softmall_(roll2_cresc|roll4_fff_long|ff)\.|susp_hit_woodmall_roll_cresc', 'snare': r'drums/snare/drum1/.*(ff|_f_|roll)', 'march': r'drums/snare/drum3_marching/', 'bass': r'drums/bass/.*(ff|_f)', 'gong': r'varMetal/Gong/.*(ff|loud|hard|_f)', 'tri': r'triangle/1/'}
def get(p):
    f = TMP + '/x.wav'; r = subprocess.run(['curl', '-sfL', '--retry', '2', '--max-time', '60', '-o', f, f'https://raw.githubusercontent.com/sgossner/VSCO-2-CE/{REV}/' + urllib.parse.quote(p)])
    if r.returncode: return None
    a, sr = sf.read(f, dtype='float32'); os.remove(f); a = a if a.ndim == 2 else np.stack([a, a], 1)
    if sr != 44100: import soxr; a = soxr.resample(a, sr, 44100); sr = 44100
    e = np.abs(a).max(1); on = int(np.argmax(e > max(.002, e.max() * .012))); return a[max(0, on - int(.004 * sr)):], sr
def cutlen(a, sr, s):
    n = min(len(a), int(s * sr)); a = a[:n].copy(); k = min(n, int(.12 * sr)); a[-k:] *= np.cos(np.linspace(0, np.pi / 2, k))[:, None] ** 2; return a
idx = json.load(open(DST + '/index.json')); tot = 0
for key, (fo, rx, lay, secs) in SETS.items():
    if key in idx and '--again' not in sys.argv: continue
    os.makedirs(f'{DST}/{key}', exist_ok=True); rows = []
    for p in [q for q in TREE if q.startswith(fo + '/') and q.endswith('.wav')]:
        m = re.search(rx, os.path.basename(p))
        if not m or (lay and int(m[2]) not in lay): continue
        g = get(p)
        if g is None: print('no', p); continue
        a, sr = g; full = len(a) / sr; a = cutlen(a, sr, secs); t = re.match(r'([A-G]#?)(-?\d)', m[1]); mono = a.mean(1); i = int(min(len(mono) * .2, .25 * sr)); seg = mono[i:i + int(.5 * sr)]; best = None
        for add in (1, 2):                                                 # which octave naming? the tuner decides
            midi = 12 * (int(t[2]) + add) + PC[t[1]]; f0 = 440 * 2 ** ((midi - 69) / 12)
            try: est = float(np.median(librosa.yin(seg, fmin=max(28, f0 / 1.4), fmax=min(f0 * 1.4, sr / 4), sr=sr, frame_length=4096 if f0 > 70 else 8192))); S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 65536)); fr = np.fft.rfftfreq(65536, 1 / sr); h = sum(S[(fr > f0 * k * .96) & (fr < f0 * k * 1.04)].max() for k in (1, 3, 5) if f0 * k < 15000); c = round(1200 * np.log2(est / f0), 1)
            except Exception: continue
            if best is None or h > best[2] * 1.15: best = (midi, c, h)
        if best is None: print('no pitch', p); continue
        midi, c, _ = best; l, r_ = int(m[2] or 1), int(m[3] or 1); out = f'{key}/{midi:03d}_v{l}_rr{r_}.flac'; sf.write(f'{DST}/{out}', a, sr, subtype='PCM_16'); tot += os.path.getsize(f'{DST}/{out}'); rows.append(dict(file=out, midi=midi, layer=l, rr=r_, cents=c, rms=round(float(np.sqrt(np.mean(mono[:int(1.0 * sr)] ** 2))), 4), len=round(len(a) / sr, 2), src=os.path.basename(p)))
    if rows: idx[key] = rows; json.dump(idx, open(DST + '/index.json', 'w'), indent=1); cs = [r['cents'] for r in rows]; print(key, len(rows), 'notes', sorted(set(r['midi'] for r in rows)), 'cents worst', max(cs, key=abs), 'MB so far', round(tot / 1e6, 1), flush=True)
hx = json.load(open(DST + '/hits.json')) if os.path.exists(DST + '/hits.json') else {}
for key, rx in HITS.items():
    if key in hx: continue
    ps = [q for q in TREE if re.search(rx, q) and q.endswith('.wav')][:10]; os.makedirs(f'{DST}/hits', exist_ok=True); rows = []
    for j, p in enumerate(ps):
        g = get(p)
        if g is None: continue
        a, sr = g; a = cutlen(a, sr, 5.0 if key in ('crash', 'susp', 'gong', 'timp_roll') else 1.6); mono = a.mean(1); S = np.abs(np.fft.rfft(mono[:int(.8 * sr)] * np.hanning(min(len(mono), int(.8 * sr))), 65536)); fr = np.fft.rfftfreq(65536, 1 / sr); lo = (fr > 55) & (fr < 320); f0 = float(fr[lo][np.argmax(S[lo])]); out = f'hits/{key}_{j}.flac'; sf.write(f'{DST}/{out}', a, sr, subtype='PCM_16'); tot += os.path.getsize(f'{DST}/{out}'); rows.append(dict(file=out, src=os.path.basename(p), f0=round(f0, 1), peak=round(float(np.abs(a).max()), 3), at=round(float(np.argmax(np.abs(mono))) / sr, 3), len=round(len(a) / sr, 2)))
    hx[key] = rows; json.dump(hx, open(DST + '/hits.json', 'w'), indent=1); print(key, [(r['src'][:26], r['f0'], r['at'], r['len']) for r in rows], flush=True)
print('done', round(tot / 1e6, 1), 'MB')
