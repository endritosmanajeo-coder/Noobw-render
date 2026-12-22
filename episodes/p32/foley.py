# BE HOME BEFORE 8 (p32) - the sound effects. Finished p29/p30 sounds are reused; only what is new in this story is made here.
# Real recordings are CC0 clips (build/real, build/credits.txt).      python3 foley.py -> build/fx/*.wav + index.json
import sys, os, json
sys.dont_write_bytecode = True
sys.path.insert(0, '/home/claude/p32')
import foley29 as F
from foley29 import *
P = '/home/claude/p32'; OUT = P + '/build/fx'; F29 = '/home/claude/p29/build/fx/'; F30 = '/home/claude/p30/build/fx/'; F31 = '/home/claude/p31/build/fx/'; RD = [P + '/build/real/', '/home/claude/p31/build/real/', '/home/claude/p30/build/real/', '/home/claude/p29/build/real/']
REUSE = {'/29': ['hero_whoosh', 'blanket_whoosh_1', 'blanket_whoosh_2', 'eyes_slide_1', 'eyes_slide_3', 'slipper_flap_1', 'slipper_flap_2', 'door_creak', 'neck_crack', 'gasp_noob', 'step_1', 'step_2', 'deep_gulp', 'cloth_rustle_1', 'mud_squish', 'breath_1', 'breath_2', 'look_shing'], '/30': ['phew', 'whip', 'creak_1', 'creak_2'], '/31': ['roar_monster', 'heart', 'slow_in', 'high_five', 'chain_click', 'run_all', 'pillow', 'vase_crash']}
def rec(cid, *a, **k): F.REAL = next(d for d in RD if os.path.exists(d + cid + '.wav')); return F.rec(cid, *a, **k)
def old(name, d): x, _ = sf.read(d + name + '.wav', dtype='float64'); return x
def env(x, pts): t = np.arange(len(x)) / SR; return x * np.interp(t, *zip(*pts))
math_sin = lambda x: float(np.sin(x))
WOODY = [(74, .5, 1.), (118, .42, .9), (171, .34, .9), (246, .26, .8), (352, .2, .7), (515, .14, .55), (760, .10, .4), (1130, .07, .3)]                                    # a whole timber house as a drum
GLASSY = [(1730, .10, .5), (2410, .09, .7), (3260, .08, .8), (4380, .06, .6), (5700, .05, .4)]
def GLASSBIT(r): return pk(modal(burst(3, r, 1500, 14000), [(f, t, g) for f, t, g in GLASSY], .35))
def stomp(sd, f=1.0, near=1.0):
    """a shoe as big as a bus: deep blow, cracking road, the timber of the house answers, windows and dishes rattle"""
    r = np.random.default_rng(sd); n = int(.7 * SR); e = np.arange(n) / SR; grit_ = pk(bp(r.normal(0, 1, n) * (r.random(n) < .05), 500, 6500, 1)) * np.exp(-e / .09); wood = pk(modal(burst(6, r, 40, 2500), [(q * f * r.uniform(.96, 1.04), t, g) for q, t, g in WOODY], .7)); gl = pk(modal(burst(2, r, 800, 12000), [(q * r.uniform(.95, 1.05), t, g) for q, t, g in GLASSY], .3))
    return room(grit(lay(1.2, (thud(44 * f, 78, .10, .5), 0, 1.), (rec('405705', .0, .4, .62 * f, 35, fo=.2), 0, .8), (wood, .004, .75), (grit_, .002, .45 * near), (gl, .05, .16 * near), (gl * .7, .11, .12 * near), (rec('402465', 3.0, 3.35, .55 * f, 50, fo=.15), .0, .6)), .6, 5), .16, .6)
