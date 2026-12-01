import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 44100; rng = np.random.default_rng(6)
def t(d): return np.arange(int(SR*d))/SR
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def lp(x, hi): return sosfilt(butter(2, hi, "lowpass", fs=SR, output="sos"), x)
def norm(x, p=.85): return x/(np.abs(x).max()+1e-9)*p
def hz(m): return 440*2**((m-69)/12)
S = {}
step = lp(rng.standard_normal(int(SR*.25)), 180)*np.exp(-t(.25)*14)*5
S["steps"] = np.concatenate([np.concatenate([step, np.zeros(int(SR*.45))]) for _ in range(6)])
S["screech"] = (np.sin(2*np.pi*np.cumsum(900+400*np.sin(2*np.pi*7*t(1.2))+np.linspace(0, 600, int(SR*1.2)))/SR)*.6+bp(rng.standard_normal(int(SR*1.2)), 1500, 6000)*.5)*np.minimum(1, t(1.2)*10)*np.exp(-t(1.2)*1.5)
S["sting"] = (sum(np.sin(2*np.pi*hz(m)*t(1.6)) for m in (48, 49, 55, 61))*.3+bp(rng.standard_normal(int(SR*1.6)), 2000, 8000)*.4)*np.exp(-t(1.6)*2)*np.minimum(1, t(1.6)*40)
x = t(20); S["crackle"] = (bp(rng.standard_normal(len(x)), 1500, 7000)*(rng.random(len(x)) > 0.997)*8+lp(rng.standard_normal(len(x)), 300)*.4)
S["fireout"] = lp(rng.standard_normal(int(SR*1.5)), 900)*np.linspace(1, 0, int(SR*1.5))**2*3
S["click"] = np.concatenate([bp(rng.standard_normal(int(SR*.03)), 2000, 9000)*np.exp(-t(.03)*80), np.zeros(int(SR*.05)), np.sin(2*np.pi*hz(96)*t(.6))*np.exp(-t(.6)*4)*.4])
x = t(30); S["crickets"] = np.sin(2*np.pi*4300*x)*(np.sin(2*np.pi*28*x) > 0.6)*(np.sin(2*np.pi*0.9*x) > 0)*.25+np.sin(2*np.pi*3900*x)*(np.sin(2*np.pi*31*x+1) > 0.7)*(np.sin(2*np.pi*0.7*x+2) > 0.2)*.2
x = t(30); S["drone"] = (np.sin(2*np.pi*55*x)+.5*np.sin(2*np.pi*58.3*x)+.3*np.sin(2*np.pi*110*x))*(0.6+0.4*np.sin(2*np.pi*0.1*x))
S["hoot"] = np.concatenate([np.sin(2*np.pi*420*t(.35))*np.sin(np.pi*t(.35)/.35), np.zeros(int(SR*.2)), np.sin(2*np.pi*380*t(.6))*np.sin(np.pi*t(.6)/.6)])*.6
S["whoosh2"] = bp(rng.standard_normal(int(SR*.6)), 400, 4000)*np.sin(np.linspace(0, np.pi, int(SR*.6)))
for k, v in S.items(): sf.write(f"audio/{k}.wav", norm(v, .8 if k not in ("crackle", "crickets", "drone") else .5).astype(np.float32), SR)
print("ok")
