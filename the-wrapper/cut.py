# tight Shorts cut: drop whole shots (frames + mixed audio + captions) -> out/cut frames, build/mix_cut.wav, build/captions_cut.ass, build/timing_cut.json
import json, os, numpy as np, soundfile as sf, subprocess
CU = json.load(open('/home/claude/p11/build/cuts.json')); FB = CU['fb']; NAMES = CU['names']; FPS = 24
DROP = {'s05', 's09', 's18', 's24'}
keep = []                                        # (f0, f1) frame ranges kept
for i, n in enumerate(NAMES):
    if n not in DROP: keep.append((FB[i], FB[i + 1]))
mr = []
for a, b in keep:
    if mr and mr[-1][1] == a: mr[-1] = (mr[-1][0], b)
    else: mr.append((a, b))
os.makedirs('/home/claude/p11/out/cut', exist_ok=True); k = 0
for a, b in mr:
    for f in range(a, b):
        dst = f'/home/claude/p11/out/cut/g_{k:04d}.jpg'
        if os.path.exists(dst): os.remove(dst)
        os.link(f'/home/claude/p11/out/pp/g_{f:04d}.jpg', dst); k += 1
A, SR = sf.read('/home/claude/p11/build/mix.wav'); xf = int(0.03 * SR); out = None
for a, b in mr:
    seg = A[int(a / FPS * SR):int(b / FPS * SR)].copy()
    if out is None: out = seg; continue
    r = np.linspace(0, 1, xf)[:, None]; out[-xf:] = out[-xf:] * (1 - r) + seg[:xf] * r; out = np.concatenate([out, seg[xf:]])
tail = A[int(mr[-1][1] / FPS * SR):]; out = np.concatenate([out, tail])
sf.write('/home/claude/p11/build/mix_cut.wav', out.astype(np.float32), SR)
def remap(t):
    acc = 0.0
    for a, b in mr:
        a_, b_ = a / FPS, b / FPS
        if t < a_: return None
        if t < b_: return acc + t - a_
        acc += b_ - a_
    return None
TM = json.load(open('/home/claude/p11/build/timing.json')); words = []
for w, t0, t1, who in TM['words']:
    r0, r1 = remap(t0), remap(t1 - 0.01)
    if r0 is not None and r1 is not None: words.append([w, round(r0, 3), round(r1 + 0.01, 3), who])
end = k / FPS; json.dump({'lines': TM['lines'], 'words': words, 'end': round(end, 2)}, open('/home/claude/p11/build/timing_cut.json', 'w'))
src = open('/home/claude/p11/captions.py').read().replace("/home/claude/p11/build/timing.json", "/home/claude/p11/build/timing_cut.json").replace("build/captions.ass", "build/captions_cut.ass")
exec(src)
print('cut frames', k, 'seconds', round(end, 2), 'audio', round(len(out) / SR, 2))
