"""Original Noob W music + Roblox-style SFX, pure numpy synthesis (no samples, nothing claimable)."""
import numpy as np, soundfile as sf, os
SR = 44100; os.makedirs("audio", exist_ok=True)
rng = np.random.default_rng(7)
def t(d): return np.arange(int(SR*d))/SR
def env(n, a=0.005, r=0.1, s=1.0):
    e = np.ones(n)*s; na, nr = int(a*SR), min(int(r*SR), n)
    e[:na] = np.linspace(0, s, na) if na else e[:na]; e[n-nr:] *= np.linspace(1, 0, nr); return e
def sq(f, d, duty=0.5): x = t(d); return np.where((x*f) % 1 < duty, 1.0, -1.0)
def tri(f, d): x = t(d); return 2*np.abs(2*((x*f) % 1)-1)-1
def sine(f, d): return np.sin(2*np.pi*f*t(d))
def sweep(f0, f1, d, shape=sine):
    x = t(d); f = np.geomspace(f0, f1, len(x)); return np.sin(2*np.pi*np.cumsum(f)/SR)
def noise(d): return rng.uniform(-1, 1, int(SR*d))
def hz(m): return 440*2**((m-69)/12)
def lp(x, k=0.15):
    y = np.zeros_like(x); a = 0
    for i, v in enumerate(x): a += k*(v-a); y[i] = a
    return y
def norm(x, p=0.9): return x/(np.max(np.abs(x))+1e-9)*p

# ---------- SFX ----------
S = {}
S["boing"] = sweep(180, 620, .35)*env(int(.35*SR), r=.2)*(1+.4*sine(18, .35))
S["coin"] = np.concatenate([sq(hz(83), .07, .5)*env(int(.07*SR), r=.01), sq(hz(88), .3, .5)*env(int(.3*SR), r=.28)])*.5
S["bloop"] = sweep(900, 250, .12)*env(int(.12*SR), r=.08)
S["click"] = noise(.015)*env(int(.015*SR), r=.012)*.8
S["pop"] = sweep(300, 1200, .08)*env(int(.08*SR), r=.05)
S["whoosh"] = lp(noise(.45), .08)*np.sin(np.linspace(0, np.pi, int(.45*SR)))*3
S["bonk"] = (sweep(520, 160, .25)+.6*lp(noise(.25), .3))*env(int(.25*SR), a=.001, r=.22)
S["snap"] = np.concatenate([noise(.02)*1.0, (sq(140, .3, .3)*.5+noise(.3)*.3)*env(int(.3*SR), r=.28)])
S["crack"] = np.concatenate([noise(.03), np.zeros(int(.05*SR)), noise(.04)*.8, np.zeros(int(.04*SR)), lp(noise(.2), .4)*env(int(.2*SR), r=.18)])
S["sparkle"] = sum(np.pad(sine(hz(84+i*3), .25)*env(int(.25*SR), r=.24)*.3, (int(i*.06*SR), int((5-i)*.06*SR))) for i in range(6))
S["sad"] = np.concatenate([sq(hz(m), d, .3)*env(int(d*SR), r=.05)*.4*(1+.03*sine(6, d)) for m, d in [(55, .35), (54, .35), (53, .35), (52, 1.0)]])
win = [72, 76, 79, 84]; S["win"] = np.concatenate([sq(hz(m), .1 if i < 3 else .5, .25)*env(int((.1 if i < 3 else .5)*SR), r=.06)*.45 for i, m in enumerate(win)])
S["oof"] = sweep(330, 140, .28, )*env(int(.28*SR), r=.15)*np.sign(sine(30, .28)+.3)*.6  # original "oof-like" drop, not the Roblox sample
S["riser"] = sweep(150, 1500, 1.2)*np.linspace(0, 1, int(1.2*SR))**2*.6 + lp(noise(1.2), .2)*np.linspace(0, 1, int(1.2*SR))*.5
S["ding"] = (sine(hz(88), 1.0)+.4*sine(hz(100), 1.0))*np.exp(-t(1.0)*5)*.6
S["thud"] = (sweep(120, 40, .25)+.3*lp(noise(.25), .1))*env(int(.25*SR), a=.001, r=.2)
for k, v in S.items(): sf.write(f"audio/sfx_{k}.wav", norm(v, .85).astype(np.float32), SR)

# ---------- MUSIC ----------
BPM = 128; B = 60/BPM; ST = B/4
def track(bars, prog, lead_pat, bass_on=True, drums=True, lead_vol=.22, wave="sq", swing=0.0):
    n = int(bars*4*B*SR)+SR; mix = np.zeros(n)
    def put(sig, start):
        i = int(start*SR); j = min(n, i+len(sig)); mix[i:j] += sig[:j-i]
    for bar in range(bars):
        root = prog[bar % len(prog)]; b0 = bar*4*B
        if drums:
            for k in range(4): put((sweep(160, 45, .18)*np.exp(-t(.18)*18))*.9, b0+k*B)  # kick
            for k in (1, 3): put(lp(noise(.15), .5)*np.exp(-t(.15)*25)*.45 + tri(220, .15)*np.exp(-t(.15)*30)*.3, b0+k*B)  # snare
            for k in range(8): put(noise(.04)*np.exp(-t(.04)*90)*(.16 if k % 2 else .1), b0+k*B/2+(swing*ST if k % 2 else 0))
        if bass_on:
            for k, off in enumerate([0, 0, 12, 0, 7, 0, 12, 7]):
                d = B/2*.9; put(tri(hz(root-24+off), d)*env(int(d*SR), r=.03)*.5, b0+k*B/2)
        # chord stabs (offbeat), major/minor by table
        third = 4 if root % 12 in (0, 5, 7) else 3
        for k in range(4):
            d = B/4; ch = sum(sq(hz(root+i), d, .25) for i in (0, third, 7))*env(int(d*SR), r=.04)*.06
            put(ch, b0+k*B+B/2)
        for step, m in enumerate(lead_pat[bar % len(lead_pat)]):
            if m is None: continue
            d = ST*1.8; w = sq(hz(m), d, .5) if wave == "sq" else tri(hz(m), d)
            vib = 1
            put(w*env(int(d*SR), r=.05)*lead_vol, b0+step*ST)
    return mix
_ = None
# catchy original 8-bar hook in C major (C-G-Am-F)
hook = [
    [72, _, 76, _, 79, _, 76, _, 81, _, 79, _, 76, _, 74, _],
    [74, _, 71, _, 74, _, 79, _, 77, _, 76, _, 74, _, _, _],
    [72, _, 76, _, 79, _, 84, _, 83, _, 81, _, 79, _, 76, _],
    [77, _, 76, _, 74, _, 72, _, 74, _, _, 72, _, _, _, _],
]
prog = [60, 55, 57, 53]
main = track(16, prog, hook)
# sneaky version (heist part): minor, no drums first half, pizzicato triangles
sneak_pat = [[60, _, _, 63, _, _, 67, _, 66, _, 67, _, _, _, 63, _], [62, _, _, 65, _, _, 68, _, 67, _, 65, _, 62, _, _, _]]
sneak = track(8, [57, 53, 55, 52], sneak_pat, drums=False, lead_vol=.25, wave="tri")
for nm, x in [("music_main", main), ("music_sneak", sneak)]:
    x = norm(x, .8); fade = int(.5*SR); x[-fade:] *= np.linspace(1, 0, fade)
    sf.write(f"audio/{nm}.wav", np.stack([x, x], 1).astype(np.float32), SR)
print("done", list(S))
