# BE HOME BEFORE 8 (p32) - the final sound mix (48 kHz stereo, exactly as long as the video, loops). Built from the p31 mixer.
#   python3 mix.py  -> build/mix.wav (all), build/mix_nomusic.wav (voices + effects).   After a change of timeline.json: python3 shots.py events && python3 score.py && python3 mix.py
import sys, os, json, math
sys.dont_write_bytecode = True
import numpy as np, soundfile as sf, scipy.signal as ss
P = '/home/claude/p32'; B = P + '/build'; V = P + '/v'; SR = 48000
LAMPY = (105, 102.6, 78.2, 75.4, 51, 48.4, 24.3, 21.6, -3, -17.9)          # where the street lamps stand
# ================================================================ EVENTS: name: (sounds, loudness on a phone speaker in dB, meaning)
EVENTS = {
    'lids': (['lids'], -19, 'the house opens its eyes'), 'pats': (['pat'], [-20, -20, -21], 'he pats the wall'), 'hum': (['house_hum'], -20, 'the house hums happily'),
    'kids': (['kids'], -15, 'the other children laugh'), 'blink1': (['blink'], -25, 'far away a window blinks'), 'gulp': (['deep_gulp'], -19, 'he swallows'),
    'horn': (['horn', 'horn2'], [-21, -22], 'cars on springs'), 'fly': (['hero_whoosh', 'blanket_whoosh_1', 'hero_whoosh'], [-17, -18, -16], 'the camera dives through the street'), 'door': (['door_creak'], -17, 'the door of the running house'),
    'grab': (['whip'], -14, 'he catches the doormat'), 'cloth': (['blanket_whoosh_1', 'blanket_whoosh_2'], [-19, -20, -19, -20, -21], 'he flaps in the wind'), 'slip': (['blanket_whoosh_2', 'blanket_whoosh_1'], [-14, -17], 'the mat is pulled away, he hangs in the air, he falls'),
    'land': (['pillow'], -11, 'he lands'), 'bounce': (['step_1'], -17, 'and bounces'), 'march': (['march'], -19, 'the town marches away'), 'lamps': (['lamp_on'], [-19, -20, -21, -22, -23, -24, -25, -26, -27, -28], 'lamps, one after another'),
    'getup': (['cloth_rustle_1'], -25, 'he stands up'), 'door2': (['door_creak'], -18, 'a door opens by itself'), 'carpet': (['carpet'], -18, 'the carpet rolls out'), 'walk': (['step_1', 'step_2'], -23, 'his steps'),
    'blink2': (['blink'], -14, 'the house blinks'), 'eyes': (['look_shing'], -21, 'and looks at him'), 'unfold': (['unfold'], -14, 'it opens'), 'legs': (['leg_1', 'leg_2', 'leg_3'], [-16, -15, -14, -14, -13, -13], 'six legs come out'), 'roar': (['house_roar'], -8, 'it roars'),
    'growl': (['growl'], -17, 'inside the mouth'), 'gasp': (['gasp_noob'], -16, 'he gasps'), 'lick': (['lick'], -20, 'the tongue'), 'roar2': (['house_roar'], -15, 'it roars behind him'), 'tongue': (['tongue'], -11, 'the carpet catches his foot'), 'drag': (['drag'], -15, 'he is pulled back'),
    'breath': (['house_breath'], [-20, -19], 'its warm breath'), 'heart': (['heart'], [-19, -18, -17], 'his heart'), 'boom1': (['boom_far'], -11, 'BOOM'), 'boom2': (['stomp_hero'], -9, 'BOOM'), 'look': (['eyes_slide_1'], -17, 'the bad house looks up'), 'neck': (['neck_crack'], -20, 'its timber cracks'),
    'lids2': (['blink'], -17, 'his house narrows its eyes'), 'step20': (['stomp_hero'], -9.5, 'its shoe comes down on the hill'), 'jump': (['whip'], -14, 'it jumps'), 'slow': (['slow_in'], -13, 'time stands still'), 'hit': (['impact_slow'], -11, 'the shoe touches'), 'impact': (['impact'], -6.5, 'and everything at once'), 'debris': (['rise_2'], -15, 'planks and teeth'),
    'flyaway': (['flyaway'], -16, 'away it goes'), 'ting': (['ting'], -17, 'ting'), 'sit': (['house_sit'], -17, 'his house sits down'), 'lick2': (['lick'], [-13, -15], 'and licks his face'), 'hum2': (['house_hum'], -17, 'it hums'), 'hug': (['cloth_rustle_1'], -21, 'he hugs it'),
    'swoosh': (['blanket_whoosh_2'], -15, 'the camera whips round'), 'wiggle': (['creak_1', 'creak_2'], [-19, -21, -20, -23], 'the whole street wiggles'), 'hum3': (['house_hum'], -20, 'all the houses hum'), 'lids3': (['lids'], -19, 'his house falls asleep'), 'blink3': (['blink'], -15, 'one house blinks'),
}
MUFFLE = {'bong': ([.42, 1.22, 2.02], -21)}                                   # what he does not hear through his headphones
DUCK = {'01': -7, '02': -7, '03': -5, '04': -2, '05': -8, '06': -10, '07': -6, '08': -6, '09': -30, '10': -5, '11': -4, '12': -4, '13': -12, '14': -8, '15': -6, '16': -6, '17': -7, '18': -30, '19': -4, '20': -3}
SPEECH = {'01': -9.2, '02': -10.5, '03': -11.5, '04': -13.0, '05': -10.4, '06': -10.5, '07': -10.0, '08': -10.0, '09': -11.5, '10': -12.5, '11': -11.5, '12': -11.5, '13': -11.5, '14': -10.0, '15': -16.5, '16': -10.5, '17': -10.0, '18': -10.0, '19': -11.0, '20': -10.5}
NARR = ('01', '02', '03', '06', '10', '11', '12', '13', '14', '16', '17', '19')
ONSET = ('roar', 'roar2', 'slow', 'kids', 'heart', 'march', 'growl', 'breath', 'drag', 'hum', 'hum2', 'hum3', 'flyaway', 'cloth', 'fly', 'house_hum', 'unfold', 'carpet', 'sit', 'lick', 'lick2', 'door', 'door2')

