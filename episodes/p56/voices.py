# THE MONSTER'S MOM (p34) - the voices. Same engine as p26 (Qwen3-TTS VoiceDesign on CPU + whisper check), but acted:
#   python3 voices.py gen     makes every take in TAKES that does not exist yet -> v/take_LL_k.wav and measures it -> build/takes.json
#   python3 voices.py pick    processes the takes named in PICK -> v/final_01..07.wav (48 kHz) and build/voices.json
import sys, os, json, time, warnings
sys.dont_write_bytecode = True
warnings.filterwarnings('ignore')
import numpy as np, soundfile as sf, scipy.signal as ss
P = '/home/claude/p56'; V = P + '/v'; B = P + '/build'; SR = 48000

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
FLESH = "A gigantic, heavy, wet creature that pretends to be a loving mother. An extremely deep, slow, thick, breathy female voice with sticky mouth sounds, sweet and horrifying at the same time, very close to the microphone. "
FALSE = "An American mother in her late thirties talking to her little child at night, soft, warm, slightly raspy natural voice, but a little too sweet and a little too calm, as if something is wrong with her. "
TAKES = [('01', 1, FALSE, 'Quiet, sweet, urgent, talking to her child in the dark from the bedroom door.', 'Sweetie? Get away from the window.', 700, {}),
  ('01', 2, MA, 'Soft and worried, half whispering at night.', 'Sweetie... get away from the window.', 701, {}),
  ('01', 3, FALSE, 'Slow, smiling, gentle, creepy.', 'Sweetie. Get away from the window.', 702, {}),
  ('02', 1, FALSE, 'Quiet, sweet, urgent, talking to her child in the dark.', 'Sweetie? Get away from the door.', 703, {}),
  ('02', 2, MA, 'Soft and worried, half whispering at night.', 'Sweetie... get away from the door.', 704, {}),
  ('02', 3, FALSE, 'Slow, smiling, gentle, creepy.', 'Sweetie. Get away from the door.', 705, {}),
  ('03', 1, KID, 'Whispers slowly, frozen with fear, voice shaking.', 'Two... moms?', 706, {}),
  ('03', 2, KID, 'Barely breathing, terrified whisper.', 'Two moms?', 707, {}),
  ('04', 1, KID, 'Whispering, trembling, trying to be brave, he is testing them.', "What do you call me when I'm sick?", 708, {}),
  ('04', 2, KID, 'Scared but clever, quiet shaking voice.', "What do you call me... when I'm sick?", 709, {}),
  ('05', 1, FALSE, 'Very tender, slow, smiling, loving.', 'My little potato.', 710, {}),
  ('05', 2, MA, 'Tender and loving, quiet.', 'My little potato.', 711, {}),
  ('06', 1, KID, 'Slow horror, he understands something terrible, whispering, voice breaking.', 'Wait. My room is on the second floor.', 712, {}),
  ('06', 2, KID, 'Whispers to himself, more and more scared.', 'Wait... my room is on the second floor.', 713, {}),
  ('07', 1, KID, 'Screams for help while running, terrified, crying.', 'Mom! Mom!', 714, {}),
  ('07', 2, KID, 'Loud scared scream.', 'MOM!', 715, {}),
  ('08', 1, FALSE, 'Warm, loving, relieved, opening her arms, a little too sweet.', 'Come here, my little potato.', 716, {}),
  ('08', 2, MA, 'Warm and comforting.', 'Come here, my little potato.', 717, {}),
  ('09', 1, KID, 'Very quiet trembling whisper, nearly crying, he sees something impossible.', 'Mom? Where are your feet?', 718, {}),
  ('09', 2, KID, 'Tiny shaking voice, slow, horrified.', 'Mom... where are your feet?', 719, {}),
  ('10', 1, FLESH, 'Very slow, playful, tender, terrifying, long pause in the middle.', 'Which one... do you like?', 720, {}),
  ('10', 2, FLESH, 'Whispering lovingly, slow, wet, hungry for love.', 'Which one do you like?', 721, {}),
  ('10', 3, DARK, 'A giant mother, extremely deep, slow, sweet.', 'Which one... do you like?', 722, {}),
  ('11', 1, KID, 'Tiny trembling voice, stuttering, terrified.', 'N... none of them?', 723, {}),
  ('11', 2, KID, 'Whispers, scared to say it.', 'None of them?', 724, {}),
  ('12', 1, FLESH, 'Very slow, calm, disappointed, threatening, sweet.', 'I can do better.', 725, {}),
  ('12', 2, FLESH, 'Whispering, slow, promising, evil.', 'I can do better.', 726, {}),
  ('12', 3, DARK, 'Extremely deep and slow.', 'I can do better.', 727, {}),
  ('13', 1, MA, 'Panicked loud whisper, terrified, calling her child to a hiding place.', 'Psst! Sweetie! In here! Quick!', 728, {}),
  ('13', 2, MA, 'Urgent scared whisper, very human.', 'Sweetie! In here! Quick!', 729, {}),
  ('14', 1, MA, 'Soothing whisper, holding her child, out of breath.', "Shhh... it's gone.", 730, {}),
  ('14', 2, MA, 'Very soft whisper, calming.', "It's okay. It's gone.", 731, {}),
  ('15', 1, KID, 'Relieved, exhausted, quiet, warm, almost falling asleep.', "You're so warm.", 732, {}),
  ('15', 2, KID, 'Soft whisper, safe at last.', "Mom... you're so warm.", 733, {}),
  ('16', 1, MA, 'Just woke up, sleepy, calling from another room, a little worried.', 'Sweetie? Where are you?', 734, {}),
  ('16', 2, MA, 'Tired mother walking through the house at night, looking for her child.', 'Sweetie? Where are you?', 735, {})]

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
