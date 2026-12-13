# Part 2: process each line, place them with gaps -> voice.wav, shot starts, speaker ranges, word timings (whisper per line).
import subprocess, json, numpy as np, soundfile as sf, os
os.chdir('/home/claude/p6')
S = '/home/claude/ext/kit/animated-shorts-kit/code/src/engine/tools/voice_roblox.sh'
ORDER = [('01','hook','noob',0),('02','dash','noob',0.35),('03','bro','dash',0.2),('04','everykid','noob',0.3),('05','plays','noob',0.3),('06','rule1','noob',0.4),('07','tank','noob',0.25),('08','fine','tank',0.15),('09','rule2','noob',0.4),('10','show','noob',0.25),('11','glitter','noob',0.3),('12','door','noob',0.5),('13','note','noob',0.3),('14','grandpa','grandpa',0.25),('15','toytoo','noob',0.3),('16','ran','noob',0.45),('17','eyes','noob',0.6),('18','cat','noob',0.5),('19','run','dash',0.2),('20','made','noob',0.6),('21','bigger','noob',0.6)]
def proc(lid, who):
    o = f'build/{lid}.wav'
    if who == 'noob': subprocess.run(['bash', S, f'v/raw_{lid}.wav', o, '1.2', '1.15'], check=True, capture_output=True)
    elif who == 'tank': subprocess.run(['bash', S, f'v/raw_{lid}.wav', o, '0.96', '1.1'], check=True, capture_output=True)
    elif who == 'blaze': subprocess.run(['bash', S, f'v/raw_{lid}.wav', o, '1.12', '1.12'], check=True, capture_output=True)
    elif who == 'beast': subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'v/raw_{lid}.wav','-af','asetrate=24000*0.86,aresample=44100,aecho=0.8:0.6:60|120:0.35|0.25,lowshelf=g=4:f=120,loudnorm=I=-16:TP=-1.5','-ar','44100','-ac','1',o], check=True)
    elif who == 'mayor': subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'v/raw_{lid}.wav','-af','aresample=44100,aecho=0.6:0.4:40:0.15,loudnorm=I=-16:TP=-1.5','-ar','44100','-ac','1',o], check=True)
    else: subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'v/raw_{lid}.wav','-af','aresample=44100,loudnorm=I=-16:TP=-1.5','-ar','44100','-ac','1',o], check=True)
    a, sr = sf.read(o); a = a if a.ndim == 1 else a.mean(1)
    nz = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, nz[0]-400): nz[-1]+1200] if len(nz) else a   # trim silence
    return a, sr
from faster_whisper import WhisperModel
wm = WhisperModel('small.en', device='cpu', compute_type='int8')
out, t, shots, words, ranges = [], 0.15, {}, [], {}
for lid, shot, who, gap in ORDER:
    a, sr = proc(lid, who); t += gap
    shots[shot] = round(max(0, t - 0.12), 3) if lid != '01' else 0.0
    import scipy.signal as ss
    a16 = ss.resample_poly(a, 160, 441).astype(np.float32)
    segs, _ = wm.transcribe(a16, word_timestamps=True)
    for sg in segs:
        for w in sg.words: words.append([w.word.strip(), round(t + w.start, 3), round(t + w.end, 3)])
    ranges.setdefault(who, []).append([round(t, 3), round(t + len(a) / sr, 3)])
    out.append((t, a)); t += len(a) / sr
end = t + 1.6
buf = np.zeros(int(end * 44100) + 10)
for st, a in out: i = int(st * 44100); buf[i:i+len(a)] += a
sf.write('build/voice.wav', buf, 44100)
json.dump({'shots': shots, 'words': words, 'ranges': ranges, 'end': round(end, 2)}, open('build/timing.json', 'w'))
print('END', round(end, 2)); print(shots)
