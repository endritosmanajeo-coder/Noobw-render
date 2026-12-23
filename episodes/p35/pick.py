# pick.py (p35): the chosen takes -> v/final_NN.wav + build/voices.json
import sys, os, json, warnings; warnings.filterwarnings('ignore'); sys.dont_write_bytecode = True; sys.path.insert(0, '/home/claude/p35')
_s = open('/home/claude/p32/pick.py').read(); _a = _s[:_s.index('def main():')].replace("P = '/home/claude/p32'", "P = '/home/claude/p35'").replace("PICK = json.load(open(P + '/pick.json'))", "PICK = {}"); exec(compile(_a, 'pickhead', 'exec')); _b = _s[_s.index('NUM = {'):_s.index("if __name__ == '__main__'")]; exec(compile(_b, 'picktail', 'exec'))
TEXT = {'01': "HEY, KID... THE MOVIE IS OVER.", '02': "SHHH! AFTER THE CREDITS!", '03': "WHO IS GARY?", '04': "NOBODY KNOWS.", '05': "IS IT... NOW?", '06': "ALMOST.", '07': "NOOB... IT'S... BEDTIME.", '08': "EVERY... SINGLE... TIME.", '09': "WAIT! THERE'S A SECOND ONE!", '10': "AAAAAAAH!"}
def big(x, wet=.14, lv=-12): return air(level(comp(eq(x, 50, ((130, 3.0, .8), (2600, 4.0, .8))), 2.8, -17), lv), wet, .8)
def dad(x, wet=.05, lv=-13): return air(level(comp(eq(x, 85, ((2600, 3.0, .8),)), 3.0, -18), lv), wet, .4)
def fade(x, a, b): y = x.copy(); k = int(a * SR); y[:k] *= np.linspace(0, 1, k); k = int(b * SR); y[-k:] *= np.linspace(1, 0, k) ** 1.3; return y
def both(a, b, g=1.0): n = max(len(a), len(b)); z = np.zeros((n, 2)); z[:len(a)] += a; z[:len(b)] += g * b; return z
def main():
    from faster_whisper import WhisperModel; wm = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2); J = {}; F = {}; low = lambda n, s, tp=1.0, w=None: rb(tighten(edge(load(n)), w) if w is not None else edge(load(n)), tp, s, False)
    giant = lambda x, wet=.16, lv=-12: air(level(comp(eq(x, 45, ((95, 4.0, .8), (2400, 4.5, .8))), 3.0, -17), lv), wet, .7)
    F['01'] = giant(low('01_2', -4, 1.14, [.10, .16, .05, .05])); F['02'] = boy(fade(cut(load('02_1'), .22, 1.93), .02, .05), .10, -13); q = load('03_1'); F['03'] = giant(rb(np.concatenate([edge(cut(q, 0, .92)), np.zeros(int(.10 * SR)), edge(cut(q, 1.72, 2.75))]), 1.10, -3, False)); F['04'] = boy(edge(load('04_1')), .10, -14)
    F['05'] = giant(low('05_1', -4, 1.12, [.30, .10])); F['06'] = air(level(comp(eq(edge(load('06_1')), 110, ((2600, 4, .8),)), 3, -18), -13), .12, .5); x = tighten(edge(load('07_2')), [.62, .10, .08]); F['07'] = air(level(comp(eq(x, 60, ((160, 4.0, .8), (3000, 3.5, .8))), 3.0, -18), -10.5), .30, 1.3)
    q = load('08_2'); z = np.zeros(int(.12 * SR)); F['08'] = giant(rb(np.concatenate([edge(cut(q, 0, .98)), z, edge(cut(q, 1.60, 2.62)), z, edge(cut(q, 3.80, 4.79))]), 1.18, -3, False), .16, -13); F['09'] = boy(tighten(edge(load('09_1')), [.16, .06, .05]), .10, -12); F['10'] = both(boy(fade(cut(load('10a_1'), .02, 1.6), .003, .2), .14, -11), giant(rb(fade(cut(load('10b_1'), .3, 2.0), .01, .3), 1.05, -9, False), .2, -12))
    for k in sorted(F):
        y = F[k]; y = y / max(1, np.abs(y).max() / .97); m = y.mean(1); h = 240; n = len(m) // h; e = 20 * np.log10(np.sqrt((m[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9); on = np.where(e > e.max() - 30)[0]; spoken = (on[-1] + 1) * h / SR; sf.write(f'{V}/final_{k}.wav', y.astype(np.float32), SR, subtype='PCM_24')
        W = VX.words(wm, m.astype(np.float32), SR); T = TEXT[k].split(); heard = ' '.join(q[0] for q in W); J[k] = dict(len=round(spoken, 3), heard=heard, words=align(T, W, m, spoken)); print(k, f'{spoken:.2f}s', repr(heard)[:60], [round(float(q['start']), 2) for q in J[k]['words']])
    json.dump(dict(sr=SR, lines=J), open(B + '/voices.json', 'w'), indent=0)
if __name__ == '__main__': main()
