# SUPERHEROES (p31) - the final sound mix (48 kHz stereo, exactly as long as the video, loops). Built from the p29 mixer.
#   python3 mix.py  -> build/mix.wav (all), build/mix_nomusic.wav (voices + effects).   After a change of timeline.json: nice -n 15 python3 score.py && nice -n 15 python3 mix.py
import sys, os, json, math
sys.dont_write_bytecode = True
import numpy as np, soundfile as sf, scipy.signal as ss
P = '/home/claude/p31'; B = P + '/build'; V = P + '/v'; SR = 48000
# ================================================================ EVENT NAMES expected in timeline.json: name: (sounds, loudness on a phone speaker in dB, meaning). Missing = skipped with a note
EVENTS = {
    'roar':         (['roar_monster'], -10.5, 'first frame: the villain roars at Captain W'),
    'cape_flap':    (['blanket_whoosh_1'], -20, 'cape'),
    'land':         (['dad_land'], -10.5, 'Dad lands'),
    'plunger':      (['hero_whoosh'], -16, 'the plunger goes up: thwop'),
    'slow_in':      (['slow_in'], -15, 'slow motion begins'),
    'heart':        (['heart'], -18, 'two heartbeats'),
    'kick':         (['pillow'], -10, 'foot into pillow'),
    'whip':         (['whip'], -20, 'the cushion flies off'),
    'vase_hit':     (['vase_hit'], -12.5, 'the cushion hits the vase'),
    'rocks':        ([f'rock_{i}' for i in range(1, 8)], [-12, -13, -14, -15, -16, -17.5, -19.5], 'the vase rocks'),
    'settle':       (['settle'], -20, 'it stands'),
    'phew':         (['phew'], -17, 'they breathe out'),
    'clap':         (['high_five'], -10.5, 'high five'),
    'crash':        (['vase_crash'], -8.5, 'CRASH'),
    'eyes_door':    (['eyes_slide_3', 'eyes_slide_1'], -20, 'all look at the door'),
    'flaps':        (['flap_door_1', 'flap_door_2', 'flap_door_3', 'flap_door_3'], [-16, -14, -12, -11], 'Mom is coming: slippers behind the door'),
    'run':          (['run_all'], -18, 'six feet run in circles'),
    'bonk':         (['bonk'], -8.5, 'three heads'),
    'door_open':    (['door_open'], -14, 'the door flies open'),
    'mom_steps':    (['slipper_flap_1', 'slipper_flap_2', 'slipper_flap_3'], [-14, -13, -12], 'slippers in the room'),
    'lamp_click':   (['chain_click'], -16, 'the monster is a lamp'),
    'cup':          (['cup_down'], -17, 'Dad is a table'),
    'teeth':        (['teeth_noob'], -26, 'Noob is a vase, his teeth are not'),
    'points':       (['point_1', 'point_2', 'point_3'], [-18, -18, -17], 'HIM! HIM! HIM!'),
    'betray':       (['neck_crack'], -16, 'the big head turns to Noob'),
    'inhale':       (['inhale_mom'], -15, 'Mom breathes in'),
    'mom_roar':     (['roar_mom'], -7.5, 'and roars; the loop makes it the villain again'),
}
EXTRA = {}
HUMAN = {'mom_huff': ('04', .110, -27, 'Mom breathes out through her nose')}
DUCK = {'01': -8, '02': -8, '03': -40, '04': -10, '05': -4, '06': -4, '07': -4}
SPEECH = {'01': -10.5, '02': -10.5, '03': -13.5, '04': -13.0, '05': -11.0, '06': -11.5, '07': -10.5}
ONSET = ('roar', 'slow_in', 'whip', 'phew', 'run', 'door_open', 'teeth', 'inhale', 'mom_roar', 'heart')

