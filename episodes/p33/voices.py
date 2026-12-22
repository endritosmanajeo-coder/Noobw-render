# SANTA PICKED THE WRONG HOUSE (p33) - the voices. Same engine as p26 (Qwen3-TTS VoiceDesign on CPU + whisper check), but acted:
#   python3 voices.py gen     makes every take in TAKES that does not exist yet -> v/take_LL_k.wav and measures it -> build/takes.json
#   python3 voices.py pick    processes the takes named in PICK -> v/final_01..07.wav (48 kHz) and build/voices.json
import sys, os, json, time, warnings
sys.dont_write_bytecode = True
warnings.filterwarnings('ignore')
import numpy as np, soundfile as sf, scipy.signal as ss
P = '/home/claude/p33'; V = P + '/v'; B = P + '/build'; SR = 48000

# ------------------------------------------------------------------------------------------------ who is speaking
KID = "An American boy of about twelve, bright clear young voice, very natural and expressive, like a kid who is a great storyteller. "
SAN = "A real jolly old man of about seventy, very deep warm chesty voice with a natural belly laugh, a real grandfather, completely human, a little raspy, not an announcer. "
BIG = "A gigantic sleepy creature, enormous deep slow voice from a huge body, breathy. "
TAKES = [('01', 1, SAN, "He laughs loudly and happily from the belly.", "Ho, ho, ho!", 11, {}), ('02', 1, SAN, "He is stuck and slowly understands that something is wrong, suspicious, quiet, a long pause after the first word.", "This... is not a chimney.", 12, {}),
 ('03', 1, SAN, "He screams in panic while he falls down a long slide, very loud, wild.", "Waaaaaaaah! Aaaaaaaah!", 13, {}), ('04', 1, KID, "He screams a warning across the street, shocked, very loud, panicked.", "That's its NOSE!", 14, {}),
 ('05', 1, SAN, "He flies through the sky, half laughing and half screaming, the last word very long.", "Ho, ho, hooooooooo!", 15, {}), ('06', 1, SAN, "Completely deadpan, exhausted, flat and slow, he is done with everything.", "Merry... Christmas.", 16, {}), ('07', 1, SAN, "Suddenly jolly and cheerful again, loud.", "Next house!", 17, {}),
 ('08', 1, BIG, "It breathes in louder and louder because it has to sneeze, then a huge sneeze.", "Ah... aah... aaaah... CHOOOO!", 18, {}),
 ('01', 2, SAN, "He laughs loudly and happily from the belly, warm and slow.", "Ho! Ho! Ho!", 21, {}), ('02', 2, SAN, "He is stuck, confused and worried, he speaks slowly and quietly.", "This... is not... a chimney.", 22, {}), ('03', 2, SAN, "He screams in terror, very loud, one long scream.", "Aaaaaaaaaaah!", 23, {}),
 ('04', 2, KID, "He shouts as loud as he can, shocked and scared for somebody.", "That's its nose!", 24, {}), ('05', 2, SAN, "He shouts it from far away while flying, happy and scared at the same time.", "Ho ho hooooooo!", 25, {}), ('06', 2, SAN, "Dry, tired, emotionless, a long pause between the two words.", "Merry... Christmas.", 26, {}), ('07', 2, SAN, "Cheerful, loud, as if nothing had happened.", "Next house!", 27, {})]

# second round, 22 Dec 15:30: Mom + monster is what people watch, so Mom comes in with a giant tissue
MA = "A real American mother in her late thirties at home with her kids. Natural everyday speaking voice, warm, slightly raspy, breathy, imperfect, genuine emotion, like a candid home video. Not an announcer, not an actress. "
HOU = "A gigantic gentle monster with an enormous, very deep, slow, rumbling voice, shy like a small child. "
TAKES2 = [('09', 1, MA, "Calm and dry, firm, like to a small child with a runny nose.", "Blow.", 41, {}), ('09', 2, MA, "She holds a tissue to a child's nose, patient, strict.", "Now... blow.", 42, {}), ('09', 3, MA, "Strict but loving, short, she has done this a thousand times.", "Blow!", 43, {}),
 ('10', 1, MA, "She waits for good manners, a little sing-song, eyebrows up.", "What do we say?", 44, {}), ('10', 2, MA, "Patient mother tone, teaching manners to a small child.", "And what do we say?", 45, {}),
 ('11', 1, HOU, "Ashamed and very shy, quiet, a long pause before the last word.", "Thank you... Mom.", 46, {}), ('11', 2, HOU, "Embarrassed like a little boy, soft, slow.", "Thank you... Mom.", 47, {}), ('11', 3, HOU, "Happy and shy, very slow and deep.", "Thank you, Mom.", 48, {}),
 ('12', 1, KID, "He cannot believe what he just heard, shocked, his voice jumps up.", "MOM?!", 49, {}), ('12', 2, KID, "Totally stunned, high and loud.", "Mom?!", 50, {}), ('13', 1, MA, "Dry and calm, as if a sneeze that blew the whole street away were nothing.", "Bless you.", 51, {}), ('13', 2, MA, "Friendly, automatic, not impressed at all.", "Bless you.", 52, {})]
if 'two' in sys.argv: TAKES = TAKES2
HO2 = "A very old giant with an extremely deep, slow, rumbling bass voice, the lowest voice in the world, gentle and shy. "
TAKES3 = [('01', q - 58, SAN, "He laughs his famous Christmas laugh, loud, warm and happy, then greets everyone.", "Ho ho ho! Merry Christmas!", q, {}) for q in (61, 62, 63)] + [('11', q - 60, HO2, "Shy like a little boy, slow, a pause before the last word.", "Thank you... Mom.", q, {}) for q in (64, 65, 66)]
if 'three' in sys.argv: TAKES = TAKES3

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
