# MOM VS MONSTER - every sound effect (48 kHz stereo).
# Wood, bones, doors, slippers, cloth, gulps and all breathing are REAL recordings: CC0 clips of the FSD50K collection (Freesound), cut and layered here.
# Credits: build/credits.txt, the clips: build/real/ID.wav. Synthesised (numpy) are only the things nobody can record: eyes, whooshes, the drooping plunger, teeth, mud bubbles.
#   python3 foley.py            writes build/fx/NAME.wav + build/fx/index.json {name: {"hit": seconds from file start to the moment of the action, "len": s}}
#   python3 foley.py sheet      also draws build/fx/_sheet.png (spectrogram of every sound) for checking by eye
import sys, os, json
sys.dont_write_bytecode = True
import numpy as np, scipy.signal as ss, soundfile as sf
SR = 48000; P = '/home/claude/p29'; OUT = P + '/build/fx'; REAL = P + '/build/real/'
FX = {}                                                                    # name -> (stereo audio, hit offset in seconds)

# ------------------------------------------------------------------------------------------------ toolkit
def sos(kind, f, o=2): return ss.butter(o, np.array(f) / (SR / 2), kind, output='sos')
def bp(x, lo, hi, o=2): return ss.sosfilt(sos('bandpass', (lo, min(hi, 23000)), o), x)
def lp(x, f, o=2): return ss.sosfilt(sos('low', f, o), x)
def hp(x, f, o=2): return ss.sosfilt(sos('high', f, o), x)
def T(d): return np.arange(int(d * SR)) / SR
def pk(x, g=1.0): return x * (g / (np.abs(x).max() + 1e-12))
def smooth(n, rate, r):                                                    # a smooth random curve that wanders `rate` times per second (unit RMS)
    k = max(4, int(n / SR * rate) + 4); y = np.interp(np.linspace(0, k - 1, n), np.arange(k), r.normal(0, 1, k)); w = max(3, int(SR / rate / 2)); w += 1 - w % 2
    y = ss.sosfiltfilt(ss.butter(1, min(0.9, rate / (SR / 2)), output='sos'), y) if n > 200 else y; return y / (y.std() + 1e-9)
def put(buf, y, t, g=1.0):
    i = int(round(t * SR))
    if i < 0: y, i = y[-i:], 0
    m = min(len(y), len(buf) - i)
    if m > 0: buf[i:i + m] += y[:m] * g
def modal(exc, modes, tail=0.6):
    """Ring a bank of resonances with an excitation signal: modes = [(Hz, ring time T60 in s, gain), ...]"""
    x = np.concatenate([exc, np.zeros(int(tail * SR))]); y = np.zeros(len(x))
    for f, t60, g in modes:
        r = 10 ** (-3 / (t60 * SR)); w = 2 * np.pi * f / SR; y += ss.lfilter([g * np.sin(w)], [1, -2 * r * np.cos(w), r * r], x)
    return y
def burst(ms, r, lo=200, hi=12000):                                        # a contact: a very short noise burst with a soft edge
    n = max(8, int(ms / 1000 * SR)); return pk(bp(np.concatenate([r.normal(0, 1, n) * np.hanning(n), np.zeros(200)]), lo, hi, 1))
def sweep_noise(d, fc, q, r, amp):
    """Noise through a band-pass whose centre moves (state-variable filter): fc(u), q(u) and amp(u) for u = 0..1."""
    n = int(d * SR); u = np.linspace(0, 1, n); x = r.normal(0, 1, n); f = np.clip(fc(u), 30, 18000); Q = np.broadcast_to(q(u) if callable(q) else q, n)
    g = np.tan(np.pi * f / SR); k = 1 / Q; a1 = 1 / (1 + g * (g + k)); a2 = g * a1; a3 = g * a2; s1 = s2 = 0.0; y = np.empty(n)
    for i in range(n):
        v3 = x[i] - s2; v1 = a1[i] * s1 + a2[i] * v3; v2 = s2 + a2[i] * s1 + a3[i] * v3; s1 = 2 * v1 - s1; s2 = 2 * v2 - s2; y[i] = v1 * k[i]
    return y * amp(u)
def grit(x, k=.5, drive=5, lo=430, hi=2800):                               # overtones for small speakers: a phone cannot play 60 Hz, it can play what belongs to it
    x = pk(x); return x * (1 - .35 * k) + k * pk(bp(np.tanh(drive * x), lo, hi, 2)) * .8
def chirp(f, amp):                                                         # a tone that follows a frequency curve
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * amp
_IR = {}
def room_ir(secs=0.38, seed=3, bright=5200, pre=0.004):
    k = (secs, seed, bright, pre)
    if k not in _IR:
        r = np.random.default_rng(seed); t = T(secs * 1.25); ir = np.zeros((len(t), 2))
        for c in range(2):
            x = r.normal(0, 1, len(t)); ir[:, c] = lp(x, bright) * np.exp(-t * 6.9 / secs) * np.clip(t / 0.012, 0, 1) + lp(x, 700) * np.exp(-t * 6.9 / (secs * 1.25)) * 0.8
            for d, g in ((pre, .9), (0.0071 + .0011 * c, .75), (0.0113 - .0013 * c, .6), (0.0167 + .0019 * c, .45), (0.0231, .3)): ir[int(d * SR), c] += g * 6 * r.choice([-1, 1])
        _IR[k] = ir / np.sqrt((ir ** 2).sum(0))
    return _IR[k]
