import subprocess, json, numpy as np, soundfile as sf, os, scipy.signal as ss
os.chdir('/home/claude/p23')
VR = '/home/claude/ext/kit/animated-shorts-kit/code/src/engine/tools/voice_roblox.sh'
ORDER = [('01','noob',0.75),('02','noob',0.3),('03','noob',0.35),('04','noob',0.3),('05','gm',0.35),('06','noob',0.4),('07','noob',0.25),('08','noob',0.3),('09','noob',0.35),('10','old',0.25),('11','old',0.45),('12','girl',0.8),('13','old',0.6)]
AF = {'pip': 'aresample=44100,loudnorm=I=-16:TP=-1.5',
      'far': 'aresample=44100,highpass=f=250,lowpass=f=5000,aecho=0.7:0.6:60|120:0.35|0.2,loudnorm=I=-17:TP=-1.5'}
def proc(lid, who):
    o = f'build/{lid}.wav'
    if who == 'noob': subprocess.run(['bash', VR, f'v/raw_{lid}.wav', o, '1.2', '1.15'], check=True, capture_output=True)
    else: subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'v/raw_{lid}.wav','-af',AF.get(who,'aresample=44100,loudnorm=I=-16:TP=-1.5'),'-ar','44100','-ac','1',o], check=True)
    a, sr = sf.read(o); a = a if a.ndim == 1 else a.mean(1); nz = np.where(np.abs(a) > 0.01)[0]
    return (a[max(0, nz[0]-400): nz[-1]+1200] if len(nz) else a), sr
from faster_whisper import WhisperModel
wm = WhisperModel('small.en', device='cpu', compute_type='int8')
out, t, lines, words = [], 0.3, {}, []
for lid, who, gap in ORDER:
    a, sr = proc(lid, who); t += gap
    segs, _ = wm.transcribe(ss.resample_poly(a, 160, 441).astype(np.float32), word_timestamps=True)
    for sg in segs:
        for w in sg.words: words.append([w.word.strip(), round(t + w.start, 3), round(t + w.end, 3), who])
    lines[lid] = [round(t, 3), round(t + len(a) / sr, 3), who]; out.append((t, a)); t += len(a) / sr
end = t + 1.6; buf = np.zeros(int(end * 44100) + 10)
for st, a in out: i = int(st * 44100); buf[i:i+len(a)] += a
sf.write('build/voice.wav', buf, 44100); json.dump({'lines': lines, 'words': words, 'end': round(end, 2)}, open('build/timing.json', 'w'))
print('END', round(end, 2)); print(' '.join(f"{k}@{v[0]}" for k, v in lines.items()))
