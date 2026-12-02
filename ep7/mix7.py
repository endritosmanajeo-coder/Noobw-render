import numpy as np, soundfile as sf, json, os
from scipy.signal import butter, sosfilt
SR = 44100
def load(p):
    x, sr = sf.read(p, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
    if sr != SR: import scipy.signal as ss; x = ss.resample_poly(x, SR, sr)
    return x
def trim(x, th=0.02): i = np.where(np.abs(x) > th)[0]; return x[max(0, i[0]-400):i[-1]+1500] if len(i) else x
V = {i: trim(load(f"lines/{i:02d}.wav")) for i in range(0, 12)}; D = {i: len(v)/SR for i, v in V.items()}
lp = sosfilt(butter(2, 900, "lowpass", fs=SR, output="sos"), V[11]); V[11] = lp/np.abs(lp).max()  # muffled behind the shutter
T, E = {}, {}
T[0] = 0.15; E["hookstamp"] = 0.75; E["cold_end"] = max(T[0]+D[0]+0.45, 1.9)
T[1] = E["cold_end"]+0.3; E["p1"] = T[1]+D[1]+0.3; T[2] = E["p1"]+1.0; E["slam1"] = T[2]+D[2]+0.05
T[3] = E["slam1"]+0.8; E["open1"] = T[3]+D[3]+0.35; E["p2"] = E["open1"]+0.5; T[4] = E["p2"]+0.9; E["stamp2"] = T[4]+D[4]+0.05
E["p3"] = E["stamp2"]+0.75; T[5] = E["p3"]+0.7; E["stamp3"] = T[5]+D[5]+0.05; E["flick"] = E["stamp3"]+0.8
T[6] = E["flick"]+1.4; T[7] = T[6]+D[6]+0.3; T[8] = T[7]+D[7]+0.5; E["cctv"] = T[8]+D[8]+0.3; T[9] = E["cctv"]+2.4
E["kick"] = T[9]+D[9]+0.3; T[10] = E["kick"]+1.1; E["slam2"] = T[10]+D[10]+0.1; T[11] = E["slam2"]+0.6; END = T[11]+D[11]+2.4; E["end"] = END
N = int(END*SR); voice = np.zeros(N); fx = np.zeros(N); mus = np.zeros(N)
def put(b, x, at, v=1.0): i = int(at*SR); j = min(N, i+len(x)); b[i:j] += x[:j-i]*v
for i in V: put(voice, V[i]/(np.abs(V[i]).max()+1e-9)*(0.8 if i == 11 else 0.95), T[i])
A = lambda k: load(f"audio/{k}.wav")
put(fx, A("hum")[:N], 0, .1); put(fx, A("monitor")[:int(E["flick"]*SR)], 0, .05)
ev = [("stamp", E["hookstamp"], .9), ("approved", E["hookstamp"]+.05, .5), ("giggle", 0.1, .4), ("scratch", E["cold_end"]-.05, .6),
      ("sad_dog", E["p1"]+.2, .5), ("shutter", E["slam1"]-.45, .9), ("buzzer", E["slam1"]+.05, .45), ("sad_dog", T[3]+D[3]-.2, .5), ("shutter", E["open1"], .5),
      ("creak", E["p2"], .4), ("stamp", E["stamp2"], .9), ("approved", E["stamp2"]+.05, .5), ("giggle", E["p3"]+.1, .6), ("stamp", E["stamp3"], .9), ("approved", E["stamp3"]+.05, .5),
      ("flicker", E["flick"], .7), ("sting", E["flick"]+.1, .7), ("heartbeat", E["flick"]+.3, .7), ("static", E["cctv"], .5), ("sting", E["cctv"]+.2, .9), ("screech", E["cctv"]+1.2, .35),
      ("whoosh", E["kick"]-.05, .7), ("bonk", E["kick"]+.05, .7), ("thud", E["kick"]+.75, .8), ("shutter", E["slam2"]-.45, 1.0), ("bang", T[11]-.2, .8), ("giggle", T[11]+.8, .5), ("win", END-2.3, .5)]
for k, at, v in ev:
    if os.path.exists(f"audio/{k}.wav"): put(fx, A(k), at, v)
mb = A("music_box"); seg = mb[:int((E["cctv"]-E["cold_end"])*SR)].copy(); seg[-int(.2*SR):] *= np.linspace(1, 0, int(.2*SR)); put(mus, seg, E["cold_end"], .35)
dr = A("drone"); seg = dr[:int((E["kick"]-E["flick"])*SR)].copy(); seg[-int(.3*SR):] *= np.linspace(1, 0, int(.3*SR)); put(mus, seg, E["flick"], .35)
m2 = A("music_anime3"); BAR = 4*60/168; off = 10*BAR; seg2 = m2[int(off*SR):int(off*SR)+int((END-E["kick"])*SR)].copy(); seg2[-int(1*SR):] *= np.linspace(1, 0, int(1*SR)); put(mus, seg2, E["kick"], .45)
env = np.convolve(np.abs(voice), np.ones(4410)/4410, "same"); duck = 1-.8*np.clip(env/.03, 0, 1)
mix = np.tanh(voice*1.5+fx*.55*(0.4+0.6*duck)+mus*.75*duck)*.92
sf.write("soundtrack.wav", np.stack([mix, mix], 1).astype(np.float32), SR)
json.dump({"lines": {k: round(v, 2) for k, v in T.items()}, "dur": {k: round(v, 2) for k, v in D.items()}, "ev": {k: round(v, 2) for k, v in E.items()}, "end": round(END, 2)}, open("timeline.json", "w"), indent=1)
SPK = {0: "noob", 1: "pro", 2: "pro", 3: "noob", 4: "pro", 5: "pro", 6: "noob", 7: "pro", 8: "noob", 9: "pro", 10: "noob", 11: "pro"}; FPS = 30
amp = {"noob": np.zeros(int(END*FPS)+10), "pro": np.zeros(int(END*FPS)+10)}
for i, w in SPK.items():
    x = V[i]; hop = SR//FPS
    for k in range(int(D[i]*FPS)):
        s = x[k*hop:(k+1)*hop]; f = int(T[i]*FPS)+k
        if len(s) and f < len(amp[w]): amp[w][f] = max(amp[w][f], float(np.sqrt((s**2).mean())))
for k in amp: amp[k] = np.clip(amp[k]/(np.percentile(amp[k][amp[k] > 0], 90)+1e-6), 0, 1.2)
json.dump({k: [round(float(a), 3) for a in v] for k, v in amp.items()}, open("amp.json", "w"))
print(round(END, 2)); print({k: round(v, 2) for k, v in T.items()}); print({k: round(v, 2) for k, v in E.items()})
