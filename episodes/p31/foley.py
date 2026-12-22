# SUPERHEROES (p31) - the sound effects. Finished p29/p30 sounds are reused; only what is new in this story is made here.
# Real recordings are CC0 clips (build/real, build/credits.txt).      python3 foley.py -> build/fx/*.wav + index.json
import sys, os, json
sys.dont_write_bytecode = True
sys.path.insert(0, '/home/claude/p31')
import foley29 as F
from foley29 import *
P = '/home/claude/p31'; OUT = P + '/build/fx'; F29 = '/home/claude/p29/build/fx/'; F30 = '/home/claude/p30/build/fx/'; RD = [P + '/build/real/', '/home/claude/p30/build/real/', '/home/claude/p29/build/real/']
REUSE = {'/29': ['dad_land', 'hero_whoosh', 'blanket_whoosh_1', 'blanket_whoosh_2', 'eyes_slide_1', 'eyes_slide_2', 'eyes_slide_3', 'slipper_flap_1', 'slipper_flap_2', 'slipper_flap_3', 'slipper_flap_4', 'door_creak', 'mom_huff', 'neck_crack', 'teeth_noob', 'look_shing', 'gasp_noob', 'step_1', 'step_2', 'step_3', 'deep_gulp', 'cloth_rustle_1'], '/30': ['phew', 'flap_door_1', 'flap_door_2', 'flap_door_3', 'whip']}
def rec(cid, *a, **k): F.REAL = next(d for d in RD if os.path.exists(d + cid + '.wav')); return F.rec(cid, *a, **k)
def old(name, d): x, _ = sf.read(d + name + '.wav', dtype='float64'); return x
def env(x, pts): t = np.arange(len(x)) / SR; return x * np.interp(t, *zip(*pts))
math_sin = lambda x: float(np.sin(x))
METAL = [(212, 1.1, .5), (388, .9, .8), (611, .8, 1.), (948, .6, .9), (1390, .5, .8), (1985, .38, .6), (2760, .28, .45), (3920, .18, .3)]      # a thin steel bowl
POT = [(690, .12, .6), (1130, .16, 1.), (1870, .13, .9), (2690, .10, .7), (3850, .07, .5), (5400, .05, .35)]                                    # glazed clay, half damped by water and flowers
def make_new():
    S = F.FX
    for tag, d in (('/29', F29), ('/30', F30)):
        ix = json.load(open(d + 'index.json'))
        for k in REUSE[tag]: S[k] = (old(k, d), ix[k]['hit'])
    r = np.random.default_rng(3101)
    # --- the villain's roar: a paper-tube dragon, two angry dogs played deep; loud from the very first sample, because the video starts on it
    x = lay(1.75, (rec('185069', 7.60, 9.20, .82, 45, fi=.004, fo=.5), 0, 1.), (rec('427871', 4.46, 5.02, .46, 45, 5000, fi=.004, fo=.4), .02, .85), (rec('395921', 5.18, 6.0, .52, 45, 4500, fi=.004, fo=.6), .0, .75), (rec('253945', 3.3, 4.6, .80, 120, fi=.01, fo=.4), .05, .32)); F.save('roar_monster', room(grit(env(np.tanh(1.7 * pk(x)), [(0, 1), (.7, .95), (1.15, .5), (1.7, 0)]), .45, 4), .14, .5))
    # --- Mom's roar: the same dragon, smaller and faster, with a hissing scream in front, so it is HER and not him
    x = lay(1.6, (rec('104030', 1.75, 3.15, 1.02, 160, fi=.006, fo=.25), 0, 1.), (rec('185069', 4.05, 5.75, 1.04, 60, fi=.01, fo=.3), .0, .95), (rec('427871', 4.46, 5.02, .62, 60, 6000, fi=.004, fo=.3), .01, .7), (rec('253945', 3.3, 4.8, 1.05, 200, fi=.01, fo=.4), .02, .35)); F.save('roar_mom', room(grit(env(np.tanh(1.8 * pk(x)), [(0, .85), (.12, 1), (1.3, 1), (1.6, 0)]), .35, 4), .16, .5))
    F.save('inhale_mom', room(env(rec('394732', .80, 1.30, 1.45, 200, 9000, fi=.02, fo=.02), [(0, .25), (.20, 1), (.30, .8), (.345, 0)]), .08), .0)
    # --- slow motion: the world drags its feet, two heartbeats
    t = T(.62); u = t / .62; F.save('slow_in', room(np.tanh(1.6 * (np.sin(2 * np.pi * np.cumsum(260 * np.exp(-2.6 * u) + 34) / SR) * np.exp(-u * 1.2) * np.minimum(1, t / .02) + .5 * pk(sweep_noise(.62, lambda u: 2600 * np.exp(-3.1 * u) + 120, 1.1, r, lambda u: (1 - u) ** 1.2)))), .18, .5))
    hb = lay(.5, (thud(58, 45, .06, .25), 0, 1.), (thud(50, 38, .07, .28), .17, .75)); F.save('heart', room(grit(hb, .55, 5), .05), .01)
    # --- the kick: foot into a pillow. Soft slap, deep mattress thump, a breath of air, then nothing but feathers
    F.save('pillow', room(lay(.8, (rec('405705', .0, .35, 1.12, 40, fo=.2), .012, .9), (pk(bp(r.normal(0, 1, 9000) * np.exp(-np.arange(9000) / 1500), 500, 5200, 1)), .0, .75), (rec('412157', .34, .50, .62, 150, 3800, fo=.08), .0, .55), (pk(sweep_noise(.45, lambda u: 1900 * np.exp(-2 * u) + 300, .9, r, lambda u: np.sin(np.pi * u ** .4) ** 1.5)), .02, .4)), .14), .034)
    # --- the vase. It hits, it rocks on its foot: clay on wood, every rock a bit softer and higher, then it stands
    kn = lambda s, g: lay(.4, (pk(modal(burst(1.6, r, 300, 12000), [(f * s, q * 1.0, a) for f, q, a in POT], .3)), 0, 1.), (rec('418523', 2.10, 2.19, 1.05 * s, 180, fo=.05), 0, .75), (pk(modal(burst(4, r, 80, 3000), [(q * 1.1, d * 1.3, a) for q, d, a in BED[:6]], .2)), .001, .55 * g))
    F.save('vase_hit', room(lay(.6, (kn(.92, 1.2), 0, 1.), (rec('406716', .66, 1.1, .72, 400, fo=.2), .004, .5)), .16), .004)
    for i, s in enumerate((.90, .96, 1.0, 1.05, 1.10, 1.16, 1.22)): F.save(f'rock_{i + 1}', room(kn(s, 1.0), .12, pan=-.1), .004)
    F.save('settle', room(kn(1.02, .8), .10), .004)
    # --- high five: two giant hands
    F.save('high_five', room(lay(.7, (rec('412157', .335, .62, .92, 120, fo=.15), .004, 1.), (rec('412157', .335, .62, .70, 80, fo=.15), .006, .6), (thud(95, 90, .04, .15), .004, .35)), .22, .5), .073)
    # --- CRASH: a real jar bursts, a second one a little deeper under it, a thump on wood, pieces dance on the floor
    F.save('vase_crash', room(lay(2.0, (rec('430702', .488, 2.15, .93, 200, fo=.2), 0, 1.), (rec('430702', .494, 1.2, .70, 150, fo=.3), .012, .7), (thud(72, 80, .06, .3), .0, .5), (kn(.8, 1.), 0, .6), (kn(1.3, .3), .33, .20), (kn(1.55, .3), .47, .16), (kn(1.42, .3), .74, .11), (kn(1.7, .2), .82, .08)), .18, .5, pan=-.15), .004)
    # --- three heads: colander, saucepan and a bald one
    bong = lambda s: pk(modal(burst(2.2, r, 200, 9000), [(f * s, q, a) for f, q, a in METAL], 1.2))
    F.save('bonk', room(lay(1.5, (rec('164573', .13, 1.2, .88, 120, fo=.4), 0, .8), (bong(1.0), .0, 1.), (bong(1.42), .055, .7), (rec('164581', .06, .5, .8, 100, fo=.2), .055, .6), (pk(modal(burst(3, r, 200, 3000), [(410, .10, 1), (820, .07, .8), (1230, .05, .5)], .2)), .11, .9), (thud(80, 90, .04, .2), 0, .4)), .16, .5), .006)
    # --- small things
    F.save('chain_click', room(lay(.35, (pk(modal(burst(.8, r, 1500, 14000), [(2300, .03, 1), (3700, .025, .9), (5600, .02, .6)], .1)), 0, .7), (pk(modal(burst(1.0, r, 900, 12000), [(1500, .04, 1), (2650, .03, .9), (4200, .02, .6)], .1)), .062, 1.)), .10), .062)
    F.save('cup_down', room(lay(.7, (rec('406716', .698, 1.25, .92, 500, fo=.3), 0, 1.), (kn(1.35, .2), 0, .35)), .10), .004)
    for i, f in enumerate((620, 520, 300)): d = .16; t = T(d); F.save(f'point_{i + 1}', room(lay(.32, (pk(sweep_noise(.12, lambda u: 700 * 5 ** u, 1.3, r, lambda u: np.sin(np.pi * u) ** 1.2)), 0, .7), (np.tanh(2 * chirp(f * (1 + 1.1 * np.minimum(1, t / .035)), np.minimum(1, t / .002) * np.exp(-t / .03))), .075, 1.)), .08, pan=(-.35, .35, 0)[i]), .075)
    F.save('door_open', room(lay(1.0, (rec('413274', .54, .80, 1.2, 160, fo=.1), 0, .7), (rec('406628', .895, .985, .9, 200), 0, .8), (pk(sweep_noise(.40, lambda u: 260 + 500 * u, 1.2, r, lambda u: np.sin(np.pi * u) ** 1.2)), .02, .45), (rec('413274', .54, .9, .9, 60, fo=.12), .36, .9)), .18, .45, pan=-.4), .0)
    st = lambda i: room(lay(.3, (rec('418853', .945, 1.02, 1.1 + .08 * (i % 4), 300, fo=.03), 0, .22), (thud(105 + 14 * (i % 3), 80, .02, .10), 0, .7), (pk(bp(r.normal(0, 1, 1400) * np.exp(-np.arange(1400) / 260), 400, 3800, 1)), 0, .8)), .08, pan=.45 * math_sin(i * 1.3))
    z = np.zeros((int(1.1 * SR), 2)); t = .0
    for i in range(13): y = st(i) * (.75 + .25 * r.random()) * (.7 + .025 * i); k = int((t + r.uniform(0, .012)) * SR); m = min(len(y), len(z) - k); z[k:k + m] += y[:m]; t += .066
    F.save('run_all', z, .003)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); make_new(); idx = {}
    for k, (x, h) in F.FX.items(): sf.write(f'{OUT}/{k}.wav', x.astype(np.float32), SR, subtype='PCM_16'); idx[k] = dict(hit=round(float(h), 4), len=round(len(x) / SR, 3))
    json.dump(idx, open(OUT + '/index.json', 'w'), indent=1); print(len(F.FX), 'effects ->', OUT)
