# FULL NAME (p30) - the voices, same method, people and processing as the first voices of p29. Same engine as p26 (Qwen3-TTS VoiceDesign on CPU + whisper check), but acted:
#   python3 voices.py gen     makes every take in TAKES that does not exist yet -> v/take_LL_k.wav and measures it -> build/takes.json
#   python3 voices.py pick    processes the takes named in PICK -> v/final_01..07.wav (48 kHz) and build/voices.json
import sys, os, json, time, warnings
sys.dont_write_bytecode = True
warnings.filterwarnings('ignore')
import numpy as np, soundfile as sf, scipy.signal as ss
P = '/home/claude/p32'; V = P + '/v'; B = P + '/build'; SR = 48000

# ------------------------------------------------------------------------------------------------ who is speaking
KID = "An American boy of about twelve, bright clear young voice, very natural and expressive, like a kid who is a great storyteller. "
TELL = "He tells his friends a mysterious, funny story, close to the microphone, relaxed and a little secretive, natural pauses, never reading, some words said with a smile."
MOM = "An American mother in her early forties, warm low alto voice, a funny sitcom mom. "
ZIG = "A cheeky American boy of nine, high nasal voice, a class clown. "
BAK = "A big jolly American baker in his fifties, very deep warm voice. "
GRA = "A sweet old American grandmother, thin trembling voice. "
STORY = ("In this town, be home before eight. Because at eight... your house leaves. I always say good night to mine. Then one day... I didn't hear the bell. "
         "And then... it was quiet. One house stayed. Lights on. Door open. But that house... was never on our street. THAT is why they run. "
         "No house ever came back for anyone. Mine did. Nobody laughs anymore.")
# the narrator of the "In this town" episodes (p26 recipe: same words about him, same seed, one line at a time, every line with its own feeling)
TEL2 = ("An energetic young American male storyteller in his early twenties, bright clear voice, very expressive and playful, like a popular Roblox story YouTuber narrating to friends. Quick pacing, dramatic little pauses, natural, warm, not robotic. ")
NL = [('01', "In this town, be home before eight.", "Quiet urgent warning, hushed."), ('02', "Because at eight, your house leaves.", "Mysterious, amazed, slow."), ('03', "I always say good night to mine.", "Warm, a little shy, with a smile."), ('06', "Then one day, I didn't hear the bell.", "Unsettled, slower."),
      ('10', "And then, it was quiet.", "Hushed, alone, a little scared."), ('11', "One house stayed. Lights on. Door open.", "Surprised and hopeful, then slower."), ('12', "But that house was never on our street.", "Slow realization, cold dread."), ('14', "THAT is why they run!", "Shocked, urgent, loud."),
      ('16', "No house ever came back for anyone.", "Soft, amazed, moved."), ('17', "Mine did.", "Proud, calm, strong."), ('19', "Nobody laughs anymore.", "Quiet, satisfied, with a smile.")]
