# finish37.py: pictures -> calm noise, motion blur, a little brighter, film finish, 1080x1920, words -> video parts -> film with sound.
#   python3 finish37.py part K        K = 0..3 (own file per part, so nothing is lost after a break)
#   python3 finish37.py join out.mp4  puts the parts and build/mix.wav together
#   python3 finish37.py look OUT.jpg n1 n2 ...   finished single pictures with their words
import sys, os, json, subprocess; sys.path.insert(0, '/home/claude/bl'); import cv2, numpy as np, stream as ST
P = '/home/claude/p37'; TL = json.load(open(P + '/build/timeline.json')); K = list(TL['cuts']); F = ST.Film(P); FB = F.FB; FPS = 24
GAM = {**{k: .76 for k in K}, **{k: .92 for k in ('d2', 'd3', 'd4', 'f5')}, **{k: .84 for k in ('c3', 'd1', 'e1', 'e2', 'f1', 'f2', 'f3', 'f4', 'f6')}, **{k: .80 for k in ('a1', 'i1', 'i2', 'j1', 'j2', 'j3', 'j4', 'j5', 'k1', 'k2', 'l1', 'l2')}}
PARTS = [(0, 12), (12, 21), (21, 31), (31, len(K))]; _g = ST.grade; now = [K[0]]; _x = np.arange(256, dtype=np.float32) / 255
def bright(im, g, sat=1.06):
    """lifts the middle tones without touching black and white, colours stay alive"""
    x = im.astype(np.float32); l = cv2.transform(im, np.float32([[.10, .65, .25]])); k = (np.maximum(_x, 1e-3) ** (g - 1.0)).astype(np.float32); k = np.minimum(k, 2.6)[l if l.ndim == 2 else l[..., 0]][..., None]; y = x * k; l2 = cv2.transform(y, np.float32([[.10, .65, .25]])); l2 = l2 if l2.ndim == 3 else l2[..., None]; return np.clip(l2 + (y - l2) * sat, 0, 255).astype(np.uint8)
ST.grade = lambda img, n, vig: _g(bright(img, GAM[now[0]]), n, vig)
VF = lambda a: f"setpts=PTS+{a / FPS + .002:.6f}/TB,ass={F.ass},setpts=PTS-STARTPTS,scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p"
def part(q, crf=18):
    a, b = FB[PARTS[q][0]], FB[PARTS[q][1]]; o = f'/dev/shm/p37/part_{q}.mkv'; c = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', str(FPS), '-i', '-', '-vf', VF(a), '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-maxrate', '26M', '-bufsize', '40M', '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-threads', '2', o + '.tmp.mkv'], stdin=subprocess.PIPE)
    for k in range(*PARTS[q]):
        now[0] = K[k]
        for y in F.frames(FB[k], FB[k + 1]): c.stdin.write(y.tobytes())
        print(K[k], end=' ', flush=True)
    c.stdin.close()
    if c.wait(): raise SystemExit('ffmpeg failed')
    os.replace(o + '.tmp.mkv', o); print('PART', q, 'ready', round(os.path.getsize(o) / 1e6, 1), 'MB', flush=True)
def join(out):
    l = '/dev/shm/p37/parts.txt'; open(l, 'w').write(''.join(f"file '/dev/shm/p37/part_{q}.mkv'\n" for q in range(len(PARTS)))); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', l, '-i', P + '/build/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-t', f'{F.NF / FPS:.4f}', '-movflags', '+faststart', out], check=True); print(out, round(os.path.getsize(out) / 1e6, 1), 'MB')
def look(out, ns, w=360):
    q = []
    for i in ns:
        k = next(k for k in range(len(FB) - 1) if FB[k] <= i < FB[k + 1]); now[0] = K[k]; y = next(F.frames(i, i + 1, FB[k], FB[k + 1])); t = i / FPS; p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', str(FPS), '-i', '-', '-vf', f"setpts=PTS+{t + .01:.6f}/TB,ass={F.ass},scale={w}:-2", '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'png', '-'], input=y.tobytes(), capture_output=True); q.append(cv2.imdecode(np.frombuffer(p.stdout, np.uint8), 1))
    c = min(len(q), 8); q += [np.zeros_like(q[0])] * (-len(q) % c); cv2.imwrite(out, np.vstack([np.hstack(q[i:i + c]) for i in range(0, len(q), c)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
if __name__ == '__main__':
    if sys.argv[1] == 'part': part(int(sys.argv[2]))
    if sys.argv[1] == 'join': join(sys.argv[2])
    if sys.argv[1] == 'look': look(sys.argv[2], [int(x) for x in sys.argv[3:]])
