# FULL NAME (p30) - the voices, same method, people and processing as the first voices of p29. Same engine as p26 (Qwen3-TTS VoiceDesign on CPU + whisper check), but acted:
#   python3 voices.py gen     makes every take in TAKES that does not exist yet -> v/take_LL_k.wav and measures it -> build/takes.json
#   python3 voices.py pick    processes the takes named in PICK -> v/final_01..07.wav (48 kHz) and build/voices.json
import sys, os, json, time, warnings
sys.dont_write_bytecode = True
warnings.filterwarnings('ignore')
import numpy as np, soundfile as sf, scipy.signal as ss
P = '/home/claude/p31'; V = P + '/v'; B = P + '/build'; SR = 48000

# ------------------------------------------------------------------------------------------------ who is speaking
N = ("An energetic young American boy of about twelve, bright clear high voice, very expressive and playful, like a popular Roblox story "
     "YouTuber, but now he is panicking. ")
DAD = ("A goofy, overconfident American dad in his mid forties, deep warm chest voice, a big cartoon sitcom father who thinks he is a superhero. ")
MOM = ("A tired American mother in her early forties, low smooth alto voice, woken up in the middle of the night. ")
MON = ("A huge old monster with a deep, rough, gravelly throat, who is now as frightened as a little child and tries to whisper. ")
SCR = "He screams for his father at the very top of his lungs in the middle of the night, terrified, extremely loud, one long stretched scream, voice cracking. "
SCM = ("The loudest, longest, most desperate scream of his life: he screams for his mother with full power, hysterical, extremely loud, holding the "
       "vowel for three seconds, voice cracking. ")
TEXT = {'01': 'i am captain w', '02': 'and i am the plunger', '03': 'what was that', '04': 'who broke my vase', '05': 'him', '06': 'him', '07': 'him'}
KID = N.replace('but now he is panicking', 'and now he plays the greatest superhero in the world')
HERO = "Epic, heroic, proud, very loud, like the big moment in a superhero movie, but clearly a kid having the time of his life."
DHERO = "Epic, heroic, much too proud, very loud, like a superhero landing in a movie."
SHOUT = "She is in another room and shouts through the whole house, sharp, suspicious and angry."
CALM = "Extremely calm, slow, quiet and very dangerous, cold controlled anger."
BLAME = "Quick, panicked, blaming somebody else, one short loud word."
TAKES = [('01', 1, KID, HERO, "I am Captain W!", 11, {}), ('02', 1, DAD, DHERO, "And I am... The Plunger!", 7, {}), ('03', 1, MOM, SHOUT, "What was THAT?!", 11, {}), ('04', 1, MOM, CALM, "Who... broke... my vase?", 13, {}), ('05', 1, KID, BLAME, "HIM!", 21, {}), ('06', 1, DAD, BLAME, "HIM!", 7, {}), ('07', 1, MON, "Quick, panicked, blaming somebody else, one short loud word, deep voice.", "HIM!", 3, {}),
 ('01', 2, KID, HERO, "I am... Captain W!", 12, {}), ('02', 2, DAD, DHERO, "And I'm The Plunger!", 8, {}), ('03', 2, MOM, SHOUT, "What was that?!", 12, {}), ('04', 2, MOM, CALM, "Who broke my vase?", 11, {}), ('05', 2, KID, BLAME, "Him!", 22, {}), ('06', 2, DAD, BLAME, "Him!", 8, {}),
 ('01', 3, KID, HERO, "I am Captain W!", 21, {}), ('02', 3, DAD, DHERO, "And I am the Plunger!", 9, {}), ('03', 3, MOM, SHOUT, "What was THAT?!", 13, {}), ('04', 3, MOM, CALM, "Who... broke my vase?", 12, {})]

