# Part 2 mix: voice on top, SFX on story beats, a music bed ducked under the voice. -> build/mix_<tag>.wav
import json, sys, numpy as np, soundfile as sf, subprocess, re
SR = 44100; A = '/home/claude/ep22/audio/'
d = json.load(open('/home/claude/p3/build/timing.json')); R = d['shots']; W = json.load(open('/home/claude/p3/build/words_final.json'))
voice, _ = sf.read('/home/claude/p3/build/voice.wav'); N = len(voice)
def load(p, gain=1.0):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64) * gain
def word(shot, w):
    st = R[shot]; return next(x[1] for x in W if x[1] >= st - 0.05 and re.sub(r'\W', '', x[0]).lower() == w)
sfx = np.zeros(N)
def put(name, t, g=0.6):
    a = load(A + name + '.wav', g); i = int(t * SR); a = a[:max(0, N - i)]; sfx[i:i + len(a)] += a
put('bell', 0.05, 0.7); put('bell', 1.0, 0.45); put('drone', 0.2, 0.3); put('whoosh', 2.06, 0.5); put('swoop', 2.6, 0.35)
put('sting', R['except'] + 0.9, 0.5); put('whoosh2', R['eyebrows'] + 0.6, 0.4); put('boing', R['eyebrows'] + 2.6, 0.45)
put('steps', R['accuse'], 0.35); put('bonk', R['roast'] + 2.4, 0.35); put('scratch', R['deal'] - 0.1, 0.4)
put('slowmo', R['deal'] + 1.9, 0.35); put('tick', R['deal'] + 0.3, 0.25); put('thud', R['strongest'] + 0.5, 0.5)
put('drone', R['price'], 0.4); put('bell', R['price'] + 1.2, 0.5); put('heartbeat', R['hid'], 0.35); put('sting', R['hid'] + 2.2, 0.45)
put('freeze', R['small'] + 0.3, 0.3); put('spin', R['spin'], 0.55); put('tick', R['spin'] + 0.2, 0.35); put('rumble', R['spin'] + 1.2, 0.5)
put('roar', R['pulling'] + 0.3, 0.5); put('whoosh', R['pulling'] + 1.5, 0.45); put('rumble', R['pulling'], 0.4)
put('screech', R['nothim'], 0.35); put('bell', R['stopped'] + 0.2, 0.75); put('boom', R['stopped'] + 0.2, 0.5)
put('riser', R['feet'], 0.35); put('static', R['feet'] + 0.8, 0.25); put('heartbeat', R['takeme'], 0.4)
put('boom', R['welcome'], 0.6); put('choir', R['welcome'] + 0.3, 0.35); put('drone', R['welcome'], 0.45)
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
sf.write(f'/home/claude/p3/build/mix_{tag}.wav', mix / max(1, np.abs(mix).max() / 0.95), SR)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'/home/claude/p3/build/mix_{tag}.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), f'/home/claude/p3/build/final_{tag}.m4a'])
print('ok', tag)