def derive(d):
    E, C = d['events'], d['cuts']; tl = json.load(open(B + '/timeline.json')); k4, k5 = C['s4'] - tl['cuts']['s4'], C['s5'] - tl['cuts']['s5']; rk = []
    for i in range(7): u = (-5 + math.sqrt(25 + 12.8 * math.pi * (i + .5))) / 6.4; a = tl['events']['wobble'] + u; rk.append(round(a + (k4 if a < tl['cuts']['s5'] else k5), 3))      # the vase stands upright for a moment: that is when its foot slaps the wood
    return dict(rocks=[q for q in rk if q < E['settle'] - .05], plunger=E['land'] + .18, heart=[E['slow_in'] + .28, E['slow_in'] + .66], whip=E['kick'] + .16, run=C['s8'] + .02, teeth=C['s10c'] + .05, points=[E['point'], E['point'] + .10, E['point'] + .20], betray=E['point'] + .62)

class Timeline:
    def __init__(self, quiet=False):
        say = (lambda *a: None) if quiet else print; d = json.load(open(B + '/real.json')); src = dict(d['events']); src.update(derive(d)); self.end = float(d['end']); self.cuts = {k: float(v) for k, v in d['cuts'].items()}; self.order = sorted(self.cuts.values()) + [self.end]; self.ev = {}
        for k in EVENTS:
            v = src.get(k); self.ev[k] = [] if v is None else sorted(float(q) for q in (v if isinstance(v, list) else [v]))
            if v is None: say(f"NOTE event '{k}' is missing in timeline.json: skipped")
        for k, (auto, *_r) in EXTRA.items(): self.ev[k] = [self.cut(auto[0]) + q for q in auto[1]]
        for k in src:
            if k not in self.ev: say(f"NOTE event '{k}' in timeline.json is not known to mix.py: ignored")
        vo = json.load(open(B + '/voices.json'))['lines']; self.lines = {k: (float(t), min(self.end, float(t) + vo[k]['len'])) for k, t in d['lines'].items()}
    def cut(self, k): return self.cuts[k]
    def shot_end(self, t): return next((c for c in self.order if c > t + .06), self.end)
    def silences(self): t = self.lines['03'][0]; return [(t - .26, t), (self.cuts['s11'], self.lines['04'][0])]

def ramp_gate(n, spans, fall=.03, rise=.004):
    """1 everywhere, 0 inside the spans; closes softly BEFORE a span's quiet part and opens fast at its end."""
    g = np.ones(n)
    for a, b in spans:
        fall = .010 if b - a < .1 else .03; i, j = int(a * SR), int(b * SR); f, r = int(fall * SR), int(rise * SR); g[i:min(n, j)] = 0; k = min(f, n - i)
        if k > 0: g[i:i + k] = np.minimum(g[i:i + k], 0) + np.cos(np.linspace(0, np.pi / 2, f))[:k] ** 2
        if j - r > 0 and j <= n: g[j - r:j] = np.linspace(0, 1, r)
    return g

def add(buf, x, t, g=1.0):
    """Mix x into buf at time t; what sticks out at the end wraps round to the start, because the video loops."""
    n = len(buf); i = int(round(t * SR)); x = x * g                          # a time before 0 lands at the end of the video: same moment in the loop
    while len(x):
        i %= n; m = min(len(x), n - i); buf[i:i + m] += x[:m]; x = x[m:]; i += m

def limit(x, ceil_db, look=.0025):
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    c = 10 ** (ceil_db / 20); w = int(look * SR); need = np.minimum(1, c / np.maximum(np.abs(x).max(1), 1e-9)); g = uniform_filter1d(minimum_filter1d(need, 2 * w + 1, mode='wrap'), 2 * w + 1, mode='wrap')
    g2 = uniform_filter1d(minimum_filter1d(need, 16 * w + 1, mode='wrap'), 16 * w + 1, mode='wrap'); return x * np.minimum(g, g2)[:, None]

