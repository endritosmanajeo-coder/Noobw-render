# make39.py N [out.mp4]: puts part N together: finished pictures of film 1 (/dev/shm/p39/c) + hits, shakes and tape glitches in time with the music + words + sound
import sys, os, subprocess, cv2, numpy as np; sys.path.insert(0, '/home/claude/p39'); import parts39 as PT
W, H, FPS = 1080, 1920, 24
FX = {  # t = seconds of the part. punch = short zoom, shake = the ground trembles, glitch = the tape jumps (start, length, strength), push = slow zoom (from, to, how much)
 1: dict(punch=[(0.0, .10), (3.125, .05), (9.84, .10), (11.0, .05), (17.32, .05), (18.72, .05), (28.08, .16)], shake=[(17.33, 15), (18.73, 15), (28.08, 30)], glitch=[(0.0, .17, 1.0), (9.80, .17, .7), (10.79, .17, .9), (16.54, .17, .6), (26.80, .13, .7), (27.96, .21, 1.2)], push=[(26.95, 27.95, .13)]),
 2: dict(punch=[(1.35, .07), (2.48, .08), (3.18, .08), (3.88, .10), (6.32, .08), (17.4, .05), (21.75, .12), (25.28, .16)], shake=[(2.48, 9), (3.18, 9), (3.88, 12), (21.75, 20), (25.28, 30)], glitch=[(0.0, .17, 1.0), (10.40, .25, .7), (19.60, .13, .7), (21.74, .13, .8), (24.20, .13, .6), (25.21, .21, 1.2)], push=[(24.15, 25.20, .12)]),
 3: dict(punch=[(0.0, .14), (.375, .08), (5.14, .10), (13.24, .06), (14.63, .08), (16.2, .05), (20.49, .04), (21.14, .04), (21.74, .05), (26.72, .10), (29.02, .10), (31.42, .06)], shake=[(0.0, 22), (.10, 14), (5.16, 26), (6.2, 16), (14.65, 14), (16.2, 12), (29.02, 14), (31.42, 9), (32.28, 9), (33.05, 9)], glitch=[(0.0, .13, 1.0), (.62, .21, 1.3), (13.18, .17, .9), (25.84, .13, .7), (28.90, .17, .9), (33.33, .30, 1.5)], push=[(13.24, 14.6, .06)]),
 4: dict(punch=[(0.0, .10), (3.667, .06), (10.74, .08), (15.0, .06), (23.6, .05), (29.71, .08), (38.14, .04)], shake=[(.38, 11), (1.25, 11), (2.03, 11), (2.70, 14), (23.62, 9)], glitch=[(0.0, .21, 1.2), (3.60, .13, .7), (7.18, .13, .8), (8.10, .17, .9), (10.30, .25, 1.0)], push=[(8.4, 10.3, .05)])}
HEAL = (10.74, 12.60)                                                                # part 4: the colours come back while the song heals
cl = lambda x, a=0.0, b=1.0: max(a, min(b, x)); sm = lambda u: u * u * (3 - 2 * u)
def glitch(im, g, r):
    """an old tape that jumps: coloured edges and torn stripes"""
    s = int(26 * g); o = im.copy(); o[:, s:, 2] = im[:, :W - s, 2]; o[:, :W - s, 0] = im[:, s:, 0]
    for _ in range(int(5 + 9 * g)): y = int(r.integers(0, H - 20)); h = int(r.integers(12, 40 + int(130 * g))); d = int(r.normal(0, 70 * g)); o[y:y + h] = np.roll(o[y:y + h], d, 1)
    y = int(r.integers(0, H - 60)); o[y:y + 26] = np.clip(o[y:y + 26].astype(np.int16) + r.integers(20, 110, (26, W, 1)), 0, 255).astype(np.uint8); return o
def frames(n):
    pc, nf = PT.pieces(n); E = FX[n]; r = np.random.default_rng(n); f = 0
    for i, j, p in pc:
        s, a = PT.shot(i); q = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f'/dev/shm/p39/c/{s}.mkv', '-vf', f'select=gte(n\\,{a}),scale=in_color_matrix=bt709:in_range=tv,format=bgr24', '-frames:v', str(j - i), '-vsync', '0', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
        for k in range(j - i):
            b = q.stdout.read(W * H * 3)
            if len(b) < W * H * 3: raise SystemExit(f'part {n}: {s} ends too early at {k} of {j - i}')
            im = np.frombuffer(b, np.uint8).reshape(H, W, 3); t = f / FPS; z = 1.0; dx = dy = 0.0
            for t0, g in E['punch']: z += g * np.exp(-(t - t0) / .13) if t >= t0 - 1e-6 else 0
            for t0, t1, g in E['push']: z += g * sm(cl((t - t0) / (t1 - t0))) if t0 <= t < t1 + .03 else 0
            for t0, g in E['shake']:
                if 0 <= t - t0 < .9: e = g * np.exp(-(t - t0) / .20); dx += e * r.normal(0, .8); dy += e * r.normal(0, 1); z = max(z, 1 + 2.2 * e / W)
            if z > 1.0008 or dx or dy: im = cv2.warpAffine(im, np.float32([[z, 0, W / 2 * (1 - z) + dx], [0, z, H * .45 * (1 - z) + dy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            if n == 4 and t < HEAL[1] and not 7.20 <= t < 8.16:
                u = sm(cl((t - HEAL[0]) / (HEAL[1] - HEAL[0]))); g = cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); im = cv2.addWeighted(im, .52 + .48 * u, g, .48 * (1 - u), 0)
            if n == 4 and HEAL[1] - .5 <= t < HEAL[1] + 1.0: e = np.exp(-((t - HEAL[1]) / .28) ** 2) * .30; l = cv2.resize(cv2.GaussianBlur(cv2.resize(im, (135, 240)), (0, 0), 9), (W, H)); im = cv2.addWeighted(im, 1, l, float(e), 0)
            for t0, d, g in E['glitch']:
                if t0 - 1e-6 <= t < t0 + d: im = glitch(im, g * r.uniform(.6, 1.0), r)
            yield im; f += 1
        q.stdout.close(); q.wait()
    while f < nf: yield np.zeros((H, W, 3), np.uint8); f += 1
def make(n, out):
    d = f'{PT.P}/{n}/build'; t = out + '.tmp.mp4'; c = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', d + '/mix.wav', '-vf', f'ass={d}/captions.ass:fontsdir=/home/claude/p37/fonts,scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-maxrate', '20M', '-bufsize', '34M', '-profile:v', 'high', '-g', '48', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', t], stdin=subprocess.PIPE); k = 0
    for im in frames(n): c.stdin.write(im.tobytes()); k += 1
    c.stdin.close()
    if c.wait(): raise SystemExit('ffmpeg failed')
    os.replace(t, out); print('part', n, k, 'pictures', round(k / FPS, 2), 's', round(os.path.getsize(out) / 1e6, 1), 'MB', flush=True)
if __name__ == '__main__': make(int(sys.argv[1]), sys.argv[2])
