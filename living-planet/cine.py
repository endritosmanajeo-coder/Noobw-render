# cine.py: common things for all shots of "What happens after Doomsday": film look, render, helpers
import sys, os, math, time; sys.path[:0] = ['/home/claude/p42', '/home/claude/p40']; sys.path.append('/home/claude/noobw-render/blender')
import numpy as np, cv2, bpy; import world as W; from world import *; import air as AI
OUT = '/home/claude/p42/f'; os.makedirs(OUT, exist_ok=True); WW, HH = 540, 960
def start(spp=8, w=WW, h=HH):
    S, cam = scene(w, h, spp)[:2]; S.render.use_persistent_data = True; S.cycles.max_bounces = 3; return S, cam
def bgcol(S, c, g=1.0): b = S.world.node_tree.nodes['Background']; b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = g
def glow(y, th=.9, a=.45, b=.34, s=1.0): hi = np.clip(y - th, 0, 7); k = y.shape[1] / 540 * s; q = cv2.resize(hi, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); g1 = cv2.GaussianBlur(q, (0, 0), 1.7 * k); g2 = cv2.GaussianBlur(q, (0, 0), 7 * k); g3 = cv2.GaussianBlur(q, (0, 0), 24 * k); return y + cv2.resize(g1 * a + g2 * b + g3 * b * .7, (y.shape[1], y.shape[0]), interpolation=cv2.INTER_CUBIC)
def look8(lin, fr=0, gain=1.0, gl=True, vig=.22, grain=.5, **k): y = np.clip(lin, 0, 60); y = glow(y, **k) if gl else y; return AI.grade(np.ascontiguousarray(y, np.float32), fr, bloom=.05, vignette=vig, grain=grain, gain=gain)
def smooth(a, b, x): u = np.clip((x - a) / (b - a + 1e-9), 0, 1); return u * u * (3 - 2 * u)
def ein(x, p=3): return np.clip(x, 0, 1) ** p
def eout(x, p=3): return 1 - (1 - np.clip(x, 0, 1)) ** p
def shake(t, amt, seed=0, f=11.): return np.array([wander(t, f, seed + k) for k in range(3)]) * amt
def save(name, i, im): d = f'{OUT}/{name}'; os.makedirs(d, exist_ok=True); cv2.imwrite(f'{d}/{i:04d}.jpg', im, [1, 95])
def run(name, n, fn, only=None, step=1):
    """fn(i, t) -> finished 8 bit picture. Pictures that exist are kept, so it can be started again at any time"""
    t0 = time.time(); k = 0
    for i in (only if only is not None else range(0, n, step)):
        if only is None and os.path.exists(f'{OUT}/{name}/{i:04d}.jpg'): continue
        save(name if only is None else name + '_t', i, fn(i, i / FPS)); k += 1
        if k in (1, 3) or k % 24 == 0: print(name, i, 'of', n, f'{(time.time() - t0) / k:.2f} s each', flush=True)
    print(name, 'DONE', flush=True)
def sheet(name, ids, out, w=270):
    ims = [cv2.imread(f'{OUT}/{name}/{i:04d}.jpg') for i in ids]; ims = [cv2.resize(q, (w, int(q.shape[0] * w / q.shape[1])), interpolation=cv2.INTER_AREA) for q in ims if q is not None]; cv2.imwrite(out, np.hstack(ims), [1, 90])
