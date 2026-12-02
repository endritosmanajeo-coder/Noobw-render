import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 44100; rng = np.random.default_rng(13)
def t(d): return np.arange(int(SR*d))/SR
def lp(x, hi): return sosfilt(butter(2, hi, "lowpass", fs=SR, output="sos"), x)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def norm(x, p=.85): return x/(np.abs(x).max()+1e-9)*p
x = t(3.0); env = np.clip(x/2.2, 0, 1)**2*np.clip((3.0-x)/0.4, 0, 1)
rush = lp(rng.standard_normal(len(x)), 300)*3*env+bp(rng.standard_normal(len(x)), 300, 2000)*env*1.2
rush += np.sin(2*np.pi*np.cumsum(90+60*env+20*np.sin(2*np.pi*13*x))/SR)*env*0.8+np.sign(np.sin(2*np.pi*np.cumsum(180+200*env)/SR))*env**3*0.25
S = {"rush": rush, "rumble": lp(rng.standard_normal(int(SR*2.5)), 120)*np.sin(np.pi*t(2.5)/2.5)*3,
     "crunch": np.concatenate([bp(rng.standard_normal(int(SR*.07)), 1500, 7000)*np.exp(-t(.07)*40)*(k % 2 + .5) for k in range(5)]+[np.zeros(int(SR*.1))]),
     "wardrobe": np.concatenate([bp(rng.standard_normal(int(SR*.5)), 200, 900)*(np.sin(2*np.pi*np.cumsum(np.linspace(15, 40, int(SR*.5)))/SR) > .2)*.6, lp(rng.standard_normal(int(SR*.3)), 250)*np.exp(-t(.3)*14)*3]),
     "slam": lp(rng.standard_normal(int(SR*.4)), 300)*np.exp(-t(.4)*12)*3+bp(rng.standard_normal(int(SR*.4)), 800, 3000)*np.exp(-t(.4)*20),
     "guiding": sum(np.sin(2*np.pi*f*t(3.0))*np.exp(-t(3.0)*1.2)*(0.9**i) for i, f in enumerate((523, 659, 784, 1047, 1319)))*.4,
     "screech": bp(rng.standard_normal(int(SR*.8)), 2000, 7000)*np.exp(-t(.8)*3)+np.sin(2*np.pi*np.cumsum(np.linspace(1800, 3000, int(SR*.8)))/SR)*np.exp(-t(.8)*4)*.5}
for k, v in S.items(): sf.write(f"audio/{k}.wav", norm(v).astype(np.float32), SR)
print("ok")