def master(x, target=-14.0, tp=-1.6):
    """Loudness to `target` LUFS with the true peak under `tp` dB. No fades: the end runs straight into the start."""
    sys.path.insert(0, '/home/claude/bl'); import trendsound as ts
    x = ss.sosfiltfilt(ss.butter(2, 32 / (SR / 2), 'high', output='sos'), np.tile(x, (3, 1)), axis=0)[len(x):2 * len(x)]; ceil = tp - .15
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
def main():
    import foley; TL = Timeline(); N = int(round(TL.end * SR)); ix = json.load(open(B + '/fx/index.json')); cache = {}
    def fx(name):
        if name not in cache: x = sf.read(f'{B}/fx/{name}.wav', dtype='float64')[0]; n = 2400; full = 10 * np.log10(np.convolve(np.pad(x.mean(1), (0, n)) ** 2, np.ones(n) / n, 'same').max() + 1e-12); cache[name] = (x, ix[name]['hit'], loud(x))       # muffled sounds are measured on their bass, or they would come out far too loud
        return cache[name]
    voice, key, mk = np.zeros((N, 2)), np.zeros(N), np.zeros(N)
    for k, (t, e) in TL.lines.items(): x = sf.read(f'{V}/final_{k}.wav', dtype='float64')[0]; add(voice, x, t, db(SPEECH[k] - talk_level(x[:int((e - t) * SR)]))); i, j = int(t * SR), int(e * SR); key[i:j] = 1; mk[i:j] = np.minimum(mk[i:j], DUCK[k])
    hits, log = np.zeros((N, 2)), []; table = {k: v[:2] for k, v in EVENTS.items() if v[0]}; table.update({k: v[1:3] for k, v in EXTRA.items()})
    for name, (files, lvl) in table.items():
        for q, t in enumerate(TL.ev[name]):
            for t1, f in ([(t + .05 * i, f) for i, f in enumerate(files)] if name.startswith('eyes') else [(t, files[min(q, len(files) - 1)])]):
                x, h, l = fx(f); L = lvl[min(q, len(lvl) - 1)] if isinstance(lvl, list) else lvl; x = x * db(L - l); t2 = t1 - h if t1 > h else 0.0
                if name == 'teeth': n = int((TL.shot_end(t) - t2) * SR); x = x[:n].copy(); x[-960:] *= np.linspace(1, 0, min(960, len(x)))[:, None]
                add(hits, x, t2); log.append((t1, name, f, x, t2))
    human = np.zeros((N, 2))
    for name, (ln, lead, lvl, _w) in HUMAN.items(): x, _h, l = fx(name); t = TL.lines[ln][0]; x = x[:int((lead - .025) * SR)] * db(lvl - l); x[-1440:] *= np.cos(np.linspace(0, np.pi / 2, 1440))[:, None] ** 2; add(human, x, t - lead); log.append((t - lead, name, name, x, t - lead))
    # the room: night with a far cricket outside (it stops when Mom shouts, and chirps once after "Everything."), dull hush inside the closet
    tone = foley.room_tone(TL.end, cricket_off=[(0, 99)], chirps=[]) * db(4)
    sm = lambda x, s: ss.sosfiltfilt(ss.butter(1, 1 / (2 * np.pi * s) / (SR / 2), output='sos'), np.tile(x, 3))[N:2 * N]; early = lambda x: np.concatenate([x[int(.05 * SR):], x[:int(.05 * SR)]]); dm = sm(early(mk), .028); gate = ramp_gate(N, TL.silences()); x, sr = sf.read(B + '/score.wav', dtype='float64'); music = np.zeros((N, 2)); music[:min(N, len(x))] = x[:N]
    if abs(len(x) - N) > 5: print('NOTE score.wav has another length: run score.py again')
    sfx = (hits + tone) * gate[:, None] + human; mus = music * db(dm)[:, None] * gate[:, None]; res = {}
    low = ss.butter(1, 125 / (SR / 2), output='sos'); sfx, mus = (x - .50 * ss.sosfiltfilt(low, x, axis=0) for x in (sfx, mus))                # a phone cannot play the deep part, it only eats loudness
    for name, y in (('mix', sfx + mus + voice), ('mix_nomusic', sfx + voice)): y, lu, tp = master(y, -14.0); sf.write(f'{B}/{name}.wav', y, SR, subtype='PCM_24'); res[name] = y; print(f'{name}.wav  {len(y) / SR:.3f} s  {lu:.1f} LUFS  true peak {tp:.2f} dB')
    if 'dump' in sys.argv: np.savez_compressed('/tmp/stems.npz', voice=voice.astype(np.float32), sfx=sfx.astype(np.float32), mus=mus.astype(np.float32))
    check(TL, N, voice, sfx, mus, log, res)

