# pick54.py : the chosen takes of WHICH ONE IS YOUR MOM -> v/final_XX.wav + build/voices.json; the numbers 10..1 are cut out one by one
import sys, os, json, warnings; warnings.filterwarnings('ignore'); sys.dont_write_bytecode = True; sys.path[:0] = ['/home/claude/p58', '/home/claude/p32']
_s = open('/home/claude/p32/pick.py').read(); _a = _s[:_s.index('def main():')].replace("P = '/home/claude/p32'", "P = '/home/claude/p58'").replace("PICK = json.load(open(P + '/pick.json'))", "PICK = {}"); exec(compile(_a, 'pickhead', 'exec')); _b = _s[_s.index('NUM = {'):_s.index("if __name__ == '__main__'")]; exec(compile(_b, 'picktail', 'exec'))
TEXT = {'01': 'THEY SAY IT SLEEPS RIGHT ABOVE US', '02': 'IT HAS ONLY TWO EYES', '03': 'ONLY TWO', '04': 'AND AT NIGHT IT CLOSES THEM', '05': 'IT CAN CLOSE THEM', '06': 'ITS BONES ARE ON THE INSIDE', '07': 'INSIDE', '08': "EWW THAT'S DISGUSTING", '09': 'WHAT HAPPENS IF YOU WAKE IT UP', '10': 'IT CALLS ITS MOM', '11': "I DON'T LIKE THIS STORY", '12': 'UM GUYS I HAVE SCHOOL TOMORROW', '13': 'AAAH', '14': 'WHO IS STILL AWAKE', '15': 'SCOOT OVER SCOOT OVER', '16': 'GOOD NIGHT BOYS', '17': 'THEY SAY SHE HAS EYES IN THE BACK OF HER HEAD', '18': 'I SAW THAT'}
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
def cut(x, a, b=None): return fade(x[int(a * SR):None if b is None else int(b * SR)], .006, .03)
def twin(x, st=0.0, lv=-12.5):
    """two throats, one voice: left and right, a hair apart"""
    a, b = rb(x, 1.0, st - .22, True), rb(x, 1.0, st + .22, True); n = min(len(a), len(b)) + 700; L_, R_ = np.zeros(n), np.zeros(n); L_[:len(a)] = a; R_[240:240 + len(b)] = b[:n - 240]; m, d = (L_ + R_) / 2, (L_ - R_) / 2; y = mom(m, .08, lv); q = np.zeros_like(y); k = min(len(y), n); g = np.sqrt((y ** 2).mean()) / (np.sqrt((m ** 2).mean()) + 1e-9); q[:k, 0] = d[:k] * g; q[:k, 1] = -d[:k] * g; return y + .9 * q
def wet(x, seed=4, k=.22):
    """sticky mouth: little clicks and bubbles where the voice begins and ends"""
    r = np.random.default_rng(seed); e = np.convolve(np.abs(x), np.ones(960) / 960, 'same'); e /= e.max() + 1e-9; y = np.zeros(len(x) + 6000); on = np.where(np.diff((e > .12).astype(int)) != 0)[0]
    for c in on:
        for _ in range(r.integers(2, 5)):
            p = int(max(0, c + r.normal(0, 1700))); f0, f1 = r.uniform(350, 900), r.uniform(1100, 2600); n = int(r.uniform(.012, .035) * SR); q = np.arange(n) / n; y[p:p + n] += (np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * q ** 1.6) / SR) * np.sin(np.pi * q) ** .6 * r.uniform(.3, 1))[:max(0, len(y) - p)]
    return x + k * np.abs(x).max() * y[:len(x)]
def flesh(x, st=-9, tp=1.0, w=(.3,), lv=-10.0, wt=.24, secs=1.4, br=.34):
    """a mother as big as a house: deep, close, wet, breath over it"""
    z = tighten(edge(x), list(w)); y = rb(z, tp, st, False); lo = rb(z, tp, st - 12, False); hi = rb(z, tp, st + 5, False); n = min(len(y), len(lo), len(hi)); y = y[:n] + .42 * ss.sosfilt(ss.butter(2, 260 / (SR / 2), output='sos'), lo[:n]) + .22 * hi[:n]; y = whisp(wet(y), br); return air(level(comp(eq(y, 42, ((105, 4.0, .8), (1900, 4.0, .8), (3600, 4.0, .8))), 3.2, -18), lv), wt, secs, slap=.18)
def hush(x, k=.45, lv=-13.0, wt=.05):
    """the boy, whispering close to the ear"""
    y = whisp(x, k); return boy(y, wt, lv)
def lidless(x, st=-1.5, tp=.96, w=(.3, .3), br=.34, lv=-11.0, wt=.07):
    """an old, tender voice right at the ear: dry mouth, breath, a second throat an octave below, very quiet"""
    z = tighten(edge(x), list(w)); y = rb(z, tp, st, True); lo = rb(z, tp, st - 12, False); n = min(len(y), len(lo)); y = y[:n] + .30 * ss.sosfilt(ss.butter(2, 240 / (SR / 2), output='sos'), lo[:n]); y = whisp(wet(y, 6, .16), br); return air(level(comp(eq(y, 60, ((160, 3.0, .8), (2600, 3.5, .8), (5200, 3.0, .8))), 3.4, -18), lv), wt, .5)
