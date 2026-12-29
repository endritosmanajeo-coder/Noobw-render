# pick51.py : the chosen takes of the New Year episode -> v/final_XX.wav + build/voices.json; the numbers 10..1 are cut out one by one
import sys, os, json, warnings; warnings.filterwarnings('ignore'); sys.dont_write_bytecode = True; sys.path[:0] = ['/home/claude/p51', '/home/claude/p32']
_s = open('/home/claude/p32/pick.py').read(); _a = _s[:_s.index('def main():')].replace("P = '/home/claude/p32'", "P = '/home/claude/p51'").replace("PICK = json.load(open(P + '/pick.json'))", "PICK = {}"); exec(compile(_a, 'pickhead', 'exec')); _b = _s[_s.index('NUM = {'):_s.index("if __name__ == '__main__'")]; exec(compile(_b, 'picktail', 'exec'))
TEXT = dict(n10='TEN...', n9='NINE...', n8='EIGHT...', n7='SEVEN...', n6='SIX!', n5='FIVE!', n4='FOUR!', n3='THREE!', n2='TWO!', n1='ONE!'); TEXT.update({'04': 'HUH?', '07': 'HAPPY NEW YEAR!', '08': 'AAAAAH!', '09': "THERE. NOW YOU'RE CUTE.", '10': 'WHERE IS MY BABY?', '13': 'MOM! NOT IN FRONT OF THE HUMAN!', '14': "NEXT YEAR, I'M GONNA BE SO SCARY.", '15': 'EVERYBODY SMILE!', '20': 'RAAAH!'})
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
    t = bits(C['count'], 4)
    for k, x in zip(('n10', 'n9', 'n8', 'n7'), t): F[k] = TM_(rb(x, max(1.0, len(x) / SR / .84), C.get('low', -9), False), .10, -12.5)
    F['n6'] = boy(rb(bits(C['six'], C.get('sixn', 1))[0], 1.0, -2.0, True), .06, -11.5); M, Dd, K = bits('05_1', 5), bits('05_2', 5), bits('05_3', 5)
    for i, k in enumerate(('n5', 'n4', 'n3', 'n2', 'n1')): F[k] = mix((mom(M[i], .07, -12.5), .9), (dad(Dd[i], .07, -13), .8), (boy(rb(K[i], 1.0, -2.0, True), .06, -13), .8))
    F['04'] = TM_(rb(bits('04_1', C.get('huhn', 2))[0], 1.0, -8, False), .06, -12.5); F['07'] = mix((mom(edge(load('07_1')), .10, -12), .9), (dad(edge(load('07_2')), .10, -12.5), .85), (boy(rb(edge(load('07_3')), 1.0, -2.0, True), .08, -12), .9))
    F['08'] = TM_(rb(fade(edge(load('08_1'))[:int(1.6 * SR)], .005, .3), 1.0, C.get('scream', -3), False), .14, -11); F['09'] = mom(tighten(edge(load(C['cute'])), [.30, .04, .04]), .06, -12.5); F['10'] = big(rb(edge(load(C['baby'])), 1.0, -6, False), .20, -10.5); F['13'] = TM_(rb(tighten(edge(load(C['mom'])), [.16, .04, .04, .04, .04, .04]), 1.20, C.get('momlow', -6), False), .08, -11.5); F['14'] = TM_(rb(edge(load(C['next'])), 1.0, -8, False), .06, -13); F['15'] = mom(rb(tighten(edge(load('15_1')), [.08]), 1.08, 0, True), .07, -12)
    r, sr = sf.read('/home/claude/p49/v/final_20.wav'); F['20'] = r
    for k in F:
        y = F[k]; y = y / max(1, np.abs(y).max() / .97); m = y.mean(1); h = 240; n = len(m) // h; e = 20 * np.log10(np.sqrt((m[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9); on = np.where(e > e.max() - 30)[0]; spoken = (on[-1] + 1) * h / SR; sf.write(f'{V}/final_{k}.wav', y.astype(np.float32), SR, subtype='PCM_24')
        W = VX.words(wm, m.astype(np.float32), SR); T = TEXT[k].split(); heard = ' '.join(q[0] for q in W); J[k] = dict(len=round(spoken, 3), heard=heard, words=align(T, W, m, spoken)); print(k, f'{spoken:.2f}s', repr(heard)[:60], [round(float(q['start']), 2) for q in J[k]['words']])
    json.dump(dict(sr=SR, lines=J), open(B + '/voices.json', 'w'), indent=0)
if __name__ == '__main__': main(json.load(open('/home/claude/p51/pick.json')))