def derive(d):
    C, D, L = d['cuts'], d['dur'], d['lines']; c = lambda k, q: round(C[k] + q, 3); W = json.load(open(B + '/voices.json'))['lines']; wd = lambda k, n: L[k] + W[k]['words'][min(n, len(W[k]['words']) - 1)]['start']
    return dict(lids=c('s2', .60), pats=[c('s2', 1.0 + .3 * i) for i in (1, 2, 3)], hum=L['04'] + .60, kids=c('s3', .02), blink1=c('s3', 1.13), gulp=c('s4', 3.12),
        horn=[c('s5', .75), c('s5', 1.75)], fly=[c('s5', .02), c('s5', 1.25), c('s5', 2.35)], door=c('s6', .1), grab=c('s8', .40), cloth=[c('s8', .55 + .32 * i) for i in range(3)], slip=[c('s8', 1.62), c('s8', 2.12)], land=c('s9', .05), bounce=c('s9', .45),
        march=c('s10', .0), lamps=[round(c('s10', .5 + (112 - y) / 70), 3) for y in LAMPY if .5 + (112 - y) / 70 < D['s10'] - .05], getup=c('s11', .05), door2=L['11'] + 1.72, carpet=L['11'] + 2.02, walk=[c('s12', .10), c('s12', .49)], blink2=c('s13', D['s13'] - .62), eyes=c('s13', D['s13'] - .48),
        unfold=c('s14', .08), legs=[c('s14', .50 + .06 * i) for i in range(6)], roar=c('s14', 1.02), growl=c('s15', .02), gasp=c('s15', .06), lick=c('s15', .35), roar2=c('s16', .02), tongue=c('s17', .14), drag=c('s17', .52), breath=[c('s18', .02)], heart=[c('s18', .10), c('s18', .95), c('s18', 1.75)],
        booms=[c('s19', .22), c('s19', .80)], boom1=c('s19', .22), boom2=c('s19', .80), look=c('s19', .36), neck=c('s19', .50), lids2=c('s20', .78), step20=c('s20', 1.36), jump=c('s22', .02), slow=c('s22', .28), hit=c('s22', 1.28), impact=c('s22', 1.85), debris=c('s22', 2.02), flyaway=c('s23', .02), ting=c('s23', .84),
        sit=c('s24', .10), swoosh=c('s24', .92), lick2=[c('s24', .98), c('s24', 1.36)], hum2=c('s24', 1.86), hug=c('s24', 1.80), wiggle=[round(wd('20', 2) + q, 3) for q in (.08, .30, .52, .74)], hum3=wd('20', 2) + .12, lids3=wd('20', 2) + .30, blink3=c('s26', D['s26'] - .42))