# ------------------------------------------------------------------------------------------------ measuring
def trim(x, sr, db=-42, pre=0.01, post=0.03):
    h = int(0.005 * sr); n = len(x) // h
    if n < 2: return x
    e = 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9); on = np.where(e > e.max() + db)[0]
    return x[max(0, on[0] * h - int(pre * sr)):min(len(x), (on[-1] + 1) * h + int(post * sr))]

def measure(x, sr):
    import librosa
    y = trim(x, sr); f, vo, _ = librosa.pyin(y.astype(np.float32), fmin=60, fmax=1100, sr=sr, frame_length=1024 if sr < 30000 else 2048)
    v = f[vo & ~np.isnan(f)] if vo.any() else np.array([])
    S = np.abs(librosa.stft(y.astype(np.float32), n_fft=1024)) ** 2; fr = librosa.fft_frequencies(sr=sr, n_fft=1024); p = S.sum(1)
    h = int(0.02 * sr); k = max(1, len(y) // h); e = np.sqrt((y[:k * h].reshape(k, h) ** 2).mean(1)); act = e > e.max() * 0.1
    r = dict(len=round(len(y) / sr, 2), f0_med=None, f0_p90=None, f0_max=None, voiced=round(float(vo.mean()), 2),
             rms_db=round(float(20 * np.log10(np.sqrt((e[act] ** 2).mean()) + 1e-9)), 1), peak_db=round(float(20 * np.log10(np.abs(y).max() + 1e-9)), 1),
             centroid=int((p * fr).sum() / (p.sum() + 1e-12)), hi_share=round(float(p[(fr > 1000) & (fr < 5000)].sum() / (p.sum() + 1e-12)), 2))
    if len(v): r.update(f0_med=int(np.median(v)), f0_p90=int(np.percentile(v, 90)), f0_max=int(v.max()))
    return r

def words(wm, x, sr):
    import soxr
    segs, _ = wm.transcribe(soxr.resample(np.pad(x, (int(0.2 * sr), int(0.3 * sr))).astype(np.float32), sr, 16000), word_timestamps=True, beam_size=5)
    return [(w.word.strip(), round(w.start - 0.2, 2), round(w.end - 0.2, 2), round(w.probability, 2)) for s in segs for w in (s.words or [])]

def norm(s): return ''.join(c if c.isalnum() or c == ' ' else ' ' for c in s.lower()).split()

def gen():
    try: open('/proc/self/oom_score_adj', 'w').write('900')               # if memory gets tight this process goes first, never a render
    except Exception: pass
    import torch; from qwen_tts import Qwen3TTSModel; torch.set_num_threads(2); m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print('loaded', flush=True)
    for lid, k, who, how, txt, seed, kw in TAKES:
        f = f'{V}/take_{lid}_{k}.wav'
        if os.path.exists(f): continue
        t1 = time.time(); torch.manual_seed(seed); w, sr = m.generate_voice_design(text=txt, instruct=who + how, language="English", max_new_tokens=90, **kw); sf.write(f, np.asarray(w[0], dtype=np.float32), sr); print('made', lid, k, round(len(w[0]) / sr, 2), 's in', round(time.time() - t1), 's', flush=True)
    print('ALLDONE', flush=True)

# ------------------------------------------------------------------------------------------------ processing
import subprocess
def load(name):
    import soxr; x, sr = sf.read(f'{V}/take_{name}.wav', dtype='float64'); return soxr.resample(x, sr, SR)
def cut(x, a, b, fi=.004, fo=.012):
    y = x[int(a * SR):int(b * SR)].copy(); k = int(fi * SR); y[:k] *= np.linspace(0, 1, k); k = int(fo * SR); y[-k:] *= np.linspace(1, 0, k); return y
def splice(a, b, xf=.03):
    """Join two pieces of the same held vowel: slide b until the waves line up, then crossfade."""
    n = int(xf * SR); m = int(.008 * SR); tail = a[-n:]; best = max(range(m), key=lambda i: float((tail * b[i:i + n]).sum() / (np.sqrt((b[i:i + n] ** 2).sum()) + 1e-9))); b = b[best:]; w = np.sin(np.linspace(0, np.pi / 2, n)) ** 2
    return np.concatenate([a[:-n], tail * (1 - w) + b[:n] * w, b[n:]])
def rb(x, tempo=1.0, semis=0.0, formant=True):
    """Pitch and speed with the rubberband filter; formant=True keeps the size of the head, False makes it bigger or smaller too."""
    q = subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f"apad=pad_dur=0.3,rubberband=tempo={tempo}:pitch={2 ** (semis / 12):.6f}:pitchq=quality:transients=smooth:window=short:formant={'preserved' if formant else 'shifted'}", '-f', 'f32le', '-'], input=np.pad(x, (0, 0)).astype(np.float32).tobytes(), capture_output=True)
    y = np.frombuffer(q.stdout, np.float32).astype(np.float64); return y[:int(len(x) / tempo)]
