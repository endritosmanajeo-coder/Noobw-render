# Music A/B: the SAME notes played by our current General MIDI soundfont (old) and by real recorded orchestra samples (new),
# through the same hall reverb, loudness-matched. Two cues: a tender waltz (Grandma: "I wish I could dance again") and a creepy cue.
import sys, json, numpy as np, soundfile as sf, tinysoundfont, pyloudnorm as pyln, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0, '/home/claude/bl'); import orch
SR = orch.SR; SF2 = '/home/claude/sf2/GeneralUser-GS.sf2'; OUT = '/home/claude/p22/music'
import os; os.makedirs(OUT, exist_ok=True)
GM = {'piano': 0, 'harp': 46, 'vln_sus': 48, 'vla_sus': 48, 'vc_sus': 48, 'cb_sus': 48, 'vln_trem': 44, 'vc_trem': 44, 'vln_pizz': 45}

def tender():
    B = 0.625; t0 = 0.3; bar = lambda i, b=0: t0 + (i * 3 + b) * B; E = []; curves = {}
    mel = [(0, 0, 69, 1), (0, 1, 74, 1), (0, 2, 78, 1), (1, 0, 78, 2), (1, 2, 76, 1), (2, 0, 74, 1), (2, 1, 76, 1), (2, 2, 74, 1), (3, 0, 73, 3),
           (4, 0, 69, 1), (4, 1, 74, 1), (4, 2, 78, 1), (5, 0, 83, 2), (5, 2, 81, 1), (6, 0, 79, 1), (6, 1, 78, 1), (6, 2, 76, 1), (7, 0, 74, 3)]
    for k, (i, b, m, d) in enumerate(mel):
        if i < 4: E.append(('piano', bar(i, b), m, d * B * 1.05, 0.5, {}))
        else: E.append(('vln_sus', bar(i, b), m, d * B + (2.2 if i == 7 else 0), 0.62, {'legato': k > 9}))
    bass = [50, 47, 43, 45, 50, 47, 40, 50]; ch = {0: [54, 57, 62], 1: [54, 59, 62], 2: [55, 59, 62], 3: [52, 57, 61], 4: [54, 57, 62], 5: [54, 59, 62], 6: [52, 55, 59, 62]}
    for i in range(7):
        lv = 1.0 if i < 4 else 0.8                                         # piano steps back when the strings take the tune
        E.append(('piano', bar(i), bass[i], 3 * B, 0.45 * lv, {}))
        if i == 6: E += [('piano', bar(6, 1), m, 0.9 * B, 0.32, {}) for m in ch[6]] + [('piano', bar(6, 2), m, 0.9 * B, 0.32, {}) for m in (52, 55, 61)] + [('piano', bar(6, 2), 45, B, 0.4, {})]
        else: E += [('piano', bar(i, b), m, 0.9 * B, 0.3 * lv, {}) for b in (1, 2) for m in ch[i]]
    E += [('piano', bar(7), m, 3 * B + 2.2, 0.38, {}) for m in (38, 50, 54, 57, 62)]
    E += [('harp', bar(3) + k * 0.5 * B, m, 2.5, 0.5, {}) for k, m in enumerate([45, 52, 57, 61, 64, 69, 73, 76])]
    E += [('harp', bar(7, 1) + k * 0.16, m, 3.0, 0.42, {}) for k, m in enumerate([50, 57, 62, 66, 69, 74, 78, 81, 86])]
    vla = [(4, 66, 3), (5, 66, 3), (6, 67, 3), (7, 66, 3)]; vc = [(4, 0, 50, 3), (5, 0, 47, 3), (6, 0, 52, 2), (6, 2, 45, 1), (7, 0, 50, 3)]
    E += [('vla_sus', bar(i), m, d * B + (2.2 if i == 7 else 0.05), 0.5, {'att': 0.25}) for i, m, d in vla]
    E += [('vc_sus', bar(i, b), m, d * B + (2.2 if i == 7 else 0.05), 0.55, {'att': 0.15}) for i, b, m, d in vc]
    E += [('cb_sus', bar(i, b), m - 12, d * B + (2.2 if i == 7 else 0.05), 0.45, {'att': 0.2}) for i, b, m, d in vc]
    s = [(0, 0.7), (bar(4), 0.7), (bar(5), 0.85), (bar(6, 2), 0.9), (bar(7), 0.75), (bar(8) + 2.0, 0.5)]
    for k in ('vln_sus', 'vla_sus', 'vc_sus', 'cb_sus'): curves[k] = s
    return E, curves, bar(8) + 2.8

