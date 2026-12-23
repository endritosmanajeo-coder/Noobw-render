# voices.py (p37, NEVER PULL THE ROPE): every spoken line of the film. Qwen3-TTS VoiceDesign on our own CPU, faster-whisper listens.
#   python3 voices.py gen     makes every take in TAKES that does not exist yet -> v/take_LINE_k.wav. Stops after 150 s, start it again until it prints ALLDONE
#   python3 voices.py listen  measures all takes and writes down what the listener program understands -> build/takes.json
#   python3 voices.py pick    the chosen takes, processed -> v/final_LINE.wav (48 kHz stereo) + build/voices.json (length and word times, format of the old films)
#   heavy: always   nice -n 5 flock /home/claude/p37/cpu.lock python3 voices.py ...
import sys, os, json, time, warnings, glob
sys.dont_write_bytecode = True
warnings.filterwarnings('ignore')
import numpy as np, soundfile as sf, scipy.signal as ss
P = '/home/claude/p37'; V = P + '/v'; B = P + '/build'; SR = 48000

# ------------------------------------------------------------------------------------------------ who is speaking
KID = "An American boy of about twelve, bright clear young voice, very natural and expressive, like a kid who is a great storyteller. "   # Noob W: never change
DAD = "A goofy, overconfident American dad in his mid forties, deep warm chest voice, a big cartoon sitcom father who thinks he is a superhero. "   # Dad: never change
GI = "The lowest voice in the world. An unbelievably big, very old creature, as tall as a mountain, who whispers softly and slowly, breathy, calm, almost sad, with long breaths. "
TAKES = [
    ('ow', 1, GI, "Quietly surprised that something hurt a little. Not loud, slow, one long low sound.", "Ow... that hurt.", 371, {}),
    ('ow', 2, GI, "A soft, slow, astonished moan, half asleep.", "Ow.", 372, {}),
    ('ow', 3, GI, "Slow and surprised, as if somebody woke it up after a thousand years.", "Owww... what was that?", 373, {}),
    ('who', 1, GI, "It whispers every word alone, with a long pause after every word, very calm and sad, and that is the frightening part.", "Who... pulled... my... hair?", 381, {}),
    ('who', 2, GI, "A deep, slow, breathy whisper very close to the ear, every word alone, patient, a little hurt.", "Who... pulled... my... hair?", 382, {}),
    ('who', 3, GI, "Very slow and sad, like a lonely giant who only wants to know, long silent pauses between the words.", "Who. Pulled. My. Hair?", 383, {}),
    ('you', 1, GI, "One word, whispered right into the ear, curious, very soft, very slow.", "You?", 391, {}),
    ('you', 2, GI, "It has found somebody. A soft slow whisper, the last word goes up like a question.", "Was it... you?", 392, {}),
    ('you', 3, GI, "Surprised and gentle, whispered right into the ear.", "You? Was it you?", 393, {}),
    ('hair', 1, KID, "He whispers, disgusted and scared, he has just understood something horrible.", "Is this... HAIR?", 401, {}),
    ('hair', 2, KID, "Frightened whisper, a tiny pause, the last word nearly chokes him.", "Is this... hair?!", 402, {}),
    ('hair', 3, KID, "Whispering, grossed out, his voice shakes.", "Eww... is this HAIR?", 403, {}),
    ('hic', 1, KID, "One single sudden hiccup that he cannot stop, short, high and squeaky.", "Hic!", 411, {}),
    ('hic', 2, KID, "He tries to be totally silent, then one short, high hiccup escapes.", "Hic! Oh no.", 412, {}),
    ('hic', 3, KID, "A funny loud hiccup, very short, his voice jumps up.", "Hup!", 413, {}),
    ('hic', 4, KID, "He has the hiccups, very short, high and clear.", "Hick! Hick! Hick!", 414, {}),
    ('them', 1, KID, "Tiny, trembling, guilty voice, he betrays somebody to save himself.", "Them.", 421, {}),
    ('them', 2, KID, "Very small shaky whisper, ashamed, almost crying.", "It was... them.", 422, {}),
    ('them', 3, KID, "A tiny, terrified, guilty little voice.", "Th... them.", 423, {}),
    ('dad', 1, DAD, "He shouts in a whisper, shocked, he cannot believe it, the second word jumps up.", "You PULLED it?!", 431, {}),
    ('dad', 2, DAD, "A loud, hissed, horrified whisper out of a window in the middle of the night, quick.", "You PULLED it?!", 432, {}),
    ('dad', 3, DAD, "Whisper-shouting in panic, breathless, very quick.", "You pulled it?!", 433, {}),
    # second round, for the lines that were not good enough yet
    ('dad', 4, DAD, "He hisses it in a very loud stage whisper, only breath and no voice, horrified, the middle word explodes.", "You PULLED it?!", 434, {}),
    ('dad', 5, DAD, "As loud as a whisper can be, the neighbours must not hear him, he is shocked and panics.", "You... PULLED it?!", 435, {}),
    ('ow', 4, GI, "Quiet and slow, surprised, like somebody who was stung in his sleep.", "Ow! My head.", 374, {}),
    ('ow', 5, GI, "One soft, long, low word, a little hurt, then silence.", "Oww... Who is there?", 375, {}),
    ('hic', 5, KID, "He has the hiccups in the most quiet moment, one very short, high, loud hiccup, then he is ashamed.", "Hic! Sorry.", 415, {}),
    ('hic', 6, KID, "Hiccup! A real, sudden, squeaky hiccup, breathing in.", "HIC!", 416, {}),
    ('you', 4, GI, "Whispered right into the ear, only breath, slow, curious, almost tender.", "Is it... you?", 394, {}),
]