def room(x, wet=0.2, secs=0.38, pan=0.0, **kw):
    """Mono -> stereo at a place in the bedroom: panned dry sound plus the room's own short echo."""
    a = (pan + 1) * np.pi / 4; ir = room_ir(secs, **kw); x = np.concatenate([x, np.zeros(int(secs * 1.1 * SR))])
    wetc = [ss.oaconvolve(x, ir[:, c])[:len(x)] for c in range(2)]
    return np.stack([x * np.cos(a) * 1.41, x * np.sin(a) * 1.41], 1) * (1 - wet * 0.4) + np.stack(wetc, 1) * wet * 1.5
def tidy(x, db=-62):                                                       # cut the dead tail, fade the last 12 ms
    e = np.abs(x).max(1); on = np.where(e > e.max() * 10 ** (db / 20))[0]; x = x[:min(len(x), on[-1] + int(0.02 * SR))].copy(); k = min(len(x), int(0.012 * SR)); x[-k:] *= np.linspace(1, 0, k)[:, None]; return x
def save(name, x, hit=0.0, peak=0.89):
    x = np.stack([x, x], 1) if x.ndim == 1 else x; x = tidy(ss.sosfilt(sos('high', 28), x, axis=0)); FX[name] = (x * peak / np.abs(x).max(), hit)
