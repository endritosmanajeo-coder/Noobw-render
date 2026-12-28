# tl50.py - cuts the takes into sentences, sets them on the time line (tight, with a few real pauses) -> build/v_line.wav + build/timeline.json (times of all words)
import json, subprocess, numpy as np, soundfile as sf, soxr, warnings; warnings.filterwarnings('ignore'); P = '/home/claude/p50'; SR = 48000; TEMPO = 1.09
from faster_whisper import WhisperModel; m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=1); TK = {}
def take(f):
    if f in TK: return TK[f]
    x, sr = sf.read(f'{P}/v/{f}.wav', dtype='float32'); S, _ = m.transcribe(soxr.resample(x, sr, 16000), beam_size=3, language='en', word_timestamps=True, condition_on_previous_text=False); w = [(q.word.strip(), q.start, q.end) for s in S for q in s.words]; TK[f] = (soxr.resample(x, sr, SR), w); print(f, ' '.join(q[0] for q in w)); return TK[f]
# id, take, first word, last word (count), words for the screen, gap before (s)
LN = [('a1', 'A_1', 'in', 11, .10), ('a2', 'A_1', 'on', 7, .26), ('a3', 'A_1', 'on', 5, .22), ('a4', 'A_1', 'it', 4, .24), ('a5', 'A_1', 'so', 9, .24), ('b1', 'B_1', 'but', 7, .30), ('b2', 'B_1', 'dad', 4, .12), ('b3', 'B_1', 'everybody', 4, .16), ('b4', 'B_1', 'and', 2, .26), ('b5', 'B_1', 'i', 3, .16),
      ('c1', 'C_1', 'this', 7, .40), ('c2', 'C_1', 'and', 5, .16), ('c3', 'C_1', 'so', 8, .22), ('c4', 'C_1', 'and', 5, .26), ('c5', 'C_1', 'the', 5, .55), ('c6', 'C_1', 'something', 8, .24), ('d1', 'D_1', 'oh', 3, 1.45), ('e1', 'E', 'and', 2, .55), ('e2', 'E', 'everybody', 4, .35)]
def main(E='E_1'):
    cur = {}; t = 0.0; out = []; J = {}; norm = lambda s: ''.join(c for c in s.lower() if c.isalnum())
    for k, f, w0, n, gap in LN:
        f = E if f == 'E' else f; x, w = take(f); i = cur.get(f, 0)
        while norm(w[i][0]) != w0: i += 1
        W = w[i:i + n]; cur[f] = i + n; a = max(0, W[0][1] - .05); nx = w[i + n][1] if i + n < len(w) else len(x) / SR; b = min(nx - .02, W[-1][2] + .22, len(x) / SR); y = x[int(a * SR):int(b * SR)]
        # inner pauses longer than .34 s get shorter (not the one before "breathing")
        q, ws, off, last = [], [], 0.0, a; keep = .62 if k in ('c4', 'b5', 'e2') else .30
        for j, (s, st, en) in enumerate(W):
            if j and st - W[j - 1][2] > keep + .06: cut = st - W[j - 1][2] - keep; c0 = W[j - 1][2] + keep / 2; q.append(x[int(last * SR):int(c0 * SR)]); last = c0 + cut; off += cut
            ws.append((s, st - a - off, en - a - off))
        if k == 'e2': g0, g1 = W[1][2] - .06, W[2][1] + .04; sg = x[int(g0 * SR):int(g1 * SR)]; h = 480; en_ = [np.abs(sg[i:i + h]).mean() for i in range(0, max(1, len(sg) - h), 120)]; c0 = g0 + (int(np.argmin(en_)) * 120 + h // 2) / SR; q.append(x[int(last * SR):int(c0 * SR)]); q.append(np.zeros(int(.34 * SR), np.float32)); last = c0; ws = [(s_, a_ + (.33 if j_ >= 2 else 0), b_ + (.33 if j_ >= 2 else 0)) for j_, (s_, a_, b_) in enumerate(ws)]
        q.append(x[int(last * SR):int(b * SR)]); fd = int(.006 * SR); r = q[0]
        for p in q[1:]: r = np.concatenate([r[:-fd], r[-fd:] * np.linspace(1, 0, fd) + p[:fd] * np.linspace(0, 1, fd), p[fd:]])
        sf.write('/tmp/_a.wav', r, SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/_a.wav', '-af', f'atempo={TEMPO}', '-ar', str(SR), '-ac', '1', '/tmp/_b.wav'], check=True); y, _ = sf.read('/tmp/_b.wav', dtype='float32'); n_ = int(.012 * SR); y[:n_] *= np.linspace(0, 1, n_); y[-n_ * 4:] *= np.linspace(1, 0, n_ * 4)
        t += gap; J[k] = dict(t=round(t, 3), len=round(len(y) / SR, 3), words=[(s, round(t + a_ / TEMPO, 3), round(t + b_ / TEMPO, 3)) for s, a_, b_ in ws]); out.append((t, y)); t += len(y) / SR - .10
    end = t + .55; v = np.zeros(int(end * SR) + SR, np.float32)
    for q, y in out: i = int(q * SR); rm = np.sqrt((y ** 2).mean()); v[i:i + len(y)] += y * (.09 / rm)
    v = v[:int(end * SR)]; sf.write(P + '/build/v_line.wav', v, SR); json.dump(dict(end=round(end, 3), lines=J), open(P + '/build/timeline.json', 'w'), indent=0); print('end', round(end, 2)); [print(k, q['t'], q['len'], ' '.join(f'{s}({a})' for s, a, b in q['words'])) for k, q in J.items()]
if __name__ == '__main__': main()
