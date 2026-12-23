# stream.py: rendered pictures (720x1280) -> calmer noise -> motion blur -> gentle film finish -> 1080x1920 -> words -> video, all in one go and without piles of temporary pictures.
#   One small video per shot (out/seg/), remade only when its pictures or its words changed; then everything is joined with the sound without touching the picture again.
#   python3 stream.py /home/claude/p32 segs [seconds]      make what is missing (stops by itself after `seconds`; run again to go on)
#   python3 stream.py /home/claude/p32 join mix.wav out.mp4 [crf]      join (crf given = make a smaller copy)
#   python3 stream.py /home/claude/p32 still FRAME out.jpg       one finished picture with its words
import sys, os, json, glob, hashlib, subprocess, time, re; import cv2, numpy as np
sys.path.insert(0, '/home/claude/p31/tech'); cv2.setNumThreads(2); FPS = 24
def vignette(H, W, a=0.20): yy, xx = np.mgrid[0:H, 0:W]; r2 = ((xx - W / 2) / (W / 2)) ** 2 * 0.6 + ((yy - H / 2) / (H / 2)) ** 2 * 0.5; return (1 - a * np.clip(r2, 0, 1.3)).astype(np.float32)
def grade(img, n, vig):
    f = img.astype(np.float32); mx = f.max(2, keepdims=True); m = np.clip((mx - 225) / 30, 0, 1); sm = cv2.GaussianBlur(cv2.resize(f * m, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), 7)
    f = f + cv2.resize(sm, (f.shape[1], f.shape[0])) * 0.14                                # soft glow around the bright bits
    x = f / 255.0; x = x * (1 + 0.10 * (x - 0.5) * (1 - np.clip(x, 0, 1)) * 4 * 0.5)       # a touch of contrast in the middle tones only
    f = x * 255.0 * vig[..., None]; f += np.random.default_rng(n).normal(0, 1.1, f.shape[:2])[..., None]; return np.clip(f, 0, 255).astype(np.uint8)
def up(img): u = cv2.resize(img, (1080, 1920), interpolation=cv2.INTER_LANCZOS4); b = cv2.GaussianBlur(u, (0, 0), 1.6); return cv2.addWeighted(u, 1.35, b, -0.35, 0)
class Blur:
    def __init__(s, shut=.45, K=9, maxd=46.0): s.dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); s.sh, s.K, s.mx, s.X = shut, K, maxd, None
    def __call__(s, prev, im, nxt):
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); H, W = g.shape; gray = lambda q: cv2.cvtColor(q, cv2.COLOR_BGR2GRAY)
        if s.X is None: s.X, s.Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
        fw = s.dis.calc(g, gray(nxt), None) if nxt is not None else None; bw = s.dis.calc(g, gray(prev), None) if prev is not None else None
        if fw is None and bw is None: return im
        fw = -bw if fw is None else fw; bw = -fw if bw is None else bw
        for f in (fw, bw): m = np.sqrt(f[..., 0] ** 2 + f[..., 1] ** 2); f *= np.minimum(1.0, s.mx / (m * s.sh * 0.5 + 1e-6))[..., None]
        acc = np.zeros(im.shape, np.float32)
        for k in range(s.K): a = (k / (s.K - 1) - 0.5) * s.sh; f = fw if a >= 0 else bw; a = abs(a); cv2.accumulate(cv2.remap(im, s.X + f[..., 0] * a, s.Y + f[..., 1] * a, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT), acc)
        return cv2.convertScaleAbs(acc, alpha=1.0 / s.K)
