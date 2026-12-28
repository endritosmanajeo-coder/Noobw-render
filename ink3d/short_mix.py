# short_mix.py - the sound of the Short: voice, music and effects of the film, moved to the times of the Short, with an ending of its own
import sys, os, json, numpy as np, soundfile as sf
sys.argv = ['x']; os.chdir('/home/claude/p48'); q_ = open('ffx.py').read(); exec(compile(q_[:q_.index('# ================= 1. the roof')], 'ffx', 'exec'))
SHT = json.load(open('shots.json')); TB = 59 / 24.; OFF = SHT[58][0] - TB; A_ = SHT[2][0] + 5 / 24.; A3 = SHT[3][0]; T3 = 40 / 24.; A0, GAP, SP = .04, .17, 6.3725; K, D = 17 / 24., T3 + .42; LEN = 655 / 24.; N = int(round(LEN * SR)); TE = float(open('te.txt').read()); OUTT = 205.54 - OFF
def ramp(n, a, z): x = np.ones(n); a = int(a * SR); z = int(z * SR); a and x.__setitem__(slice(0, a), np.linspace(0, 1, a)); z and x.__setitem__(slice(n - z, n), np.linspace(1, 0, z) ** 1.5); return x[:, None]
def cut_(D, x, t, a=.005, z=.02): i = int(round(t * SR)); x = x * ramp(len(x), a, z); j = max(0, -i); i = max(0, i); n = min(len(x) - j, len(D) - i); D[i:i + n] += x[j:j + n]
rd = lambda f, a, z: (lambda y: y if y.ndim > 1 else y[:, None])(sf.read(f, start=int(round(a * SR)), stop=int(round(z * SR)), dtype='float64')[0])
# ---------- voice
V = np.zeros((N + SR * 2, 1)); cut_(V, rd('voice.wav', 5.62, SP), 5.62 - 5.68 + A0, .01, .012); cut_(V, rd('voice.wav', SP, 7.44), SP - 5.68 + A0 + GAP, .006, .06); cut_(V, rd('voice.wav', 182.0, 205.4), 182.0 - OFF, .02, .05)
# ---------- effects
b = np.zeros((N + SR * 4, 2)); cut_(b, rd('fx.wav', A_, A_ + T3 + .03), 0, .004, .03); cut_(b, rd('fx.wav', A3, A3 + TB - T3 + .5), T3, .03, .5); cut_(b, rd('fx.wav', SHT[58][0], 205.6), TB, .03, .4); shim(OUTT - .3, LEN - .2, -28, 15, 21); PU_(TE + .03, pop(520), -15, -.1); PU_(TE + .19, pop(640), -16, .1); PU_(TE + .40, pop(800), -14); W_(TE + .02, .3, 700, 2600, -21, 0, 77, .4); X = b
# ---------- music
import importlib.util as iu; sp_ = iu.spec_from_file_location('score', '/home/claude/p48/score.py'); SC = iu.module_from_spec(sp_); sp_.loader.exec_module(SC)
def m14s(c): SC.m14(c); SC.lull(c, 205.12, .45, (1,), ('harp', 'glock'), .46, 'harp'); c.n('vln_sus', 205.1, 81, 2.0, .22, att=.7)
M = np.zeros((N + SR * 4, 2)); g_ = lambda nm: (lambda f: (np.load('cues/' + f).astype(np.float64), float(open('cues/' + f[:-4] + '.t').read())))([f for f in os.listdir('cues') if f.startswith(nm + '_') and f.endswith('.npy')][0])
def m01s(c):                                                                                  # the fight, only as long as we need it
    q = (D - K) / 14; SC.wars(c, .02, 7, .0975, .55, 1.); [c.sp('vc_sus', .02 + i * .04875, 38 + (0, 0, 12, 0, 0, 7, 0, 12)[i % 8], .6 + .025 * i) for i in range(14)]; c.n('tbn_sus', .02, (38, 45), .6, .7, att=.05); c.swell(K, .68, -7); SC.tutti(c, K, 38, .5, 1., 3); SC.motor(c, K + .02, D, 38, .85, 1., q); [c.war(K + q * k, .95 if k % 4 == 0 else .62, k, (-.4, .4)[k % 2]) for k in (3, 6, 8, 10, 11, 12, 13)]; SC.theme(c, 50, [K + q * k for k in (2, 4, 6, 9, 11)], D - .04, .95); SC.tutti(c, D, 34, .9, 1., 4); c.n('vln_trem', D + .1, (82, 86, 89), .5, .5, att=.2)
c = SC.Cue(0, TB, 1, .9); m01s(c); y, a0 = c.done(-16.5, stops=[(K - .05, K - .01, .03)], drums=3, verb=.3, secs=2.2); cut_(M, y, a0, 0, .3)
y, a0 = g_('m12'); i = int((SHT[58][0] - a0) * SR); cut_(M, y[i:], TB, .05, .02)
y, a0 = g_('m13'); cut_(M, y, a0 - OFF, .002, .02)
c = Cue_ = SC.Cue(196.6, 207.0, 14, 1.2); m14s(c); y, a0 = c.done(-20.5, verb=.36, drums=3, secs=2.2); cut_(M, y, a0 - OFF, .002, .4)
e = int(.35 * SR); M = M[:N]; X = X[:N]; V = V[:N, 0]; M[-e:] *= np.linspace(1, 0, e)[:, None]
sf.write('sv.wav', V, SR); sf.write('sm.wav', M, SR); sf.write('sx.wav', X, SR); print('levels', [round(float(np.abs(q).max()), 2) for q in (V, M, X)])
s = open('mixdown.py').read().replace("\nmain_()\n", "\n").replace("V, _ = sf.read('voice.wav', dtype='float32'); M, _ = sf.read('music.wav', dtype='float32'); X, _ = sf.read('fx.wav', dtype='float32');", "V, M, X = [np.asarray(q, np.float32) for q in VMX];").replace("'stems.npy'", "'short_stems.npy'").replace("'mix.wav'", "'short.wav'").replace("e = int(.6 * SR)", "e = int(.08 * SR)")
s = s.replace("gx = under(X, -29., .01, .25, 12);", "gx = under(X, -29., .01, .25, 12); tt = np.arange(m_) / 1000.; free = np.interp(tt, (KT - .05, KT - .02, KT + .13, KT + .20), (0, 1, 1, 0)); gx = gx * (1 - free); gm = gm * (1 - .8 * free);"); assert 'free' in s      # the kick lands between two words, so nothing holds it back
assert 'VMX' in s; VMX = (V, M, X); g = dict(KT=K, VMX=VMX, __name__='mixs'); exec(compile(s, 'mixs', 'exec'), g); g['main_']()
