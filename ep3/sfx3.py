import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 44100; rng = np.random.default_rng(3)
def t(d): return np.arange(int(SR*d))/SR
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def sweep(f0, f1, d): f = np.geomspace(f0, f1, int(SR*d)); return np.sin(2*np.pi*np.cumsum(f)/SR)
def norm(x, p=.85): return x/(np.abs(x).max()+1e-9)*p
def hz(m): return 440*2**((m-69)/12)
S = {}
S["tick"] = bp(rng.standard_normal(int(SR*.03)), 2000, 8000)*np.exp(-t(.03)*120)
S["stop"] = (np.sin(2*np.pi*hz(84)*t(.6))+.5*np.sin(2*np.pi*hz(91)*t(.6)))*np.exp(-t(.6)*6)
S["fail"] = np.concatenate([np.sign(np.sin(2*np.pi*hz(m)*t(.22)))*.35*np.exp(-t(.22)*3) for m in (60, 59, 58, 55)])  # womp womp
S["choir"] = sum(np.sin(2*np.pi*hz(m)*t(2.4))*(1+.003*np.sin(2*np.pi*5*t(2.4))) for m in (60, 64, 67, 72, 76))*np.minimum(1, t(2.4)*4)*np.exp(-t(2.4)*0.8)
S["shine"] = sum(np.sin(2*np.pi*hz(84+3*i)*t(.25))*np.exp(-t(.25)*10)*.3 for i in range(5))
S["chomp"] = np.concatenate([bp(rng.standard_normal(int(SR*.09)), 300, 3000)*np.exp(-t(.09)*30), np.zeros(int(SR*.05)), bp(rng.standard_normal(int(SR*.12)), 200, 2000)*np.exp(-t(.12)*25)])
S["crack"] = bp(rng.standard_normal(int(SR*.25)), 2500, 9000)*np.exp(-t(.25)*18)*(1+np.sign(np.sin(2*np.pi*35*t(.25))))
S["rumble"] = bp(rng.standard_normal(int(SR*2.0)), 30, 200)*np.minimum(1, t(2.0)*2)*4
S["roar"] = (sweep(90, 60, 1.6)*(1+.6*np.sin(2*np.pi*28*t(1.6)))+.6*bp(rng.standard_normal(int(SR*1.6)), 80, 1200))*np.minimum(1, t(1.6)*5)*np.exp(-t(1.6)*1.2)
S["fire"] = bp(rng.standard_normal(int(SR*2.2)), 150, 3000)*(0.7+0.3*np.sin(2*np.pi*9*t(2.2)))*np.minimum(1, t(2.2)*6)*np.exp(-t(2.2)*0.7)
S["drop"] = np.concatenate([(sweep(400, 120, .15)*np.exp(-t(.15)*12))*(.8**i) for i in range(6)])  # rockets falling clonk
S["fury"] = sweep(200, 1800, 1.2)*np.linspace(.2, 1, int(SR*1.2))
S["notif"] = (np.sin(2*np.pi*hz(81)*t(.12))*np.exp(-t(.12)*20))
for k, v in S.items(): sf.write(f"audio/{k}.wav", norm(v).astype(np.float32), SR)
print("ok")
