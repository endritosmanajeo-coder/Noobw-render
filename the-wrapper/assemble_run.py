import subprocess, json, numpy as np, soundfile as sf, os, scipy.signal as ss
os.chdir('/home/claude/p11')
VR = '/home/claude/ext/kit/animated-shorts-kit/code/src/engine/tools/voice_roblox.sh'
ORDER = [('01','noob',0.05),('02','noob',0.25),('03','noob',0.35),('04','rex',0.2),('05','noob',0.2),('06','pip',0.3),('07','noob',0.3),('08','nova',0.35),('09','noob',0.25),('10','nova',0.3),('11','noob',0.35),('12','rex',0.2),('13','noob',0.35),('14','noob',0.35),('15','pip',0.25),('16','noob',0.6),('17','noob',0.25),('18','noob',0.5),('19','noob',0.3),('20','nova',0.4),('21','noob',0.35),('22','noob',0.3),('23','noob',0.5),('24','noob',0.3),('25','noob',0.35),('26','wrapper',0.6)]
AF = {'wrapper': 'aresample=44100,asetrate=44100*0.9,aresample=44100,highpass=f=180,lowpass=f=7500,aecho=0.8:0.7:60|130:0.4|0.25,loudnorm=I=-16:TP=-1.5', 'announcer': 'aresample=44100,highpass=f=350,lowpass=f=3800,aecho=0.8:0.6:120|240:0.35|0.2,loudnorm=I=-16:TP=-1.5', 'whisper': 'aresample=44100,highpass=f=250,lowpass=f=6000,aecho=0.8:0.75:90|180:0.45|0.3,loudnorm=I=-19:TP=-2',
      'mayor': 'aresample=44100,aecho=0.6:0.4:40:0.15,loudnorm=I=-16:TP=-1.5', 'lily': 'aresample=44100,loudnorm=I=-16:TP=-1.5'}
def proc(lid, who):
    o = f'build/{lid}.wav'
    if who == 'noob': subprocess.run(['bash', VR, f'v/raw_{lid}.wav', o, '1.2', '1.15'], check=True, capture_output=True)
    else: subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'v/raw_{lid}.wav','-af',AF.get(who,'aresample=44100,loudnorm=I=-16:TP=-1.5'),'-ar','44100','-ac','1',o], check=True)
    a, sr = sf.read(o); a = a if a.ndim == 1 else a.mean(1); nz = np.where(np.abs(a) > 0.01)[0]
    return (a[max(0, nz[0]-400): nz[-1]+1200] if len(nz) else a), sr
from faster_whisper import WhisperModel
wm = WhisperModel('small.en', device='cpu', compute_type='int8')
out, t, lines, words = [], 0.5, {}, []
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
