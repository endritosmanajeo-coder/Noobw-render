# Part 2 mix: voice on top, SFX on story beats, a music bed ducked under the voice. -> build/mix_<tag>.wav
import json, sys, numpy as np, soundfile as sf, subprocess, re
SR = 44100; A = '/home/claude/ep22/audio/'
d = json.load(open('/home/claude/p6/build/timing.json')); import re as _re; R = json.loads(_re.search(r'SHOT_REAL: Record<string, number> = (\{.*?\});', open('/home/claude/ext/kit/animated-shorts-kit/code/src/videos/18_toybox/timeline.ts').read()).group(1)); W = json.load(open('/home/claude/p6/build/words_final.json'))
voice, _ = sf.read('/home/claude/p6/build/voice.wav'); N = len(voice)
def load(p, gain=1.0):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64) * gain
def word(shot, w):
    st = R[shot]; return next(x[1] for x in W if x[1] >= st - 0.05 and re.sub(r'\W', '', x[0]).lower() == w)
sfx = np.zeros(N)
def put(name, t, g=0.6):
    a = load(A + name + '.wav', g); i = int(t * SR); a = a[:max(0, N - i)]; sfx[i:i + len(a)] += a
# a sound on (almost) every cut + the story hits
for k in ['box1','dash','everykid','tank','rule2','door','ran','floor','made']: put('swoop', R[k], 0.22)
put('drone', 0.0, 0.4); put('rumble', 0.2, 0.35); put('heartbeat', R['hook_b'], 0.4); put('sting', R['hook_b'] + 0.3, 0.45)
put('pop', R['bro'] + 0.1, 0.3); put('sting67', R['bro_b'] + 0.1, 0.35); put('drone', R['everykid'], 0.3)
put('whoosh', R['plays'], 0.45); put('thud', R['plays'] + 1.4, 0.55); put('freeze', R['rule1'] + 0.2, 0.35); put('heartbeat', R['rule1_b'], 0.35)
put('rev', R['tank'], 0.45); put('engine', R['race'], 0.4); put('skid', R['fine'] + 0.3, 0.45); put('crash', R['fine_b'] + 0.2, 0.35); put('boing', R['fine_b'] + 0.6, 0.3)
put('sting', R['rule2_b'] + 0.2, 0.45); put('whoosh', R['show'] + 0.8, 0.5); put('thud', R['show'] + 0.9, 0.5); put('slowmo', R['showtell'], 0.35)
put('shine', R['glitter'], 0.5); put('star', R['glitter'] + 0.4, 0.35); put('fail', R['glitter'] + 1.0, 0.3)
put('steps', R['door'], 0.3); put('drone', R['door_b'], 0.35); put('riser', R['doorfound'] - 0.4, 0.35); put('sting', R['doorfound'] + 0.2, 0.5)
put('scratch', R['note'] + 0.2, 0.25); put('choir', R['grandpa'], 0.25); put('boom', R['toytoo'] + 0.05, 0.45)
put('steps', R['ran'], 0.5); put('steps', R['floor'], 0.45); put('heartbeat', R['eyes'], 0.5); put('screech', R['eyes'] + 0.7, 0.3); put('drone', R['cat'], 0.45); put('roar', R['cat'] + 0.3, 0.25)
put('whoosh2', R['run'] + 0.4, 0.45); put('steps', R['run_b'], 0.5); put('click', R['made'] + 0.6, 0.45); put('riser', R['bigger'] - 0.6, 0.35); put('boom', R['bigger_b'], 0.5); put('choir', R['bigger_b'] + 0.3, 0.35)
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
sf.write(f'/home/claude/p6/build/mix_{tag}.wav', mix / max(1, np.abs(mix).max() / 0.95), SR)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'/home/claude/p6/build/mix_{tag}.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), f'/home/claude/p6/build/final_{tag}.m4a'])
print('ok', tag)