def creepy():
    E = [('cb_sus', 0.2, 28, 6.4, 0.62, {'att': 0.8}), ('vc_trem', 0.4, 40, 6.2, 0.58, {'att': 1.0}), ('vc_trem', 0.4, 41, 6.2, 0.58, {'att': 1.0}),
         ('vln_trem', 1.2, 84, 5.4, 0.42, {'att': 1.6}), ('vln_trem', 1.2, 85, 5.4, 0.42, {'att': 1.6})]
    r = np.random.default_rng(5)
    E += [('vln_pizz', 1.0 + k * 0.42 + float(r.normal(0, 0.04)), m, 0.5, 0.6, {}) for k, m in enumerate([71, 70, 69, 68, 67, 66, 65, 64, 63, 64, 63])]
    E += [('piano', 2.6, 88, 2.5, 0.4, {}), ('piano', 4.1, 89, 2.0, 0.45, {})] + [('piano', 6.6, m, 1.6, 0.8, {}) for m in (28, 29, 35, 40)]
    cut = [(0, 0.85), (6.5, 1.25), (6.62, 0.0), (9, 0.0)]
    return E, {k: cut for k in ('cb_sus', 'vc_trem', 'vln_trem', 'vln_pizz')}, 8.8

def render_new(E, curves, dur):
    S = orch.Score(dur)
    for inst, t, m, d, v, kw in E: S.note(inst, t, m, d, v, **kw)
    for k, p in curves.items(): S.expr(k, p)
    return S.render(verb=0.32)

def render_old(E, curves, dur):
    """What the channel uses now: the General MIDI soundfont, one synth per section, then the SAME seating, curves and hall."""
    S = orch.Score(dur); n = S.n
    for inst in sorted(set(e[0] for e in E)):
        s = tinysoundfont.Synth(samplerate=SR); sid = s.sfload(SF2); s.program_select(0, sid, 0, GM[inst], False)
        ev = sorted([(t, 1, m, v) for i_, t, m, d, v, kw in E if i_ == inst] + [(t + d, 0, m, 0) for i_, t, m, d, v, kw in E if i_ == inst])
        out, cur = [], 0
        for t, on, m, v in ev:
            k = int(t * SR) - cur
            if k > 0: out.append(np.frombuffer(s.generate(k), np.float32).reshape(-1, 2)); cur += k
            (s.noteon(0, m, int(20 + v * 100)) if on else s.noteoff(0, m))
        if n > cur: out.append(np.frombuffer(s.generate(n - cur), np.float32).reshape(-1, 2))
        S.bus[inst] = np.concatenate(out)[:n].copy()
    for k, p in curves.items(): S.expr(k, p)
    return S.render(verb=0.32)

def loud(x, lufs=-18.0):
    m = pyln.Meter(SR); y = pyln.normalize.loudness(x.astype(np.float64), m.integrated_loudness(x.astype(np.float64)), lufs)
    pk = np.abs(y).max(); return (y * (0.9 / pk if pk > 0.9 else 1)).astype(np.float32)

if __name__ == '__main__':
    for name, fn in (('tender', tender), ('creepy', creepy)):
        E, C, dur = fn()
        for ver, r in (('old', render_old), ('new', render_new)):
            y = loud(r(E, C, dur)); sf.write(f'{OUT}/{name}_{ver}.wav', y, SR); print(name, ver, round(len(y) / SR, 2), 'peak', round(float(np.abs(y).max()), 2), flush=True)
