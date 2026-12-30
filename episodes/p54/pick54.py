# pick54.py : the chosen takes of IN EVERY PHOTO -> v/final_XX.wav + build/voices.json; the numbers 10..1 are cut out one by one
import sys, os, json, warnings; warnings.filterwarnings('ignore'); sys.dont_write_bytecode = True; sys.path[:0] = ['/home/claude/p54', '/home/claude/p32']
_s = open('/home/claude/p32/pick.py').read(); _a = _s[:_s.index('def main():')].replace("P = '/home/claude/p32'", "P = '/home/claude/p54'").replace("PICK = json.load(open(P + '/pick.json'))", "PICK = {}"); exec(compile(_a, 'pickhead', 'exec')); _b = _s[_s.index('NUM = {'):_s.index("if __name__ == '__main__'")]; exec(compile(_b, 'picktail', 'exec'))
TEXT = {'01': 'WHY IS HE IN MY BABY PHOTO?', '02': "HE'S HERE.", '03': 'AND HERE.', '04': 'AND HERE?!', '05': "THAT'S... TONIGHT.", '06': 'HI.', '07': 'AAAAAH!', '08': 'AAAAAH!', '09': "IT'S NOT WHAT IT LOOKS LIKE!", '10': "HE'S WALKING! HE'S WALKING!", '11': "I'M DOING IT! ALL BY MYSELF!", '12': 'YES... YOU... ARE...', '13': 'NOT THIS ONE.', '14': 'IT WAS YOU. THE WHOLE TIME.', '15': 'WHY?', '16': 'YOU WAVED AT ME.', '17': 'ME?', '18': "THIS TIME, YOU'RE IN FRONT.", '19': 'CHEEEEESE!', '20': 'WAIT. WHY IS SHE IN THE PHOTO?!', '21': 'HI, SWEETIE!', '22': 'HEE HEE HEE!', '23': 'GIVE US THE BOY...'}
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
    loud = lambda y, sec: (lambda e, h: int(np.argmax(np.convolve(e, np.ones(max(1, int(sec * SR / h))), 'valid')) * h))(np.array([float((y[i:i + 480] ** 2).mean()) for i in range(0, len(y) - 480, 480)]), 480)
    F['01'] = boy(rb(tighten(edge(load('01_1')), [.05] * 5), 1.06, 1, True), .05, -11.5); q = bits('02_2', 3); F['02'], F['03'], F['04'] = [boy(rb(x, 1.06, -2, True), .05, l) for x, l in zip(q, (-12.5, -12, -11))]; F['05'] = boy(rb(tighten(edge(load('05_1')), [.32]), 1.0, -1, True), .07, -12.5)
    F['06'] = TM_(rb(edge(load('06_1')), .95, -7, False), .06, -13); x = edge(load('07_1')); F['07'] = boy(fade(rb(x, 1.15, -1, True)[:int(1.05 * SR)], .004, .10), .12, -13); x = load('08_1'); i = loud(x, 1.0); F['08'] = TM_(fade(rb(x[i:i + int(1.1 * SR)], 1.1, -5, False), .02, .12), .14, -13); F['09'] = low('09_1', -6, [.05] * 5, 1.02, -12)
    F['10'] = mom(rb(tighten(edge(load('10_1')), [.05, .22, .05]), 1.05, -1, True), .07, -11.5); F['11'] = air(level(comp(eq(rb(tighten(edge(load('11_2')), [.05, .05, .20, .05, .05]), 1.10, 2, False), 150, ((3200, 3.0, .8),)), 3.0, -18), -12), .05, .3); F['12'] = low('12_1', -6, [.14, .14], 1.62, -12.5)
    F['13'] = giant(rb(tighten(edge(load('13_1')), [.12, .12]), .86, -8, False), .20, -9.5, .40, 1.2); F['14'] = boy(rb(tighten(edge(load('14_1')), [.06, .06, .55, .06, .06]), .97, -2, True), .06, -12.5); F['15'] = boy(rb(edge(load('15_2')), .90, -3, True), .06, -13.5); F['16'] = TM_(rb(tighten(edge(load('16_3')), [.07, .30, .30]), .96, -5, False), .08, -11.5); F['17'] = TM_(rb(edge(load('17_1')), .9, -2, False), .10, -12)
    x = load('18_2'); w = VX.words(wm, x.astype(np.float32), SR); print('18', w); a_ = next((q[1] for q in w if q[0].lower().startswith('this')), .16); F['18'] = boy(rb(tighten(fade(edge(x[int(max(0, a_ - .02) * SR):]), .012, .02), [.05, .22, .05, .05]), 1.02, 0, True), .06, -12); x = edge(load('19_1')); F['19'] = TM_(fade(rb(x, 1.15, -6, False)[:int(1.25 * SR)], .004, .15), .08, -12)
    x = edge(load('20_1')); w = VX.words(wm, x.astype(np.float32), SR); print('20', w); a_ = next(q[1] for q in w if q[0].lower().startswith('why')); b_ = w[0][2]; F['20'] = boy(np.concatenate([fade(x[:int(min(b_ + .05, .75) * SR)], .004, .05), np.zeros(int(.16 * SR)), rb(fade(x[int((a_ - .03) * SR):], .012, .02), 1.18, 0, True)]), .05, -11.5); F['21'] = giant(rb(edge(load('21_1')), 1.18, -4, False), .16, -9.5, .30, .9); x = edge(load('22_2')); F['22'] = air(level(rb(x[:int(1.2 * SR)], 1.05, 4, False), -15), .06, .3); x = rb(edge(load('23_1')), 1.35, -5, False); y1 = rb(edge(load('23_1')), 1.40, 3, False); n = max(len(x), len(y1)); z = np.zeros(n + int(.05 * SR)); z[:len(x)] += x; z[int(.04 * SR):int(.04 * SR) + len(y1)] += .6 * y1; F['23'] = air(level(eq(z, 180, ((3800, 5.0, .8),)), -13.5), .45, 1.8)
    for k in F:
        y = F[k]; y = y / max(1, np.abs(y).max() / .97); m = y.mean(1); h = 240; n = len(m) // h; e = 20 * np.log10(np.sqrt((m[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9); on = np.where(e > e.max() - 30)[0]; spoken = (on[-1] + 1) * h / SR; sf.write(f'{V}/final_{k}.wav', y.astype(np.float32), SR, subtype='PCM_24')
        W = VX.words(wm, m.astype(np.float32), SR); T = TEXT[k].split(); heard = ' '.join(q[0] for q in W); J[k] = dict(len=round(spoken, 3), heard=heard, words=align(T, W, m, spoken)); print(k, f'{spoken:.2f}s', repr(heard)[:60], [round(float(q['start']), 2) for q in J[k]['words']])
    json.dump(dict(sr=SR, lines=J), open(B + '/voices.json', 'w'), indent=0)
if __name__ == '__main__': main({})
