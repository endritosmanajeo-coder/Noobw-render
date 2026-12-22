# pick.py: the chosen takes -> v/final_01..20.wav (48 kHz stereo) + build/voices.json (length and the time of every word)
#   python3 pick.py
import sys, os, json, warnings; warnings.filterwarnings('ignore'); sys.dont_write_bytecode = True
import numpy as np, soundfile as sf, scipy.signal as ss
import voices as VX; from voices import load, cut, eq, comp, level, air, trim, rb, SR, V, B
P = '/home/claude/p32'
TEXT = {'01': "IN THIS TOWN, BE HOME BEFORE EIGHT.", '02': "BECAUSE AT EIGHT, YOUR HOUSE LEAVES.", '03': "I ALWAYS SAY GOOD NIGHT TO MINE.", '04': "GOOD NIGHT, HOUSE.", '05': "HE TALKS TO A HOUSE!", '06': "THEN ONE DAY, I DIDN'T HEAR THE BELL.", '07': "WAIT! MOM!", '08': "NOOB! JUMP!", '09': "I HAVE NO HANDS.", '10': "AND THEN, IT WAS QUIET.",
        '11': "ONE HOUSE STAYED. LIGHTS ON. DOOR OPEN.", '12': "BUT THAT HOUSE", '13': "WAS NEVER ON OUR STREET.", '14': "THAT IS WHY THEY RUN!", '15': "GOOD NIGHT, HOUSE.", '16': "NO HOUSE EVER CAME BACK FOR ANYONE.", '17': "MINE DID.", '18': "IT'S EIGHT OH FOUR!", '19': "NOBODY LAUGHS ANYMORE.", '20': "GOOD NIGHT, HOUSE!"}
PICK = json.load(open(P + '/pick.json'))                                      # line -> take
def edge(x, db=-36): return trim(x, SR, db, .008, .03)
def pauses(x, quiet=-34, least=.10):
    h = 240; e = 20 * np.log10(np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-9); q = e < e.max() + quiet; out = []; i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if (j - i) * h / SR >= least and i > 0 and j < len(q): out.append((i * h, j * h))
            i = j
        else: i += 1
    return out
def tighten(x, want):
    """every pause inside the line gets the wished length (list, or one number for all); words themselves are never stretched"""
    ps = pauses(x); out = []; last = 0
    for n, (a, b) in enumerate(ps):
        w = want[min(n, len(want) - 1)] if isinstance(want, (list, tuple)) else want
        if w is None: continue
        keep = int(w * SR)
        if b - a <= keep: continue
        k1 = a + keep // 2; k2 = b - (keep - keep // 2); s = x[last:k1].copy(); f = min(240, len(s)); s[-f:] *= np.linspace(1, 0, f); out.append(s); last = k2
    s = x[last:].copy(); f = min(240, len(s)); s[:f] *= np.linspace(0, 1, f) if last else 1; out.append(s); return np.concatenate(out)
