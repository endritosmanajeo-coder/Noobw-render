import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 44100; rng = np.random.default_rng(5)
def t(d): return np.arange(int(SR*d))/SR
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def lp(x, hi): return sosfilt(butter(2, hi, "lowpass", fs=SR, output="sos"), x)
def norm(x, p=.85): return x/(np.abs(x).max()+1e-9)*p
S = {}
S["boom"] = lp(rng.standard_normal(int(SR*2.2)), 400)*np.exp(-t(2.2)*2.2)*6+bp(rng.standard_normal(int(SR*2.2)), 400, 3000)*np.exp(-t(2.2)*6)
S["glass"] = sum(np.sin(2*np.pi*f*t(1.2))*np.exp(-t(1.2)*k)*.3 for f, k in ((2400, 6), (3300, 8), (4100, 9), (5200, 11)))+bp(rng.standard_normal(int(SR*1.2)), 3000, 12000)*np.exp(-t(1.2)*5)
S["crash"] = lp(rng.standard_normal(int(SR*1.0)), 900)*np.exp(-t(1.0)*4)*4+S["glass"][:int(SR*1.0)]
x = t(3.0); S["siren"] = np.sin(2*np.pi*np.cumsum(np.where((x*1.6) % 1 < .5, 960, 770))/SR)*.6*np.minimum(1, x*3)
S["engine"] = (np.sign(np.sin(2*np.pi*np.cumsum(np.linspace(60, 160, int(SR*1.5)))/SR))*.4+.3*lp(rng.standard_normal(int(SR*1.5)), 300))*np.minimum(1, t(1.5)*4)
S["cuff"] = np.concatenate([bp(rng.standard_normal(int(SR*.04)), 2000, 9000)*np.exp(-t(.04)*60), np.zeros(int(SR*.06)), bp(rng.standard_normal(int(SR*.05)), 1500, 8000)*np.exp(-t(.05)*50)])
S["beep"] = np.concatenate([np.sin(2*np.pi*1500*t(.1))*.5, np.zeros(int(SR*.9))])
S["cash"] = bp(rng.standard_normal(int(SR*1.2)), 1500, 7000)*(0.5+0.5*np.abs(np.sin(2*np.pi*14*t(1.2))))*np.exp(-t(1.2)*1.5)
S["keycard"] = np.concatenate([np.sin(2*np.pi*1800*t(.08))*.4, np.zeros(int(SR*.04)), np.sin(2*np.pi*2400*t(.12))*.4])
S["skid"] = bp(rng.standard_normal(int(SR*0.8)), 800, 4000)*(1+0.5*np.sin(2*np.pi*35*t(0.8)))*np.minimum(1, t(0.8)*8)
for k, v in S.items(): sf.write(f"audio/{k}.wav", norm(v).astype(np.float32), SR)
print("ok")