# ------------------------------------------------------------------------------------------------ making
def gen(budget=150):
    t0 = time.time(); todo = [t for t in TAKES if not os.path.exists(f'{V}/take_{t[0]}_{t[1]}.wav')]
    if not todo: print('ALLDONE', flush=True); return
    try: open('/proc/self/oom_score_adj', 'w').write('900')               # if memory gets tight this process goes first, never a render
    except Exception: pass
    import torch; from qwen_tts import Qwen3TTSModel; torch.set_num_threads(2)
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print('loaded', round(time.time() - t0), 's', flush=True)
    for lid, k, who, how, txt, seed, kw in todo:
        if time.time() - t0 > budget: print('PAUSE: start me again', flush=True); return
        t1 = time.time(); torch.manual_seed(seed); w, sr = m.generate_voice_design(text=txt, instruct=who + how, language="English", **dict(dict(max_new_tokens=90), **kw))
        sf.write(f'{V}/take_{lid}_{k}.wav', np.asarray(w[0], dtype=np.float32), sr); print('made', lid, k, round(len(w[0]) / sr, 2), 's in', round(time.time() - t1), 's', flush=True)
    print('ALLDONE', flush=True)

if __name__ == '__main__' and sys.argv[1:2] == ['gen']: gen(float(sys.argv[2]) if len(sys.argv) > 2 else 150)

# ------------------------------------------------------------------------------------------------ measuring (I can not hear: programs listen for me)
def trim(x, sr, db=-42, pre=0.01, post=0.03):
    h = int(0.005 * sr); n = len(x) // h
    if n < 2: return x
    e = 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9); on = np.where(e > e.max() + db)[0]
    return x[max(0, on[0] * h - int(pre * sr)):min(len(x), (on[-1] + 1) * h + int(post * sr))]