def glide(x, pts):
    """Bend the pitch along a curve [(share of the length, semitones), ...] by playing faster and slower."""
    u = np.linspace(0, 1, len(x)); r = 2 ** (np.interp(u, [q[0] for q in pts], [q[1] for q in pts]) / 12); r = ss.sosfiltfilt(ss.butter(1, 9 / (SR / 2), output='sos'), r); pos = np.cumsum(r); pos = pos[pos < len(x) - 2]; return np.interp(pos, np.arange(len(x)), x)
def shake(x, cents=30, hz=6.0, frm=.2):                                    # fear in a held note
    t = np.arange(len(x)) / SR; g = np.clip((t - frm) / .25, 0, 1); d = cents / 1200 * np.log(2) / (2 * np.pi * hz) * SR * g * np.sin(2 * np.pi * hz * t); return np.interp(np.arange(len(x)) + d, np.arange(len(x)), x)
def rough(x, depth=.3, hz=74, frm=.08, seed=1):                            # a real scream is rough: its loudness flutters 50-100 times a second
    r = np.random.default_rng(seed); t = np.arange(len(x)) / SR; w = np.interp(t, np.arange(0, t[-1] + .1, .05), r.normal(0, 1, len(np.arange(0, t[-1] + .1, .05)))); g = np.clip((t - frm) / .1, 0, 1); return x * (1 - depth * g * (.5 + .5 * np.sin(2 * np.pi * hz * t + 1.2 * np.cumsum(w) / SR * 40)))
def eq(x, lowcut=90, bumps=()):
    y = ss.sosfilt(ss.butter(2, lowcut / (SR / 2), 'high', output='sos'), x)
    for f0, g, q in bumps:
        A = 10 ** (g / 40); w = 2 * np.pi * f0 / SR; al = np.sin(w) / (2 * q); b = np.array([1 + al * A, -2 * np.cos(w), 1 - al * A]); a = np.array([1 + al / A, -2 * np.cos(w), 1 - al / A]); y = ss.lfilter(b / a[0], a / a[0], y)
    return y
def comp(x, ratio=3.0, over=-14, att=.004, rel=.07):
    """Squeeze the loud parts so quiet syllables stay audible on a phone. `over` = threshold in dB below the loudest moment."""
    h = 48; n = len(x) // h + 1; p = np.pad(x, (0, n * h - len(x))); e = np.sqrt((p.reshape(n, h) ** 2).mean(1)) + 1e-9; L = 20 * np.log10(e / e.max()); g = np.minimum(0, -(L - over) * (1 - 1 / ratio)); o = np.zeros(n); c = 0.0
    for i in range(n): k = np.exp(-h / ((att if g[i] < c else rel) * SR)); c = k * c + (1 - k) * g[i]; o[i] = c
    return x * 10 ** (np.interp(np.arange(len(x)), np.arange(n) * h + h / 2, o) / 20)
