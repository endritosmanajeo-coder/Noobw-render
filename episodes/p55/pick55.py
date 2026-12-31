# pick54.py : the chosen takes of ONE IS MISSING -> v/final_XX.wav + build/voices.json; the numbers 10..1 are cut out one by one
import sys, os, json, warnings; warnings.filterwarnings('ignore'); sys.dont_write_bytecode = True; sys.path[:0] = ['/home/claude/p55', '/home/claude/p32']
_s = open('/home/claude/p32/pick.py').read(); _a = _s[:_s.index('def main():')].replace("P = '/home/claude/p32'", "P = '/home/claude/p55'").replace("PICK = json.load(open(P + '/pick.json'))", "PICK = {}"); exec(compile(_a, 'pickhead', 'exec')); _b = _s[_s.index('NUM = {'):_s.index("if __name__ == '__main__'")]; exec(compile(_b, 'picktail', 'exec'))
TEXT = {'01': 'NINE HUNDRED NINETY NINE', '02': 'ONE IS MISSING', '03': 'ONE THOUSAND', '04': "PLEASE DON'T BE MY FOOT PLEASE DON'T BE MY FOOT", '05': "IT'S MY FOOT", '06': 'YOU HAVE TWO HUNDRED AND SIX', '07': 'WE ONLY NEED ONE', '08': 'UM CAN IT BE A SMALL ONE', '09': 'NO', '10': 'WHAT IS THAT NOISE', '11': 'HIDE', '12a': 'HOW MANY TIMES DID I TELL YOU', '12b': 'NO EATING IN BED', '13': 'NINETY EIGHT', '14': 'JUST ASK HER', '15': 'YOU ASK HER', '16': 'NOPE', '17': 'OOH PRETTY', '18': 'GOOD NIGHT SWEETIE'}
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
def dry(x, k=.30, seed=3):
    """bones click under every syllable: tiny dry ticks where the voice is loud"""
    n = len(x); r = np.random.default_rng(seed); e = np.convolve(np.abs(x), np.ones(480) / 480, 'same'); e /= e.max() + 1e-9; y = np.zeros(n + 4800); t = 0
    while t < n:
        t += int(SR * r.uniform(.022, .060))
        if t >= n: break
        if e[t] > .16: m = 700; q = np.arange(m) / SR; f = r.uniform(1500, 4200); y[t:t + m] += np.sin(2 * np.pi * f * q) * np.exp(-q / .0022) * e[t] * r.uniform(.4, 1)
    return x + k * np.abs(x).max() * y[:n]
def whisp(x, k=.5):
    """the same words as breath: noise that follows the voice in eight bands"""
    r = np.random.default_rng(5).normal(0, 1, len(x)); o = np.zeros(len(x)); B_ = np.geomspace(260, 9000, 11)
    for lo, hi in zip(B_[:-1], B_[1:]): q = ss.butter(2, (lo / (SR / 2), hi / (SR / 2)), 'band', output='sos'); e = np.convolve(np.abs(ss.sosfilt(q, x)), np.ones(360) / 360, 'same'); o += ss.sosfilt(q, r) * e
    return x * (1 - .45 * k) + o * k * (np.sqrt((x ** 2).mean()) / (np.sqrt((o ** 2).mean()) + 1e-9)) * 1.1
def left(x, st=-3, tp=1.0, w=(.24,), lv=-10.5, wet=.16):
    """LEFT: deep, dry, slow"""
    y = rb(tighten(edge(x), list(w)), tp, st, False); lo = rb(tighten(edge(x), list(w)), tp, st - 12, False); n = min(len(y), len(lo)); y = y[:n] + .38 * ss.sosfilt(ss.butter(2, 300 / (SR / 2), output='sos'), lo[:n]); y = whisp(dry(y, .16, 3), .42); return air(level(comp(eq(y, 45, ((110, 4.0, .8), (2300, 5.0, .8), (5200, 3.0, .8))), 3.4, -18), lv), wet, 1.1)
def right(x, st=3, tp=1.0, w=(.16,), lv=-10.5, wet=.14):
    """RIGHT: thin and high"""
    y = rb(tighten(edge(x), list(w)), tp, st, False); y = whisp(dry(y, .12, 8), .46); return air(level(comp(eq(y, 190, ((1700, 3.5, .8), (4200, 4.0, .8))), 3.4, -18), lv), wet, .9)
def left2(x, st=-3, tp=1.0, wk=.10, wet=.08, e=36):
    """LEFT without the breath: one short word must stay clear"""
    z = edge(x, -e); y = rb(z, tp, st, False); lo = rb(z, tp, st - 12, False); n = min(len(y), len(lo)); y = y[:n] + .30 * ss.sosfilt(ss.butter(2, 300 / (SR / 2), output='sos'), lo[:n]); y = whisp(y, wk) if wk else y; return air(level(comp(eq(y, 45, ((110, 3.0, .8), (1000, 3.0, .8), (2300, 5.0, .8))), 3.0, -18), -10.5), wet, .7)
