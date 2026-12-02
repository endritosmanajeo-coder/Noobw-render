import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 44100; rng = np.random.default_rng(14)
def t(d): return np.arange(int(SR*d))/SR
def lp(x, hi): return sosfilt(butter(2, hi, "lowpass", fs=SR, output="sos"), x)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def norm(x, p=.85): return x/(np.abs(x).max()+1e-9)*p
x = t(8.0); f = 95+25*np.sin(2*np.pi*0.7*x)+15*np.sin(2*np.pi*2.3*x); ph = np.cumsum(f)/SR*2*np.pi
jet = (np.sign(np.sin(ph))*.4+np.sin(2*ph)*.3+bp(rng.standard_normal(len(x)), 800, 4000)*.25)*(0.8+0.2*np.sin(2*np.pi*3*x))
surf = lp(rng.standard_normal(int(SR*10)), 1500)*(0.4+0.6*np.clip(np.sin(2*np.pi*0.18*t(10)), 0, 1)**2)
spray = bp(rng.standard_normal(int(SR*.9)), 1500, 9000)*np.exp(-t(.9)*4)
for k, v in {"jetski": jet, "surf": surf, "spray": spray}.items(): sf.write(f"audio/{k}.wav", norm(v).astype(np.float32), SR)
print("ok")
