# EVERY HUG SWAPS YOUR AGES - score, played by the REAL orchestra (lib/orch.py, VSCO 2 CE samples, CC0).
# An original waltz ("Grandma's waltz", D major): magic chord + harp gliss on the hook, creepy pizzicato for the rule, the waltz on a lone
# piano for Grandma, strings join for "she spent hers taking care of me", a swell into the hug, a creepy tremolo cluster for the Knitter,
# near-silence for "And I was ninety", total silence before the twist, a music-box piano under it, and the full waltz for the dance.
import sys, json, numpy as np, soundfile as sf
sys.path.insert(0, '/home/claude/bl'); import orch
P = '/home/claude/p23'; SR = orch.SR
TM = json.load(open(P + '/build/timing.json')); LN = TM['lines']; END = TM['end']; DUR = END + 1.5
def L(i): return LN[f'{i:02d}'][0]
def LE(i): return LN[f'{i:02d}'][1]
S = orch.Score(DUR, seed=23)
MEL = [(0, 0, 69, 1), (0, 1, 74, 1), (0, 2, 78, 1), (1, 0, 78, 2), (1, 2, 76, 1), (2, 0, 74, 1), (2, 1, 76, 1), (2, 2, 74, 1), (3, 0, 73, 3),
       (4, 0, 69, 1), (4, 1, 74, 1), (4, 2, 78, 1), (5, 0, 83, 2), (5, 2, 81, 1), (6, 0, 79, 1), (6, 1, 78, 1), (6, 2, 76, 1), (7, 0, 74, 3)]
BASS = {0: 50, 1: 47, 2: 43, 3: 45, 4: 50, 5: 47, 6: 40, 7: 50}
CHD = {0: [54, 57, 62], 1: [54, 59, 62], 2: [55, 59, 62], 3: [52, 57, 61], 4: [54, 57, 62], 5: [54, 59, 62], 6: [52, 55, 59, 62], 7: [54, 57, 62]}
def piano_waltz(t0, B, bars, vel=0.5, rh=True, lh=True, up=0, first=0):
    for i in bars:
        tb = t0 + (i - first) * 3 * B
        if rh:
            for (bi, b, m, d) in MEL:
                if bi == i: S.note('piano', tb + b * B, m + up, d * B * 1.05, vel)
        if lh:
            S.note('piano', tb, BASS[i], 3 * B, vel * 0.85)
            for b in (1, 2): S.chord('piano', tb + b * B, CHD[i], 0.9 * B, vel * 0.6)
cut_all = lambda a, b: [(0, 1.0), (a, 1.0), (a + 0.02, 0.0), (b - 0.02, 0.0), (b, 1.0), (DUR, 1.0)]
# 1) HOOK: harp glissando + a warm D chord with a shimmer of high tremolo
S.arp('harp', 0.04, [50, 52, 54, 55, 57, 59, 61, 62, 64, 66, 67, 69, 71, 73, 74, 76, 78, 79, 81, 83, 85, 86], 0.026, 2.2, 0.45)
for inst, m, v in (('vla_sus', 66, 0.5), ('vc_sus', 50, 0.55), ('cb_sus', 38, 0.45), ('vln_sus', 74, 0.45), ('vln_sus', 78, 0.42)): S.note(inst, 0.05, m, L(1) + 0.25, v, att=0.12)
for m in (81, 86): S.note('vln_trem', 0.1, m, L(1) + 0.2, 0.35, att=0.3)
# 2) THE RULE: sneaky pizzicato in D minor over a low cello tremolo
S.note('vc_trem', L(1) - 0.05, 38, L(3) - L(1) - 0.1, 0.42, att=0.35); S.note('vln_trem', L(1) + 0.3, 81, L(3) - L(1) - 0.5, 0.25, att=0.6)
t = L(1); k = 0
while t < L(3) - 0.25: S.note('vln_pizz', t, [62, 65, 69, 65, 62, 65, 70, 69][k % 8], 0.4, 0.5 + 0.1 * (k % 4 == 0)); t += 0.31; k += 1
S.note('harp', L(2) + 1.0, 38, 2.5, 0.5)
# 3) GRANDMA: the waltz alone on the piano (bars 1-4), stretched to fit lines 3-5
B3 = min(0.75, max(0.5, (L(6) - L(3) + 0.1) / 12)); piano_waltz(L(3) - 0.15, B3, range(4), 0.5)
# 4) "Everyone said... / But she spent hers...": strings join, Bm G D A, piano keeps the waltz under them
B4 = (L(8) - L(6) + 0.1) / 12; prog = [(47, [54, 59, 62], 66, 59), (43, [55, 59, 62], 67, 62), (50, [54, 57, 62], 66, 62), (45, [52, 57, 61], 64, 61)]
for i, (bs, ch, va, vn) in enumerate(prog):
    tb = L(6) - 0.1 + i * 3 * B4
    S.note('piano', tb, bs, 3 * B4, 0.4); [S.chord('piano', tb + b * B4, ch, 0.9 * B4, 0.26) for b in (1, 2)]
    S.note('vla_sus', tb, va, 3 * B4 + 0.1, 0.45, att=0.3); S.note('vc_sus', tb, bs, 3 * B4 + 0.1, 0.5, att=0.25); S.note('cb_sus', tb, bs - 12, 3 * B4 + 0.1, 0.4, att=0.3)
    if i >= 2: S.note('vln_sus', tb, vn + 12, 3 * B4 + 0.1, 0.4, att=0.35)