class Timeline:
    def __init__(self, quiet=False):
        say = (lambda *a: None) if quiet else print; d = json.load(open(B + '/timeline.json')); src = derive(d); self.end = float(d['end']); self.cuts = {k: float(v) for k, v in d['cuts'].items()}; self.order = sorted(self.cuts.values()) + [self.end]; self.ev = {k: sorted(float(q) for q in (v if isinstance(v, list) else [v])) for k, v in src.items()}
        for k in EVENTS:
            if k not in self.ev: say(f"NOTE event '{k}' has no time: skipped"); self.ev[k] = []
        self.steps = json.load(open(B + '/steps.json')) if os.path.exists(B + '/steps.json') else {}
        vo = json.load(open(B + '/voices.json'))['lines']; self.lines = {k: (float(t), min(self.end, float(t) + vo[k]['len'])) for k, t in d['lines'].items()}
    def shot_end(self, t): return next((c for c in self.order if c > t + .06), self.end)
    def silences(self): return [(self.cuts['s13'] + 1.60 if False else self.ev['blink2'][0] - .30, self.ev['blink2'][0]), (self.lines['15'][1] + .12, self.ev['boom1'][0])]

def ramp_gate(n, spans, fall=.03, rise=.004):
    """1 everywhere, 0 inside the spans; closes softly at the start and opens fast at the end."""
    g = np.ones(n)
    for a, b in spans:
        if b - a < .03: continue
        i, j = int(a * SR), int(b * SR); f, r = int(min(.12, (b - a) * .4) * SR), int(rise * SR); g[i:min(n, j)] = 0; k = min(f, n - i); g[i:i + k] = np.cos(np.linspace(0, np.pi / 2, f))[:k] ** 2
        if j <= n: g[j - r:j] = np.linspace(0, 1, r)
    return g
def add(buf, x, t, g=1.0):
    """Mix x into buf at time t; what sticks out at the end wraps round to the start, because the video loops."""
    n = len(buf); i = int(round(t * SR)); x = x * g
    while len(x):
        i %= n; m = min(len(x), n - i); buf[i:i + m] += x[:m]; x = x[m:]; i += m
def limit(x, ceil_db, look=.0025):
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    c = 10 ** (ceil_db / 20); w = int(look * SR); need = np.minimum(1, c / np.maximum(np.abs(x).max(1), 1e-9)); g = uniform_filter1d(minimum_filter1d(need, 2 * w + 1, mode='wrap'), 2 * w + 1, mode='wrap')
    g2 = uniform_filter1d(minimum_filter1d(need, 16 * w + 1, mode='wrap'), 16 * w + 1, mode='wrap'); return x * np.minimum(g, g2)[:, None]
def master(x, target=-14.0, tp=-1.6):
    """Loudness to `target` LUFS with the true peak under `tp` dB. No fades: the end runs straight into the start."""
    sys.path.insert(0, '/home/claude/bl'); import trendsound as ts
    x = ss.sosfiltfilt(ss.butter(2, 32 / (SR / 2), 'high', output='sos'), np.concatenate([x[-SR:], x, x[:SR]]), axis=0)[SR:-SR]; ceil = tp - .15
    for _ in range(12):
        x = x * 10 ** ((target - ts.lufs(x)) / 20); pk = ts.true_peak_db(x)
        if pk <= tp and abs(ts.lufs(x) - target) < .12: break
        x = limit(x, ceil); over = ts.true_peak_db(x) - tp; ceil -= max(0, over)
    pk = ts.true_peak_db(x); x = x * 10 ** (min(0, tp - pk) / 20); return x.astype(np.float32), ts.lufs(x), ts.true_peak_db(x)
def db(v): return 10 ** (v / 20)
_PB = ss.butter(3, (400 / (SR / 2), 7000 / (SR / 2)), 'bandpass', output='sos')
def phone(x): return ss.sosfilt(_PB, x if x.ndim == 1 else x.mean(1))        # what a phone speaker can play
def loud(x, win=.05):
    """Loudest `win` seconds on a phone speaker, in dB."""
    p = phone(np.concatenate([x, np.zeros((int(win * SR), 2))]) if x.ndim == 2 else x) ** 2; n = int(win * SR); return 10 * np.log10(np.convolve(p, np.ones(n) / n, 'same').max() + 1e-12)