def level(x, target):                                                      # loudness of the spoken part (loudest half of the 20 ms frames) -> target dB, nothing over -1 dB
    h = 960; m = x if x.ndim == 1 else x.mean(1); k = len(m) // h; e = np.sort((m[:k * h].reshape(k, h) ** 2).mean(1))[k // 2:]; y = x * 10 ** (target / 20) / np.sqrt(e.mean()); pk = np.abs(y).max(); return y if pk < .89 else np.tanh(y / .89 * 1.0) * .89
def air(x, wet, secs=.45, slap=0.0):
    """Mono -> stereo with a short room echo (scream) or almost none (whisper)."""
    from foley import room_ir; ir = room_ir(secs, 23, 6200, .009); n = len(x) + int(secs * 1.2 * SR); d = np.pad(x, (0, n - len(x))); w = np.stack([ss.oaconvolve(d, ir[:, c])[:n] for c in range(2)], 1); y = np.stack([d, d], 1) + w * wet
    if slap: k = int(.105 * SR); e = ss.sosfilt(ss.butter(1, (300 / (SR / 2), 3800 / (SR / 2)), 'bandpass', output='sos'), d) * slap; y[k:, 0] += e[:-k] * .8; y[int(k * 1.27):, 1] += e[:-int(k * 1.27)]
    return y

