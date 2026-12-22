# FULL NAME (p30) - the sound effects. Same family, same room as p29: the finished p29 sounds are reused as they are (foley29.py is a copy of p29/foley.py),
# only what is new in this story is made here. Real recordings are CC0 clips (build/real, build/credits.txt).      python3 foley.py -> build/fx/*.wav + index.json
import sys, os, json
sys.dont_write_bytecode = True
sys.path.insert(0, '/home/claude/p30')
import foley29 as F
from foley29 import *
P = '/home/claude/p30'; OUT = P + '/build/fx'; F29 = '/home/claude/p29/build/fx/'; R30 = P + '/build/real/'; R29 = '/home/claude/p29/build/real/'
REUSE = ['throat_rattle', 'snap', 'neck_crack', 'eyes_slide_1', 'eyes_slide_2', 'eyes_slide_3', 'jaw_clack', 'deep_gulp', 'slipper_flap_1', 'slipper_flap_2', 'slipper_flap_3', 'creak_1', 'creak_2', 'door_creak', 'mom_arrives', 'mom_huff']
def rec(cid, *a, **k): F.REAL = R30 if os.path.exists(R30 + cid + '.wav') else R29; return F.rec(cid, *a, **k)
def inside(x, f=750, g=1.0):
    """How it sounds from inside the closet: wood and coats swallow everything above `f`, the little box rings a bit."""
    y = ss.sosfilt(sos('low', f, 3), x, axis=0); y = y + .35 * ss.sosfilt(sos('bandpass', (170, 330), 1), y, axis=0); return y * g
def old(name): x, _ = sf.read(F29 + name + '.wav', dtype='float64'); return x

def make_new():
    ix = json.load(open(F29 + 'index.json')); S = F.FX
    for k in REUSE: S[k] = (old(k), ix[k]['hit'])
    r = np.random.default_rng(301); flap = [old(f'slipper_flap_{k}') for k in (1, 2, 3)]; H = ix['slipper_flap_1']['hit']
    # three slippers come closer behind the bedroom door: less muffled every time, the door and its handle shake with them
    for n, (f, rg) in enumerate(((900, .16), (1500, .24), (2600, .34))):
        rat = room(lay(.45, (rec('406628', .895, .985, 1.0, 260), 0, 1.), (rec('406628', .895, .97, 1.12, 260), .07, .6), (rec('406628', .895, .96, .93, 260), .13, .35)), .12, pan=-.1); x = ss.sosfilt(sos('low', f), flap[n], axis=0); rat = ss.sosfilt(sos('low', 2600), rat, axis=0); z = np.zeros((int(.8 * SR), 2)); z[:len(x)] += pk(x); i = int((H + .015) * SR); m = min(len(rat), len(z) - i); z[i:i + m] += rg * pk(rat)[:m]; b = np.stack([thud(64, 50, .05, .3)] * 2, 1); z[int(H * SR):int(H * SR) + len(b)] += .45 * b; F.save(f'flap_door_{n + 1}', z, H)
    F.save('blanket_fly', room(lay(.7, (rec('389170', .122, .47, .85, 90, fo=.08), 0, 1.), (pk(sweep_noise(.30, lambda u: 300 + 1500 * np.sin(np.pi * u ** .8) ** 1.4, 1.2, r, lambda u: np.sin(np.pi * u ** .9) ** 1.2)), 0, .55)), .10), .012)
    F.save('whip', room(pk(sweep_noise(.32, lambda u: 380 * 9 ** (np.sin(np.pi * u) ** 1.2), 1.5, r, lambda u: np.sin(np.pi * u ** 1.3) ** 1.6)), .08), .05)
    F.save('closet_slam', room(grit(lay(.95, (rec('413274', .54, .95, .95, 60, fo=.1), .0, 1.), (rec('406625', 1.16, 1.80, 1.05, 55, fo=.1), .038, .9), (rec('413274', .54, .80, 1.12, 90, fo=.08), .040, .5), (thud(56, 60, .07, .35), .038, .4)), .35, 3), .16, .42, pan=-.25), .040, .95)
    # the closet from inside
    F.save('door_creak_in', inside(old('door_creak'), 1100)); [F.save(f'slipper_in_{n + 1}', inside(flap[n], 620), H) for n in range(3)]
    br = lambda c, a, b, sp, g=1.0: rec(c, a, b, sp, 200, 7000, fi=.04, fo=.08, g=g)                                                                                      # fast frightened breathing, very close: Noob high, the monster slow and low
    F.save('closet_breath', room(lay(1.5, (br('434549', .03, .46, 1.0), .02, .8), (br('151919', .25, .80, .95), .55, .55), (br('434548', 2.245, 2.72, .66, .55), .40, .8), (br('434548', 1.48, 1.88, .68, .5), 1.05, .7)), .03, .25), .02)
    F.save('phew', room(lay(.95, (rec('242909', .08, .58, 1.12, 160, 8000, fi=.02, fo=.12), 0, 1.), (rec('242909', .08, .58, .66, 90, 5000, fi=.03, fo=.15), .10, .75)), .05, .25), .02)       # Noob and, a little later and much deeper, the monster
    # giant feet leave the picture: rubbery squeak that climbs, then a wet plop
    for n, (sp, rr) in enumerate(((1.0, [55, 150, 280, 420, 560]), (.92, [60, 190, 340, 500, 690]))):
        h = b_hinge(dict(PRM['creak_1'], d=.25, bs=1.15, ts=1.0, am=.5, jit=.10, sat=2.2, hpf=420, wet=.10, tick=.5, tr=45, r=rr), 5 + n); z = np.zeros((int(.75 * SR), 2)); m = min(len(h), len(z)); z[:m] += pk(h)[:m]; p = room(rec('418853', .945, 1.10, sp, 110, fo=.03), .08); i = int(.235 * SR); z[i:i + len(p)] += .85 * pk(p)[:len(z) - i]; F.save(f'feet_pull_{n + 1}', z)
def closet_tone(n, seed=5): x = np.random.default_rng(seed).normal(0, 1, n); return np.stack([lp(x, 260), lp(np.roll(x, 337), 260)], 1) * .010                                      # the dull hush between coats

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); make_new(); idx = {}
    for k, (x, h) in F.FX.items(): sf.write(f'{OUT}/{k}.wav', x.astype(np.float32), SR, subtype='PCM_16'); idx[k] = dict(hit=h, len=round(len(x) / SR, 3))
    json.dump(idx, open(OUT + '/index.json', 'w'), indent=1); print(len(F.FX), 'effects ->', OUT)