def big_creak(sd, d, sp, a='402465', x0=.3, x1=1.1): return rec(a, x0, x1, sp, 50, 5000, fi=.02, fo=.15)
def make_new():
    S = F.FX
    for tag, d in (('/29', F29), ('/30', F30), ('/31', F31)):
        ix = json.load(open(d + 'index.json'))
        for k in REUSE[tag]: S[k] = (old(k, d), ix[k]['hit'])
    r = np.random.default_rng(3201)
    for i, f in enumerate((1.0, .92, 1.08, .86)): F.save(f'stomp_{i + 1}', stomp(40 + i, f), .004)
    F.save('stomp_hero', room(np.tanh(1.8 * pk(lay(1.3, (stomp(50, .8)[:, 0], 0, 1.), (thud(38, 90, .16, .7), 0, .9), (rec('341947', 4.9, 6.0, .8, 35, fo=.5), 0, .5)))), .18, .7), .004)
    F.save('boom_far', room(lp(lay(1.4, (thud(40, 50, .22, .9), 0, 1.), (rec('341947', 4.9, 6.1, .7, 35, 900, fo=.6), .0, .8)), 420) + .25 * pk(bp(np.tanh(5 * thud(40, 50, .22, 1.4)), 300, 1100, 1)), .35, 1.1), .004)
    # a house tears itself out of the ground: nails, beams, bricks, earth
    for i, sd in enumerate((61, 62, 63)):
        q = np.random.default_rng(sd); br = [(pk(modal(burst(3, q, 150, 7000), [(f * q.uniform(.7, 1.5), t, g) for f, t, g in BED[:6]], .2)), .12 + .5 * q.random(), .10 + .16 * q.random()) for _ in range(11)]
        F.save(f'rise_{i + 1}', room(grit(lay(1.35, (rec('400653', 5.6, 6.9, .62 + .06 * i, 60, 7000, fo=.3), 0, .8), (big_creak(1, .8, .50 + .05 * i), .02, .7), (rec('399449', .05, .9, .55 + .05 * i, 45, 3500, fo=.4), .0, .55), (thud(48, 60, .14, .5), .06, .9), (pk(bp(np.random.default_rng(sd).normal(0, 1, int(.9 * SR)) * np.sin(np.linspace(0, np.pi, int(.9 * SR))) ** .7, 60, 420, 1)), .0, .5), *br), .5, 4), .16, .6), .05)
    # many feet far away: the town marches
    m = np.zeros((int(3.2 * SR), 2)); t = .0; i = 0
    while t < 2.7: y = stomp(70 + i % 5, r.uniform(.85, 1.15), .4) * r.uniform(.35, .8); k = int(t * SR); n = min(len(y), len(m) - k); m[k:k + n] += y[:n] * np.array([r.uniform(.6, 1), r.uniform(.6, 1)]); t += r.uniform(.07, .17); i += 1
    F.save('march', m, .0)
    B_ = [(196, 3.2, 1.), (98, 4.0, .7), (235, 2.4, .8), (294, 2.0, .6), (392, 2.2, .9), (494, 1.5, .4), (588, 1.2, .5), (784, .9, .4), (1190, .5, .3), (1760, .3, .2)]
    F.save('bong', room(lay(3.2, (pk(modal(burst(4, r, 80, 5000), B_, 3.0)), 0, 1.), (rec('402382', .32, 3.2, .72, 60, fo=.8), .0, .55)), .20, .9), .01)
    # windows as eyelids: a wooden blind falls and flies up again
    kl = lambda f: pk(modal(burst(1.2, r, 400, 9000), [(q * f, t, g) for q, t, g in ((620, .05, .8), (980, .045, 1.), (1540, .035, .8), (2500, .02, .5))], .1)); F.save('blink', room(lay(.45, (kl(.9), 0, 1.), (kl(1.25), .125, .8), (rec('400653', .30, .42, 1.3, 400, fo=.05), .0, .3)), .14, .5), .003)
    F.save('lids', room(lay(.5, (kl(1.1), 0, .7), (kl(1.35), .06, .5), (big_creak(1, .3, 1.3, '433749', .35, .62), .02, .35)), .12), .003)
    F.save('lamp_on', room(lay(.5, (kl(1.8) * .6, 0, .7), (pk(np.sin(2 * np.pi * 120 * T(.35)) * np.exp(-T(.35) / .1) + .5 * np.sin(2 * np.pi * 3600 * T(.35)) * np.exp(-T(.35) / .05)), .0, .30)), .2, .6), .002)
    # children laugh at him
    kd = lay(2.1, (rec('416703', 1.15, 3.1, 1.12, 160, fi=.03, fo=.25), 0, 1.), (rec('434108', 4.1, 5.5, 1.10, 160, fi=.03, fo=.2), .15, .6), (rec('428504', .1, .75, 1.0, 160, fi=.02, fo=.1), .0, .5)); F.save('kids', room(kd, .10, .4), .02)
    F.save('horn', room(rec('424603', .75, 1.25, 1.0, 200, 6000, fo=.05), .14, .5), .06); F.save('horn2', room(rec('431841', .42, .72, 1.12, 200, 6000, fo=.05), .16, .5), .05)
    # carpet and tongue
    F.save('carpet', room(lay(.95, (rec('389170', .122, .47, .60, 90, fo=.1), 0, .9), (pk(sweep_noise(.80, lambda u: 260 + 700 * u, 1.0, r, lambda u: np.sin(np.pi * u ** .8))), .02, .5), (rec('405705', .0, .2, 1.3, 60, fo=.1), .74, .5)), .10), .02)
    F.save('tongue', room(lay(.7, (pk(sweep_noise(.22, lambda u: 500 * 7 ** (np.sin(np.pi * u) ** 1.2), 1.6, r, lambda u: np.sin(np.pi * u ** 1.2) ** 1.5)), 0, 1.), (rec('382673', 4.42, 4.66, .75, 90, fo=.05), .20, .9), (rec('405705', .0, .2, 1.2, 60, fo=.1), .20, .7)), .10), .20)
    F.save('drag', room(lay(1.2, (pk(bp(r.normal(0, 1, int(1.0 * SR)) * (.6 + .4 * smooth(int(1.0 * SR), 16, r)).clip(.1, 1.4), 250, 3200, 1)), 0, 1.), (pk(bp(r.normal(0, 1, int(1.0 * SR)), 60, 260, 1)), 0, .5)), .08) , .0)
    F.save('lick', room(lay(.8, (rec('167454', 2.3, 2.9, 1.25, 120, fi=.02, fo=.1), 0, 1.), (rec('382673', 4.42, 4.66, 1.1, 120, fo=.05), .05, .6)), .08), .02)
    # the fake house opens: long timber groan, then the roar with wood in its throat; six legs like falling planks
    F.save('unfold', room(grit(lay(1.4, (rec('399449', .0, 1.6, .60, 45, 5000, fi=.02, fo=.4), 0, 1.), (rec('400653', 5.6, 6.9, .75, 70, 7000, fo=.3), .1, .6), (big_creak(1, 1., .45), .0, .8)), .4, 4), .16, .6), .02)
    ro = old('roar_monster', F31); import soxr; ro = soxr.resample(ro, SR, SR * 1.22); wd = rec('399449', .0, 2.4, .50, 45, 3000, fi=.01, fo=.4); z = np.zeros((max(len(ro), len(wd)), 2)); z[:len(ro)] += pk(ro); z[:len(wd)] += .55 * wd[:, None]; F.save('house_roar', np.tanh(1.5 * z), .01)
    pl = lambda sd: pk(modal(burst(2.5, np.random.default_rng(sd), 100, 6000), [(f * np.random.default_rng(sd).uniform(.55, .8), t * 1.4, g) for f, t, g in BED[:7]], .25))
    for i in range(3): F.save(f'leg_{i + 1}', room(grit(lay(.5, (pl(90 + i), 0, 1.), (thud(70, 60, .05, .2), 0, .8), (pl(95 + i), .055, .5)), .4, 4), .14, .5, pan=(-.4, .4, 0)[i]), .003)
    F.save('jaw', room(grit(lay(.6, (pl(99) , 0, 1.), (pl(100), .03, .8), (thud(60, 90, .07, .3), 0, .9), (kl(.7), .01, .6)), .4, 4), .16, .5), .003)
    F.save('growl', room(rec('395921', 5.0, 7.0, .50, 45, 2600, fi=.1, fo=.5), .10), .0)
    # the kick: everything at once. And then: far, far away, ting
    im = lay(2.4, (thud(36, 110, .20, .9), 0, 1.), (rec('413274', .54, .95, .70, 45, fo=.2), 0, .9), (rec('400653', 5.6, 6.9, .85, 90, fo=.3), .01, .8), (rec('402465', 3.0, 3.35, .60, 50, fo=.2), .0, .8), (rec('412157', .34, .62, .55, 80, fo=.2), .0, .7), (rec('430702', .488, 2.0, .80, 200, fo=.3), .03, .45), (rec('341947', 4.9, 6.4, .9, 35, fo=.7), .0, .5)); F.save('impact', room(grit(np.tanh(1.8 * pk(im)), .5, 4), .20, .8), .004)
    import soxr as _sx; q = _sx.resample(im, SR, SR * 2.1); F.save('impact_slow', room(lp(np.tanh(1.6 * pk(q[:int(1.1 * SR)])), 1500) * np.linspace(1, 0, int(1.1 * SR))[:, None] ** .8 if q.ndim == 2 else lp(np.tanh(1.6 * pk(q[:int(1.1 * SR)])), 1500) * np.linspace(1, 0, len(q[:int(1.1 * SR)])) ** .8, .3, 1.2), .004)
    d = .85; t = T(d); f = 2100 * np.exp(-1.25 * t / d); wh = np.sin(2 * np.pi * np.cumsum(f * (1 + .012 * np.sin(2 * np.pi * 7 * t))) / SR) * np.minimum(1, t / .03) * (1 - t / d) ** .6; F.save('flyaway', room(lay(1.0, (pk(wh), 0, .8), (rec('140723', .1, .8, .9, 400, fo=.3), .0, .35)), .25, .9), .0)
    F.save('ting', room(pk(modal(burst(.6, r, 2000, 16000), [(2637, 1.6, 1.), (5274, 1.0, .6), (7911, .6, .4), (3951, .9, .3)], 1.8)), .35, 1.2), .002)
    F.save('house_breath', room(lay(1.6, (rec('394732', .4, 1.5, .55, 60, 2500, fi=.1, fo=.2), 0, 1.), (rec('242909', .08, .58, .45, 60, 2500, fi=.05, fo=.2), .85, .9)), .08), .05)
    F.save('house_sit', room(lay(1.0, (big_creak(1, .8, .75), 0, 1.), (rec('399449', .3, .9, .8, 60, 3500, fi=.03, fo=.2), .1, .6), (thud(52, 60, .10, .4), .55, .9)), .14, .5), .02)
    r2 = np.random.default_rng(77); metal = pk(modal(burst(4, r2, 150, 9000), [(q_ * r2.uniform(.97, 1.03), t_, g_) for q_, t_, g_ in ((212, .22, 1.), (347, .20, .9), (528, .17, .8), (811, .15, .7), (1244, .12, .6), (1890, .09, .5), (2870, .07, .4), (4100, .05, .3))], .6))
    F.save('kick_car', room(grit(lay(1.1, (thud(58, 90, .10, .35), 0, 1.), (rec('413274', .54, .95, .95, 60, fo=.15), 0, .9), (metal, .0, .9), (rec('430702', .488, 1.4, 1.05, 250, fo=.3), .02, .55), (rec('424603', .75, .95, .92, 250, 5000, fo=.05), .10, .28), (GLASSBIT(r2), .05, .35)), .5, 4), .16, .6), .004)
    for i, sd in enumerate((81, 82)): q3 = np.random.default_rng(sd); F.save(f'kick_wood_{i + 1}', room(grit(lay(.8, (pk(modal(burst(3, q3, 120, 7000), [(f_ * q3.uniform(.8, 1.3), t_, g_) for f_, t_, g_ in BED[:7]], .3)), 0, 1.), (rec('400653', (5.6, 1.2)[i], (6.1, 1.6)[i], 1.1, 200, fo=.1), .01, .7), (thud(80, 60, .05, .2), 0, .7), (rec('412157', .34, .55, .8, 120, fo=.1), 0, .5)), .4, 4), .14, .5), .003)
    F.save('pat', room(lay(.25, (pl(77), 0, .8), (thud(130, 60, .02, .08), 0, .6)), .10), .003); F.save('house_hum', room(lay(1.0, (pk(np.sin(2 * np.pi * np.cumsum(92 + 14 * np.sin(np.pi * T(.8) / .8)) / SR) * np.sin(np.pi * T(.8) / .8) ** 1.2 * (1 + .5 * np.sin(2 * np.pi * np.cumsum(2 * (92 + 14 * np.sin(np.pi * T(.8) / .8))) / SR))), 0, 1.), (big_creak(1, .5, .9, '433749', .3, .7), .1, .25)), .12), .1)
def wind(n, seed=4): x = np.concatenate([rec('45642', 1.0, 11.0, .85, 90, 5000, fi=.5, fo=.5)] * (n // int(10 / .85 * SR) + 2))[:n]; return np.stack([x, np.roll(x, 2311)], 1)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); make_new(); idx = {}
    for k, (x, h) in F.FX.items(): sf.write(f'{OUT}/{k}.wav', x.astype(np.float32), SR, subtype='PCM_16'); idx[k] = dict(hit=round(float(h), 4), len=round(len(x) / SR, 3))
    json.dump(idx, open(OUT + '/index.json', 'w'), indent=1); print(len(F.FX), 'effects ->', OUT)
