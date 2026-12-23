# pick.py (p36): the chosen takes -> v/final_NN.wav + build/voices.json
import sys, os, json, warnings; warnings.filterwarnings('ignore'); sys.dont_write_bytecode = True; sys.path.insert(0, '/home/claude/p36')
_s = open('/home/claude/p32/pick.py').read(); _a = _s[:_s.index('def main():')].replace("P = '/home/claude/p32'", "P = '/home/claude/p36'").replace("PICK = json.load(open(P + '/pick.json'))", "PICK = {}"); exec(compile(_a, 'pickhead', 'exec')); _b = _s[_s.index('NUM = {'):_s.index("if __name__ == '__main__'")]; exec(compile(_b, 'picktail', 'exec'))
TEXT = {'01': "AAAAAAAH!", '02': "WHAT DID YOU DO?!", '03': "I ATE... HER FAVORITE SOCK.", '04': "IT CAN'T GET IN HERE.", '05': "NOBODY CAN FIND US HERE.", '06': "BOYS... DINNER IS READY.", '07': "YES, MOM.", '08': "SORRY... MOM.", '09': "GOOD BOY! AND WHO... ATE MY COOKIES?", '10': "UH OH."}
def big(x, wet=.14, lv=-12): return air(level(comp(eq(x, 50, ((130, 3.0, .8), (2600, 4.0, .8))), 2.8, -17), lv), wet, .8)
def dad(x, wet=.05, lv=-13): return air(level(comp(eq(x, 85, ((2600, 3.0, .8),)), 3.0, -18), lv), wet, .4)
def fade(x, a, b): y = x.copy(); k = int(a * SR); y[:k] *= np.linspace(0, 1, k); k = int(b * SR); y[-k:] *= np.linspace(1, 0, k) ** 1.3; return y
def both(a, b, g=1.0): n = max(len(a), len(b)); z = np.zeros((n, 2)); z[:len(a)] += a; z[:len(b)] += g * b; return z
def main():
    from faster_whisper import WhisperModel; wm = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2); J = {}; F = {}; low = lambda n, s, tp=1.0, w=None: rb(tighten(edge(load(n)), w) if w is not None else edge(load(n)), tp, s, False)
    sock = lambda x, wet=.08, lv=-11.5: air(level(comp(eq(x, 55, ((115, 3.0, .8), (2700, 5.0, .8))), 3.0, -17), lv), wet, .45); mom = lambda x, lv=-12: air(level(comp(eq(x, 95, ((3000, 2.5, .8),)), 2.6, -18), lv), .06, .4); z = lambda s_: np.zeros(int(s_ * SR))
    F['01'] = both(boy(fade(cut(load('01a_1'), .02, 1.6), .003, .2), .14, -11), sock(rb(fade(cut(load('01b_1'), .0, 1.6), .004, .3), 1.0, -9, False), .16, -12)); F['02'] = boy(edge(load('02_2')), .08, -10.5); F['03'] = sock(rb(tighten(edge(load('03_1')), [.05, .10, .05, .05]), 1.10, -6, False))
    F['04'] = boy(edge(load('04_2')), .10, -12); F['05'] = boy(edge(load('05_1')), .10, -12.5); q = load('06_2'); F['06'] = mom(np.concatenate([fade(cut(q, 0, .50), .005, .06), z(.22), fade(cut(q, 1.02, 1.94), .01, .06)]), -11.5)
    F['07'] = both(boy(edge(load('07a_1')), .10, -13), sock(rb(edge(load('07b_1')), 1.0, -6, False), .10, -13.5)); q = load('08_1'); F['08'] = sock(rb(np.concatenate([fade(cut(q, 0, .72), .005, .08), z(.18), fade(cut(q, 1.10, 2.10), .01, .06)]), 1.08, -6, False)); q = load('09_1'); F['09'] = mom(np.concatenate([fade(cut(q, 0, .92), .005, .08), z(.20), fade(cut(q, 1.46, 3.70), .01, .06)]), -11.5); F['10'] = boy(edge(load('10_1')), .08, -13)
    for k in sorted(F):
        y = F[k]; y = y / max(1, np.abs(y).max() / .97); m = y.mean(1); h = 240; n = len(m) // h; e = 20 * np.log10(np.sqrt((m[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9); on = np.where(e > e.max() - 30)[0]; spoken = (on[-1] + 1) * h / SR; sf.write(f'{V}/final_{k}.wav', y.astype(np.float32), SR, subtype='PCM_24')
        W = VX.words(wm, m.astype(np.float32), SR); T = TEXT[k].split(); heard = ' '.join(q[0] for q in W); J[k] = dict(len=round(spoken, 3), heard=heard, words=align(T, W, m, spoken)); print(k, f'{spoken:.2f}s', repr(heard)[:60], [round(float(q['start']), 2) for q in J[k]['words']])
    json.dump(dict(sr=SR, lines=J), open(B + '/voices.json', 'w'), indent=0)
if __name__ == '__main__': main()
