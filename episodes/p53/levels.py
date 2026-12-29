import soundfile as sf, numpy as np, json
P = '/home/claude/p53/build/'; x, sr = sf.read(P + 'mix.wav'); m = x.mean(1); t = json.load(open(P + 'timeline.json')); v, mu, fx = [sf.read(P + f + '.wav')[0].mean(1) for f in 'vmx']; db = lambda q: 20 * np.log10(np.sqrt((q ** 2).mean()) + 1e-9)
print(' | '.join(f"{k} {db(m[int(a*sr):int((a+t['dur'][k])*sr)]):.0f} v{db(v[int(a*sr):int((a+t['dur'][k])*sr)]):.0f} m{db(mu[int(a*sr):int((a+t['dur'][k])*sr)]):.0f} f{db(fx[int(a*sr):int((a+t['dur'][k])*sr)]):.0f}" for k, a in t['cuts'].items()))
