# THE RAIN ERASES PEOPLE - score, real orchestra (lib/orch.py, VSCO 2 CE, CC0). Original "rain lullaby" in A minor:
# pizzicato raindrops + harp, a lonely piano tune for the girl, a creepy tremolo cluster when the cloud smiles, strings swell when Noob
# steps into the rain, almost nothing while he fades, warm C major when she draws him home, silence before the blink, open ending.
import sys, json, numpy as np, soundfile as sf
sys.path.insert(0, '/home/claude/bl'); import orch
P = '/home/claude/p24'; SR = orch.SR
TM = json.load(open(P + '/build/timing.json')); LN = TM['lines']; END = TM['end']; DUR = END + 1.5
def L(i): return LN[f'{i:02d}'][0]
def LE(i): return LN[f'{i:02d}'][1]
S = orch.Score(DUR, seed=24)
TUNE = [(0, 76, 1), (1, 72, 1), (2, 74, 1), (3, 71, 2), (5, 69, 1), (6, 72, 1), (7, 71, 1), (8, 69, 1), (9, 68, 2), (11, 64, 1),
        (12, 76, 1), (13, 77, 1), (14, 76, 1), (15, 74, 2), (17, 72, 1), (18, 71, 1), (19, 72, 1), (20, 74, 1), (21, 69, 3)]
CH = [(45, [57, 60, 64]), (41, [57, 60, 65]), (43, [55, 59, 62]), (40, [56, 59, 64]), (45, [57, 60, 64]), (38, [57, 62, 65]), (40, [56, 59, 62]), (45, [57, 60, 64])]
def tune(inst, t0, B, vel, up=0, legato=False):
    for k, (b, m, d) in enumerate(TUNE): S.note(inst, t0 + b * B, m + up, d * B * 1.05, vel, **({'legato': k > 0} if legato else {}))
def chords(t0, B, vel, inst='piano', bars=range(8)):
    for i in bars:
        bs, c = CH[i]; tb = t0 + i * 3 * B
        if inst == 'piano': S.note('piano', tb, bs, 3 * B, vel); [S.chord('piano', tb + b * B, c, 0.9 * B, vel * 0.6) for b in (1, 2)]
        else: S.note('vc_sus', tb, bs, 3 * B + 0.05, vel, att=0.2); S.note('cb_sus', tb, bs - 12, 3 * B + 0.05, vel * 0.8, att=0.25); S.note('vla_sus', tb, c[1], 3 * B + 0.05, vel * 0.85, att=0.3)
def drops(t0, t1, rate, vel=0.4, seed=1):
    r = np.random.default_rng(seed); t = t0
    while t < t1: S.note('vln_pizz' if r.random() < 0.7 else 'harp', t, int(r.choice([76, 79, 81, 84, 88, 72])), 0.4, vel * r.uniform(0.7, 1.1)); t += r.exponential(1 / rate)
