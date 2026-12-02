import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 44100; rng = np.random.default_rng(7)
def t(d): return np.arange(int(SR*d))/SR
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def lp(x, hi): return sosfilt(butter(2, hi, "lowpass", fs=SR, output="sos"), x)
def norm(x, p=.85): return x/(np.abs(x).max()+1e-9)*p
def hz(m): return 440*2**((m-69)/12)
S = {}
# metal shutter: rattle roll + big slam
roll = bp(rng.standard_normal(int(SR*.45)), 600, 5000)*(0.5+0.5*np.sign(np.sin(2*np.pi*38*t(.45))))*np.linspace(.3, 1, int(SR*.45))
slam = (lp(rng.standard_normal(int(SR*.6)), 400)*3+bp(rng.standard_normal(int(SR*.6)), 1500, 7000)*.8+np.sin(2*np.pi*70*t(.6))*1.2)*np.exp(-t(.6)*9)
S["shutter"] = np.concatenate([roll, slam])
S["stamp"] = (lp(rng.standard_normal(int(SR*.35)), 250)*4+np.sin(2*np.pi*90*t(.35))*1.5)*np.exp(-t(.35)*18)
S["approved"] = np.concatenate([sum(np.sin(2*np.pi*hz(m)*t(.14)) for m in (76, 83))*np.exp(-t(.14)*6), sum(np.sin(2*np.pi*hz(m)*t(.6)) for m in (81, 88))*np.exp(-t(.6)*5)])*.5
S["buzzer"] = np.sign(np.sin(2*np.pi*110*t(.7)))*.4*np.minimum(1, t(.7)*50)*np.minimum(1, (0.7-t(.7))*20)
x = t(30); S["hum"] = (np.sin(2*np.pi*60*x)+.4*np.sin(2*np.pi*120*x)+.15*np.sin(2*np.pi*180*x))*.3+lp(rng.standard_normal(len(x)), 500)*.05
fl = np.zeros(int(SR*1.2)); 
for a, b in ((0, .08), (.2, .25), (.4, .55), (.7, .74), (.9, 1.1)): fl[int(a*SR):int(b*SR)] = 1
S["flicker"] = (np.sign(np.sin(2*np.pi*120*t(1.2)))*.5+bp(rng.standard_normal(int(SR*1.2)), 2000, 8000)*.6)*fl
S["static"] = bp(rng.standard_normal(int(SR*1.5)), 800, 9000)*(0.7+0.3*np.sin(2*np.pi*13*t(1.5)))
hb = lp(rng.standard_normal(int(SR*.12)), 90)*np.exp(-t(.12)*25)*6; gap = lambda d: np.zeros(int(SR*d))
S["heartbeat"] = np.concatenate(sum([[hb, gap(.12), hb*.7, gap(.5)] for _ in range(6)], []))
bang = (lp(rng.standard_normal(int(SR*.25)), 300)*4+bp(rng.standard_normal(int(SR*.25)), 900, 3000)*.6)*np.exp(-t(.25)*16)
S["bang"] = np.concatenate([bang, gap(.18), bang, gap(.15), bang*.9, gap(.25), bang])
S["monitor"] = np.concatenate([np.concatenate([np.sin(2*np.pi*hz(93)*t(.12))*.35, gap(.88)]) for _ in range(25)])
S["sad_dog"] = np.sin(2*np.pi*np.cumsum(np.linspace(900, 600, int(SR*.7))+60*np.sin(2*np.pi*9*t(.7)))/SR)*np.sin(np.pi*t(.7)/.7)*.5
S["creak"] = bp(rng.standard_normal(int(SR*1.0)), 300, 1200)*(np.sin(2*np.pi*np.cumsum(np.linspace(20, 45, int(SR)))/SR) > .3)*np.sin(np.pi*t(1.0))
S["giggle"] = np.concatenate([np.sin(2*np.pi*(hz(60+k%3)+40*np.sin(2*np.pi*30*t(.12)))*t(.12))*np.sin(np.pi*t(.12)/.12)*.4 for k in range(7)])
for k, v in S.items(): sf.write(f"audio/{k}.wav", norm(v).astype(np.float32), SR)
print("ok")