def measure(x, sr):
    import librosa
    y = trim(x, sr); f, vo, _ = librosa.pyin(y.astype(np.float32), fmin=35, fmax=1100, sr=sr, frame_length=2048)
    v = f[vo & ~np.isnan(f)] if vo.any() else np.array([])
    S = np.abs(librosa.stft(y.astype(np.float32), n_fft=1024)) ** 2; fr = librosa.fft_frequencies(sr=sr, n_fft=1024); p = S.sum(1)
    h = int(0.02 * sr); k = max(1, len(y) // h); e = np.sqrt((y[:k * h].reshape(k, h) ** 2).mean(1)); act = e > e.max() * 0.1
    r = dict(len=round(len(y) / sr, 2), f0_med=None, f0_p90=None, f0_max=None, voiced=round(float(vo.mean()), 2),
             rms_db=round(float(20 * np.log10(np.sqrt((e[act] ** 2).mean()) + 1e-9)), 1), peak_db=round(float(20 * np.log10(np.abs(y).max() + 1e-9)), 1),
             centroid=int((p * fr).sum() / (p.sum() + 1e-12)), share_300_3000=round(float(p[(fr > 300) & (fr < 3000)].sum() / (p.sum() + 1e-12)), 2))
    if len(v): r.update(f0_med=int(np.median(v)), f0_p90=int(np.percentile(v, 90)), f0_max=int(v.max()))
    return r

def words(wm, x, sr):
    import soxr
    segs, _ = wm.transcribe(soxr.resample(np.pad(x, (int(0.2 * sr), int(0.3 * sr))).astype(np.float32), sr, 16000), word_timestamps=True, beam_size=5)
    return [(w.word.strip(), round(w.start - 0.2, 2), round(w.end - 0.2, 2), round(w.probability, 2)) for s in segs for w in (s.words or [])]

def bars(x, sr, step=.05):
    """the loudness of a take as text, one sign per 50 ms"""
    h = int(step * sr); n = len(x) // h; e = 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-6); return ''.join(' .:-=+*#%@'[int(np.clip((v - e.max() + 45) / 45 * 9, 0, 9))] for v in e)

def listen():
    from faster_whisper import WhisperModel; wm = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2); J = {}
    said = {f'{t[0]}_{t[1]}': (t[4], t[3]) for t in TAKES}; only = sys.argv[2:]
    if os.path.exists(B + '/takes.json'): J = json.load(open(B + '/takes.json'))
    for f in sorted(glob.glob(V + '/take_*.wav')):
        k = os.path.basename(f)[5:-4]
        if (k in J and not only) or (only and k not in only and k.split('_')[0] not in only): continue
        x, sr = sf.read(f, dtype='float64'); m = measure(x, sr); W = words(wm, x, sr); J[k] = dict(text=said.get(k, ('?', ''))[0], heard=' '.join(w[0] for w in W), words=W, **m)
        print(k, m['len'], 's f0', m['f0_med'], m['f0_p90'], m['f0_max'], 'voiced', m['voiced'], 'mid', m['share_300_3000'], '|', ' '.join(f'{w}@{a:.2f}-{b:.2f}({p})' for w, a, b, p in W)[:170]); print('     ', bars(x, sr), flush=True)
    json.dump(J, open(B + '/takes.json', 'w'), indent=0)

if __name__ == '__main__' and sys.argv[1:2] == ['listen']: listen()

# ------------------------------------------------------------------------------------------------ processing: the chosen takes -> v/final_LINE.wav
TEXT = dict(ow="...OW.", hair="IS THIS... HAIR?", dad="YOU PULLED IT?!", hic="HIC!", who="WHO... PULLED... MY... HAIR?", them="...THEM.", you="YOU?")
def tk(name):
    import soxr; x, sr = sf.read(f'{V}/take_{name}.wav', dtype='float64'); return soxr.resample(x, sr, SR)
def join(x, words_, gaps, pre=.02, post=.09):
    """words cut out of a take (seconds) and set again with the wished silence between them. Returns the sound and where every piece begins"""
    out, at, n = [], [], 0
    for i, (a, b) in enumerate(words_):
        y = S.fade(x[max(0, int((a - pre) * SR)):int((b + post) * SR)], .008, .06); at.append((n / SR + min(a, pre), n / SR + min(a, pre) + b - a)); out.append(y); n += len(y)
        if i < len(words_) - 1: k = int(max(0, gaps[i] - pre - post) * SR); out.append(np.zeros(k)); n += k
    return np.concatenate(out), at
def twin(x, seed=1, cut=.0016):
    """the same words spoken with air instead of a voice: noise through the mouth shapes of x. It lies exactly on the voice, that is why it sounds like one throat"""
    n, h = 2048, 256; w = np.hanning(n + 1)[:-1]; y = np.pad(x, (n, n)); k = (len(y) - n) // h; F = np.lib.stride_tricks.sliding_window_view(y, n)[::h][:k] * w; c = np.fft.irfft(np.log(np.abs(np.fft.rfft(F, axis=1)) + 1e-7), axis=1); q = int(cut * SR); l = np.zeros(n); l[:q] = 1; l[-q + 1:] = 1; l[q - 20:q] = np.linspace(1, 0, 20); l[-q + 1:-q + 21] = np.linspace(0, 1, 20)
    E = np.exp(np.fft.rfft(c * l, axis=1).real); f = np.fft.irfft(E * np.exp(2j * np.pi * np.random.default_rng(seed).random(E.shape)), n, axis=1) * w; o = np.zeros(len(y) + n)
    for i in range(k): o[i * h:i * h + n] += f[i]
    return S.pk(o[n:n + len(x)])
