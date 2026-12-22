# MOM VS MONSTER - the final sound mix (48 kHz stereo, exactly as long as the video, loops without a seam).
#   python3 mix.py            build/timeline.json + v/final_*.wav + build/fx + build/score.wav -> build/mix.wav (all), mix_nomusic.wav (voices + effects), mix_novoice.wav (music + effects)
#   after every change of timeline.json:   nice -n 12 python3 score.py && nice -n 12 python3 mix.py        (20 seconds; voices.py and foley.py stay as they are)
#
# ================================================================ EVENT NAMES THIS FILE EXPECTS in timeline.json ["events"]
# One time or a list of times, in seconds. A missing name is skipped with a printed note, an unknown name is ignored with a printed note.
#   name            (time used until timeline.json exists, sounds, loudness in dB, what the time means)
#   loudness = how loud the action is on a phone speaker (400-7000 Hz, loudest 50 ms) before mastering; the voices sit around -14
EVENTS = {
    'monster_slide': (0.00, ['throat_rattle'], -16, 'first frame: he stares at us, a breath rattles in his throat (0.5 s)'),
    'head_snap':     (0.10, ['snap'], -13, 'his head snaps round, three dry bone cracks in 0.1 s'),
    'eyes_snap':     (0.28, ['eyes_snap'], -19, 'his eyes open wide'),
    'jaw_drop':      (0.40, ['jaw_drop'], -16, 'his long jaw falls open: old wood, then a wet click of teeth'),
    'scream':        (0.55, None, 0, 'same moment as line 01 (no extra sound)'),
    'door_slam':     (1.25, ['door_slam'], -10.5, 'the door flies open'),
    'dad_land':      (1.42, ['dad_land'], -21, "Dad's feet hit the floor"),
    'plunger_pop':   (1.50, ['hero_whoosh'], -24, 'the plunger is up (the pop; its whoosh starts 0.33 s earlier by itself)'),
    'feet':          (2.75, ['mud_squish'], -20, 'the shot opens on his muddy feet, the toes curl'),
    'tilt_up':       (2.98, ['creak_1', 'creak_2'], -22, 'the camera starts to climb: a wood creak, and another one 0.62 s later'),
    'groan':         (3.30, ['monster_groan'], -19, 'low groan starts'),
    'neck_creak':    (3.50, ['neck_creak'], -18, 'his neck bends down, bones crack slowly'),
    'eyes_up':       (4.20, ['eyes_slide_2'], -22, "Dad's eyes go up"),
    'droop':         (4.50, ['plunger_droop'], -22, 'the plunger sinks (short version when the gulp follows quickly)'),
    'gulp':          (4.62, ['gulp'], -17, 'Dad gulps (short version when "Nope." follows quickly)'),
    'blanket1':      (5.27, ['blanket_whoosh_1'], -16, 'the blanket lands on Noob and Dad'),
    'chatter1':      (5.40, ['teeth'], -26, 'teeth chatter, Noob + Dad, until the shot ends'),
    'head_shake':    (6.30, ['head_shake'], -24, 'Noob shakes his head on the pillow'),
    'text_mom':      (6.80, ['text_flip'], -25, 'the words at the top flip to "Mom:"'),
    'scream_mom':    (6.86, None, 0, 'same moment as line 05 (no extra sound)'),
    'door_creak':    (7.92, ['door_creak'], -20, 'the door opens (0.6 s of hinge, then a tock)'),
    'slipper_flaps': ([8.45, 8.85], ['slipper_flap_1', 'slipper_flap_2', 'slipper_flap_3'], -15, 'a slipper lands (the last one is softer: on the rug)'),
    'slipper_taps':  ([9.20, 9.36, 9.52], ['slipper_tap_1', 'slipper_tap_2', 'slipper_tap_3'], -14, 'tap, tap, tap'),
    'look_down':     (9.75, None, 0, 'Mom looks at the mud: only her angry breath'),
    'look_up':       (10.42, ['look_shing'], -34, 'Mom looks up: one cold thin glint'),
    'foot_shuffle':  (11.10, ['foot_shuffle'], -26, 'the monster slides his foot over the print'),
    'push_in':       (11.85, None, 0, 'camera creeps in on Mom (music only)'),
    'crash_zoom':    (12.95, ['crash_zoom'], -17, 'the zoom starts (it lands 0.17 s later)'),
    'look_feet':     (13.10, ['neck_crack'], -20, 'he looks down at his feet'),
    'eyes_wide':     (13.40, ['eyes_wide'], -20, 'his eyes pop wide'),
    'jaw_clack':     (13.50, ['jaw_clack'], -11.5, 'his jaw snaps shut'),
    'gulp2':         (13.70, ['deep_gulp'], -16, 'the monster gulps'),
    'blanket2':      (14.02, ['blanket_whoosh_2'], -15, 'the blanket lands on all three'),
    'chatter2':      (14.95, ['teeth'], -26, 'teeth chatter, all three, stops dead at the first tap'),
    'taps2':         ([15.42, 15.56, 15.70], ['slipper_tap_1', 'slipper_tap_2', 'slipper_tap_3'], -13, "Mom's slipper next to the bed: tap, tap, tap"),
    'eyes_slide':    (15.76, ['eyes_slide_1', 'eyes_slide_2', 'eyes_slide_3'], -22, 'three pairs of eyes slide to Mom, 0.05 s apart'),
    'mom_slide':     (16.00, ['mom_arrives'], -36, 'Mom slides in: soft cloth, a knee on the mattress'),
    'dive':          (16.08, ['blanket_dive'], -36, 'Dad and the monster dive under the blanket (soft: the half second before the snap is very quiet)'),
    'mom_snap':      (16.42, ['snap'], -13, 'her head snaps round: the SAME file at the SAME level as head_snap, that is the joke'),
}
# extras: sounds without a name in timeline.json. They follow a cut, or give them a name there to move them (None = silent until it has one)
EXTRA = {
    'dad_steps':     (('s2', [.45, .57, .66]), ['step_1', 'step_2', 'step_3'], -23, 'Dad walks in, slippers'),
    'mom_step_in':   (('s6', [.35]), ['slipper_flap_3'], -18, 'the first slipper comes through the door'),
    'fingers_tap':   (None, ['fingers_tap'], -20, 'long fingernails on wood one by one'),
    'rustle':        (None, ['cloth_rustle_1', 'cloth_rustle_2', 'cloth_rustle_3'], -28, 'fingers pull at the blanket'),
}
# people breathing (real recordings, CC0). Placed by the line they lead into, never on top of a word: (line, seconds from the start of the sound to that line)
HUMAN = {
    'gasp_noob':     ('01', .345, -19, 'Noob gasps, then holds his breath for 55 ms, then screams'),
    'breath_1':      ('04', .350, -33, 'a scared breath under the blanket'),
    'mom_huff':      ('06', .310, -29, 'Mom breathes out through her nose, angry'),
    'breath_2':      ('07', .310, -34, 'a last scared breath in the silence'),
}
CUTS = {'s0': 0.0, 's1': 1.25, 's2': 2.75, 's3': 4.1, 's4': 5.25, 's5': 6.8, 's6': 7.85, 's7a': 9.7, 's7b': 10.85, 's7c': 11.85, 's8': 12.95, 's9': 14.0, 's10': 16.0}      # used until timeline.json has "cuts"
LINES = {'01': 0.55, '02': 1.48, '03': 4.78, '04': 5.72, '05': 6.86, '06': 9.95, '07': 14.55}; END = 16.9
VOICE_DB = {'01': 0, '02': 0, '03': 0, '04': 1.5, '05': 0, '06': 0, '07': 1.0}                              # fine trim of the lines
DUCK = {'01': -4.5, '02': -10.5, '03': -12, '04': -8, '05': -1.5, '06': -8, '07': -14}                      # how far the music steps back under each line
# ================================================================
import sys, os, json
sys.dont_write_bytecode = True
import numpy as np, soundfile as sf, scipy.signal as ss
P = '/home/claude/p29'; B = P + '/build'; V = P + '/v'; SR = 48000

