# finish29.py: rendered frames (720x1280) -> motion blur -> gentle film finish -> 1080x1920 -> video with words and sound
#   python3 finish29.py calm | blur | post | video [mix.wav] [out.mp4]      calm: out/fr -> out/cm (less flicker), blur: out/cm -> out/mb, post: out/mb -> out/pp
import sys, os, json, glob, subprocess, math; import cv2, numpy as np
sys.path.insert(0, '/home/claude/noobw-render'); P = '/home/claude/p29'; cv2.setNumThreads(2); MODEL = '/home/claude/models_dl/fsrcnn/models/FSRCNN_x2.pb'
def grade(img, n, vig):
    f = img.astype(np.float32); mx = f.max(2, keepdims=True); m = np.clip((mx - 225) / 30, 0, 1); sm = cv2.GaussianBlur(cv2.resize(f * m, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), 7)
    f = f + cv2.resize(sm, (f.shape[1], f.shape[0])) * 0.14                                # soft glow around the bright bits
    x = f / 255.0; x = x * (1 + 0.10 * (x - 0.5) * (1 - np.clip(x, 0, 1)) * 4 * 0.5)       # a touch of contrast in the middle tones only
    f = x * 255.0 * vig[..., None]; f += np.random.default_rng(n).normal(0, 1.1, f.shape[:2])[..., None]; return np.clip(f, 0, 255).astype(np.uint8)
def up(img, sr):
    u = sr.upsample(img) if sr is not None else cv2.resize(img, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4); u = cv2.resize(u, (1080, 1920), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(u, (0, 0), 1.6); return cv2.addWeighted(u, 1.35, b, -0.35, 0)
def vignette(H, W, a=0.20): yy, xx = np.mgrid[0:H, 0:W]; r2 = ((xx - W / 2) / (W / 2)) ** 2 * 0.6 + ((yy - H / 2) / (H / 2)) ** 2 * 0.5; return (1 - a * np.clip(r2, 0, 1.3)).astype(np.float32)
def make_sr(): s = cv2.dnn_superres.DnnSuperResImpl_create(); s.readModel(MODEL); s.setModel('fsrcnn', 2); return s
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'calm':                                                                     # flow-aligned neighbours take the boiling out of the noise; never across a cut
        sys.path.insert(0, P + '/tech'); from snippets import calm; src, dst = P + '/out/fr', P + '/out/cm'; os.makedirs(dst, exist_ok=True); FB = json.load(open(P + '/build/cuts.json'))['fb']; NF = FB[-1]; FBs = set(FB)
        rd = lambda i: cv2.imread(f'{src}/g_{i:04d}.jpg'); mt = lambda i: os.path.getmtime(f'{src}/g_{i:04d}.jpg') if 0 <= i < NF else 0; c = {}; done = 0
        def g(i):
            if i not in c:
                c[i] = rd(i); [c.pop(k) for k in list(c) if k < i - 3]
                if c[i] is None: raise SystemExit(f'unreadable frame {i}')
            return c[i]
        for i in range(NF):
            o = f'{dst}/g_{i:04d}.jpg'
            if os.path.exists(o) and os.path.getmtime(o) > max(mt(i - 1), mt(i), mt(i + 1)): continue
            cv2.imwrite(o, calm(g(i - 1) if i > 0 and i not in FBs else None, g(i), g(i + 1) if i + 1 < NF and (i + 1) not in FBs else None), [cv2.IMWRITE_JPEG_QUALITY, 96]); done += 1
        print('calm', done, 'of', NF)
    if m == 'blur':
        from engine.episode import Episode; from engine import frames as F; print(F.mblur(Episode(P), SHUT=0.45))
    if m == 'post':
        src, dst = P + '/out/mb', P + '/out/pp'; os.makedirs(dst, exist_ok=True); sr = None; fs = sorted(glob.glob(src + '/g_*.jpg')); vig = None
        for p in fs:
            o = f'{dst}/{os.path.basename(p)}'
            if os.path.exists(o) and os.path.getmtime(o) > os.path.getmtime(p): continue
            im = cv2.imread(p); vig = vignette(*im.shape[:2]) if vig is None else vig; n = int(os.path.basename(p)[2:6]); cv2.imwrite(o, up(grade(im, n, vig), sr), [cv2.IMWRITE_JPEG_QUALITY, 94])
        print('post', len(fs))
    if m == 'video':
        mix = sys.argv[2] if len(sys.argv) > 2 else P + '/build/mix.wav'; out = sys.argv[3] if len(sys.argv) > 3 else P + '/out/noobw_monster_in_my_room.mp4'; n = len(glob.glob(P + '/out/pp/g_*.jpg')); need = round(json.load(open(P + '/build/timeline.json'))['end'] * 24)
        if n != need: raise SystemExit(f'{n} frames, need {need}')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', P + '/out/pp/g_%04d.jpg', '-i', mix, '-vf', f'ass={P}/build/captions.ass', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-shortest', '-movflags', '+faststart', out], check=True); print(out)
