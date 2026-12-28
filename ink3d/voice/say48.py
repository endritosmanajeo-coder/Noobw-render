# all lines of the film; several lines at once, because the model then reads its weights only once
import os, sys, time, json; os.environ['QBASE'] = '/home/claude/p42/m/base'; import importlib.util as _iu
import numpy as np, soundfile as sf, torch; _sp = _iu.spec_from_file_location('fixvoice', '/home/claude/noobw-render/blender/fixvoice.py'); fixvoice = _iu.module_from_spec(_sp); _sp.loader.exec_module(fixvoice); from lines48 import LINES; os.chdir('/home/claude/p47'); VO = '/home/claude/p48/vo'
REF = "Doctor Doom won. So what happens after Doomsday? Marvel already told us, in a comic from twenty fifteen. And now it gets insane. You see that sun? That's not a sun. That's the Human Torch."
CALM = "Every evening, at nine o'clock, you read to your little sister. She has only one book. It's about a bear who sleeps through the whole winter. And you never, ever make it to the end."
take = int(sys.argv[1]); only = sys.argv[2].split(',') if len(sys.argv) > 2 else None
def many(fv, texts, seed):
    torch.manual_seed(seed); w, sr = fixvoice.Fix._m.generate_voice_clone(text=texts, language=['English'] * len(texts), voice_clone_prompt=fv.p * len(texts) if isinstance(fv.p, list) else fv.p, max_new_tokens=70 + int(max(map(len, texts)) * 1.5)); return [np.asarray(x, np.float32) for x in w], sr
if not os.path.exists('ref_N.wav'):                                                # our storyteller, but calm: the calmest of four takes becomes the model
    fv = fixvoice.Fix('/home/claude/p42/v_B.wav', REF); t = time.time(); X, sr = many(fv, [CALM] * 4, 5); import librosa; best = None
    for i, x in enumerate(X):
        f0 = librosa.pyin(x.astype(float), fmin=60, fmax=350, sr=sr, frame_length=2048)[0]; f = f0[~np.isnan(f0)]; m, v, d = float(np.median(f)), float(np.std(np.log2(f)) * 12), len(x) / sr; print('calm', i, 'pitch', round(m), 'melody', round(v, 1), 'length', round(d, 1), flush=True); s = v * .6 - m / 40 + min(d, 13.5) * .5; best = max(best or (-1e9, 0), (s, i)); sf.write(f'calm_{i}.wav', x, sr)
    sf.write('ref_N.wav', X[best[1]], sr); print('chosen', best, round(time.time() - t), 's', flush=True)
refs = json.load(open('refs.json')); refs['N'] = CALM; F = {}
todo = [(v, n, t) for v, n, t in LINES if (not only or n in only) and not os.path.exists(f'{VO}/{n}_{take}.wav')]
for v in 'NMOVKH':
    L = sorted([(n, t) for q, n, t in todo if q == v], key=lambda a: len(a[1]))
    if not L: continue
    fv = fixvoice.Fix(f'ref_{v}.wav', refs[v]); B = 5
    for i in range(0, len(L), B):
        g = L[i:i + B]; a = time.time(); X, sr = many(fv, [t for _, t in g], 1000 * take + i + ord(v)); [sf.write(f'{VO}/{n}_{take}.wav', x, sr) for (n, _), x in zip(g, X)]; print(v, i, [n for n, _ in g], round(sum(map(len, X)) / sr, 1), 's sound in', round(time.time() - a), flush=True)
print('ALLDONE', flush=True)
