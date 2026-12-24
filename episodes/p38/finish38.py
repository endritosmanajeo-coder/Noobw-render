# finish38.py: the last step of film 2: a little motion blur, 1080 x 1920, words, sound.
#   python3 finish38.py unpack            the packed shots -> single pictures in memory
#   python3 finish38.py part K | join out.mp4 | look OUT.jpg n1 n2 ...
import sys, os, json, subprocess, glob; sys.path.insert(0, '/home/claude/bl'); import cv2, numpy as np, stream as ST
P = '/home/claude/p38'; M = '/dev/shm/p38'; FR = M + '/fr'; TL = json.load(open(P + '/build/timeline.json')); K = list(TL['cuts']); F = ST.Film(P); FB = F.FB; FPS = 24; F.f = lambda i: f'{FR}/g_{i:04d}.jpg'; PARTS = [(0, 10), (10, 20), (20, 30), (30, len(K))]
def grade(img, n, vig):
    """soft glow, a little contrast, a breath of grain"""
    f = img.astype(np.float32); mx = f.max(2, keepdims=True); m = np.clip((mx - 222) / 33, 0, 1); sm = cv2.GaussianBlur(cv2.resize(f * m, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), 7); f = f + cv2.resize(sm, (f.shape[1], f.shape[0])) * .10; x = f / 255; x = np.clip(x * (1 + .16 * (x - .5) * (1 - np.clip(x, 0, 1)) * 2), 0, 1); f = x * 255 * (1 - .5 * (1 - vig[..., None])); f += np.random.default_rng(n).normal(0, .8, f.shape[:2])[..., None]; return np.clip(f, 0, 255).astype(np.uint8)
ST.grade = grade
def unpack(only=None):
    os.makedirs(FR, exist_ok=True)
    for q, k in enumerate(K):
        a, b = FB[q], FB[q + 1]
        if only and k not in only: continue
        if all(os.path.exists(F.f(i)) for i in range(a, b)): continue
        f = f'{P}/out/arc/{k}.mkv'
        if not os.path.exists(f): print('not there yet', k); continue
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f, '-vf', 'scale=in_color_matrix=bt709:in_range=tv:out_color_matrix=bt601:out_range=pc:flags=accurate_rnd+full_chroma_int,format=yuvj444p', '-start_number', str(a), '-q:v', '1', FR + '/g_%04d.jpg'], check=True)
    print(len(glob.glob(FR + '/g_*.jpg')), 'pictures')
VF = lambda a: f"setpts=PTS+{a / FPS + .002:.6f}/TB,ass={F.ass},setpts=PTS-STARTPTS,scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p"
def part(q, crf=18):
    a, b = FB[PARTS[q][0]], FB[PARTS[q][1]]; o = f'{M}/part_{q}.mkv'; c = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', str(FPS), '-i', '-', '-vf', VF(a), '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-maxrate', '24M', '-bufsize', '36M', '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-threads', '2', o + '.tmp.mkv'], stdin=subprocess.PIPE)
    for k in range(*PARTS[q]):
        for y in F.frames(FB[k], FB[k + 1]): c.stdin.write(y.tobytes())
        print(K[k], end=' ', flush=True)
    c.stdin.close()
    if c.wait(): raise SystemExit('ffmpeg failed')
    os.replace(o + '.tmp.mkv', o); print('PART', q, 'ready', round(os.path.getsize(o) / 1e6, 1), 'MB', flush=True)
def join(out):
    l = M + '/parts.txt'; open(l, 'w').write(''.join(f"file '{M}/part_{q}.mkv'\n" for q in range(len(PARTS)))); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', l, '-i', P + '/build/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-t', f'{F.NF / FPS:.4f}', '-movflags', '+faststart', out], check=True); print(out, round(os.path.getsize(out) / 1e6, 1), 'MB')
def look(out, ns, w=360):
    q = []
    for i in ns:
        k = next(k for k in range(len(FB) - 1) if FB[k] <= i < FB[k + 1]); y = next(F.frames(i, i + 1, i, i + 1)); t = i / FPS; p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', str(FPS), '-i', '-', '-vf', f"setpts=PTS+{t + .01:.6f}/TB,ass={F.ass},scale={w}:-2", '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'png', '-'], input=y.tobytes(), capture_output=True); q.append(cv2.imdecode(np.frombuffer(p.stdout, np.uint8), 1))
    c = min(len(q), 8); q += [np.zeros_like(q[0])] * (-len(q) % c); cv2.imwrite(out, np.vstack([np.hstack(q[i:i + c]) for i in range(0, len(q), c)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'unpack': unpack(sys.argv[2:])
    if m == 'part': part(int(sys.argv[2]))
    if m == 'join': join(sys.argv[2])
    if m == 'look': look(sys.argv[2], [int(x) for x in sys.argv[3:]])