def rec(cid, a, b, speed=1.0, lo=60, hi=None, fi=.002, fo=.012, g=1.0):
    """A piece of a real recording: seconds a..b of clip `cid`; speed < 1 = slower and deeper like tape (small things become big ones)."""
    import soxr; x, sr = sf.read(REAL + cid + '.wav', dtype='float64'); x = x if x.ndim == 1 else x.mean(1); i = max(0, int((a - .02) * sr)); y = soxr.resample(x[i:int((b + .02) * sr)], sr * speed, SR, quality='VHQ'); y = y[int((a - i / sr) / speed * SR):][:int((b - a) / speed * SR)]
    y = np.concatenate([np.zeros(2400), y]); y = hp(y, lo)[2400:]; y = lp(y, hi) if hi else y; k = max(2, int(fi * SR)); y[:k] *= np.linspace(0, 1, k); k = min(len(y), max(2, int(fo * SR))); y[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2; return pk(y, g)
def lay(d, *parts):
    """Layer sounds on one track: parts = (sound, start time, gain)."""
    z = np.zeros(int(d * SR)); [put(z, y, t, g) for y, t, g in parts]; return z
def thud(f0, drop, tau, d=.3, at=.004): t = T(d); return np.sin(2 * np.pi * np.cumsum(f0 + drop * np.exp(-t * 30)) / SR) * np.exp(-t / tau) * np.minimum(1, t / at)

BED = [(212, .09, .7), (318, .08, 1.), (455, .07, 1.), (640, .055, .9), (905, .045, .8), (1210, .035, .6), (1690, .025, .4), (2480, .018, .25)]
def creak(dur, rate, body, amp, seed, rough=0.10, sharp=0.35):
    """Stick-slip friction: the joint sticks, slips, sticks... `rate(u)` slips per second. Slow = single dry ticks, fast = the squeal of a hinge."""
    r = np.random.default_rng(seed); n = int(dur * SR); ex = np.zeros(n); t = 0.004; wob = smooth(n, 7, r); big = 1.0
    while t < dur - 0.002:
        i = int(t * SR); u = t / dur; f = max(3.0, rate(u) * (1 + 0.035 * wob[i])); q = float(np.clip(70 / f, .10, 1.0)); big = 0.75 * big + 0.25 * r.uniform(1 - .65 * q, 1 + .5 * q)   # q: 1 = single ticks, 0.1 = steady squeal
        w = max(3, int(SR * min(0.0011, 0.22 / f) * r.uniform(1 - .3 * q, 1 + .3 * q))); s = np.concatenate([np.linspace(0, 1, w), -np.linspace(1, 0, max(2, int(w * sharp)))]) * big * r.uniform(1 - .2 * q, 1 + .2 * q)   # slow load, sudden release
        m = min(len(s), n - i); ex[i:i + m] += s[:m] * amp(u); t += (1 / f) * np.exp(r.normal(0, rough * q * (1.0 if q > .4 else .45)))
    ex = np.diff(ex, prepend=0); ex = pk(ex) + .5 * pk(np.diff(ex, prepend=0))                                                                       # the slip is an edge, not a bump: that is what makes wood squeak
    y = modal(ex, [(f * r.uniform(.98, 1.02), q * .42, g) for f, q, g in body], 0.25); y = pk(y) + 0.30 * pk(bp(np.concatenate([ex, np.zeros(len(y) - n)]), 700, 6500, 1))
    return np.tanh(pk(y) * 1.8)
def curve(*pts):                                                           # smooth curve through (u, value) points, values blended on a log scale
    x, v = zip(*pts); lv = np.log(np.maximum(v, 1e-4)); return lambda u: np.exp(np.interp(u, x, lv))

def grains(d, r, dens, lo, hi, amp):
    """Cloth: thousands of tiny fibre ticks whose density and level follow the movement."""
    n = int(d * SR); x = np.zeros(n); k = r.poisson(dens * d); pos = (r.random(k) * n).astype(int); u = pos / n; keep = r.random(k) < amp(u); np.add.at(x, pos[keep], (r.pareto(2.4, k) * r.choice([-1, 1], k))[keep].clip(-6, 6))
    y = bp(x, lo, hi, 1); nz = bp(r.normal(0, 1, n), lo * .7, hi * .8, 1); v = amp(np.linspace(0, 1, n)); return pk(y) * .75 + pk(nz * v ** 1.5) * .4

# ------------------------------------------------------------------------------------------------ tuned synthesis
# Settings found by a search over a few hundred variants, judged by a sound classifier trained on real recordings (YAMNet): it hears "Squeak, Door", "Breathing, Snoring", "Slap", "Knock".
R = np.random.default_rng
SQ = [(820, .05, .7), (1340, .05, 1), (2050, .04, 1), (2900, .03, .8), (3900, .02, .5)]
def b_hinge(p, seed=5):
    """Dry wood that squeaks: friction squeal through small high resonances plus slow ratchet ticks, no bass."""
    body = [(f * p['bs'], t * p['ts'], g) for f, t, g in SQ]; a = lambda u: np.sin(np.pi * np.clip(u, 0, 1)) ** .5 * (1 - p['am'] * (.5 + .5 * np.sin(2 * np.pi * p['ar'] * u + p['ap']))); y = creak(p['d'], curve(*zip(p['u'], p['r'])), body, a, seed, rough=p['jit'])
    if p['tick'] > 0: z = creak(p['d'], curve((0, p['tr'] * .6), (.5, p['tr'] * 1.5), (1, p['tr'] * .5)), [(f * 1.25, t * .5, g) for f, t, g in body], lambda u: np.sin(np.pi * np.clip(u, 0, 1)) ** .4, seed + 1, rough=.3); y = pk(y) + p['tick'] * pk(z)
    y = pk(hp(y, p['hpf'], 2)); return room(np.tanh(p['sat'] * y) / np.tanh(p['sat']), p['wet'], .45)
def b_rattle(p):
    """Air rattling through a dry throat, very close: about 25 slow pulses a second ring the mouth, breath in between. Loud from the very first sample."""
    r = R(78); d = .56; n = int(d * SR); ex = np.zeros(n); t = 0.0
    while t < d - .01: i = int(t * SR); ex[i] += r.uniform(.5, 1.3); j = i + int(r.uniform(.003, .007) * SR); ex[min(n - 1, j)] -= r.uniform(.2, .7); t += np.exp(r.normal(0, p['jit'])) / (p['r0'] + (p['r1'] - p['r0']) * t / d)
    F = [(430, .020, 1.), (820, .016, 1.1), (1350, .012, .9), (2450, .008, .6), (3500, .006, .35)]; y = pk(modal(ex, [(f * p['fs'], q * p['q'], g) for f, q, g in F], 0)); e = np.convolve(np.abs(y), np.ones(400) / 400, 'same'); nz = bp(r.normal(0, 1, n), 500, 4200, 1)
    y = y + p['br'] * pk(nz) * (.25 + e / e.max()); u = np.linspace(0, 1, n); return room(np.tanh(p['sat'] * pk(y)) * np.minimum(1, (1 - u) / .06) * (.85 + .15 * smooth(n, 5, r)), p['wet'], .4, pan=-.15)
def b_jaw(p):
    r=R(84); z=np.zeros(int(.45*SR)); J=[(265,.06,.45),(418,.06,.8),(743,.055,1.2),(1180,.045,1.3),(1960,.032,1.1),(2870,.022,.8),(4300,.012,.45)]
    for t0,f,g in ((0,1,1.),(.05,1.07,p['reb']),(.084,1.1,p['reb']*.4)): put(z,pk(modal(burst(p['bw'],r,200,14000),[(q*f*p['f'],tt*p['q'],a) for q,tt,a in J],.2)),t0,g)
    n=int(.02*SR); put(z,pk(bp(r.normal(0,1,n)*np.exp(-np.arange(n)/SR/.002),1500,9000,1)),0,p['ck']); t=T(.12); put(z,np.sin(2*np.pi*(115+60*np.exp(-t*40))*t)*np.exp(-t/.022),0,p['lo']); return room(np.tanh(pk(z)*p['sat']),p['wet'],p['rs'])
def one_flap(p,sd,g2=1.):
    r=R(sd); z=np.zeros(int(.42*SR)); n=int(.12*SR); e=np.arange(n)/SR; put(z,pk(lp(r.normal(0,1,n),420)*np.exp(-e/.024)*np.minimum(1,e/.004)),0,p['heel']); t=T(.14); put(z,np.sin(2*np.pi*(78+50*np.exp(-t*45))*t)*np.exp(-t/.028),0,p['lo'])
    put(z,pk(bp(r.normal(0,1,n),p['cl'],p['ch'],1)*np.exp(-e/p['ct'])*np.minimum(1,e/p['at'])),.052,p['cg']); put(z,pk(modal(burst(p['bw'],r,100,4000),[(q*p['ls'],tt*p['ld'],a) for q,tt,a in BED[:6]],.1)),.052,p['wood']); put(z,pk(bp(r.normal(0,1,n),p['cl']*1.5,p['ch']*1.3,1)*np.exp(-e/(p['ct']*.7))*np.minimum(1,e/.001)),.178,p['fg']*g2); put(z,grains(.2,r,3000,2000,7000,lambda u:np.sin(np.pi*u)),.08,p['fur']); return z
PRM = {
    'door': dict(d=0.62, u=[0, 0.2, 0.45, 0.75, 1], r=[10.28, 1241.82, 952.02, 1146.12, 187.78], bs=1.3942, ts=0.8069, am=0.6313, ar=16.316, ap=1.084, jit=0.0874, tick=0.5316, tr=26.8828, hpf=266.8673, sat=1.5896, wet=0.1768),
    'creak_1': dict(d=0.55, u=[0, 0.2, 0.45, 0.75, 1], r=[9.13, 1188.74, 874.65, 1187.93, 153.59], bs=2.1185, ts=0.7117, am=0.7535, ar=16.3157, ap=1.0837, jit=0.0479, tick=0.0, tr=27.488, hpf=380.0657, sat=2.9254, wet=0.1589),
    'creak_2': dict(d=0.55, u=[0, 0.2, 0.45, 0.75, 1], r=[9.0, 992.29, 1434.52, 1500.0, 66.63], bs=1.5675, ts=1.0642, am=0.4304, ar=12.5957, ap=1.0837, jit=0.0566, tick=0.0, tr=26.378, hpf=395.7532, sat=2.1117, wet=0.1425),
    'rattle': dict(r0=60.0, r1=36.4096, jit=0.1136, fs=1.4, q=0.9929, br=0.105, sat=1.1815, wet=0.3),
    'jaw': dict(reb=0.4922, bw=0.9876, f=0.6, q=0.2034, ck=0.6602, lo=0.1692, sat=1.0, wet=0.2193, rs=0.256),
    'flap': dict(heel=0.3821, lo=0.0, cl=900.0, ch=2760.2235, ct=0.03, at=0.0015, cg=1.3, bw=1.1607, ls=0.6854, ld=0.6328, wood=0.1442, fg=0.4659, fur=0.0981, wet=0.1493),
}
def both(a, b, g):
    """Two stereo sounds that start together: a plus g times b (each at full scale first)."""
    n = max(len(a), len(b)); z = np.zeros((n, 2)); z[:len(a)] += pk(a); z[:len(b)] += g * pk(b); return z

# ------------------------------------------------------------------------------------------------ real recordings
def make_real():
    # --- the first second: a throat rattles, the neck snaps round, the jaw falls open. "snap" is used again for Mom in the last second, same file, same level
    q = both(b_rattle(PRM['rattle']), room(rec('426229', .35, .90, 1, 140, fi=.003, fo=.05), .10, pan=-.15), .28); k = int(.008 * SR); q[:k] *= np.sin(np.linspace(0, np.pi / 2, k))[:, None] ** 2; save('throat_rattle', q)                 # 8 ms soft start: the loop point must not click
    save('snap', room(lay(.30, (rec('402759', .036, .074, 1, 250), 0, 1.), (rec('402759', .247, .290, 1.06, 250), .042, .8), (rec('144159', .303, .44, .95, 180, fo=.03), .084, 1.), (thud(105, 170, .012, .06, .001), .084, .5)), .10, .34, pan=-.1))
    save('jaw_drop', room(lay(.32, (rec('248258', .66, .85, 1.5, 250, fi=.004, fo=.03), 0, 1.), (rec('160828', 1.45, 1.62, 1.3, 250, fi=.004, fo=.03), 0, .5), (rec('418853', .945, 1.02, 1.25, 400, fo=.02), .086, .9), (rec('402759', .036, .066, .85, 300), .086, .5)), .10, .34, pan=-.1))      # old floorboard, cracks, then spit and teeth
    # --- doors and wood
    save('door_slam', room(grit(lay(.95, (rec('406628', .895, 1.0, 1, 200, 5000), 0, .22), (rec('406625', 1.16, 1.90, 1, 50, fo=.1), .10, .9), (rec('406628', 1.505, 2.1, 1, 55, fo=.1), .10, .7), (thud(50, 60, .085, .4), .10, .30)), .3, 3), .14, .45, pan=-.3), .10, .95)      # two real doors at once, the handle rattles first
    q = b_hinge(PRM['door'], 21); z = np.zeros((int(1.6 * SR), 2)); z[:len(q)] += pk(q); w = room(rec('406628', .895, .96, .75, 150), .25, .5, pan=-.35); i = int(.60 * SR); z[i:i + len(w)] += .5 * w[:len(z) - i]; save('door_creak', z)                                              # 0.6 s of dry hinge, then the door stops with a tock
    save('creak_1', b_hinge(PRM['creak_1'], 5)); save('creak_2', b_hinge(PRM['creak_2'], 5))
    save('fingers_tap', room(rec('431535', .06, .58, 1, 200, fo=.03), .15, pan=.3))
    # --- bones and throat of the monster
    save('neck_creak', room(rec('160828', 1.25, 2.08, .95, 200, fi=.02, fo=.1), .16, pan=.15)); save('neck_crack', room(lay(.3, (rec('402759', .036, .076, .8, 220), 0, 1.), (rec('402759', .247, .300, .85, 220), .072, .8)), .16, pan=.15))
    save('monster_groan', room(rec('396048', .36, 1.10, .80, 50, fi=.07, fo=.38), .26, .6, pan=.1))
    save('jaw_clack', both(b_jaw(PRM['jaw']), room(rec('320456', .06, .25, .9, 120), .12, .4), .4), 0, .95)
    save('gulp', room(rec('418853', 1.935, 2.17, 1, 110, fo=.03), .06)); save('gulp_quick', room(rec('418853', .945, 1.10, 1, 110, fo=.03), .06)); save('deep_gulp', room(grit(rec('418853', 1.93, 2.18, .72, 60, fo=.05), .45, 4, 380, 2400), .16, .5))
    # --- feet
    st = {1: .10, 2: .522, 3: .902, 4: 1.372, 5: 1.872, 7: 2.952, 8: 3.492}; sl = lambda k, sp=1.0, d=.105, hi=None, lo=90: rec('388518', st[k], st[k] + d, sp, lo, hi, fo=.05)
    for n, (k, hi) in enumerate(((3, None), (7, None), (4, None), (2, 3000))): x = one_flap(PRM['flap'], 101 + n, (1, .9, 1.1, .7)[n]); x = lp(x, hi) if hi else x; save(f'slipper_flap_{n + 1}', room(lay(.45, (x, 0, 1.), (sl(k, .9, hi=hi), .046, .6)), .16, .42, pan=(-.12, .1, -.05, .06)[n]), .052)       # soft heel, the sole claps the floor (real slipper + tuned slap), then it flaps back against her heel
    for n, k in enumerate((8, 1, 5)): save(f'step_{n + 1}', room(sl(k, 1.08, .09), .14, pan=(-.45, -.35, -.25)[n]), .004)
    for n, (a, b) in enumerate(((1.034, 1.20), (2.004, 2.17), (2.924, 3.11))): save(f'slipper_tap_{n + 1}', room(grit(lay(.26, (rec('360462', a, b, .97, 90, fo=.06), 0, 1.), (sl((3, 5, 7)[n], .95, .07), 0, .45)), .25, 3), .20, .48, pan=.05), .006)
    save('dad_land', room(grit(lay(.45, (rec('148796', 4.655, 4.92, .9, 70, fo=.08), .0, 1.), (sl(4, .9), .018, .5), (thud(62, 60, .035, .2), 0, .35)), .3, 3), .16, pan=-.2), .010)
    save('foot_shuffle', room(lay(.5, (rec('273384', 1.88, 2.40, 1.3, 180, fi=.03, fo=.08), 0, 1.), (rec('418853', .95, 1.10, .9, 200), .06, .35), (rec('418853', 2.80, 2.95, .8, 200), .24, .4)), .12, pan=.15))
    # --- blankets and beds
    for n, q in enumerate((1.0, .92)): save(f'blanket_whoosh_{n + 1}', room(grit(lay(.75, (rec('389170', .122, .47, q, 90, fo=.08), 0, .75), (rec('389999', .848, 1.30, q, 60, 5200, fi=.004, fo=.2), .074, 1.), (thud(56, 60, .06, .3, .007), .10, .35)), .3, 3, 300, 1800), .10), .10, .92)
    save('blanket_dive', room(lay(.7, (rec('389170', .122, .47, 1.1, 120, 4500, fo=.08), 0, .6), (rec('346694', .466, .95, 1, 60, 3000, fo=.15), .06, .8)), .08), .022)
    save('mom_arrives', room(lay(.7, (rec('280205', 2.30, 2.70, 1, 150, 5000, fi=.08, fo=.15), 0, 1.), (lp(thud(58, 40, .05, .25, .012), 420), .17, .5)), .08, pan=-.25))
    for n, (a, b) in enumerate(((2.30, 2.75), (.55, .95), (3.15, 3.65))): save(f'cloth_rustle_{n + 1}', room(rec('280205', a, b, 1.1, 250, fi=.05, fo=.12), .08, pan=(-.2, .2, 0)[n]))
    # --- people (never on top of a word): Noob's gasp, scared breathing under the blanket, Mom's angry breath through the nose
    save('gasp_noob', room(rec('188209', 2.735, 3.022, 1, 180, fi=.01, fo=.012), .08, pan=-.1)); save('breath_1', room(rec('151919', .25, .66, 1.3, 220, 9000, fi=.05, fo=.08), .02, pan=.12)); save('breath_2', room(rec('434548', 2.245, 2.505, 1, 220, 9000, fi=.02, fo=.06), .02, pan=-.12)); save('mom_huff', room(rec('377736', .885, 1.155, 1, 160, 9000, fi=.02, fo=.12), .05, pan=.05))

# ------------------------------------------------------------------------------------------------ air, rubber, glass (synthesised)
def make_air():
    r = np.random.default_rng(51); w = pk(sweep_noise(.40, lambda u: 380 * 6.5 ** (np.sin(np.pi * np.clip(u * 1.02, 0, 1)) ** 1.3), 1.5, r, lambda u: np.sin(np.pi * u ** 1.6) ** 1.6)); z = np.zeros(int(.72 * SR)); h = .33
    put(z, w, 0, .85); t = T(.11); f = 255 + 760 * np.clip(t / .034, 0, 1) ** 1.6; cup = np.tanh(2.2 * chirp(f, np.minimum(1, t / .002) * np.exp(-np.maximum(0, t - .02) / .017)))       # the suction cup lets go: thwOP
    put(z, cup, h, 1.0); put(z, pk(bp(r.normal(0, 1, 1700) * np.exp(-np.arange(1700) / 260), 500, 5200, 1)), h + .001, .45)
    t = T(.26); put(z, np.tanh(1.6 * np.sin(2 * np.pi * np.cumsum(215 + 24 * np.sin(2 * np.pi * 17 * t)) / SR)) * np.exp(-t / .07) * (.5 + .5 * np.sin(2 * np.pi * 17 * t)), h + .05, .33)     # rubber wobble
    save('hero_whoosh', room(z, .14, pan=.1), h, .9)
    # the plunger goes limp: breathy slide whistle that sinks and gives up, then the rubber flops over (long and quick version)
    for nm, d, fa, fb in (('plunger_droop', .74, 1580, 430), ('plunger_droop_quick', .27, 1350, 480)):
        r = np.random.default_rng(52); n = int(d * SR); u = np.linspace(0, 1, n); f = fa * (fb / fa) ** (u ** 1.25) * (1 + .012 * np.sin(2 * np.pi * 6.3 * u * d) * (u > .15)); a = np.minimum(1, u * d / .02) * (1 - .45 * u) * np.minimum(1, (1 - u) / .06)
        ph = 2 * np.pi * np.cumsum(f) / SR; tone = np.sin(ph) + .16 * np.sin(2 * ph + .4) + .10 * np.sin(3 * ph); br = sweep_noise(d, lambda q: fa * (fb / fa) ** (q ** 1.25), 7, r, lambda q: 1 + 0 * q); br2 = bp(r.normal(0, 1, n), 1200, 7000, 1)
        y = (tone * (1 + .10 * smooth(n, 14, r)) * .8 + pk(br) * .5 + pk(br2) * .07) * a; z = np.zeros(int((d + .41) * SR)); put(z, y, 0, .75)
        t = T(.2); put(z, np.tanh(2 * np.sin(2 * np.pi * np.cumsum(170 + 150 * np.exp(-t * 28)) / SR)) * np.exp(-t / .035), d + .01, .75); put(z, pk(lp(r.normal(0, 1, 2600) * np.exp(-np.arange(2600) / 420), 1500)), d + .01, .5)
        t = T(.12); put(z, np.tanh(2 * np.sin(2 * np.pi * np.cumsum(150 + 90 * np.exp(-t * 30)) / SR)) * np.exp(-t / .025), d + .125, .3); save(nm, room(z, .12, pan=.05), 0.0, .75)
    # eyes snapping to one side: two tiny glass balls clicking in wet sockets
    def eyes(sd, f=1.0, pre=.035):
        r = np.random.default_rng(sd); z = np.zeros(int(.42 * SR)); put(z, pk(sweep_noise(pre + .004, lambda u: 1800 * f + 5200 * f * u, 2.5, r, lambda u: u ** 3)), 0, .20)
        for dt, k, g in ((0, 1.0, 1.0), (.021, 1.127, .6)):
            ex = burst(.35, r, 2000, 18000); put(z, pk(modal(ex, [(2930 * f * k, .13, 1), (4710 * f * k, .10, .75), (7090 * f * k, .07, .55), (10300 * f * k, .04, .3)], .3)), pre + dt, g)
        t = T(.018); put(z, np.sin(2 * np.pi * np.cumsum((900 - 480 * t / .018) * f) / SR) * np.hanning(len(t)), pre - .004, .42); return z
    save('eyes_snap', room(eyes(61), .16, pan=.15), .035, .8)
    for k, (f, p) in enumerate(((1.12, -.35), (.86, 0.), (.55, .4))): save(f'eyes_slide_{k + 1}', room(eyes(62 + k, f), .14, pan=p), .035, .7)                                      # Noob, Dad, monster
    # eyes popping wide: rubbery stretch up, two glass balls knock at the top
    r = np.random.default_rng(68); z = np.zeros(int(.45 * SR)); t = T(.085); u = t / t[-1]; put(z, np.tanh(2 * chirp(210 + 520 * u ** 1.6, np.sin(np.pi * np.minimum(1, u * 1.05)) ** .6)), 0, .55); put(z, pk(sweep_noise(.085, lambda u: 500 + 2500 * u, 3, r, lambda u: u ** 1.5)), 0, .25)
    for dt, k, g in ((.08, 1.0, 1.0), (.108, 1.19, .8)): put(z, pk(modal(burst(.4, r, 1500, 16000), [(1720 * k, .12, 1), (2790 * k, .1, .8), (4310 * k, .07, .5), (6900 * k, .045, .3)], .3)), dt, g)
    save('eyes_wide', room(z, .14), .08, .75)
    # Mom looks up: something cold and thin is drawn, very quiet
    r = np.random.default_rng(69); z = np.zeros(int(.75 * SR)); put(z, pk(sweep_noise(.12, lambda u: 2600 + 5200 * u, 4, r, lambda u: u ** 1.4 * np.minimum(1, (1 - u) / .08))), 0, .5)
    put(z, pk(modal(np.concatenate([burst(.5, r, 2500, 18000), bp(r.normal(0, 1, 2400), 4000, 14000) * np.linspace(.06, 0, 2400)]), [(3170, .5, 1), (4390, .42, .8), (6120, .33, .6), (8010, .22, .4), (10900, .13, .2)], .5)), .115, 1.); save('look_shing', room(z, .22, .6), .115, .6)
    # crash zoom: air sucked towards the face, then a dull bump
    r = np.random.default_rng(66); z = np.zeros(int(.62 * SR)); put(z, pk(sweep_noise(.27, lambda u: 260 * 15 ** u, 1.4, r, lambda u: u ** 2.2 * np.minimum(1, (1 - u) / .03))), 0, .9)
    t = T(.3); put(z, np.tanh(2.5 * np.sin(2 * np.pi * np.cumsum(62 + 110 * np.exp(-t * 34)) / SR)) * np.exp(-t / .06), .26, .8); put(z, pk(bp(r.normal(0, 1, 1900) * np.exp(-np.arange(1900) / 330), 200, 2600, 1)), .26, .35)
    save('crash_zoom', room(grit(z, .6), .16), .26, .85)
    # the word on the screen flips over: a thick paper card, not a beep
    r = np.random.default_rng(67); z = np.zeros(int(.2 * SR)); put(z, pk(sweep_noise(.055, lambda u: 1300 + 2600 * u, 1.3, r, lambda u: np.sin(np.pi * u))), 0, .6); put(z, pk(bp(r.normal(0, 1, 900) * np.exp(-np.arange(900) / 110), 700, 6000, 1)), .055, 1.)
    put(z, pk(modal(burst(.7, r, 400, 9000), [(820, .02, 1), (1500, .015, .7)], .04)), .055, .5); save('text_flip', room(z, .08), .055, .7)

# ------------------------------------------------------------------------------------------------ teeth, mud, pillow (synthesised)
def make_small():
    # teeth: small ones (Noob, Dad) and the monster's big ones. 2.6 s long, the mix cuts them to the shot
    def teeth(sd, f, rate, d=2.6):
        r = np.random.default_rng(sd); z = np.zeros(int((d + .1) * SR)); t, k = .0, 0; env = np.clip(.72 + .4 * smooth(len(z), 2.2, r), .12, 1.15)
        while t < d:
            q = f * (1.0 if k % 2 else 1.16) * r.uniform(.97, 1.03); y = pk(modal(burst(.4, r, 900, 14000), [(1480 * q, .02, 1), (2360 * q, .016, .9), (3720 * q, .012, .6), (5600 * q, .008, .35)], .05)); put(z, y, t, env[int(t * SR)] * r.uniform(.65, 1)); k += 1
            t += np.exp(r.normal(0, .09)) / rate + (r.uniform(.05, .13) if r.random() < .07 else 0)
        return z
    save('teeth_noob', room(teeth(81, 1.12, 15.5), .07, pan=-.35), 0.0, .7); save('teeth_dad', room(teeth(82, .8, 12.5), .07, pan=.05), 0.0, .7); save('teeth_monster', room(teeth(83, .40, 9.5), .12, pan=.4), 0.0, .8)
    # muddy toes curl on the floor: small wet bubbles in thick mud
    r = np.random.default_rng(85); z = np.zeros(int(.5 * SR)); put(z, pk(sweep_noise(.3, lambda u: 480 + 500 * np.sin(np.pi * u * 2) ** 2, 2.2, r, lambda u: np.sin(np.pi * u) ** 1.2 * (.6 + .4 * np.sin(2 * np.pi * 13 * u) ** 2))), 0, .5)
    for t0 in np.sort(r.uniform(.02, .33, 11)): d = r.uniform(.02, .05); t = T(d); f0 = r.uniform(260, 850); put(z, chirp(f0 * (1 + 1.1 * (t / d) ** 2), np.sin(np.pi * t / d) ** .8), t0, r.uniform(.25, .8))
    save('mud_squish', room(z, .12), 0.0, .8)

    r = np.random.default_rng(98); z = np.zeros(int(.9 * SR))                                                                                       # Noob's head rubs left - right - left on the pillow
    for k, t0 in enumerate((0, .25, .5)): put(z, grains(.21, r, 5200, 700 + 120 * k, 4200, lambda u: np.sin(np.pi * u) ** 1.2), t0, (1, .85, .7)[k])
    save('head_shake', room(z, .06, pan=-.3), .02, .6)

# ------------------------------------------------------------------------------------------------ the room at night (made to the exact length, loops without a seam)
def room_tone(dur, seed=7, cricket=True, cricket_off=(), chirps=()):
    """Quiet night bedroom: soft low air plus one far cricket behind the window. cricket_off = [(from, to), ...]: it goes quiet when something scary is there. chirps = [(time, gain)]: extra chirps on cue."""
    r = np.random.default_rng(seed); n = int(round(dur * SR)); f = np.fft.rfftfreq(n, 1 / SR); out = np.zeros((n, 2)); shape = (1 / np.maximum(f, 45) ** .9) * (f > 38) / (1 + (f / 2600) ** 4) ** .5
    com = r.normal(0, 1, len(f)) + 1j * r.normal(0, 1, len(f))
    for c in range(2): own = r.normal(0, 1, len(f)) + 1j * r.normal(0, 1, len(f)); x = np.fft.irfft((com * .6 + own * .8) * shape, n); out[:, c] = x / x.std()                      # noise built in the frequency domain is periodic: no seam
    out *= .0030
    if cricket:
        ck = np.zeros(n); t0 = .18
        while t0 < dur - .25:
            if not any(a - .05 < t0 < b for a, b in cricket_off):
                for j in range(r.integers(3, 5)): d = .017; t = T(d); put(ck, chirp((4310 + r.normal(0, 18)) * (1 - .02 * t / d), np.sin(np.pi * t / d) ** .8), t0 + j * .034, (.6, .85, 1, .9)[j] * r.uniform(.85, 1.1))
            t0 += r.uniform(.62, .98)
        for t1, g1 in chirps:                                              # the cricket in the awkward silence
            for j in range(3): d = .017; t = T(d); put(ck, chirp(4310 * (1 - .02 * t / d), np.sin(np.pi * t / d) ** .8), t1 + j * .036, g1 * (.7, .9, 1)[j])
        far = lp(ck, 5200, 1); ir = room_ir(.9, 17, 4200, .012); w = np.stack([np.real(np.fft.ifft(np.fft.fft(far) * np.fft.fft(np.pad(ir[:, c], (0, max(0, n - len(ir))))[:n]))) for c in range(2)], 1); w[:, 1] *= 1.25; w[:, 0] *= .7
        out += np.stack([far * .35, far * .6], 1) * .011 + w * .016
    return out

SOFT = dict(mud_squish=.035, creak_1=.085, monster_groan=.050, neck_creak=.045, deep_gulp=.030, mom_arrives=.045)      # these swell in: start them a little earlier so that the ear hears them on the frame
def build():
    os.makedirs(OUT, exist_ok=True); [os.remove(OUT + '/' + f) for f in os.listdir(OUT) if f.endswith('.wav')]; make_real(); make_air(); make_small(); idx = {}
    for k, (x, h) in FX.items(): sf.write(f'{OUT}/{k}.wav', x.astype(np.float32), SR, subtype='PCM_16'); idx[k] = dict(hit=SOFT.get(k, h), len=round(len(x) / SR, 3))
    json.dump(idx, open(OUT + '/index.json', 'w'), indent=1); print(len(FX), 'effects ->', OUT); return idx

def sheet(path=OUT + '/_sheet.png'):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    names = list(FX); c = 6; rws = -(-len(names) // c); fig, ax = plt.subplots(rws, c, figsize=(c * 3.1, rws * 2.1)); ax = ax.ravel()
    for a in ax[len(names):]: a.axis('off')
    for a, k in zip(ax, names):
        m = FX[k][0].mean(1); f, t, S = ss.spectrogram(m, SR, nperseg=512, noverlap=448, nfft=2048); a.pcolormesh(t, f, 10 * np.log10(S + 1e-12), vmin=-95, vmax=-35, shading='auto', cmap='magma'); a.set_yscale('symlog', linthresh=400, linscale=.6); a.set_ylim(50, 16000)
        a.axvline(FX[k][1], color='c', lw=.6); a.set_title(f'{k} {len(m) / SR:.2f}s', fontsize=8); a.tick_params(labelsize=5)
    plt.tight_layout(); plt.savefig(path, dpi=70); print(path)

if __name__ == '__main__':
    build()
    if 'sheet' in sys.argv: sheet()
