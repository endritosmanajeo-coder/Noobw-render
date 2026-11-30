"""Ep2 original SFX + music (numpy synthesis): stadium crowd, whistle, kick, goal horn, cheer, record scratch, slow-mo, hype beat."""
import numpy as np, soundfile as sf
SR = 44100; rng = np.random.default_rng(11)
def t(d): return np.arange(int(SR*d))/SR
def env(n, a=0.005, r=0.1):
    e = np.ones(n); na, nr = int(a*SR), min(int(r*SR), n)
    if na: e[:na] = np.linspace(0, 1, na)
    e[n-nr:] *= np.linspace(1, 0, nr); return e
def lp(x, k):
    from scipy.signal import lfilter
    return lfilter([k], [1, k-1], x)
def bp(x, lo, hi):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def sweep(f0, f1, d): f = np.geomspace(f0, f1, int(SR*d)); return np.sin(2*np.pi*np.cumsum(f)/SR)
def norm(x, p=.9): return x/(np.abs(x).max()+1e-9)*p
def hz(m): return 440*2**((m-69)/12)
S = {}
d = 40; n = rng.standard_normal(int(SR*d)); murmur = bp(n, 300, 2500)*(0.6+0.4*lp(np.abs(rng.standard_normal(int(SR*d))), 0.0005)*8)
S["crowd"] = murmur
S["cheer"] = bp(rng.standard_normal(int(SR*3.5)), 400, 4000)*np.concatenate([np.linspace(0, 1, int(SR*.3)), np.ones(int(SR*2)), np.linspace(1, 0, int(SR*1.2))])
S["groan"] = bp(rng.standard_normal(int(SR*2)), 200, 1200)*np.linspace(1, 0, int(SR*2))*(1+0.3*np.sin(2*np.pi*3*t(2)))
x = t(0.9); S["whistle"] = np.sin(2*np.pi*(2900+120*np.sign(np.sin(2*np.pi*28*x)))*x)*env(len(x), .01, .1)*(1+.2*rng.standard_normal(len(x)))
S["kick"] = (sweep(180, 50, .18)+.5*bp(rng.standard_normal(int(SR*.18)), 800, 5000))*np.exp(-t(.18)*22)
S["bonk"] = (sweep(600, 180, .25)+.5*bp(rng.standard_normal(int(SR*.25)), 300, 3000))*np.exp(-t(.25)*14)
S["post"] = sum(np.sin(2*np.pi*f*t(1.2))*np.exp(-t(1.2)*k) for f, k in ((880, 4), (1320, 5), (1975, 7)))  # crossbar clang
S["thud"] = (sweep(120, 40, .3)+.3*bp(rng.standard_normal(int(SR*.3)), 100, 800))*np.exp(-t(.3)*12)
S["horn"] = sum(np.sign(np.sin(2*np.pi*f*t(1.6)))*.3 for f in (233, 294, 349))*env(int(SR*1.6), .03, .3)
S["whoosh"] = bp(rng.standard_normal(int(SR*.5)), 500, 5000)*np.sin(np.linspace(0, np.pi, int(SR*.5)))
S["slowmo"] = sweep(400, 60, 1.0)*np.linspace(1, .2, int(SR*1.0))+.4*bp(rng.standard_normal(int(SR)), 100, 600)
S["scratch"] = bp(rng.standard_normal(int(SR*.45)), 600, 3000)*np.abs(np.sin(2*np.pi*7*t(.45)))
S["sting67"] = np.concatenate([(sweep(160, 45, .2)*np.exp(-t(.2)*10)), np.zeros(int(SR*.12)), (sweep(160, 45, .25)*np.exp(-t(.25)*8))])
S["riser"] = sweep(150, 1400, 1.4)*np.linspace(0, 1, int(SR*1.4))**2
S["pop"] = sweep(300, 1200, .08)*env(int(SR*.08), r=.05)
S["boing"] = sweep(180, 620, .35)*env(int(SR*.35), r=.2)
S["win"] = np.concatenate([np.sign(np.sin(2*np.pi*hz(m)*t(.1 if i < 3 else .5)))*.4*env(int(SR*(.1 if i < 3 else .5)), r=.05) for i, m in enumerate((72, 76, 79, 84))])
S["spin"] = sweep(500, 1600, .6)*np.abs(np.sin(2*np.pi*10*t(.6)))*.6
for k, v in S.items(): sf.write(f"audio/{k}.wav", norm(v, .85 if k != "crowd" else .5).astype(np.float32), SR)
# hype stadium beat (original): 140 bpm, 4-on-floor + claps + bass + chant-like square hook
B = 60/140; bars = 20; N = int(bars*4*B*SR)+SR; mix = np.zeros(N)
def put(s, at): i = int(at*SR); j = min(N, i+len(s)); mix[i:j] += s[:j-i]
prog = [57, 57, 53, 55]; hook = [[69, None, 72, None, 74, 72, None, 69], [69, None, 72, None, 76, 74, 72, None], [65, None, 69, None, 72, 69, None, 65], [67, None, 71, None, 74, 72, 71, None]]
for bar in range(bars):
    b0 = bar*4*B; r = prog[bar % 4]
    for k in range(4): put(sweep(160, 45, .2)*np.exp(-t(.2)*16)*.9, b0+k*B)
    for k in (1, 3): put(bp(rng.standard_normal(int(SR*.12)), 900, 6000)*np.exp(-t(.12)*30)*.5, b0+k*B)
    for k in range(8): put(bp(rng.standard_normal(int(SR*.04)), 6000, 12000)*np.exp(-t(.04)*80)*.15, b0+k*B/2)
    for k in range(8): d_ = B/2*.9; put(np.sign(np.sin(2*np.pi*hz(r-24)*t(d_)))*.25*env(int(d_*SR), r=.03), b0+k*B/2)
    for s, m in enumerate(hook[bar % 4]):
        if m: d_ = B/2*.85; put(np.sign(np.sin(2*np.pi*hz(m)*t(d_)))*(0.5+0.5*np.sign(np.sin(2*np.pi*hz(m)*2*t(d_))))*.12*env(int(d_*SR), r=.05), b0+s*B/2)
mix = norm(mix, .8); sf.write("audio/music_hype.wav", mix.astype(np.float32), SR)
print("ok", list(S))
