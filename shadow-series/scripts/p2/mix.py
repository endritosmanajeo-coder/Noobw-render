# Part 2 mix: voice on top, SFX on story beats, a music bed ducked under the voice. -> build/mix_<tag>.wav
import json, sys, numpy as np, soundfile as sf, subprocess, re
SR = 44100; A = '/home/claude/ep22/audio/'
d = json.load(open('/home/claude/p2/build/timing.json')); R = d['shots']; W = json.load(open('/home/claude/p2/build/words_final.json'))
voice, _ = sf.read('/home/claude/p2/build/voice.wav'); N = len(voice)
def load(p, gain=1.0):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64) * gain
def word(shot, w):
    st = R[shot]; return next(x[1] for x in W if x[1] >= st - 0.05 and re.sub(r'\W', '', x[0]).lower() == w)
sfx = np.zeros(N)
def put(name, t, g=0.6):
    a = load(A + name + '.wav', g); i = int(t * SR); a = a[:max(0, N - i)]; sfx[i:i + len(a)] += a
put('rumble', 0.0, 0.5); put('sting', word('hook', 'me'), 0.55)
put('swoop', R['town'] + 0.1, 0.35); put('fire', R['powers'] + 0.4, 0.35)
put('whoosh', R['car'] + 1.0, 0.5); put('crash', R['car'] + 2.0, 0.45)
put('swoop', R['mine'] + 0.05, 0.3); put('drone', R['showed'], 0.45); put('roar', R['showed'] + 0.8, 0.35)
put('steps', R['attacked'], 0.4)
for i in range(6): put('fire', R['fire'] + 0.15 + i * 0.32, 0.25); put('crackle', R['fire'] + 0.7 + i * 0.32, 0.2)
put('steps', R['push'], 0.35); put('thud', R['push'] + 0.6, 0.7); put('boom', R['push'] + 0.6, 0.35); put('whoosh', R['push'] + 1.15, 0.5); put('skid', R['push'] + 1.4, 0.5)
put('riser', R['eyesopen'], 0.3); put('sting', R['eyesopen'] + 0.7, 0.5); put('steps', R['eyesopen'] + 1.3, 0.35)
put('fireout', R['candle'] + 1.6, 0.5); put('crickets', R['nosleep'], 0.25)
put('heartbeat', R['blood'], 0.45); put('rumble', R['blood'] + 0.2, 0.35); put('rumble', R['locked'], 0.35)
put('steps', R['grandpa'], 0.3); put('drone', R['noshadow'], 0.35); put('sting', word('noshadow', 'shadow'), 0.6)
put('riser', R['his'], 0.35); put('boom', word('his', 'his'), 0.7)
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
sf.write(f'/home/claude/p2/build/mix_{tag}.wav', mix / max(1, np.abs(mix).max() / 0.95), SR)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'/home/claude/p2/build/mix_{tag}.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), f'/home/claude/p2/build/final_{tag}.m4a'])
print('ok', tag)