class Timeline:
    """ev[name] -> list of times, lines[id] -> (start, end), words06 -> [(word, start, end)], cut(name) -> start of a shot, end."""
    def __init__(self, quiet=False):
        say = (lambda *a: None) if quiet else print; f = B + '/timeline.json'; d = json.load(open(f)) if os.path.exists(f) else {}
        say('timeline.json: used' if d else 'NOTE timeline.json does not exist yet: using built-in times'); src = d.get('events', {}) if d else {k: v[0] for k, v in EVENTS.items()}; self.end = float(d.get('end', END)); self.ev = {}
        for k in list(EVENTS) + [q for q in EXTRA]:
            v = src.get(k)
            if v is None or v == []:
                self.ev[k] = []
                if k in EVENTS: say(f"NOTE event '{k}' is missing in timeline.json: skipped")
                continue
            self.ev[k] = sorted(float(q) for q in (v if isinstance(v, (list, tuple)) else [v]))
        self.cuts = {k: float(v) for k, v in (d.get('cuts') or {k: v * self.end / END for k, v in CUTS.items()}).items()}; self.order = sorted(self.cuts.values()) + [self.end]
        for k, (auto, *_r) in EXTRA.items():
            if auto and not self.ev[k]: self.ev[k] = [self.cut(auto[0]) + q for q in auto[1]]
        for k in src:
            if k not in self.ev: say(f"NOTE event '{k}' in timeline.json is not known to mix.py: ignored")
        vj = B + '/voices.json'; self.vo = json.load(open(vj))['lines'] if os.path.exists(vj) else {}; ln = d.get('lines', LINES); self.lines = {}
        for k in LINES:
            if ln.get(k) is None: say(f"NOTE line {k} is missing in timeline.json: skipped"); continue
            t = float(ln[k][0] if isinstance(ln[k], (list, tuple)) else ln[k]); self.lines[k] = (t, t + float(self.vo.get(k, {}).get('len', 1.0)))
        self.words06 = [(w['word'], self.lines['06'][0] + w['start'], self.lines['06'][0] + w['end']) for w in self.vo.get('06', {}).get('words', [])] if '06' in self.lines else []
    def cut(self, k): return self.cuts.get(k, CUTS[k] * self.end / END)
    def shot_end(self, t): return next((c for c in self.order if c > t + .06), self.end)
    def silences(self):
        """Total silence before three lines: a 55 ms breath-hold before the scream, then before "Who." and "Is she gone?" (at most 0.34 / 0.36 s, the last sound before it may finish its attack)."""
        out = [(self.lines['01'][0] - .055, self.lines['01'][0])] if '01' in self.lines else []; hits = sorted((t, k) for k, v in self.ev.items() if (EVENTS.get(k) or EXTRA.get(k))[1] for t in v)
        for k, lead in (('06', .34), ('07', .36)):
            if k in self.lines: t = self.lines[k][0]; last = max([h + .14 for h, n in hits if h < t - .10] + [0]); out.append((min(max(t - lead, last), t - .10), t))
        return out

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
SPEECH = {'01': -13.0, '02': -14.5, '03': -14.5, '04': -15.5, '05': -10.5, '06': -14.5, '07': -15.0}         # where every line sits on a phone speaker: the MOM scream on top, whispers only 1 dB under normal speech
ONSET = ('monster_slide', 'tilt_up', 'groan', 'neck_creak', 'droop', 'jaw_drop', 'chatter1', 'chatter2', 'head_shake', 'door_creak', 'foot_shuffle', 'mom_slide', 'dive', 'feet', 'gulp', 'gulp2', 'rustle')           # long sounds: their start sits on the event, all others: their hit

