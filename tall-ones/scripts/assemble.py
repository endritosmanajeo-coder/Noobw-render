# Part 2: process each line, place them with gaps -> voice.wav, shot starts, speaker ranges, word timings (whisper per line).
import subprocess, json, numpy as np, soundfile as sf, os
os.chdir('/home/claude/p5')
S = '/home/claude/ext/kit/animated-shorts-kit/code/src/engine/tools/voice_roblox.sh'
ORDER = [('01','hook','noob',0),('02','normal','noob',0.25),('03','weather','sunny',0.3),('04','biscuit','noob',0.3),('05','mayor1','mayor',0.15),('06','rules','noob',0.35),('07','shoes','noob',0.2),('08','wave','noob',0.25),('09','blazewave','noob',0.4),('10','moved','noob',0.2),('11','bathroom','blaze',0.2),('12','mayor2','mayor',0.15),('13','missing','noob',0.45),('14','dash','ruler',0.2),('15','backpack','noob',0.2),('16','lily','noob',0.4),('17','drawings','noob',0.2),('18','looking','lily',0.3),('19','guard','noob',0.45),('20','foot','noob',0.2),('21','gone','noob',1.6),('22','grandpa','grandpa',0.35),('23','hill','noob',0.45),('24','ended','noob',0.9),('25','edge','noob',1.4),('26','nottown','noob',1.0),('27','toyset','noob',0.25),('28','picked','noob',0.3),('29','ran','noob',0.45),('30','shoesin','noob',0.25),('31','final','noob',2.6),('32','picked2','noob',0.35)]
def proc(lid, who):
    o = f'build/{lid}.wav'
    if who == 'noob': subprocess.run(['bash', S, f'v/raw_{lid}.wav', o, '1.2', '1.15'], check=True, capture_output=True)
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
