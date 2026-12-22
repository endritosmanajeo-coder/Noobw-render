# pick.py (p33): the chosen takes -> v/final_NN.wav (48 kHz stereo) + build/voices.json (length and the time of every word)
import sys, os, json, warnings; warnings.filterwarnings('ignore'); sys.dont_write_bytecode = True; sys.path.insert(0, '/home/claude/p33')
_s = open('/home/claude/p32/pick.py').read(); _a = _s[:_s.index('def main():')].replace("P = '/home/claude/p32'", "P = '/home/claude/p33'").replace("PICK = json.load(open(P + '/pick.json'))", "PICK = {}"); exec(compile(_a, 'pickhead', 'exec')); _b = _s[_s.index('NUM = {'):_s.index("if __name__ == '__main__'")]; exec(compile(_b, 'picktail', 'exec'))
TEXT = {'01': "HO! HO! HO! MERRY CHRIST-", '02': "THIS... IS NOT A CHIMNEY.", '03': "AAAAAAH!", '04': "THAT'S ITS NOSE!", '05': "HO HO HOOOO!", '06': "MERRY... CHRISTMAS.", '07': "NEXT HOUSE!", '09': "NOW... BLOW.", '10': "WHAT DO WE SAY?", '11': "THANK YOU... MOM.", '12': "MOM?!", '13': "BLESS YOU."}
def santa(x, wet=.06, lv=-13): return air(level(comp(eq(x, 70, ((160, 2.0, .8), (2700, 3.0, .8), (6000, 1.5, .7))), 2.6, -16), lv), wet, .40)
def house(x, wet=.20, lv=-12): return air(level(comp(eq(x, 42, ((110, 3.0, .8), (420, -1.5, 1), (2400, 5.0, .8))), 3.0, -18), lv), wet, 1.1)
def fade(x, a, b): y = x.copy(); k = int(a * SR); y[:k] *= np.linspace(0, 1, k); k = int(b * SR); y[-k:] *= np.linspace(1, 0, k) ** 1.3; return y
def main():
    from faster_whisper import WhisperModel; wm = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2); J = {}; fin = {}
    fin['01'] = santa(rb(fade(cut(load('01_5'), .17, 2.03), .004, .03), 1.0, -4.0, False), .08, -11); fin['02'] = santa(rb(tighten(edge(load('02_1')), [.24, .06, .06]), 1.18)); fin['03'] = air(level(comp(eq(fade(cut(load('03_1'), .30, 1.62), .02, .10), 120, ((2600, 3, .8),)), 3, -18), -11), .22, .9)
    fin['04'] = far(edge(load('04_2')), .08, -11); fin['05'] = far(fade(rb(edge(load('05_2')), .92, -5.0), .004, .35), .20, -12); fin['06'] = santa(tighten(edge(load('06_2')), .30)); fin['07'] = santa(edge(load('07_1')), .08, -12)
    fin['09'] = mom(tighten(edge(load('09_2')), .20), .06, -13); fin['10'] = mom(edge(load('10_1')), .06, -13); fin['11'] = house(rb(tighten(edge(load('11_4')), .26), 1.04, -3.0, False)); fin['12'] = boy(edge(load('12_1')), .06, -11, 3.5); fin['13'] = mom(edge(load('13_2')), .08, -14)
    for k in sorted(fin):
        y = fin[k]; y = y / max(1, np.abs(y).max() / .97); m = y.mean(1); h = 240; n = len(m) // h; e = 20 * np.log10(np.sqrt((m[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9); on = np.where(e > e.max() - 30)[0]; spoken = (on[-1] + 1) * h / SR; sf.write(f'{V}/final_{k}.wav', y.astype(np.float32), SR, subtype='PCM_24')
        W = VX.words(wm, m.astype(np.float32), SR); T = TEXT[k].split(); heard = ' '.join(q[0] for q in W); J[k] = dict(len=round(spoken, 3), heard=heard, words=align(T, W, m, spoken)); f = VX.measure(m, SR); print(k, f'{spoken:.2f}s', repr(heard), [(q['word'], q['start']) for q in J[k]['words']], 'f0', f['f0_med'], f['f0_p90'])
    json.dump(dict(sr=SR, lines=J), open(B + '/voices.json', 'w'), indent=0)
if __name__ == '__main__': main()
