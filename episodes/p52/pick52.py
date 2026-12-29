# pick52.py : the chosen takes of HUMAN UNDER THE BED -> v/final_XX.wav + build/voices.json; the numbers 10..1 are cut out one by one
import sys, os, json, warnings; warnings.filterwarnings('ignore'); sys.dont_write_bytecode = True; sys.path[:0] = ['/home/claude/p52', '/home/claude/p32']
_s = open('/home/claude/p32/pick.py').read(); _a = _s[:_s.index('def main():')].replace("P = '/home/claude/p32'", "P = '/home/claude/p52'").replace("PICK = json.load(open(P + '/pick.json'))", "PICK = {}"); exec(compile(_a, 'pickhead', 'exec')); _b = _s[_s.index('NUM = {'):_s.index("if __name__ == '__main__'")]; exec(compile(_b, 'picktail', 'exec'))
TEXT = {'01': "MOM! THERE'S A HUMAN UNDER MY BED!", '02': 'AGAIN?', '03': "SWEETIE... HUMANS AREN'T REAL.", '04': "HUMANS AREN'T REAL. HUMANS AREN'T REAL.", '05': 'BOO!', '06': 'OH! HI, SWEETIE!', '07': 'YOU CAN SEE HIM?!', '08': 'HELLO. HAVE YOU SEEN MY SON?', '09': 'AAAAAH!'}
def big(x, wet=.14, lv=-12): return air(level(comp(eq(x, 50, ((130, 3.0, .8), (2600, 4.0, .8))), 2.8, -17), lv), wet, .8)
def dad(x, wet=.05, lv=-13): return air(level(comp(eq(x, 85, ((2600, 3.0, .8),)), 3.0, -18), lv), wet, .4)
def fade(x, a, b): y = x.copy(); k = int(a * SR); y[:k] *= np.linspace(0, 1, k); k = int(b * SR); y[-k:] *= np.linspace(1, 0, k) ** 1.3; return y
def mix(*q): n = max(len(a) for a, g in q); z = np.zeros((n, 2)); [z.__setitem__(slice(0, len(a)), z[:len(a)] + a * g) for a, g in q]; return z
TM_ = lambda x, wet=.08, lv=-12.5: air(level(comp(eq(x, 60, ((150, 3.0, .8), (2700, 4.0, .8))), 3.0, -18), lv), wet, .5)
def bits(name, n):
    """a counted line in single numbers: cut at the quiet moments"""
    y = edge(load(name)); h = int(.01 * SR); e = np.array([float((y[i:i + h] ** 2).mean()) for i in range(0, len(y) - h, h)]); g = np.convolve(e, np.ones(5) / 5, 'same'); q = g > g.max() * .012; runs, a = [], None
    for i, v in enumerate(list(q) + [False]):
        if v and a is None: a = i
        if not v and a is not None: runs.append([a, i]); a = None
    runs = [r for r in runs if r[1] - r[0] > 6]
    while len(runs) > n: k = min(range(len(runs) - 1), key=lambda i: runs[i + 1][0] - runs[i][1]); runs[k][1] = runs[k + 1][1]; runs.pop(k + 1)
    print(name, 'pieces', [(round(a * .01, 2), round(b * .01, 2)) for a, b in runs]); return [fade(y[max(0, (a - 2) * h):min(len(y), (b + 6) * h)], .004, .05) for a, b in runs]
def main(C):
    from faster_whisper import WhisperModel; wm = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2); J = {}; F = {}
    low = lambda n, st, w, tp=1.0, lv=-12, wet=.08: TM_(rb(tighten(edge(load(n)), w), tp, st, False), wet, lv)
    F['01'] = low('01_1', -5, [.20] + [.04] * 6, 1.14, -11.5); F['02'] = big(rb(edge(load('02_1')), 1.2, -6, False), .20, -11); F['03'] = big(rb(tighten(edge(load('03_1')), [.42, .05, .05]), 1.15, -6, False), .16, -11.5); F['04'] = low('04_1', -7, [.04, .04, .26, .04, .04], 1.12, -14.5, .05)
    F['05'] = boy(rb(edge(load('05_1')), 1.0, -2, True), .05, -12); F['06'] = big(rb(tighten(edge(load('06_1')), [.12, .06]), 1.04, -6, False), .16, -10.5); F['07'] = low('07_1', -4, [.04] * 4, 1.0, -11.5); F['08'] = mom(tighten(edge(load('08_1')), [.34] + [.04] * 5), .06, -12.5); q_, _ = sf.read('/home/claude/p51/v/final_08.wav'); F['09'] = q_
    for k in F:
        y = F[k]; y = y / max(1, np.abs(y).max() / .97); m = y.mean(1); h = 240; n = len(m) // h; e = 20 * np.log10(np.sqrt((m[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9); on = np.where(e > e.max() - 30)[0]; spoken = (on[-1] + 1) * h / SR; sf.write(f'{V}/final_{k}.wav', y.astype(np.float32), SR, subtype='PCM_24')
        W = VX.words(wm, m.astype(np.float32), SR); T = TEXT[k].split(); heard = ' '.join(q[0] for q in W); J[k] = dict(len=round(spoken, 3), heard=heard, words=align(T, W, m, spoken)); print(k, f'{spoken:.2f}s', repr(heard)[:60], [round(float(q['start']), 2) for q in J[k]['words']])
    json.dump(dict(sr=SR, lines=J), open(B + '/voices.json', 'w'), indent=0)
if __name__ == '__main__': main({})