# ------------------------------------------------------------------------------------------------ the chosen takes
PICK = {'01': '01_1', '02': '02_4', '03': '03_1', '04': '04_3', '05': 'real'}
WANT = {'01': 1.35, '02': 1.2, '03': 0.85, '04': 1.5, '05': 0.55}
def pieces(x, gap, quiet=-30):
    """Split at the longest pause inside a line and put a pause of `gap` seconds there instead."""
    y = edge(x); h = 480; e = 20 * np.log10(np.sqrt((y[:len(y) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-9); q = e < e.max() + quiet; best = (0, 0); i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            best = max(best, (j - i, i)); i = j
        else: i += 1
    n, i = best; a, b = y[:(i + 2) * h].copy(), y[max(0, (i + n - 1)) * h:].copy(); a[-480:] *= np.linspace(1, 0, 480); b[:192] *= np.linspace(0, 1, 192); return np.concatenate([a, np.zeros(int(gap * SR)), b])
def make(k, t):
    if k == '05':                                                         # Noob and the monster scream together: two real CC0 screams (FSD50K), no word
        import soxr
        def rec(cid, a, b, sp): x, sr = sf.read(f'{P}/build/real/{cid}.wav', dtype='float64'); x = x if x.ndim == 1 else x.mean(1); return soxr.resample(x[int(a * sr):int(b * sr)], sr * sp, SR)
        n = int(.55 * SR); f = np.ones(n); f[:240] = np.linspace(0, 1, 240); f[-480:] = np.linspace(1, 0, 480); o = [np.pad(q, (0, max(0, n - len(q))))[:n] for q in (rec('222586', .10, .75, 1.0), rec('243376', .45, .95, .84))]; y = sum(level(eq(q, 150, ((3000, 2.0, .9),)), l) for q, l in zip(o, (-12, -14))); y = level(comp(y * f, 3), -11); return air(y, .10, .30)[:n], []
    x = load(t)
    if k == '01':                                                         # Mom from downstairs: sharp and loud, but through the whole house: less air on top, a long hallway echo
        y = edge(x)
        if t == '01_3':                                                   # lift the first word and the soft B at its end (lips closing), shorten the pause behind it
            q = np.arange(len(y)) / SR; y = y * np.interp(q, [0, .44, .46, .54, .56, .64], [1.6, 1.6, 6.0, 6.0, 1, 1]); a, b = y[:int(.555 * SR)].copy(), y[int(.645 * SR):].copy(); a[-480:] *= np.linspace(1, 0, 480); y = np.concatenate([a, np.zeros(int(.03 * SR)), b])
        y = rb(y, max(1.0, len(y) / SR / WANT[k]), 0, True); y = np.tanh(1.5 * y / np.abs(y).max()); y = eq(y, 170, ((1100, 2.5, .8), (2800, 3.5, .8))); y = ss.sosfilt(ss.butter(1, 5200 / (SR / 2), output='sos'), y); y = level(comp(y, 4, -18), -12.5); y = air(y, .30, .85, .20)
    elif k == '02':                                                       # the monster's whisper, exactly the chain of "Is she gone?"
        y = edge(x, -40); y = rb(y, max(1.0, len(y) / SR / WANT[k]), .6, True); y = y / np.abs(y).max(); n = len(y); t_ = np.arange(n) / SR; env = ss.sosfiltfilt(ss.butter(1, 14 / (SR / 2), output='sos'), np.abs(y)); env /= env.max(); big = rb(y, 1.0, -8, False); big = np.pad(big, (0, max(0, n - len(big))))[:n]; big = eq(big / np.abs(big).max(), 90, ((420, 3, .8),)); big = ss.sosfilt(ss.butter(2, 1500 / (SR / 2), output='sos'), big)
        tr = 1 - .22 * (.5 + .5 * np.sin(2 * np.pi * 7.4 * t_)); y = (comp(eq(y, 240, ((2600, 7, .7),)), 3.5, -22) + .30 * big) * tr; y = level(comp(eq(y, 100), 2.5, -14), -16.5); y = air(y, .045, .35)
    elif k == '03':                                                       # Noob, tiny and guilty: small, close, dry
        y = edge(x, -36); y = rb(y, max(1.0, len(y) / SR / WANT[k]), 1.0, True); y = level(comp(eq(y, 180, ((2600, 5, .8), (900, 1.5, 1))), 3, -20), -16.5); y = air(y, .03, .3)
    else:                                                                 # Mom, calm and deadly, the chain of "Who. Walked. On my carpet?"
        y = pieces(x, .16); y = rb(y, max(1.0, len(y) / SR / WANT[k]), -1.2, True); y = y / np.abs(y).max(); hot = ss.sosfilt(ss.butter(2, (480 / (SR / 2), 3600 / (SR / 2)), 'bandpass', output='sos'), np.tanh(7 * y)); y = y + .34 * hot; y = level(comp(eq(y, 85, ((190, -1.0, .8), (750, 3.0, .7), (2600, 4.0, .8))), 5, -22), -13.5); y = air(y, .05, .4)
    return y, []
def edge(x, db=-34): return trim(x, SR, db, .006, .02)

def pick():
    from faster_whisper import WhisperModel; wm = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=1); J = {}; h = 240
    for k, t in PICK.items():
        y, _ = make(k, t); y = y / max(1, np.abs(y).max() / .97); m = y.mean(1); n = len(m) // h; e = 20 * np.log10(np.sqrt((m[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9); lim = min(n, int(WANT[k] * SR / h)); spoken = (np.where(e[:lim] > e.max() - 26)[0][-1] + 1) * h / SR
        sf.write(f'{V}/final_{k}.wav', y.astype(np.float32), SR, subtype='PCM_24'); w = words(wm, m, SR) if k != '05' else []; J[k] = dict(text={'01': 'NOOB WOBBLEBOTTOM!', '02': 'What did you do?', '03': 'Everything.', '04': 'I can see your feet.', '05': '(scream)'}[k], take=t, len=round(float(spoken), 3), file_len=round(len(y) / SR, 3), heard=' '.join(q[0] for q in w), words=[dict(word=(['NOOB', 'WOBBLE', 'BOTTOM!'][w.index(q)] if k == '01' and len(w) == 3 else q[0]), start=max(0.0, float(q[1])), end=min(round(float(spoken), 3), float(q[2]))) for q in w]); print(k, t, J[k]['len'], 's', repr(J[k]['heard']), [(q['word'], q['start'], q['end']) for q in J[k]['words']], flush=True)
    json.dump(dict(sr=SR, lines=J), open(B + '/voices.json', 'w'), indent=1)

if __name__ == '__main__':
    {'gen': gen, 'pick': pick}[sys.argv[1]]()