def comp(x, ratio=3.0, over=-18, att=.005, rel=.09):
    """squeeze the loud parts so that quiet syllables stay audible on a phone; `over` = threshold in dB below the loudest moment"""
    h = 48; n = len(x) // h + 1; e = np.sqrt((np.pad(x, (0, n * h - len(x))).reshape(n, h) ** 2).mean(1)) + 1e-9; Lv = 20 * np.log10(e / e.max()); g = np.minimum(0, -(Lv - over) * (1 - 1 / ratio)); o = np.zeros(n); c = 0.0
    for i in range(n): k = np.exp(-h / ((att if g[i] < c else rel) * SR)); c = k * c + (1 - k) * g[i]; o[i] = c
    return x * S.db(np.interp(np.arange(len(x)), np.arange(n) * h + h / 2, o))
def giant(x, pitch, mouth, tempo=1.0, breath=.55, chest=.35, near=6.0, wait=0.0):
    """the Hanger. pitch / mouth = semitones down for the vocal cords / for the size of the head; breath = the whisper twin; chest = an octave below; near = how close the lips are (2-3 kHz)"""
    a = S.rb(S.pk(x), tempo, pitch - mouth, True); a = S.rb(a, 1.0, mouth, False) if mouth else a; b = S.filt(twin(a, 3), 420, 9500); s = S.rb(S.pk(x), tempo, pitch - 12, False); m = min(len(a), len(b), len(s)); s = S.filt(S.sat(s[:m], 2.5), 40, 320); b = S.env(b[:m], (0, 0), (wait + .001, 0), (wait + .12, 1)) if wait else b[:m]
    y = S.pk(a[:m]) + breath * b + chest * S.pk(s); y = S.bell(S.bell(S.bell(S.filt(y, 42), 125, 4, .9), 1150, 2, .8), 2300, near, .7); return S.pk(comp(y, 3.2, -18))
def two_throats(y, cents=11, ms=17, g=.30):
    """left and right a second and third throat, a little too high and too low: wide and not human. In mono almost nothing changes"""
    a, b = S.rb(y, 1.0, cents / 100, True), S.rb(y, 1.0, -cents / 100, True); k = int(ms / 1000 * SR); n = len(y) + 2 * k; z = np.zeros((n, 2)); z[:len(y)] += y[:, None]; m = min(len(a), n - k); z[k:k + m, 0] += g * a[:m]; z[k:k + m, 1] -= g * .8 * a[:m]; m = min(len(b), n - 2 * k); z[2 * k:2 * k + m, 1] += g * b[:m]; z[2 * k:2 * k + m, 0] -= g * .8 * b[:m]; return z
def tremble(x, cents=30, hz=7.2, loud=.16):
    t = np.arange(len(x)) / SR; d = cents / 1200 * np.log(2) / (2 * np.pi * hz) * SR * np.sin(2 * np.pi * hz * t); return np.interp(np.arange(len(x)) + d, np.arange(len(x)), x) * (1 - loud * (.5 + .5 * np.sin(2 * np.pi * hz * t + .7)))
def small(x, low=130, bright=3.0): return S.pk(comp(S.bell(S.bell(S.filt(x, low), 2700, bright, .8), 900, 1.0, 1), 3.0, -18))      # people: only a little cleaner and closer