S.expr('vla_sus', [(0, 1.0), (L(6), 0.6), (L(8), 1.0), (DUR, 1.0)]); S.expr('vc_sus', [(0, 1.0), (L(6), 0.6), (L(8), 1.0), (DUR, 1.0)])
# 5) THE HUG: the violins sing bars 5-6 of the waltz, everything swells, a harp run leads into the swap
B5 = (L(9) - L(8) + 0.05) / 6
for k, (bi, b, m, d) in enumerate([x for x in MEL if x[0] in (4, 5)]): S.note('vln_sus', L(8) - 0.05 + ((bi - 4) * 3 + b) * B5, m, d * B5 + 0.05, 0.62, legato=k > 0)
for i, (bs, va) in enumerate(((50, 66), (47, 66))):
    tb = L(8) - 0.05 + i * 3 * B5; S.note('vla_sus', tb, va, 3 * B5 + 0.05, 0.55, att=0.15); S.note('vc_sus', tb, bs, 3 * B5 + 0.05, 0.6, att=0.12); S.note('cb_sus', tb, bs - 12, 3 * B5 + 0.05, 0.5, att=0.15)
S.arp('harp', L(9) - 0.55, [57, 61, 64, 69, 73, 76, 81], 0.07, 1.5, 0.5)
# 6) THE SWAP: harp glissando + a creepy tremolo cluster (the Knitter), cut dead at "And I was ninety"
S.arp('harp', L(9) - 0.02, [62, 64, 66, 69, 71, 74, 76, 78, 81, 83, 86, 88, 90, 93], 0.03, 1.8, 0.5)
for m in (84, 85): S.note('vln_trem', L(9) + 0.1, m, L(10) - L(9) - 0.1, 0.5, att=0.4)
for m in (40, 41): S.note('vc_trem', L(9), m, L(10) - L(9), 0.55, att=0.3)
S.note('cb_sus', L(9), 28, L(10) - L(9), 0.55, att=0.2)
for inst in ('vln_trem', 'vc_trem'): S.expr(inst, [(0, 1.0), (L(9), 0.8), (L(10) - 0.05, 1.3), (L(10) - 0.03, 0.0), (L(11) - 0.2, 0.0), (L(11), 1.0), (DUR, 1.0)])
S.expr('cb_sus', [(0, 1.0), (L(9), 1.0), (L(10) - 0.03, 1.2), (L(10) - 0.01, 0.0), (L(10) + 0.05, 0.0), (L(10) + 0.06, 1.0), (DUR, 1.0)])
# 7) "And I was ninety.": almost nothing - a low D and a high piano ping
S.note('cb_sus', L(10) + 0.06, 26, LE(10) - L(10) + 0.6, 0.35, att=0.3); S.note('piano', L(10) + 0.08, 90, 2.0, 0.42); S.note('piano', L(10) + 0.6, 78, 2.0, 0.3)
# 8) the photo: a slow harp arpeggio in B minor
S.arp('harp', L(11) - 0.05, [47, 54, 59, 62, 66, 71], 0.28, 2.0, 0.42)
# 9) SILENCE before the twist (handled by the final gate), then a music-box piano: bars 1-2 of the waltz an octave up
B9 = 0.55; piano_waltz(L(12) - 0.05, B9, range(2), 0.38, rh=True, lh=False, up=12)
S.note('vla_sus', L(12) + 0.6, 66, LE(12) - L(12), 0.32, att=0.8)
# 10) THE DANCE: the full waltz, bars 5-7 + an open chord that falls back into the hook (loop)
B10 = max(0.42, min(0.6, (END - 0.4 - L(13)) / 9)); t10 = L(13) - 0.1
for k, (bi, b, m, d) in enumerate([x for x in MEL if x[0] in (4, 5, 6)]): S.note('vln_sus', t10 + ((bi - 4) * 3 + b) * B10, m, d * B10 + 0.05, 0.6, legato=k > 0)
for i, bi in enumerate((4, 5, 6)):
    tb = t10 + i * 3 * B10; S.note('cb_sus', tb, BASS[bi] - 12, 0.9 * B10, 0.55); S.note('vc_sus', tb, BASS[bi], 0.9 * B10, 0.55)
    for b in (1, 2):
        for m in CHD[bi][:3]: S.note('vla_sus' if m < 58 else 'vln_sus', tb + b * B10, m, 0.42 * B10, 0.4)
        S.chord('piano', tb + b * B10, CHD[bi], 0.8 * B10, 0.28)
    S.arp('harp', tb, [BASS[bi], BASS[bi] + 7, BASS[bi] + 12, BASS[bi] + 16 if bi != 5 else BASS[bi] + 15], 0.12, 1.2, 0.35)
tf = t10 + 9 * B10
for inst, m in (('cb_sus', 33), ('vc_sus', 45), ('vla_sus', 62), ('vla_sus', 64), ('vln_sus', 67), ('vln_sus', 73)): S.note(inst, tf, m, DUR - tf - 0.5, 0.48, att=0.1)
S.arp('harp', tf, [45, 52, 57, 62, 64, 67, 73, 76], 0.08, 2.0, 0.42)
mix = S.render(verb=0.3)
T = np.arange(len(mix)) / SR; gate = np.ones(len(mix))
gate[(T > LE(11) + 0.05) & (T < L(12) - 0.05)] = 0.0                       # dead silence right before the twist
gate = np.convolve(gate, np.ones(882) / 882, 'same'); mix = mix * gate[:, None]
mix /= np.abs(mix).max() / 0.9; sf.write(P + '/build/score.wav', mix.astype(np.float32), SR); print('score ok', round(len(mix) / SR, 1))