def two():
    """clear 'It only moves' of the second take, slow 'when you blink' of the first"""
    a = rb(edge(load('02_2')), 1.0, .6, True)[:int(.80 * SR)].copy(); f = int(.05 * SR); a[-f:] *= np.linspace(1, 0, f); b = rb(edge(load('02_1')), 1.12, 1.0, True); i = int(.965 * SR); b = b[i:].copy(); b[:f] *= np.linspace(0, 1, f); a = a * (np.sqrt((b ** 2).mean()) / np.sqrt((a ** 2).mean())) * 1.05; return hush(np.concatenate([a, np.zeros(i - len(a)), b]))
def cave(x, k=.30):
    """the small face speaks inside a big wet mouth: two very short echoes and a hollow tone"""
    y = x.copy(); n = len(x)
    for d, g in ((.0031, .62), (.0053, -.48), (.0094, .36), (.0170, .22)): i = int(d * SR); y[i:] += k * g * x[:n - i]
    return y + k * .55 * ss.sosfilt(ss.butter(2, (420 / (SR / 2), 900 / (SR / 2)), 'band', output='sos'), x)
def teller(x, st=0.0, tp=1.0, w=(.35,), br=.20, lv=-10.5, wt=.10):
    z = tighten(edge(x), list(w)); y = rb(z, tp, st, True); lo = rb(z, tp, st - 12, False); n = min(len(y), len(lo)); y = y[:n] + .34 * ss.sosfilt(ss.butter(2, 230 / (SR / 2), output='sos'), lo[:n]); y = cave(whisp(wet(y, 7, .14), br)); return air(level(comp(eq(y, 52, ((110, 3.0, .8), (2500, 4.5, .8), (5200, 3.0, .8))), 3.4, -18), lv), wt, .7)
def off(x, t): return np.concatenate([np.zeros(int(t * SR)), x])
def mono(*q): n = max(len(a) for a, g in q); z = np.zeros(n); [z.__setitem__(slice(0, len(a)), z[:len(a)] + a * g) for a, g in q]; return z
def main(C):
    from faster_whisper import WhisperModel; wm = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2); J = {}; F = {}; ld = load
    F['01'] = teller(ld('01_1'), 0, 1.10, (.40, .08, .08)); F['02'] = teller(ld('02_1'), -4, 1.20, (.08, .34, .20)); F['04'] = teller(ld('04_1'), -6, 1.10, (.36, .08)); F['06'] = teller(ld('06_2'), -.5, 1.18, (.08, .36)); F['10'] = teller(ld('10_1'), -1, .98, (.14, .60))
    c = lambda n, st: level(edge(rb(edge(ld(n)), 1.0, st, False)), -12); F['03'] = air(mono((level(edge(ld('03_2')), -11), 1.0), (off(c('03_1', 0), .36), .55), (off(c('03_3', -5), .37), .45), (off(c('03_1', -7), .39), .35), (off(c('03_4', 3), .38), .35))[:int(1.25 * SR)], .14, .7)
    F['05'] = lidless(ld('05_1'), -1.5, .98, (.3, .3), br=.16, lv=-10.5); F['07'] = left2(ld('07_1'), -2, 1.05, .06, .10, 30); F['08'] = right2(ld('08_2'), 1, 1.28, .06, .10, 30); F['09'] = TM_(rb(tighten(edge(ld('09_2')), [.22, .10, .05, .05]), 1.02, -12, False), .10, -11.0); F['11'] = flesh(ld('11_1'), -10, 1.02, (.1, .1), -10.0, .14, .8, .12)
    F['12'] = boy(rb(tighten(edge(ld('12_1')), [.16, .42, .05, .05]), 1.04, 0, True), .06, -12.0)
    S = lambda n, st, tp=1.0: level(rb(edge(ld(n)), tp, st, False), -11); F['13'] = air(fade(mono((S('13_2', 0), .9), (off(S('13_4', 3, 1.25), .02), .6), (S('13_1', -7, 1.55), .8), (off(S('13_3', -9, .62), .0), .9), (off(S('13_2', -12, .8), .05), .6))[:int(1.55 * SR)], .004, .18), .16, .9)
    F['14'] = far(rb(edge(ld('14_1')), 1.0, -1.5, True), .22, -9.5); F['15'] = boy(rb(tighten(edge(ld('15_2')), [.06, .08, .05]), 1.22, -1, True), .05, -12.0); F['16'] = far(rb(edge(ld('16_1')), .94, 0, True), .14, -12.0); F['17'] = hush(rb(tighten(edge(ld('17_1')), [.34, .16, .16, .08]), 1.16, -1, True), .16, -11.5, .07)
    a_ = mom(rb(edge(ld('18_2')), .90, 0, True), .08, -12.0); b_ = lidless(ld('18_3'), -3.0, .80, (.2, .2), br=.25, lv=-13.0); F['18'] = mix((a_, .9), (b_, .55))
    for k in F:
        y = F[k]; y = y / max(1, np.abs(y).max() / .97); m = y.mean(1); h = 240; n = len(m) // h; e = 20 * np.log10(np.sqrt((m[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9); on = np.where(e > e.max() - 30)[0]; spoken = (on[-1] + 1) * h / SR; sf.write(f'{V}/final_{k}.wav', y.astype(np.float32), SR, subtype='PCM_24')
        W = VX.words(wm, m.astype(np.float32), SR); T = TEXT[k].split(); heard = ' '.join(q[0] for q in W); J[k] = dict(len=round(spoken, 3), heard=heard, words=align(T, W, m, spoken)); print(k, f'{spoken:.2f}s', repr(heard)[:60], [round(float(q['start']), 2) for q in J[k]['words']])
    json.dump(dict(sr=SR, lines=J), open(B + '/voices.json', 'w'), indent=0)
if __name__ == '__main__': main({})
