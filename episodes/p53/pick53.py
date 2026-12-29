# pick53.py : the chosen takes of HUMAN UNDER THE BED -> v/final_XX.wav + build/voices.json; the numbers 10..1 are cut out one by one
import sys, os, json, warnings; warnings.filterwarnings('ignore'); sys.dont_write_bytecode = True; sys.path[:0] = ['/home/claude/p53', '/home/claude/p32']
_s = open('/home/claude/p32/pick.py').read(); _a = _s[:_s.index('def main():')].replace("P = '/home/claude/p32'", "P = '/home/claude/p53'").replace("PICK = json.load(open(P + '/pick.json'))", "PICK = {}"); exec(compile(_a, 'pickhead', 'exec')); _b = _s[_s.index('NUM = {'):_s.index("if __name__ == '__main__'")]; exec(compile(_b, 'picktail', 'exec'))
TEXT = {'01': 'WHAT WAS THAT?!', '02': "THAT WASN'T ME!", '03': 'AAAAAH!', '04': 'EXCUSE ME?!', '05': 'DO YOU HAVE ANY IDEA WHAT TIME IT IS?!', '06': 'UHH... THREE?', '07': "AND WHO'S GONNA CLEAN UP THIS MESS?!", '09': 'YOU MISSED A SPOT.', '10': 'YOUR MOM IS SCARY.', '11': 'I KNOW.', '12': 'KEVIN!', '13': 'UH-OH!', '14': 'DO YOU KNOW WHAT TIME IT IS?!', '15': 'THANK YOU!', '16': 'OW! OW! OW! OW!', '17': 'LOVE THE HAIR, SWEETIE!'}
def giant(x, wet=.30, lv=-11, low=.35, secs=1.5):
    """a voice as big as a mountain: an octave below under it, a long echo between the hills"""
    n = len(x); o = rb(x, 1.0, -12, False)[:n]; o = np.pad(o, (0, n - len(o))); y = x + low * ss.sosfilt(ss.butter(2, 420 / (SR / 2), output='sos'), o) * 1.6; y = level(comp(eq(y, 38, ((95, 4.0, .8), (2400, 4.5, .8))), 3.0, -17), lv); return air(y, wet, secs, slap=.22)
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
    F['01'] = boy(rb(edge(load('01_2')), 1.08, -2, True), .06, -12); F['02'] = low('02_1', -5, [.04] * 3, 1.12, -12); x = edge(load('03_1')); F['03'] = boy(VX.rough(rb(x[:int(1.7 * SR)], 1.0, -1, True), .25), .12, -13); F['04'] = mom(tighten(edge(load('04_1')), [.04]), .07, -11)
    F['05'] = mom(rb(tighten(edge(load('05_2')), [.05, .05, .05, .16, .05, .05, .05, .05]), 1.08, 0, True), .06, -11); F['06'] = giant(rb(tighten(edge(load('06_1')), [.30]), 1.0, -1, False), .22, -11.5, .20, 1.0); F['07'] = mom(rb(edge(load('07_1')), 1.06, 0, True), .06, -11); F['09'] = mom(edge(load('09_1')), .05, -12.5)
    F['10'] = low('10_1', -5, [.04] * 3, 1.12, -13.5); F['11'] = boy(rb(edge(load('11_1')), 1.05, 0, True), .05, -13); F['12'] = giant(rb(edge(load('12_2')), .80, -7, False), .36, -9.0, .36, 2.0); F['13'] = giant(rb(edge(load('13_1')), .92, -9, False), .22, -11, .25, 1.0)
    F['14'] = giant(rb(edge(load('14_2')), 1.18, -8, False), .34, -9.5, .45, 1.6); x = edge(load('15_2')); F['15'] = x; F['16'] = giant(rb(edge(load('16_1')), 1.15, -6, False), .20, -11.5, .20, 1.0); F['17'] = mom(edge(load('17_1')), .08, -11.5)
    w = VX.words(wm, F['15'].astype(np.float32), SR); print('15 words', w); e_ = next((q[1] for q in w if q[0].lower().startswith("that")), .9); F['15'] = mom(fade(x[:int(e_ * SR)], .004, .06), .07, -10.5)
    for k in F:
        y = F[k]; y = y / max(1, np.abs(y).max() / .97); m = y.mean(1); h = 240; n = len(m) // h; e = 20 * np.log10(np.sqrt((m[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9); on = np.where(e > e.max() - 30)[0]; spoken = (on[-1] + 1) * h / SR; sf.write(f'{V}/final_{k}.wav', y.astype(np.float32), SR, subtype='PCM_24')
        W = VX.words(wm, m.astype(np.float32), SR); T = TEXT[k].split(); heard = ' '.join(q[0] for q in W); J[k] = dict(len=round(spoken, 3), heard=heard, words=align(T, W, m, spoken)); print(k, f'{spoken:.2f}s', repr(heard)[:60], [round(float(q['start']), 2) for q in J[k]['words']])
    json.dump(dict(sr=SR, lines=J), open(B + '/voices.json', 'w'), indent=0)
if __name__ == '__main__': main({})