def right2(x, st=2, tp=1.0, wk=.10, wet=.08, e=36): y = rb(edge(x, -e), tp, st, False); y = whisp(y, wk) if wk else y; return air(level(comp(eq(y, 170, ((900, 2.5, .8), (1900, 3.5, .8))), 3.0, -18), -10.5), wet, .6)
def main(C):
    from faster_whisper import WhisperModel; wm = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2); J = {}; F = {}; ld = load
    F['01'] = left(ld('01_1'), -2, 1.42, (.20,)); F['02'] = right(ld('02_1'), 1, 1.40, (.18, .16)); F['03'] = left(ld('03_1'), -1, 1.48, (.18,), -10); F['04'] = boy(rb(tighten(edge(ld('04_1')), [.04] * 9), 1.34, 0, True), .05, -12.5); F['05'] = boy(rb(edge(ld('05_1')), .98, -1, True), .05, -12)
    F['06'] = left(ld('06_2'), -2, 1.54, (.08, .05)); F['07'] = right(ld('07_2'), 2, 1.32, (.05, .05, .18)); F['08'] = boy(rb(tighten(edge(ld('08_2')), [.24, .05]), 1.10, 0, True), .05, -12.5); F['09'] = mix((left2(ld('09_1'), -3, 1.35, 0, .12, 26), .85), (right2(ld('09_2'), 2, 1.35, .06, .12, 26), .7)); F['10'] = far(rb(edge(ld('10_2')), 1.05, -1, True), .18, -10.5); F['11'] = right(ld('11_1'), 2, .92, (.1,), -8.5, .10)
    x = edge(ld('12_1')); w = VX.words(wm, x.astype(np.float32), SR); print('12', w); you = next(q for q in w if q[0].lower().startswith('you')); no = next(q for q in w if q[1] > you[1] and q[0].lower().startswith('no')); h = int(.01 * SR); e = np.array([float((x[i:i + h] ** 2).mean()) for i in range(0, len(x) - h, h)]); i0, i1 = int(you[2] * 100) - 5, int(no[1] * 100) + 5; cut = i0 + int(np.argmin(np.convolve(e, np.ones(5) / 5, 'same')[i0:max(i0 + 3, i1)])); a, b = x[:cut * h], x[cut * h:]
    F['12a'] = mom(rb(tighten(edge(fade(a, .004, .03)), [.05] * 6), 1.20, -1, True), .05, -11.5); F['12b'] = mom(rb(tighten(edge(fade(b, .012, .03), -30), [.05] * 5), 1.04, -1, True), .08, -9.0); x = edge(ld('13_2')); w = VX.words(wm, x.astype(np.float32), SR); print('13', w); h13 = pauses(x, -30, .12); print('pauses', [(round(a / SR, 2), round(b / SR, 2)) for a, b in h13]); k = max(h13, key=lambda q: q[1] - q[0]); F['13'] = left(fade(x[int(k[1] - .03 * SR):], .012, .03), -2, 1.45, (.14,)); F['14'] = boy(rb(edge(ld('14_1')), .98, 0, True), .05, -12.5); F['15'] = right(ld('15_2'), 1, 1.0, (.05,), -10); F['16'] = boy(rb(edge(ld('16_2')), .92, -3, True), .05, -12.5); F['17'] = mom(rb(tighten(edge(ld('17_1')), [.14]), 1.12, -1, True), .05, -12.5); F['18'] = mom(rb(edge(ld('18_1')), .96, 0, True), .07, -12)
    for k in F:
        y = F[k]; y = y / max(1, np.abs(y).max() / .97); m = y.mean(1); h = 240; n = len(m) // h; e = 20 * np.log10(np.sqrt((m[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9); on = np.where(e > e.max() - 30)[0]; spoken = (on[-1] + 1) * h / SR; sf.write(f'{V}/final_{k}.wav', y.astype(np.float32), SR, subtype='PCM_24')
        W = VX.words(wm, m.astype(np.float32), SR); T = TEXT[k].split(); heard = ' '.join(q[0] for q in W); J[k] = dict(len=round(spoken, 3), heard=heard, words=align(T, W, m, spoken)); print(k, f'{spoken:.2f}s', repr(heard)[:60], [round(float(q['start']), 2) for q in J[k]['words']])
    json.dump(dict(sr=SR, lines=J), open(B + '/voices.json', 'w'), indent=0)
if __name__ == '__main__': main({})
