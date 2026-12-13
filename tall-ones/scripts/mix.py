# Part 2 mix: voice on top, SFX on story beats, a music bed ducked under the voice. -> build/mix_<tag>.wav
import json, sys, numpy as np, soundfile as sf, subprocess, re
SR = 44100; A = '/home/claude/ep22/audio/'
d = json.load(open('/home/claude/p5/build/timing.json')); import re as _re; R = json.loads(_re.search(r'SHOT_REAL: Record<string, number> = (\{.*?\});', open('/home/claude/ext/kit/animated-shorts-kit/code/src/videos/17_tallones/timeline.ts').read()).group(1)); W = json.load(open('/home/claude/p5/build/words_final.json'))
voice, _ = sf.read('/home/claude/p5/build/voice.wav'); N = len(voice)
def load(p, gain=1.0):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64) * gain
def word(shot, w):
    st = R[shot]; return next(x[1] for x in W if x[1] >= st - 0.05 and re.sub(r'\W', '', x[0]).lower() == w)
sfx = np.zeros(N)
def put(name, t, g=0.6):
    a = load(A + name + '.wav', g); i = int(t * SR); a = a[:max(0, N - i)]; sfx[i:i + len(a)] += a
# a sound on (almost) every cut + the story hits
for k in ['hook_b','normal','weather','biscuit','rules','shoes','moved','missing','lily','guard','gone','hill','reveal','ran']: put('swoop', R[k], 0.22)
put('drone', 0.0, 0.35); put('thud', 0.6, 0.45); put('thud', 1.9, 0.4); put('rumble', 0.6, 0.3)
put('ding', R['tall6'] + 0.2, 0.4); put('hoot', R['biscuit'] + 0.2, 0.0)
for i in range(4): put('bonk', R['biscuit'] + 0.3 + i * 0.45, 0.25)
put('sting67', R['mayor1'] + 0.1, 0.35); put('click', R['curt'] + 0.4, 0.5); put('heartbeat', R['count'], 0.4); put('tick', R['count'] + 0.3, 0.35)
put('riser', R['wave'], 0.3); put('sting', R['wave_b'] + 0.2, 0.5); put('pop', R['blazewave'] + 0.2, 0.4)
put('boing', R['moved2'] + 0.2, 0.4); put('fail', R['bathroom_b'] + 0.1, 0.35); put('sting67', R['mayor2'], 0.4)
put('drone', R['missing'], 0.3); put('bell', R['dash'] + 0.1, 0.25); put('heartbeat', R['bag'], 0.35)
put('scratch', R['hold'] + 0.1, 0.3); put('static', R['looking'], 0.25); put('sting', R['looking_b'] + 0.3, 0.5)
put('horn', R['bus'] + 0.2, 0.45); put('thud', R['foot'] + 0.3, 0.5); put('whoosh', R['stomp'], 0.6); put('boom', R['stomp'] + 0.35, 0.75); put('crash', R['stomp'] + 0.38, 0.55); put('rumble', R['stomp'] + 0.4, 0.5)
put('crickets', R['gone'], 0.25); put('drone', R['grandpa'], 0.35)
put('steps', R['hill'], 0.35); put('riser', R['ended'], 0.35); put('sting', R['edge'] + 0.1, 0.55); put('slowmo', R['reveal'], 0.4); put('boom', R['nottown'] + 0.1, 0.4)
put('steps', R['ran'], 0.45); put('heartbeat', R['shoesin'], 0.5)
put('rumble', R['lift'], 0.5); put('thud', R['lift'] + 0.9, 0.7); put('crack', R['lift'] + 1.0, 0.55); put('crash', R['shoesin_b'], 0.4); put('whoosh2', R['final'], 0.4); put('choir', R['final'] + 0.4, 0.3); put('drone', R['picked2'], 0.4)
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
sf.write(f'/home/claude/p5/build/mix_{tag}.wav', mix / max(1, np.abs(mix).max() / 0.95), SR)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'/home/claude/p5/build/mix_{tag}.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), f'/home/claude/p5/build/final_{tag}.m4a'])
print('ok', tag)
