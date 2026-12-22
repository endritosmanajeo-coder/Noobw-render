# pick.py (p34): the chosen takes -> v/final_NN.wav + build/voices.json
import sys, os, json, warnings; warnings.filterwarnings('ignore'); sys.dont_write_bytecode = True; sys.path.insert(0, '/home/claude/p34')
_s = open('/home/claude/p32/pick.py').read(); _a = _s[:_s.index('def main():')].replace("P = '/home/claude/p32'", "P = '/home/claude/p34'").replace("PICK = json.load(open(P + '/pick.json'))", "PICK = {}"); exec(compile(_a, 'pickhead', 'exec')); _b = _s[_s.index('NUM = {'):_s.index("if __name__ == '__main__'")]; exec(compile(_b, 'picktail', 'exec'))
TEXT = {'01': "WHERE... IS MY SON?", '02': "WRONG HOUSE.", '03': "IT IS... THREE... A.M.", '04': "IS THAT... AVOCADO?", '05': "WITH HONEY.", '06': "AAAAAH!", '07': "LOOK! MY LITTLE BABY!", '08': "MOOOM!", '09': "MOOOM!", '10': "MOM... CAN WE GO TO BED?", '11': "FIVE MINUTES!", '12': "OH! DID I TELL YOU ABOUT-", '13': "NOOOO!"}
def big(x, wet=.14, lv=-12): return air(level(comp(eq(x, 50, ((130, 3.0, .8), (2600, 4.0, .8))), 2.8, -17), lv), wet, .8)
def dad(x, wet=.05, lv=-13): return air(level(comp(eq(x, 85, ((2600, 3.0, .8),)), 3.0, -18), lv), wet, .4)
def fade(x, a, b): y = x.copy(); k = int(a * SR); y[:k] *= np.linspace(0, 1, k); k = int(b * SR); y[-k:] *= np.linspace(1, 0, k) ** 1.3; return y
def both(a, b, g=1.0): n = max(len(a), len(b)); z = np.zeros((n, 2)); z[:len(a)] += a; z[:len(b)] += g * b; return z
def main():
    from faster_whisper import WhisperModel; wm = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2); J = {}; F = {}; low = lambda n, s, tp=1.0, w=None: rb(tighten(edge(load(n)), w) if w is not None else edge(load(n)), tp, s, False)
    F['01'] = big(low('01_1', -5, 1.18, [.16, .08, .08])); F['02'] = dad(edge(load('02_1'))); F['03'] = mom(tighten(edge(load('03_1')), [.13, .15, .08]), .06, -12); F['04'] = big(low('04_1', -5, 1.10, [.05, .16, .1])); F['05'] = mom(edge(load('05_1')), .06, -13)
    F['06'] = both(big(rb(fade(cut(load('06a_1'), 0, 1.45), .003, .25), 1.0, -5, False), .2, -12), mom(fade(cut(load('06b_1'), 0, 1.35), .003, .2), .16, -13)); F['07'] = big(low('07_1', -5, 1.40, [.06, .05, .05])); F['08'] = air(level(comp(eq(rb(fade(edge(cut(load('08_1'), 0, 1.75)), .01, .2), 1.15, -11, False), 60, ((2600, 4, .8),)), 3, -18), -11), .10, .5); F['09'] = boy(fade(cut(load('09_1'), .05, 1.55), .01, .2), .08, -11)
    F['10'] = boy(rb(tighten(edge(load('10_1')), [.24, .06, .05]), 1.14, -2.0, True), .06, -13); F['11'] = both(mom(edge(load('11a_1')), .06, -12), big(rb(edge(load('11b_1')), 1.10, -5, False), .12, -12)); F['12'] = big(low('12_2', -5, 1.12, [.12, .05, .05])); a = load('13a_1'); b = cut(a, 4.3, 6.2); F['13'] = both(boy(fade(cut(a, .05, 1.35), .01, .25), .10, -11), air(level(rb(fade(edge(b)[:int(1.3 * SR)], .01, .25), 1.0, -10, False), -13), .10, .5))
    for k in sorted(F):
        y = F[k]; y = y / max(1, np.abs(y).max() / .97); m = y.mean(1); h = 240; n = len(m) // h; e = 20 * np.log10(np.sqrt((m[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9); on = np.where(e > e.max() - 30)[0]; spoken = (on[-1] + 1) * h / SR; sf.write(f'{V}/final_{k}.wav', y.astype(np.float32), SR, subtype='PCM_24')
        W = VX.words(wm, m.astype(np.float32), SR); T = TEXT[k].split(); heard = ' '.join(q[0] for q in W); J[k] = dict(len=round(spoken, 3), heard=heard, words=align(T, W, m, spoken)); print(k, f'{spoken:.2f}s', repr(heard)[:60], [round(float(q['start']), 2) for q in J[k]['words']])
    json.dump(dict(sr=SR, lines=J), open(B + '/voices.json', 'w'), indent=0)
if __name__ == '__main__': main()
