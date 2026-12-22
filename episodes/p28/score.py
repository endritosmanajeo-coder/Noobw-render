# YOUR REFLECTION BLINKS FIRST - score, real orchestra (lib/orch.py, VSCO 2 CE, CC0). Original "mirror waltz" in E minor that is
# played twice - once forward and once as its own mirror image (inverted melody) - a music-box piano + harp over soft strings, pizzicato steps,
# a creepy tremolo cluster for the Glass Smile, a big swell at the swap, total silence before the reveal, an unresolved ending.
import sys, json, numpy as np, soundfile as sf
sys.path.insert(0, '/home/claude/bl'); import orch
P = '/home/claude/p28'; SR = orch.SR
TM = json.load(open(P + '/build/timing.json')); LN = TM['lines']; END = TM['end']; DUR = END + 1.5
def L(i): return LN[f'{i:02d}'][0]
def LE(i): return LN[f'{i:02d}'][1]
S = orch.Score(DUR, seed=26)
MEL = [(0, 76, 1), (1, 79, 1), (2, 83, 1), (3, 81, 2), (5, 79, 1), (6, 78, 1), (7, 79, 1), (8, 76, 1), (9, 75, 3),
       (12, 76, 1), (13, 79, 1), (14, 83, 1), (15, 84, 2), (17, 83, 1), (18, 81, 1), (19, 79, 1), (20, 78, 1), (21, 76, 3)]
INV = [(b, 2 * 76 - m, d) for b, m, d in MEL]                              # the melody's mirror image (inverted around E)
CH = [(40, [55, 59, 64]), (45, [57, 60, 64]), (47, [54, 59, 63]), (40, [55, 59, 64]), (36, [55, 60, 64]), (38, [54, 57, 62]), (35, [54, 59, 63]), (40, [55, 59, 64])]
def tune(inst, t0, B, vel, mel=MEL, up=0, legato=False):
    for k, (b, m, d) in enumerate(mel): S.note(inst, t0 + b * B, m + up, d * B * 1.05, vel, **({'legato': k > 0} if legato else {}))
def bed(t0, B, vel, bars, strings=True):
    for i in bars:
        bs, c = CH[i % 8]; tb = t0 + i * 3 * B
        if strings: S.note('vc_sus', tb, bs, 3 * B + 0.05, vel, att=0.25); S.note('vla_sus', tb, c[1], 3 * B + 0.05, vel * 0.85, att=0.3); S.note('cb_sus', tb, bs - 12, 3 * B + 0.05, vel * 0.7, att=0.3)
        S.note('harp', tb, bs + 12, 1.6, vel * 0.8); [S.chord('harp', tb + b * B, c, 0.8 * B, vel * 0.55) for b in (1, 2)]
# hook: tremolo cluster + the Glass Smile sting
for m in (83, 84): S.note('vln_trem', 0.05, m, L(1), 0.45, att=0.15)
S.note('vc_trem', 0.0, 40, L(1) + 0.2, 0.5, att=0.1); S.note('piano', 0.35, 88, 1.5, 0.5)
# lines 1-6: the mirror waltz, music box (piano up an octave) + harp bed, pizzicato steps
B = 0.5; tune('piano', L(1) - 0.1, B, 0.42, up=12); bed(L(1) - 0.1, B, 0.38, range(8), strings=False)
t = L(1)
while t < L(4): S.note('vln_pizz', t, 64 if int(t / B) % 2 else 71, 0.3, 0.35); t += B
bed(L(4) - 0.1, 0.52, 0.42, range(6))                                     # strings enter when it stops copying him
tune('vln_sus', L(5) - 0.1, 0.48, 0.5, legato=True)                       # the crying: violins sing the tune
# line 6: help me - a fragile high violin over a held low E
S.note('vln_sus', L(6), 88, LE(6) - L(6) + 0.6, 0.35, att=0.5); S.note('cb_sus', L(6), 28, LE(6) - L(6) + 0.8, 0.4, att=0.5)
# line 7: warnings - the MIRRORED tune, darker, on the piano low
tune('piano', L(7) - 0.1, 0.45, 0.4, mel=INV, up=-12)
# line 8: the Glass Smile - creepy cluster
for m in (82, 83, 84): S.note('vln_trem', L(8), m, LE(8) - L(8) + 0.5, 0.5, att=0.4)
S.note('vc_trem', L(8), 40, LE(8) - L(8) + 0.5, 0.55, att=0.2); S.note('vc_trem', L(8), 41, LE(8) - L(8) + 0.5, 0.5, att=0.2)
# lines 9-10: the touch and the swap - harp glissando up, everything swells, then a sudden cut
S.arp('harp', L(9) + 0.6, [52, 55, 59, 64, 67, 71, 76, 79, 83, 88], 0.06, 1.8, 0.5)
for i, (bs, c) in enumerate(CH[:3]):
    tb = L(9) - 0.1 + i * 1.2; S.note('vc_sus', tb, bs, 1.25, 0.6, att=0.15); S.note('cb_sus', tb, bs - 12, 1.25, 0.5, att=0.2); S.note('vla_sus', tb, c[1], 1.25, 0.55, att=0.2); S.note('vln_sus', tb, c[2] + 12, 1.25, 0.55, att=0.25)
for inst in ('vln_sus', 'vla_sus', 'vc_sus', 'cb_sus'): S.expr(inst, [(0, 1.0), (L(9), 0.8), (L(10) + 0.3, 1.25), (L(10) + 0.35, 0.0), (L(11) - 0.2, 0.0), (L(11), 1.0), (DUR, 1.0)])
# line 11: the signs - the waltz again, but now the RIGHT way round in the strings (the world is the right way round)
tune('vln_sus', L(11) - 0.1, 0.44, 0.5, legato=True); bed(L(11) - 0.1, 0.44, 0.4, range(4))
# silence before the reveal (gate), then the mirrored tune alone on a music box for the last line
tune('piano', L(13) - 0.1, 0.42, 0.36, mel=INV[:9], up=12)
tf = END - 0.5
for inst, m in (('cb_sus', 28), ('vc_sus', 40), ('vla_sus', 58), ('vln_sus', 71), ('vln_sus', 77)): S.note(inst, tf, m, DUR - tf - 0.3, 0.42, att=0.2)
mix = S.render(verb=0.36)
T = np.arange(len(mix)) / SR; gate = np.ones(len(mix)); gate[(T > LE(11) + 0.15) & (T < L(12) + 0.2)] = 0.0; gate[(T > LE(12) + 0.1) & (T < L(13) - 0.15)] = 0.0
gate = np.convolve(gate, np.ones(1764) / 1764, 'same'); mix = mix * gate[:, None]
mix /= np.abs(mix).max() / 0.9; sf.write(P + '/build/score.wav', mix.astype(np.float32), SR); print('score ok', round(len(mix) / SR, 1))