def main():
    import foley; TL = Timeline(); N = int(round(TL.end * SR)); ix = json.load(open(B + '/fx/index.json')); cache = {}
    def fx(name):
        if name not in cache: x = sf.read(f'{B}/fx/{name}.wav', dtype='float64')[0]; cache[name] = (x, ix[name]['hit'], loud(x))
        return cache[name]
    # voices: the owner's final choice, only their loudness is set here
    voice = np.zeros((N, 2)); key = np.zeros(N); mk = np.zeros(N)
    for k, (t, e) in TL.lines.items():
        f = f'{V}/final_{k}.wav'
        if not os.path.exists(f): print(f'NOTE {f} is missing: skipped'); continue
        x = sf.read(f, dtype='float64')[0]; x = np.stack([x, x], 1) if x.ndim == 1 else x; add(voice, x, t, db(SPEECH[k] - talk_level(x[:int((e - t) * SR)])))
        spans = [(a, b) for _, a, b in TL.words06] if k == '06' and TL.words06 else [(t, e)]                       # Mom's pauses stay open for the march
        for a, b in spans: i, j = int(a * SR), int(min(TL.end, b) * SR); key[i:j] = 1; mk[i:j] = np.minimum(mk[i:j], DUCK[k])
    # effects. bed = long sounds that step back while somebody talks, hits = single actions that stay at full level
    hits, bed, log = np.zeros((N, 2)), np.zeros((N, 2)), []; LONG = ('tilt_up', 'groan', 'rustle', 'door_creak', 'foot_shuffle')
    table = {k: v[1:3] for k, v in list(EVENTS.items()) + list(EXTRA.items()) if v[1]}; nxt = lambda t: min([a for a, _ in TL.lines.values() if a > t] + [TL.end])
    for name, (files, lvl) in table.items():
        ts_ = TL.ev[name]
        for q, t in enumerate(ts_):
            if name.startswith('chatter'):                                # until the shot ends, but it freezes when Mom's slipper taps
                end = min([TL.shot_end(t)] + [a for a in TL.ev['taps2'][:1] if a > t]); who = ('teeth_noob', 'teeth_dad') + (('teeth_monster',) if name == 'chatter2' else ()); n = int((end - t) * SR)
                for w in who: x, _h, l = fx(w); x = np.tile(x, (1 + n // len(x), 1))[:n].copy(); h = min(n, int(.012 * SR)); x[-h:] *= np.linspace(1, 0, h)[:, None]; x *= db(lvl - l + (2 if w == 'teeth_monster' else 0)); add(bed, x, t); log.append((t, name, w, x, t))
                continue
            burst_ = [(t + .62 * i, f) for i, f in enumerate(files)] if name == 'tilt_up' else [(t + .05 * i, f) for i, f in enumerate(files)] if name == 'eyes_slide' and len(ts_) == 1 else [(t, files[min(q, len(files) - 1)] if 'taps' in name else files[q % len(files)])]
            for t1, f in burst_:
                if name == 'slipper_flaps' and q == len(ts_) - 1: f = 'slipper_flap_4'
                if name == 'droop' and any(0 < g - t < .6 for g in TL.ev['gulp']): f += '_quick'
                if name == 'gulp' and nxt(t) - t < .3: f += '_quick'
                x, h, l = fx(f); x = x * db(lvl - l); h = h - .17 if name == 'crash_zoom' else h; t2 = t1 - h if t1 - h > 0 or t1 > .5 else 0; add(bed if name in LONG else hits, x, t2); log.append((t1 + (.17 if name == 'crash_zoom' else 0), name, f, x, t2))
    # people: real breaths. They may sound inside the silences, but they end before the word
    human = np.zeros((N, 2))
    for name, (ln, lead, lvl, _w) in HUMAN.items():
        if ln not in TL.lines: continue
        x, _h, l = fx(name); t = TL.lines[ln][0]; n = min(len(x), int((lead - (.055 if ln == '01' else .025)) * SR)); x = x[:n] * db(lvl - l); h = int(.030 * SR) if ln != '01' else int(.006 * SR); x[-h:] *= np.cos(np.linspace(0, np.pi / 2, h))[:, None] ** 2; add(human, x, t - lead); log.append((t - lead, name, name, x, t - lead))
    # night: one far cricket. It holds its breath when the door flies open and stops for good when Mom's slippers come
    first = min(TL.ev['mom_step_in'] + TL.ev['slipper_flaps'] + [TL.cut('s6') + .6]); slam = (TL.ev['door_slam'] or [TL.cut('s1')])[0]; tone = foley.room_tone(TL.end, cricket_off=[(slam - .1, TL.cut('s4')), (TL.cut('s5') - .1, TL.cut('s6')), (first - .1, TL.end)], chirps=[(TL.cut('s3') + .20, 3.0)]) * db(4)          # and once in the nothing while Dad's face falls
    sm = lambda x, s: ss.sosfiltfilt(ss.butter(1, 1 / (2 * np.pi * s) / (SR / 2), output='sos'), np.tile(x, 3))[N:2 * N]; early = lambda x: np.concatenate([x[int(.05 * SR):], x[:int(.05 * SR)]])          # ducking starts 50 ms before a word
    d = np.clip(sm(early(key), .035), 0, 1); dm = sm(early(mk), .028); gate = ramp_gate(N, TL.silences()); sfx = hits + bed * db(-7 * d)[:, None] + tone; music = np.zeros((N, 2)); f = B + '/score.wav'
    if os.path.exists(f):
        x, sr = sf.read(f, dtype='float64'); assert sr == SR, 'score.wav must be 48 kHz'
        if abs(len(x) - N) > 5: print(f'NOTE score.wav is {len(x) / SR:.2f} s but the video is {TL.end:.2f} s: run score.py again')
        n = min(N, len(x)); music[:n] = x[:n]
    else: print('NOTE build/score.wav is missing: no music')
    sfx = sfx * gate[:, None] + human; mus = music * db(dm)[:, None] * gate[:, None]; res = {}
    for name, y, target in (('mix', sfx + mus + voice, -14.0), ('mix_nomusic', sfx + voice, -14.0), ('mix_novoice', sfx + mus, -17.0)):
        y, lu, tp = master(y, target); sf.write(f'{B}/{name}.wav', y, SR, subtype='PCM_24'); res[name] = y; print(f'{name}.wav  {len(y) / SR:.3f} s  {lu:.1f} LUFS  true peak {tp:.2f} dB')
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
    for (a, b), who in zip(TL.silences(), ('DAAAD!', 'Who.', 'Is she gone?')): i, j = int((a + .035 * min(1, (b - a) / .1)) * SR), int((b - .006) * SR); print(f'  before "{who}" {a:.3f}-{b:.3f} ({(b - a) * 1000:.0f} ms): loudest sample {20 * np.log10(np.abs(y[i:j]).max() + 1e-9):.0f} dB' + ('' if who == 'DAAAD!' else ' (that is only the breath; music, effects and room are off)'))
    z = np.concatenate([y[-4800:], y[:4800]]); hf = np.abs(ss.sosfiltfilt(ss.butter(4, 5000 / (SR / 2), 'high', output='sos'), z)); st = np.abs(np.diff(z)); print(f'  loop point: step {st[4799]:.4f} (normal steps there {np.percentile(st[4300:5300], 95):.4f}), high-frequency peak at the joint {hf[4780:4820].max():.4f} (around it {np.percentile(hf[3800:5800], 99):.4f})'); print('  all', len(log), 'sounds checked,', 'nothing to fix' if not bad else f'{bad} to look at')

if __name__ == '__main__': main()