# hook: heavy rain, the creepy cluster, the yellow umbrella chord
S.note('vln_trem', 0.05, 84, L(1), 0.45, att=0.2); S.note('vln_trem', 0.05, 85, L(1), 0.45, att=0.2); S.note('vc_trem', 0.0, 40, L(1) + 0.2, 0.5, att=0.15); drops(0.0, L(1), 9, 0.5)
# lines 1-5: drizzle + the lonely tune on the piano (the city), then the vendor's street
B = 0.55; drops(L(1), L(5), 3.5, 0.35, 2); tune('piano', L(1) - 0.1, B, 0.42); chords(L(1) - 0.1, B, 0.3, bars=range(min(8, int((L(5) - L(1)) / (3 * B)) + 1)))
# line 4: the clouds - low tremolo + a dark held chord
S.note('vc_trem', L(4) - 0.1, 41, LE(4) - L(4) + 0.6, 0.45, att=0.4); S.note('cb_sus', L(4) - 0.1, 29, LE(4) - L(4) + 0.6, 0.45, att=0.4)
# lines 5-7: the girl - harp + piano tune an octave up, strings enter softly
S.arp('harp', L(5) - 0.1, [57, 60, 64, 69, 72, 76], 0.12, 2.0, 0.4); tune('piano', L(6) - 0.2, 0.5, 0.36, up=12); chords(L(6) - 0.2, 0.5, 0.35, 'strings', range(6))
# line 8: the cloud smiles - silence, then a rising creepy cluster
for m in (83, 84, 85): S.note('vln_trem', L(8) + 0.1, m, LE(8) - L(8) + 0.4, 0.5, att=0.5)
S.note('vc_trem', L(8), 40, LE(8) - L(8) + 0.5, 0.55, att=0.3); S.note('cb_sus', L(8), 28, LE(8) - L(8) + 0.6, 0.55, att=0.2)
# lines 9-11: pouring - fast pizz rain, strings swell as he steps into it, then thin out as he fades
drops(L(9), L(12), 12, 0.5, 3); B2 = 0.5
for i, (bs, c) in enumerate(CH[:6]):
    tb = L(9) - 0.1 + i * 3 * B2; S.note('vc_sus', tb, bs, 3 * B2 + 0.05, 0.6, att=0.12); S.note('cb_sus', tb, bs - 12, 3 * B2, 0.5, att=0.15); S.note('vla_sus', tb, c[1], 3 * B2, 0.5, att=0.2)
tune('vln_sus', L(10) - 0.1, 0.42, 0.62, legato=True)
for inst in ('vln_sus', 'vla_sus', 'vc_sus', 'cb_sus'): S.expr(inst, [(0, 1.0), (L(10), 0.8), (L(11), 1.1), (L(12) - 0.3, 0.5), (L(12), 0.15), (L(13), 0.15), (L(13) + 1.0, 1.0), (DUR, 1.0)])
# line 12: almost nothing - one high violin note, a low A
S.note('vln_sus', L(12), 81, LE(12) - L(12) + 0.5, 0.35, att=0.6); S.note('cb_sus', L(12), 33, LE(12) - L(12) + 0.5, 0.35, att=0.5)
# lines 13-14: drawn home - warm C major, harp, the tune in major on the violins
S.arp('harp', L(13) - 0.1, [48, 55, 60, 64, 67, 72, 76, 79], 0.1, 2.0, 0.45)
for i, (bs, c) in enumerate([(48, [60, 64, 67]), (41, [60, 65, 69]), (43, [59, 62, 67]), (48, [60, 64, 67])]):
    tb = L(13) - 0.1 + i * 1.5; S.note('vc_sus', tb, bs, 1.55, 0.55, att=0.25); S.note('cb_sus', tb, bs - 12, 1.55, 0.45, att=0.3); S.note('vla_sus', tb, c[1], 1.55, 0.5, att=0.3); S.note('vln_sus', tb, c[2] + 12, 1.55, 0.45, att=0.35)
    S.chord('piano', tb + 0.5, c, 0.9, 0.3)
# silence before the blink (gate), a single harp harmonic on "blinked"
S.note('harp', L(15) + 1.0, 88, 2.0, 0.4)
# line 16 + end: the tune in A minor on strings + piano, ending open on E (falls back into the hook)
tune('vln_sus', L(16) - 0.1, 0.45, 0.55, legato=True); chords(L(16) - 0.1, 0.45, 0.4, 'strings', range(4)); drops(L(16), DUR - 0.5, 2.0, 0.3, 4)
tf = END - 0.6
for inst, m in (('cb_sus', 28), ('vc_sus', 40), ('vla_sus', 59), ('vln_sus', 68), ('vln_sus', 71)): S.note(inst, tf, m, DUR - tf - 0.3, 0.45, att=0.2)
mix = S.render(verb=0.34)
T = np.arange(len(mix)) / SR; gate = np.ones(len(mix)); gate[(T > L(15) - 0.8) & (T < L(15) + 0.9)] = 0.0
gate = np.convolve(gate, np.ones(1764) / 1764, 'same'); mix = mix * gate[:, None]
mix /= np.abs(mix).max() / 0.9; sf.write(P + '/build/score.wav', mix.astype(np.float32), SR); print('score ok', round(len(mix) / SR, 1))