def lines():
    """line -> (stereo sound, where its pieces begin and end)"""
    F = {}
    x = S.fade(tk('ow_4')[:int(1.0 * SR)], .004, .15); y = S.filt(two_throats(giant(x, -5, -2.5, 1.0, .25, .40, 3.0, .10)), None, 4200, 1); F['ow'] = (S.wet(y, 'sky', .85, .80, 4.5), [(.015, .86)])                                             # far away above the clouds: more echo than voice
    x, at = join(tk('hair_1'), [(.01, .535), (1.125, 1.655)], [.30]); F['hair'] = (S.wet(small(x), 'street', .05), at)
    x, at = join(tk('dad_3'), [(.02, .24), (.34, .96)], [.10]); b = S.filt(twin(x, 5), 700, 11000); x = .45 * S.pk(x) + .55 * 1.3 * b[:len(x)]; F['dad'] = (S.wet(small(x, 95), 'street', .16), at)                                                    # a shout made of air
    x = S.rb(tk('hic_2')[:int(.30 * SR)], 1.0, 4, True); F['hic'] = (S.st(S.bell(S.filt(S.fade(x, .002, .02), 140), 2500, 2.5, .8)), [(.03, .28)])                                                                                                           # take it as it is, every trick made it worse; the street answers in the mix
    x, at = join(tk('who_3'), [(.05, .60), (1.32, 1.79), (2.73, 3.14), (3.78, 4.20)], [.32, .30, .26]); y = two_throats(giant(x, -5.5, -5.5, 1.0, .62, .38, 6.5)); y = S.wet(y, 'throat', .16); F['who'] = (S.wet(y, 'sky', .17, 1.0, 4.0), at)          # big and near at the same time
    x = S.rb(tk('them_1')[int(.03 * SR):int(.62 * SR)], .86, 0, True); b = S.filt(twin(x, 7), 900, 10000); x = tremble(.85 * S.pk(x) + .22 * b[:len(x)]); F['them'] = (S.wet(small(S.fade(x, .01, .06), 220, 3.5), 'street', .04), [(.05, .62)])
    x = S.fade(tk('you_2')[int(1.17 * SR):int(1.82 * SR)], .006, .08); y = giant(x, -3, -1, .82, .95, .34, 7.0); z = np.zeros((len(y) + 40, 2)); z[:len(y), 1] = y; z[14:14 + len(y), 0] = .74 * y; F['you'] = (S.wet(z, 'throat', .05), [(.03, .74)])     # at the right ear: a third of a millisecond earlier and a little louder there
    return F

def pick():
    from faster_whisper import WhisperModel; wm = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2); J = {}
    for k, (y, at) in lines().items():
        y = y * (.70 / np.abs(y).max()); m = y.mean(1); h = 240; n = int(min(len(m), (at[-1][1] + .25) * SR)) // h; e = 20 * np.log10(np.sqrt((m[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9); on = np.where(e > e.max() - 26)[0]; spoken = min((on[-1] + 1) * h / SR, at[-1][1] + .10); sf.write(f'{V}/final_{k}.wav', y.astype(np.float32), SR, subtype='PCM_24')
        Wd = words(wm, m[:int((spoken + .5) * SR)], SR); T = TEXT[k].split(); heard = ' '.join(q[0] for q in Wd); ph = ' '.join(f'{q[0]}({q[3]})' for q in words(wm, S.phone(m[:int((spoken + .5) * SR)]), SR)); out = []
        if len(at) == len(T): out = [dict(word=t, start=round(a, 3), end=round(b, 3)) for t, (a, b) in zip(T, at)]
        else:                                                              # two words in one breath: the listener knows where the second one begins
            st_ = [max(0.0, q[1]) for q in Wd] if len(Wd) == len(T) else None
            for i, t in enumerate(T):
                piece = at[0] if i < (2 if k == 'hair' else 1) else at[1]; a = st_[i] if st_ else piece[0] + (piece[1] - piece[0]) * (.40 if k == 'hair' and i == 1 else .72 if k == 'dad' and i == 2 else 0); out.append(dict(word=t, start=round(max(a, piece[0]), 3)))
            for i, q in enumerate(out): q['end'] = round(out[i + 1]['start'] - .01 if i + 1 < len(out) and not (k == 'hair' and i == 1) and not (k == 'dad' and i == 0) else (at[0][1] if i < len(out) - 1 else at[1][1]), 3)
        out = [dict(word=q['word'], start=round(float(q['start']), 3), end=round(float(min(q['end'], spoken)), 3)) for q in out]; J[k] = dict(len=round(float(spoken), 3), heard=heard, words=out); print(f'{k:5s}{spoken:5.2f}s  full: {heard!r}  phone: {ph}  words', [(q['word'], q['start'], q['end']) for q in out], flush=True)
    json.dump(dict(sr=SR, lines=J), open(B + '/voices.json', 'w'), indent=0)

if __name__ == '__main__' and sys.argv[1:2] == ['pick']: sys.path.insert(0, P); import sound37 as S; pick()