def check(TL, N, voice, sfx, mus, log, res):
    """Is every event on its frame and audible, are the voices in front, are the silences silent, does the end run into the start?"""
    pv, po, pm = phone(voice), phone(sfx + mus), phone(sfx + mus + voice); r = lambda x: 10 * np.log10((x ** 2).mean() + 1e-12); bad = 0
    for k, (t, e) in TL.lines.items():
        i, j = int(t * SR), min(N, int(e * SR)); n = 960; a = (pv[i:j][:(j - i) // n * n].reshape(-1, n) ** 2).mean(1); b = (po[i:j][:(j - i) // n * n].reshape(-1, n) ** 2).mean(1); on = a > a.max() * .03; q = 10 * np.log10(a[on].mean() / (b[on].mean() + 1e-12)); w = 10 * np.log10(np.percentile(a[on] / (b[on] + 1e-12), 15)); print(f'  line {k} {t:6.2f}-{e:5.2f}: voice {q:+.0f} dB over everything else on a phone, in its weakest moments {w:+.0f}'); bad += q < 8
    for t, name, f, x, t2 in log:                                          # long sounds: their first sound counts; hits: the strong peak nearest to the event (a whoosh may lead into it)
        n = 96; e = np.sqrt((x[:len(x) // n * n].mean(1).reshape(-1, n) ** 2).mean(1)); g = np.where(e > e.max() * (.06 if name in ONSET or name in HUMAN else .5))[0] * n / SR; a = g[0] if name in ONSET or name in HUMAN else g[np.argmin(np.abs(t2 + g - t))]; off = (t2 + a - t) * 1000; i, j = int(max(0, t2) * SR), min(N, int((t2 + .4) * SR)); px = phone(np.concatenate([x, np.zeros((SR, 2))]))[:j - i]; m = 2400; s = np.convolve(px ** 2, np.ones(m) / m, 'same'); p = int(np.argmax(s)); rest = pm[i:j][:len(px)] - px; q = 10 * np.log10(s[p] / ((rest[max(0, p - 1200):p + 1200] ** 2).mean() + 1e-12)); flag = '' if (abs(off) <= 21 or name in HUMAN) and q > (-20 if 'chatter' in name else -9) else '   <-- LOOK'; bad += flag != ''
        if flag or 'all' in sys.argv: print(f'  event {t:6.2f} frame {round(t * 24):3d} {name:14s} {f:20s} off by {off:+4.0f} ms, {q:+4.0f} dB against the rest{flag}')
    y = res['mix'].mean(1)
    for (a, b), who in zip(TL.silences(), ('What was that?!', 'Who broke my vase?')): i, j = int((a + .035 * min(1, (b - a) / .1)) * SR), int((b - .006) * SR); print(f'  before "{who}" {a:.3f}-{b:.3f} ({(b - a) * 1000:.0f} ms): loudest sample {20 * np.log10(np.abs(y[i:j]).max() + 1e-9):.0f} dB' + ('' if who == 'DAAAD!' else ' (that is only the breath; music, effects and room are off)'))
    z = np.concatenate([y[-4800:], y[:4800]]); hf = np.abs(ss.sosfiltfilt(ss.butter(4, 5000 / (SR / 2), 'high', output='sos'), z)); st = np.abs(np.diff(z)); print(f'  loop point: step {st[4799]:.4f} (normal steps there {np.percentile(st[4300:5300], 95):.4f}), high-frequency peak at the joint {hf[4780:4820].max():.4f} (around it {np.percentile(hf[3800:5800], 99):.4f})'); print('  all', len(log), 'sounds checked,', 'nothing to fix' if not bad else f'{bad} to look at')

if __name__ == '__main__': main()