def teller(x, wet=.035, lv=-14): return air(level(comp(eq(x, 85, ((190, 1.5, .8), (2800, 3.0, .8), (6500, 2.0, .7))), 3.0, -16), lv), wet, .35)
def boy(x, wet=.05, lv=-14, bright=3.0): return air(level(comp(eq(x, 130, ((2700, bright, .8), (900, 1.0, 1))), 3.0, -18), lv), wet, .35)
def mom(x, wet=.05, lv=-13): return air(level(comp(eq(x, 100, ((2600, 1.5, .8),)), 2.2, -16), lv), wet, .45)            # Mom is a real person: no distortion, no pitch change
def far(x, wet=.16, lv=-12): return air(level(comp(eq(x, 190, ((1300, 2.5, .8), (3000, 2.5, .8))), 4, -20), lv), wet, .7, .10)
def halves(x):
    """'Good night,' and 'house!' of one voice: cut at the quietest moment in the middle"""
    y = edge(x); h = 240; e = np.sqrt((y[:len(y) // h * h].reshape(-1, h) ** 2).mean(1)); e = np.convolve(e, np.ones(5) / 5, 'same'); n = len(e); i = int(n * .30) + int(np.argmin(e[int(n * .30):int(n * .72)])); a, b = y[:i * h].copy(), y[i * h:].copy(); b = edge(b, -30); a[-240:] *= np.linspace(1, 0, 240); return a, b
def main():
    from faster_whisper import WhisperModel; wm = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2); J = {}; import soxr
    fin = {}
    for k in ('01', '02', '03', '06', '10', '11', '14', '16', '17', '19'): t, p = PICK[k]; x = load(t); a, b = PICK.get('cut', {}).get(k, (0, None)); fin[k] = teller(tighten(edge(cut(x, a, b or len(x) / SR)), p))
    t, p = PICK['12']; x = tighten(edge(load(t)), p); at = p_split = PICK['split12']; fin['12'] = teller(cut(x, 0, at)); fin['13'] = teller(edge(cut(x, at, len(x) / SR)))
    fin['04'] = boy(edge(load(PICK['04'][0])), .05, -15); t, p, a, b = PICK['05']; fin['05'] = far(cut(edge(load(t)), a, b), .10, -13); fin['07'] = far(tighten(edge(load(PICK['07'][0])), PICK['07'][1]), .14); fin['08'] = mom(tighten(edge(load(PICK['08'][0])), PICK['08'][1]), .14, -12); fin['09'] = boy(edge(load(PICK['09'][0])), .03, -14, 4.0)
    fin['15'] = air(level(comp(eq(tighten(edge(cut(load(PICK['15'][0]), *PICK['cut']['15'], fo=.10), -44), PICK['15'][1]), 170, ((3200, 5, .8),)), 3.5, -24), -17), .06, .5); fin['18'] = mom(tighten(edge(load(PICK['18'][0])), PICK['18'][1]), .05, -12)
    n = int(2.3 * SR); z = np.zeros((n, 2)); at = .66; r = np.random.default_rng(4)
    for q, (t, pan, g) in enumerate((('20a_1', .45, .8), ('20c_1', -.45, .8), ('04_1', 0, 1.0))):
        a, b = halves(load(t))
        for c in range(2 if t != '04_1' else 1):
            sp = 1.0 if c == 0 else 2 ** (r.uniform(-1.1, 1.1) / 12); dt = 0 if c == 0 else r.uniform(.012, .045); gg = g * (1 if c == 0 else .55); pp = pan if c == 0 else -pan * 1.2 + r.uniform(-.2, .2); an = (np.clip(pp, -.9, .9) + 1) * np.pi / 4
            for y, t0 in ((a, 0.0), (b, at)):
                y = level(eq(y, 110, ((2500, 2.0, .8),)), -16); y = soxr.resample(y, SR * sp, SR) if c else y; i = int((t0 + dt) * SR); m = min(len(y), n - i); z[i:i + m, 0] += y[:m] * gg * np.cos(an); z[i:i + m, 1] += y[:m] * gg * np.sin(an)
    e = np.abs(z).max(1); z = z[:min(n, np.where(e > e.max() * .02)[0][-1] + int(.05 * SR))]; from foley import room_ir; ir = room_ir(.7, 23, 6200, .012); w = np.stack([ss.oaconvolve(np.pad(z[:, c], (0, int(.5 * SR))), ir[:, c])[:len(z) + int(.5 * SR)] for c in range(2)], 1); z = np.pad(z, ((0, int(.5 * SR)), (0, 0))) + .12 * w; fin['20'] = z / np.abs(z).max() * .8
    for k in sorted(fin):
        y = fin[k]; y = y / max(1, np.abs(y).max() / .97); m = y.mean(1); h = 240; n = len(m) // h; e = 20 * np.log10(np.sqrt((m[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9); on = np.where(e > e.max() - 30)[0]; spoken = (on[-1] + 1) * h / SR; sf.write(f'{V}/final_{k}.wav', y.astype(np.float32), SR, subtype='PCM_24')
        W = VX.words(wm, m.astype(np.float32), SR); T = TEXT[k].split(); heard = ' '.join(q[0] for q in W); J[k] = dict(len=round(spoken, 3), heard=heard, words=align(T, W, m, spoken)); print(k, f'{spoken:.2f}s', repr(heard), [(q['word'], q['start']) for q in J[k]['words']])
    m = sf.read(f'{V}/final_15.wav')[0].mean(1); h = 240; e = 20 * np.log10(np.sqrt((m[:len(m) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-9); q = e > e.max() - 9; i = next(i for i in range(len(q) - 1, 0, -1) if q[i] and not q[max(0, i - 24):i].any()); J['15']['words'][2]['start'] = round(i * h / SR, 3); print('whisper: house at', J['15']['words'][2]['start'])   # between night and house he takes a shaky breath: the listener takes it for the word
    json.dump(dict(sr=SR, lines=J), open(B + '/voices.json', 'w'), indent=0)
NUM = {'eight': '8', 'eight,': '8', 'ate': '8'}
def align(T, W, m, spoken):
    """word times: from the listener if he heard the same number of words, otherwise shared out by letters; a word never starts inside a pause"""
    ws = []
    for w, a, b, p in W:
        q = w.replace('Goodnight', 'Good night').split(); d = (b - a) / len(q); ws += [(x, a + i * d, a + (i + 1) * d) for i, x in enumerate(q)]
    h = 240; e = 20 * np.log10(np.sqrt((m[:len(m) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-9); loud = e > e.max() - 30
    if len(ws) == len(T): S = [max(0, w[1]) for w in ws]; E = [w[2] for w in ws]
    else: L = np.array([len(t) + 1 for t in T], float); c = np.concatenate([[0], np.cumsum(L)]) / L.sum() * spoken; S, E = list(c[:-1]), list(c[1:])
    out = []
    for i, t in enumerate(T):
        a = S[i]; j = int(a * SR / h)
        while j < len(loud) - 1 and not loud[j] and j * h / SR < E[i] - .04: j += 1
        a = j * h / SR if j * h / SR > a else a; j = int(a * SR / h)            # the listener often lets a word begin before the pause in front of it
        while j < min(len(loud) - 1, int((a + .16) * SR / h)) and loud[j]: j += 1
        q = j
        while q < len(loud) - 1 and not loud[q]: q += 1
        if (q - j) * h / SR >= .07 and q * h / SR < E[i] - .05: a = q * h / SR
        out.append(dict(word=t, start=round(max(a, out[-1]['start'] + .04 if out else 0), 3), end=round(E[i], 3)))
    out[-1]['end'] = round(max(out[-1]['end'], spoken - .05), 3); return out
if __name__ == '__main__': main()
