# MOM VS MONSTER - the voices. FINAL DECISION OF THE OWNER: the first voices stay. v/final_01..07.wav (identical to v/old_01..07.wav) are never written again.
# This file only measures them:
#   python3 voices.py times     -> build/voices.json (length of every line, start and end of every word)
# How they were made: v/old_voices.py.txt. The rejected natural takes and their script: v/natural/.
import sys, os, json, warnings
sys.dont_write_bytecode = True
warnings.filterwarnings('ignore')
import numpy as np, soundfile as sf
P = '/home/claude/p29'; V = P + '/v'; B = P + '/build'; SR = 48000
TEXT = {'01': 'DAAAD!', '02': 'I got this, buddy!', '03': 'Nope.', '04': 'Is he gone?', '05': 'MOOOM!', '06': 'Who. Walked. On my carpet?', '07': 'Is she gone?'}

def load(f):
    x, sr = sf.read(f, dtype='float64'); return (x if x.ndim == 1 else x.mean(1)), sr
def words(wm, x, sr):
    import soxr; pad = int(.25 * sr); segs, _ = wm.transcribe(soxr.resample(np.pad(x, (pad, pad)).astype(np.float32), sr, 16000), word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    return [(w.word.strip(), round(float(w.start) - .25, 3), round(float(w.end) - .25, 3), round(float(w.probability), 2)) for s in segs for w in (s.words or [])]
def frames(x, sr, h=.01): n = int(h * sr); k = len(x) // n; return 20 * np.log10(np.sqrt((x[:k * n].reshape(k, n) ** 2).mean(1)) + 1e-7)
def islands(x, sr, gap=.07, floor=-38):
    """Stretches of sound between real pauses: [(start, end, loudest dB)], a pause is >= `gap` s below `floor` dB under the loudest moment."""
    e = frames(x, sr); on = e > e.max() + floor; out = []; i = 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j:j + int(gap / .01)].any(): j += 1
            out.append((round(i * .01, 2), round(j * .01, 2), round(float(e[i:j].max()), 1))); i = j
        else: i += 1
    return out
def snap_words(w, isl):
    """Whisper lets a word start inside the pause before it. Real sound decides: a word lives in the stretch of sound where it ends."""
    out = []
    for i, (t, a, b, _) in enumerate(w):
        q = max(isl, key=lambda z: min(b, z[1]) - max(a, z[0]) + (.2 if z[0] - .02 <= b - .06 <= z[1] else 0)); out.append([t, a, b, q])
    for i, o in enumerate(out):
        q = o[3]; first = i == 0 or out[i - 1][3] is not q; last = i + 1 == len(out) or out[i + 1][3] is not q; o[1] = q[0] if first else max(o[1], q[0]); o[2] = q[1] if last else min(o[2], q[1])
    return [dict(word=t, start=round(max(0.0, float(a)), 3), end=round(float(b), 3)) for t, a, b, _ in out]
def times():
    from faster_whisper import WhisperModel; wm = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=1); J = {}
    for k, text in TEXT.items():
        x, sr = load(f'{V}/final_{k}.wav'); assert sr == SR; e = frames(x, SR, .005); spoken = (np.where(e > e.max() - 30)[0][-1] + 1) * .005; isl = [(a, min(b, spoken), c) for a, b, c in islands(x, SR, gap=.12, floor=-28)]; own = text.replace(',', '').replace('.', '').replace('!', '').replace('?', '').split()
        w = words(wm, x, SR); W = snap_words(w, isl) if len(w) == len(own) else [dict(word=text, start=0.0, end=round(float(spoken), 3))]                       # a scream is one word, whatever whisper thinks it heard
        for q, t in zip(W, own if len(W) == len(own) else [text]): q['word'] = t
        J[k] = dict(text=text, len=round(float(spoken), 3), file_len=round(len(x) / SR, 3), words=W); print(k, J[k]['len'], 's', [(q['word'], q['start'], q['end']) for q in W], flush=True)
    json.dump(dict(sr=SR, lines=J), open(B + '/voices.json', 'w'), indent=1)

if __name__ == '__main__':
    {'times': times}[sys.argv[1] if len(sys.argv) > 1 else 'times']()
