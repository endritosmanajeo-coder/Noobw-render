# Part 2 mix: voice on top, SFX on story beats, a music bed ducked under the voice. -> build/mix_<tag>.wav
import json, sys, numpy as np, soundfile as sf, subprocess, re
SR = 44100; A = '/home/claude/ep22/audio/'
d = json.load(open('/home/claude/p4/build/timing.json')); import re as _re; R = json.loads(_re.search(r'SHOT_REAL: Record<string, number> = (\{.*?\});', open('/home/claude/ext/kit/animated-shorts-kit/code/src/videos/15_shadow_p4/timeline.ts').read()).group(1)); W = json.load(open('/home/claude/p4/build/words_final.json'))
voice, _ = sf.read('/home/claude/p4/build/voice.wav'); N = len(voice)
def load(p, gain=1.0):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64) * gain
def word(shot, w):
    st = R[shot]; return next(x[1] for x in W if x[1] >= st - 0.05 and re.sub(r'\W', '', x[0]).lower() == w)
sfx = np.zeros(N)
def put(name, t, g=0.6):
    a = load(A + name + '.wav', g); i = int(t * SR); a = a[:max(0, N - i)]; sfx[i:i + len(a)] += a
put('drone', 0.0, 0.45); put('sting', 0.9, 0.45); put('swoop', R['walk'], 0.35); put('steps', R['walk'] + 0.4, 0.3)
put('bonk', R['step'] + 0.5, 0.4); put('boing', R['brows'] + 1.2, 0.35); put('cheer', R['party'] + 0.2, 0.25); put('pop', R['party'] + 1.5, 0.3)
put('riser', R['hanging'], 0.35); put('bell', R['hang2'], 0.35); put('rumble', R['beast'], 0.5); put('roar', R['beast'] + 0.2, 0.35)
put('drone', R['keeps'], 0.4); put('heartbeat', R['backwards'], 0.4); put('whoosh', R['stairs'] + 0.2, 0.5); put('whoosh2', R['stairs'] + 1.6, 0.4)
put('swoop', R['rope'], 0.35); put('bell', R['pull'] + 0.25, 0.8); put('boom', R['pull'] + 0.25, 0.5)
put('scratch', R['back'], 0.55); put('slowmo', R['back'] + 0.2, 0.4); put('bell', R['noon'], 0.5); put('shine', R['noon'] + 1.5, 0.35)
put('win', R['gotback'], 0.3); put('sting', R['except'] + 0.2, 0.55); put('bell', R['bell'] + 0.4, 0.55); put('bell', R['bell'] + 2.0, 0.45); put('drone', R['bell'], 0.4)
tag = sys.argv[1]
if tag == 'NO_MUSIC': bed = np.zeros(N)
else:
    src = sys.argv[2]; b = load(src)
    while len(b) < N: b = np.concatenate([b, b])
    bed = b[:N] * (0.30 if tag == 'SAFE_MUSIC' else 0.32)
    # duck under the voice
    env = np.abs(voice); k = int(0.25 * SR); env = np.convolve(env, np.ones(k) / k, 'same'); duck = 1 - 0.55 * np.clip(env / (env.max() * 0.25), 0, 1)
    bed *= duck
    fade = int(1.5 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
mix = voice * 1.0 + sfx * 0.8 + bed
sf.write(f'/home/claude/p4/build/mix_{tag}.wav', mix / max(1, np.abs(mix).max() / 0.95), SR)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'/home/claude/p4/build/mix_{tag}.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), f'/home/claude/p4/build/final_{tag}.m4a'])
print('ok', tag)
