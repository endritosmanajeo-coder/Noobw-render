# THE MONSTER'S MOM (p34) - the voices. Same engine as p26 (Qwen3-TTS VoiceDesign on CPU + whisper check), but acted:
#   python3 voices.py gen     makes every take in TAKES that does not exist yet -> v/take_LL_k.wav and measures it -> build/takes.json
#   python3 voices.py pick    processes the takes named in PICK -> v/final_01..07.wav (48 kHz) and build/voices.json
import sys, os, json, time, warnings
sys.dont_write_bytecode = True
warnings.filterwarnings('ignore')
import numpy as np, soundfile as sf, scipy.signal as ss
P = '/home/claude/p55'; V = P + '/v'; B = P + '/build'; SR = 48000

# ------------------------------------------------------------------------------------------------ who is speaking
KID = "An American boy of about twelve, bright clear young voice, very natural and expressive, like a kid who is a great storyteller. "
DAD = "A goofy, overconfident American dad in his mid forties, deep warm chest voice, a big cartoon sitcom father who thinks he is a superhero. "
MA = "A real American mother in her late thirties at home with her kids. Natural everyday speaking voice, warm, slightly raspy, breathy, imperfect, genuine emotion, like a candid home video. Not an announcer, not an actress. "
BM = "An enormous old monster mother, a very deep, loud, gravelly female voice from a gigantic throat, strict but motherly, a little theatrical, like a giantess in a cartoon movie. "
TEEN = "A big young monster with a very deep, rough, cracking teenage voice, whiny and embarrassed. "
GI = "A creature as big as a mountain, an extremely deep, slow, rumbling, booming male voice from a gigantic chest, but shy and ashamed like a little boy who got caught. "
GM = "An unbelievably huge giantess, a very deep, loud, booming, thundering female voice that fills the whole sky, a strict mother who is angry with her little son. "
TINY = "A tiny little American boy of about five years old, a very high, small, sweet child voice, natural, like a home video. "
BABY = "A happy little baby, about one year old, very high tiny voice. "
SOFT = "A big, gentle, lonely young monster with a very deep, soft, warm, slightly rough voice, shy, he speaks quietly and carefully. "
DARK = "A creepy ghost in the dark, whispering very quietly, breathy, slow, evil. "
LEFT = "An ancient creature made of old dry bones, an extremely deep, hollow, dry male whisper, very slow, very close to the microphone, cold, calm and patient, terrifying. "
RIGHT = "A thin, high, creaky whispering voice of a very old and evil little creature, breathy, sweet and cruel at the same time, very close to the microphone. "
TAKES = [('01', 1, LEFT, "Counting in the dark, very slowly, whispering, satisfied.", "Nine hundred... ninety-nine.", 601, {}), ('01', 2, LEFT, "Counts his treasure at night, whispers, long pause in the middle.", "Nine hundred... and ninety-nine.", 602, {}), ('01', 3, DARK, "Counting very slowly, deep, whispering.", "Nine hundred... ninety-nine.", 603, {}),
  ('02', 1, RIGHT, "Whispering slowly, suddenly cold and disappointed.", "One... is missing.", 604, {}), ('02', 2, RIGHT, "Whispers, creepy, long pauses between the words.", "One. Is. Missing.", 605, {}),
  ('03', 1, LEFT, "Whispering with hungry delight, very slowly, he has found what he was looking for.", "One... thousand.", 606, {}), ('03', 2, LEFT, "Greedy, slow, a whisper that gets deeper.", "One... thousand...", 607, {}),
  ('04', 1, KID, "Whispers very fast, terrified, praying with his eyes shut.", "Please don't be my foot. Please don't be my foot.", 608, {}), ('04', 2, KID, "Fast scared whisper, breathless.", "Please don't be my foot, please don't be my foot, please don't be my foot.", 609, {}),
  ('05', 1, KID, "Whispers flatly, hopeless, deadpan.", "It's my foot.", 610, {}), ('05', 2, KID, "Quiet, resigned, nearly crying.", "It is my foot.", 611, {}),
  ('06', 1, LEFT, "Slow, calm, terrifying, whispering right into your ear.", "You have two hundred and six.", 612, {}), ('06', 2, LEFT, "Slow and deep, counting, evil.", "You... have two hundred and six.", 613, {}),
  ('07', 1, RIGHT, "Sweet and evil, whispering, smiling.", "We only need one.", 614, {}), ('07', 2, RIGHT, "Very friendly and very evil, slow whisper.", "We only need... one.", 615, {}),
  ('08', 1, KID, "Tiny trembling voice, asking politely.", "Can it be a small one?", 616, {}), ('08', 2, KID, "Very small, scared, hopeful.", "Um... can it be a small one?", 617, {}),
  ('09', 1, LEFT, "Short, cold.", "No.", 618, {}), ('09', 2, RIGHT, "Short, cold.", "No.", 619, {}),
  ('10', 1, MA, "Angry, shouting through the house from another room, a tired mother in the middle of the night.", "What is that noise?!", 620, {}), ('10', 2, MA, "Yells from downstairs, very annoyed.", "WHAT is that NOISE?!", 621, {}),
  ('11', 1, RIGHT, "Panicked, squeaky, terrified of somebody's mother, quick.", "Hide!", 622, {}), ('11', 2, RIGHT, "In total panic, high and fast.", "Hide, hide, hide!", 623, {}),
  ('12', 1, MA, "Very strict, slow and disappointed, then suddenly loud and angry.", "How many times did I tell you? NO EATING IN BED!", 624, {}), ('12', 2, MA, "Tired and annoyed, then she explodes.", "How many times did I tell you... No eating in bed!", 625, {}), ('12', 3, MA, "Strict mother, slow, then shouting.", "How many times do I have to tell you? No eating in bed!", 626, {}),
  ('13', 1, LEFT, "Sad, defeated, quiet.", "Nine hundred... ninety-eight.", 627, {}), ('13', 2, LEFT, "Disappointed, tired, a deep sigh.", "Nine hundred... ninety-eight.", 628, {}),
  ('14', 1, KID, "Whispering, helpful, casual.", "Just ask her.", 629, {}), ('14', 2, KID, "Whispers, a little annoyed.", "You could just ask her.", 630, {}),
  ('15', 1, RIGHT, "Whispering, offended, scared, quick.", "YOU ask her!", 631, {}), ('15', 2, RIGHT, "Quick, scared, sassy whisper.", "You ask her.", 632, {}),
  ('16', 1, KID, "Quick, quiet, scared.", "No.", 633, {}), ('16', 2, KID, "Very quick.", "Nope.", 634, {}),
  ('17', 1, MA, "She finds something pretty, quietly delighted.", "Ooh. Pretty.", 635, {}), ('17', 2, MA, "Pleasantly surprised, soft.", "Oh... that's pretty.", 636, {}),
  ('18', 1, MA, "Suddenly very sweet and loving.", "Good night, sweetie!", 637, {}), ('18', 2, MA, "Warm, tender, singing a little.", "Good night!", 638, {})]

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
    from foley29 import room_ir; ir = room_ir(secs, 23, 6200, .009); n = len(x) + int(secs * 1.2 * SR); d = np.pad(x, (0, n - len(x))); w = np.stack([ss.oaconvolve(d, ir[:, c])[:n] for c in range(2)], 1); y = np.stack([d, d], 1) + w * wet
    if slap: k = int(.105 * SR); e = ss.sosfilt(ss.butter(1, (300 / (SR / 2), 3800 / (SR / 2)), 'bandpass', output='sos'), d) * slap; y[k:, 0] += e[:-k] * .8; y[int(k * 1.27):, 1] += e[:-int(k * 1.27)]
    return y


if __name__ == '__main__' and sys.argv[1:2] == ['gen']: gen()