def talk_level(x):
    """Speech level of a line on a phone speaker: average of its louder 60 % (20 ms frames)."""
    p = phone(x); n = 960; e = np.sort((p[:len(p) // n * n].reshape(-1, n) ** 2).mean(1)); return 10 * np.log10(e[int(len(e) * .4):].mean() + 1e-12)
def panned(x, p): a = (np.clip(p, -.9, .9) + 1) * np.pi / 4; m = x.mean(1); s = (x[:, 0] - x[:, 1]) * .5; return np.stack([m * np.cos(a) * 1.41 + s * .6, m * np.sin(a) * 1.41 - s * .6], 1)
def bed(TL, N):
    """the air of every scene: evening birds, wind, the rush of a running town, crickets at night"""
    import foley; import soxr
    def loop(f, g, lo, hi, sp=1.0): x, sr = sf.read(f'{B}/real/{f}.wav', dtype='float64'); x = x if x.ndim == 1 else x.mean(1); x = soxr.resample(x, sr * sp, SR); x = ss.sosfilt(ss.butter(2, (lo / (SR / 2), hi / (SR / 2)), 'bandpass', output='sos'), x); k = int(.8 * SR); w = np.linspace(0, 1, k); y = x[:-k].copy(); y[:k] = y[:k] * w + x[-k:] * (1 - w); y = np.tile(y, N // len(y) + 2); y = np.stack([y[:N], np.roll(y, 3 * SR + 777)[:N]], 1); return y / (np.sqrt((y ** 2).mean()) + 1e-9) * db(g)
    C = TL.cuts; t = np.arange(N) / SR; env = lambda *seg: np.interp(t, [q[0] for q in seg], [q[1] for q in seg]); X = lambda a, b, v=1.0, f=.03: np.clip(np.minimum((t - a) / f, (b - t) / f), 0, 1) * v
    st = C['s4'] + 2.75; birds = X(C['s2'], C['s4']) + .8 * X(C['s26'], TL.ev['blink3'][0], f=.15); wind = X(0, C['s2'], 1.0) + .35 * X(C['s2'], C['s4']) + X(C['s5'], C['s10'], 1.0) + .5 * X(C['s10'], C['s14'], f=.4) + .8 * X(C['s14'], C['s18']) + .3 * X(C['s18'], C['s20']) + .9 * X(C['s20'], C['s24']) + .35 * X(C['s24'], TL.end); night = .9 * X(C['s10'] + .5, TL.ev['blink2'][0], f=.8) + .6 * X(C['s18'], TL.lines['15'][1], f=.2) + .5 * X(C['s24'] + .3, C['s26'], f=.4)
    return loop('427085', -36, 1500, 9000) * birds[:, None] + (loop('45642', -34, 120, 5000, .85) + loop('390849', -40, 700, 8000)) * wind[:, None] + loop('248103', -39, 1500, 9000) * night[:, None]
STEP = {  # shot: (sounds, level of a step 12 m away, how fast it fades with distance)
    's0': (['stomp_1', 'stomp_2', 'stomp_3', 'stomp_4'], -12.5, .8), 's1': (['stomp_2', 'stomp_4', 'stomp_1'], -14, .8), 's5': (['rise_1', 'rise_2', 'rise_3'], -11.5, .7), 's6': (['stomp_1', 'stomp_3'], -15, .8), 's7': (['stomp_2', 'stomp_4'], -15, .8), 's8': (['stomp_1', 'stomp_3'], -16, .8), 's9': (['stomp_4', 'stomp_2'], -11.5, .8), 's16': (['leg_1', 'leg_2', 'leg_3'], -9, .6), 's21': (['stomp_1', 'stomp_4', 'stomp_2'], -9.5, .6)}
def main():
    TL = Timeline(); N = int(round(TL.end * SR)); ix = json.load(open(B + '/fx/index.json')); cache = {}; C = TL.cuts
    def fx(name):
        if name not in cache: x = sf.read(f'{B}/fx/{name}.wav', dtype='float64')[0]; cache[name] = (x, ix[name]['hit'], loud(x))
        return cache[name]
    voice, key, mk, nk = np.zeros((N, 2)), np.zeros(N), np.zeros(N), np.zeros(N)
    for k, (t, e) in TL.lines.items():
        x = sf.read(f'{V}/final_{k}.wav', dtype='float64')[0]; x = np.stack([x, x], 1) * .5 ** .5 if x.ndim == 1 else x; add(voice, x, t, db(SPEECH[k] - talk_level(x[:int((e - t) * SR)]))); i, j = int(t * SR), min(N, int(e * SR)); key[i:j] = 1; mk[i:j] = np.minimum(mk[i:j], DUCK[k]); nk[i:j] = np.minimum(nk[i:j], -4.5 if k in NARR else -3)
    hits, log = np.zeros((N, 2)), []
    for name, (files, lvl, _w) in EVENTS.items():
        for q, t1 in enumerate(TL.ev[name]):
            f = files[q % len(files)]; x, h, l = fx(f); LV = lvl[min(q, len(lvl) - 1)] if isinstance(lvl, list) else lvl; x = x * db(LV - l); t2 = t1 - h if t1 > h else 0.0
            if name == 'wiggle': x = panned(x, (-.7, .6, -.2, .8)[q % 4])
            if name in ('kids', 'drag', 'growl', 'march', 'breath', 'roar2', 'cloth'): n = int((TL.shot_end(t1 + .1) + (.5 if name == 'march' else 0) - t2) * SR); x = x[:n].copy(); k = min(len(x), int((.5 if name == 'march' else .04) * SR)); x[-k:] *= np.linspace(1, 0, k)[:, None]
            add(hits, x, t2); log.append((t1, name, f, x, t2))
    ns = 0
    for sh, (files, base, fall) in STEP.items():
        rows = TL.steps.get(sh, []); r_ = [q for q in rows]; last = -1
        for q, r in enumerate(sorted(r_, key=lambda r: r['t'])):
            lv = base - fall * 20 * math.log10(max(6, r['dist']) / 12) + (3 if r['size'] > 2 else 0) - (0 if r.get('front', True) else 2)
            if lv < base - 16 or r['t'] - last < .035: continue
            last = r['t']; x, h, l = fx(files[q % len(files)]); x = panned(x * db(min(lv, base + 3) - l), r['pan'] * .8); t2 = max(0, r['t'] - h); add(hits, x, t2); ns += 1; (log.append((r['t'], 'step_' + sh, files[q % len(files)], x, t2)) if lv > base - 6 else None)
    nk_ = 0
    for sh in C:                                                           # cars and benches that a shoe kicks away
        for q, r in enumerate(TL.steps.get('kick_' + sh, [])):
            car_ = r['what'].startswith('car'); f = ('kick_car' if car_ else ('kick_wood_1', 'kick_wood_2')[q % 2]); x, h, l = fx(f); lv = (-11.5 if car_ else -16.5) - 14 * math.log10(max(7, r['dist']) / 12) - (0 if r['front'] else 3); add(hits, panned(x * db(max(-26, min(-9.5, lv)) - l), r['pan'] * .85), max(0, r['t'] - h)); nk_ += 1
    x, h, l = fx('stomp_hero'); add(hits, x * db(-8 - l), 0.0); log.append((0.0, 'first', 'stomp_hero', x * db(-8 - l), 0.0))             # the very first picture is already a step
    # s4: the world through his headphones
    mu = np.zeros((N, 2)); st = C['s4'] + 2.75; x, h, l = fx('bong')
    for t in MUFFLE['bong'][0]: add(mu, x * db(MUFFLE['bong'][1] + 6 - l), C['s4'] + t)
    for q, r in enumerate(TL.steps.get('s4', [])):
        if r['t'] < st - .05: x, h, l = fx(('rise_1', 'rise_2', 'rise_3')[q % 3]); add(mu, x * db(-13 - l), max(0, r['t'] - h))
    mu = ss.sosfilt(ss.butter(4, 420 / (SR / 2), output='sos'), mu, axis=0) + .10 * ss.sosfilt(ss.butter(2, (420 / (SR / 2), 1500 / (SR / 2)), 'bandpass', output='sos'), mu, axis=0); g = np.ones(N); g[int(st * SR):] = 0; hits += mu * g[:, None]
    x, h, l = fx('stomp_hero'); add(hits, x * db(-8 - l), st - h); log.append((st, 'shoe', 'stomp_hero', x * db(-8 - l), st - h))
    sm = lambda x, s: ss.sosfiltfilt(ss.butter(1, 1 / (2 * np.pi * s) / (SR / 2), output='sos'), np.concatenate([x[-SR:], x, x[:SR]]))[SR:-SR]; early = lambda x: np.concatenate([x[int(.05 * SR):], x[:int(.05 * SR)]]); dm = sm(early(mk), .03); dn = sm(early(nk), .03); gate = ramp_gate(N, TL.silences()); x, sr = sf.read(B + '/score.wav', dtype='float64'); music = np.zeros((N, 2)); music[:min(N, len(x))] = x[:N]
    if abs(len(x) - N) > 5: print('NOTE score.wav has another length: run score.py again')
    sfx = (hits * db(dn)[:, None] + bed(TL, N)) * gate[:, None]; mus = music * db(dm)[:, None] * gate[:, None]; res = {}
    low = ss.butter(1, 125 / (SR / 2), output='sos'); sfx, mus = (x - .50 * ss.sosfiltfilt(low, x, axis=0) for x in (sfx, mus))                # a phone cannot play the deep part, it only eats loudness
    for name, y in (('mix', sfx + mus + voice), ('mix_nomusic', sfx + voice)): y, lu, tp = master(y, -14.0); sf.write(f'{B}/{name}.wav', y, SR, subtype='PCM_24'); res[name] = y; print(f'{name}.wav  {len(y) / SR:.3f} s  {lu:.1f} LUFS  true peak {tp:.2f} dB  ({ns} steps, {nk_} things kicked away)')
    if 'dump' in sys.argv: np.savez_compressed('/tmp/stems32.npz', voice=voice.astype(np.float32), sfx=sfx.astype(np.float32), mus=mus.astype(np.float32))
    check(TL, N, voice, sfx, mus, log, res)
def check(TL, N, voice, sfx, mus, log, res):
    """Is every event on its frame and audible, are the voices in front, are the silences silent, does the end run into the start?"""
    pv, po, pm = phone(voice), phone(sfx + mus), phone(sfx + mus + voice); bad = 0
    for k, (t, e) in sorted(TL.lines.items()):
        i, j = int(t * SR), min(N, int(e * SR)); n = 960; a = (pv[i:j][:(j - i) // n * n].reshape(-1, n) ** 2).mean(1); b = (po[i:j][:(j - i) // n * n].reshape(-1, n) ** 2).mean(1); on = a > a.max() * .03; q = 10 * np.log10(a[on].mean() / (b[on].mean() + 1e-12)); w = 10 * np.log10(np.percentile(a[on] / (b[on] + 1e-12), 15)); flag = '' if q >= 8 else '   <-- LOOK'; print(f'  line {k} {t:6.2f}-{e:5.2f}: voice {q:+.0f} dB over everything else on a phone, in its weakest moments {w:+.0f}{flag}'); bad += q < 8
    for t, name, f, x, t2 in sorted(log, key=lambda q: q[0]):
        n = 96; e = np.sqrt((x[:len(x) // n * n].mean(1).reshape(-1, n) ** 2).mean(1)); g = np.where(e > e.max() * (.06 if name in ONSET else .5))[0] * n / SR; a = g[0] if name in ONSET else g[np.argmin(np.abs(t2 + g - t))]; off = (t2 + a - t) * 1000; i, j = int(max(0, t2) * SR), min(N, int((t2 + .4) * SR)); px = phone(np.concatenate([x, np.zeros((SR, 2))]))[:j - i]; m = 2400; s = np.convolve(px ** 2, np.ones(m) / m, 'same'); p = int(np.argmax(s)); rest = pm[i:j][:len(px)] - px; q = 10 * np.log10(s[p] / ((rest[max(0, p - 1200):p + 1200] ** 2).mean() + 1e-12)); flag = '' if abs(off) <= 45 and q > (-16 if name.startswith('step') or name in ('blink1', 'wiggle', 'swoosh', 'horn', 'walk', 'lamps', 'cloth', 'fly') else -10) else '   <-- LOOK'; bad += flag != ''
        if flag or 'all' in sys.argv: print(f'  event {t:6.2f} frame {round(t * 24):4d} {name:9s} {f:18s} off by {off:+4.0f} ms, {q:+4.0f} dB against the rest{flag}')
    y = res['mix'].mean(1)
    for a, b in TL.silences(): i, j = int((a + min(.12, (b - a) * .4) + .01) * SR), int((b - .006) * SR); print(f'  silence {a:.2f}-{b:.2f}: loudest sample {20 * np.log10(np.abs(y[i:j]).max() + 1e-9):.0f} dB') if j > i else print('  silence too short', a, b)
    n = 24000; e = [10 * np.log10((pm[i:i + n] ** 2).mean() + 1e-12) for i in range(0, N - n, n)]; print('  loudness every half second:', ' '.join(f'{q:.0f}' for q in e))
    z = np.concatenate([y[-4800:], y[:4800]]); st = np.abs(np.diff(z)); print(f'  loop point: step {st[4799]:.4f} (normal steps there {np.percentile(st[4300:5300], 95):.4f})'); print('  all', len(log), 'sounds checked,', 'nothing to fix' if not bad else f'{bad} to look at')
if __name__ == '__main__': main()
