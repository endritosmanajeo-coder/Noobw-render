# finish.py - puts all scenes together, a bit brighter, less grain, with the mix.  python3 finish.py out.mp4 [crf]
import json, glob, subprocess, sys, os
SH = json.load(open('shots.json')); L = []; n = 0
for i, (a, d, k) in enumerate(SH):
    f = glob.glob(f'sg/{i:03d}_*.mkv'); want = round(d * 24)
    if len(f) != 1: print('MISSING or double', i, k, f); sys.exit(1)
    st, m = [int(x) for x in f[0].split('/')[-1][:-4].split('_')[1:]]
    if m != want or st != round(a * 24): print('WRONG LENGTH', i, k, st, m, 'wanted', round(a * 24), want); sys.exit(1)
    L.append(f"file '{os.path.abspath(f[0])}'"); n += m
open('list.txt', 'w').write('\n'.join(L)); print(n, 'pictures', n / 24, 's'); out = sys.argv[1]; crf = sys.argv[2] if len(sys.argv) > 2 else '26'
r = subprocess.run(['ffmpeg', '-v', 'error', '-stats', '-y', '-f', 'concat', '-safe', '0', '-i', 'list.txt', '-i', 'mix.wav', '-map', '0:v', '-map', '1:a', '-vf', 'setpts=N/(24*TB),hqdn3d=4:3:7:6,eq=gamma=1.10:saturation=1.03,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709', '-r', '24', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', crf, '-pix_fmt', 'yuv420p', '-g', '48', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', out], capture_output=True, text=True); print(r.stderr[-300:]); print(round(os.path.getsize(out) / 1e6, 1), 'MB')