def sec(t): h, m, s = t.split(':'); return int(h) * 3600 + int(m) * 60 + float(s)
class Film:
    def __init__(s, P):
        s.P = P; s.FB = json.load(open(P + '/build/cuts.json'))['fb']; s.NF = s.FB[-1]; s.ass = P + '/build/captions.ass'; s.blur = Blur(); s.vig = None; os.makedirs(P + '/out/seg', exist_ok=True)
        t = open(s.ass).read().split('\n'); s.head = [q for q in t if not q.startswith('Dialogue')]; s.evs = [(sec(q.split(',')[1]), sec(q.split(',')[2]), q) for q in t if q.startswith('Dialogue')]
    def f(s, i): return f'{s.P}/out/fr/g_{i:04d}.jpg'
    def words(s, a, b): return [q for x, y, q in s.evs if y > a / FPS - .05 and x < b / FPS + .05]
    def sig(s, k):
        a, b = s.FB[k], s.FB[k + 1]; h = hashlib.md5()
        for i in range(a, b): st = os.stat(s.f(i)); h.update(f'{i}:{st.st_size}:{int(st.st_mtime)}'.encode())
        h.update('\n'.join(s.head + s.words(a, b)).encode()); return h.hexdigest()
    def frames(s, a, b, lo=None, hi=None):
        """finished pictures a..b (words not yet on them); lo, hi = limits of the shot"""
        from snippets import calm; lo = a if lo is None else lo; hi = b if hi is None else hi; raw, cm = {}, {}
        def rd(i):
            if i not in raw:
                raw[i] = cv2.imread(s.f(i)); [raw.pop(k) for k in list(raw) if k < i - 4]
                if raw[i] is None: raise SystemExit(f'unreadable frame {i}')
            return raw[i]
        def cl(i):
            if i < lo or i >= hi: return None
            if i not in cm: cm[i] = calm(rd(i - 1) if i > lo else None, rd(i), rd(i + 1) if i + 1 < hi else None); [cm.pop(k) for k in list(cm) if k < i - 3]
            return cm[i]
        for i in range(a, b):
            p, c, n = cl(i - 1), cl(i), cl(i + 1); y = s.blur(p, c, n); s.vig = vignette(*y.shape[:2]) if s.vig is None else s.vig; yield up(grade(y, i, s.vig))
    def seg(s, k, crf=16, preset='slow'):
        a, b = s.FB[k], s.FB[k + 1]; o = f'{s.P}/out/seg/s_{k:02d}'; g = s.sig(k)
        if os.path.exists(o + '.mkv') and os.path.exists(o + '.sig') and open(o + '.sig').read() == g: return 0
        vf = f"setpts=PTS+{a / FPS + .002:.6f}/TB,ass={s.ass},setpts=PTS-STARTPTS,scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p"
        q = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', str(FPS), '-i', '-', '-vf', vf, '-c:v', 'libx264', '-preset', preset, '-crf', str(crf), '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-threads', '2', o + '.tmp.mkv'], stdin=subprocess.PIPE)
        for y in s.frames(a, b): q.stdin.write(y.tobytes())
        q.stdin.close()
        if q.wait(): raise SystemExit('ffmpeg failed')
        os.replace(o + '.tmp.mkv', o + '.mkv'); open(o + '.sig', 'w').write(g); return b - a
    def segs(s, secs=1e9, only=None):
        t0 = time.time(); n = 0; left = []
        for k in range(len(s.FB) - 1):
            if only and k not in only: continue
            if any(not os.path.exists(s.f(i)) for i in range(s.FB[k], s.FB[k + 1])): left.append(k); continue
            if n and time.time() - t0 + (time.time() - t0) / n * (s.FB[k + 1] - s.FB[k]) > secs: left.append(k); continue
            n += s.seg(k)
        print('made', n, 'pictures in', round(time.time() - t0), 's; shots still to do:', left or 'none'); return not left
    def join(s, mix, out, crf=None):
        ks = range(len(s.FB) - 1); bad = [k for k in ks if not os.path.exists(f'{s.P}/out/seg/s_{k:02d}.sig') or open(f'{s.P}/out/seg/s_{k:02d}.sig').read() != s.sig(k)]
        if bad: raise SystemExit(f'shots not up to date: {bad}')
        l = s.P + '/out/seg/list.txt'; open(l, 'w').write(''.join(f"file 's_{k:02d}.mkv'\n" for k in ks)); v = ['-c:v', 'copy'] if crf is None else ['-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', l, '-i', mix, '-map', '0:v', '-map', '1:a', *v, '-r', str(FPS), '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-t', f'{s.NF / FPS:.4f}', '-movflags', '+faststart', out], check=True); print(out, round(os.path.getsize(out) / 1e6, 1), 'MB')
    def still(s, i, out, w=1080):
        k = next(k for k in range(len(s.FB) - 1) if s.FB[k] <= i < s.FB[k + 1]); y = next(s.frames(i, i + 1, s.FB[k], s.FB[k + 1])); t = i / FPS
        p = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', str(FPS), '-i', '-', '-vf', f"setpts=PTS+{t + .01:.6f}/TB,ass={s.ass},scale={w}:-2", '-frames:v', '1', '-update', '1', '-q:v', '3', out], input=y.tobytes()); return p.returncode
if __name__ == '__main__':
    F = Film(sys.argv[1]); m = sys.argv[2]
    if m == 'segs': F.segs(float(sys.argv[3]) if len(sys.argv) > 3 else 1e9, [int(q) for q in sys.argv[4].split(',')] if len(sys.argv) > 4 else None)
    if m == 'join': F.join(sys.argv[3], sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else None)
    if m == 'still': F.still(int(sys.argv[3]), sys.argv[4])