TAKES0 = [(k, 5, TEL2, emo, txt, 21, {}) for k, txt, emo in NL] + [(k, 6, TEL2, emo, txt, 22, {}) for k, txt, emo in NL]
# Mom, 22 Dec 12:23: "honestly it sound so robotic": three natural mothers to choose from, no effects on them
MA = "A real American mother in her late thirties at home with her kids. Natural everyday speaking voice, warm, slightly raspy, breathy, imperfect, genuine emotion, like a candid home video. Not an announcer, not an actress. "
MB = "A lively American mom, about forty, bright clear friendly voice with a natural smile in it, talks fast and lots of ups and downs, sounds completely human and spontaneous, like a mom in a family vlog. "
MC = "A tired but loving American mother in her mid forties, soft low husky voice, very natural and close, small breaths between words, real irritation and real love in it, like talking to her own child in the kitchen. "
TAKES0 = [(f'M{v}{i}', 1, who, how, txt, sd, {}) for v, who, sd in (('a', MA, 31), ('b', MB, 32), ('c', MC, 33)) for i, how, txt in (('2', "She scolds her late son, strict but relieved.", "It's eight oh four!"), ('1', "She shouts to her son, urgent, scared for him.", "Noob! Jump!"), ('4', "She has just seen the mess. Dangerously calm at first, then louder.", "Who broke... my vase?"), ('3', "She calls up the stairs, alarmed.", "What was that?!"))]
TAKES0 = [(f'Ma4', sd - 39, MA, how, txt, sd, {}) for sd, how, txt in ((41, "She has just seen the mess. Dangerously calm at first, then louder.", "Who broke my vase?"), (42, "She has just seen the mess. Very calm and slow, that is the scary part.", "Who... broke my vase?"), (43, "She has just seen the mess, strict and disappointed.", "Who broke my vase?"), (44, "She has just seen the mess. Quiet anger, slow, one word after the other.", "Who... broke... my vase?"))] + [('Ma3', sd - 39, MA, "She calls up the stairs, alarmed, loud.", "What was that?!", sd, {}) for sd in (41, 42)]
TAKES = [('N', 1, KID, TELL, STORY, 21, dict(max_new_tokens=700)), ('04', 1, KID, "He says good night to his house, soft, warm and loving, with a smile.", "Good night, house.", 5, {}), ('05', 1, ZIG, "He laughs and makes fun of another kid, loud, mocking, laughing while he talks.", "He talks to a HOUSE! Hahaha!", 3, {}),
 ('07', 1, KID, "He runs after his own house and screams as loud as he can, panicked, out of breath.", "WAIT! MOM!", 11, {}), ('08', 1, MOM, "She shouts from the door of a running house to her son far below, very loud, urgent.", "NOOB! JUMP!", 11, {}), ('09', 1, KID, "Suddenly calm, dry and deadpan, as if he just noticed a small problem.", "I have no hands.", 4, {}),
 ('15', 1, KID, "He is terrified and close to tears, he whispers with a trembling voice, eyes closed.", "Good night... house.", 7, {}), ('18', 1, MOM, "She scolds her son, loud, strict, both hands on her hips, but relieved.", "It's EIGHT OH FOUR!", 11, {}),
 ('20a', 1, BAK, "He says it loud, happy and proud together with a crowd.", "Good night, house!", 7, {}), ('20b', 1, GRA, "She says it lovingly.", "Good night, house!", 9, {}), ('20c', 1, ZIG, "He shouts it happily.", "Good night, house!", 6, {}), ('20d', 1, MOM, "She says it warm and loving.", "Good night, house!", 13, {}),
 ('N', 2, KID, TELL, STORY, 33, dict(max_new_tokens=700)), ('04', 2, KID, "He says good night to his house, soft, warm and loving, with a smile.", "Good night, house.", 12, {}), ('05', 2, ZIG, "He laughs and makes fun of another kid, loud, mocking, laughing while he talks.", "He talks to a HOUSE!", 8, {}), ('07', 2, KID, "He runs after his own house and screams as loud as he can, panicked, out of breath.", "WAIT! MOOOM!", 22, {}),
 ('08', 2, MOM, "She shouts from the door of a running house to her son far below, very loud, urgent.", "Noob! Jump!", 12, {}), ('09', 2, KID, "Suddenly calm, dry and deadpan, as if he just noticed a small problem.", "Oh. I have no hands.", 9, {}), ('15', 2, KID, "He is terrified and close to tears, he whispers with a trembling voice, eyes closed.", "Good night... house.", 15, {}), ('18', 2, MOM, "She scolds her son, loud, strict, both hands on her hips, but relieved.", "It's eight oh FOUR!", 12, {}),
 ]
TAKES = TAKES0 + TAKES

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
        t1 = time.time(); torch.manual_seed(seed); w, sr = m.generate_voice_design(text=txt, instruct=who + how, language="English", **dict(dict(max_new_tokens=110), **kw)); sf.write(f, np.asarray(w[0], dtype=np.float32), sr); print('made', lid, k, round(len(w[0]) / sr, 2), 's in', round(time.time() - t1), 's', flush=True)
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


if __name__ == '__main__' and sys.argv[1:2] == ['gen']: gen()
