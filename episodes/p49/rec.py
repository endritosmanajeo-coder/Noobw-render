# writes down the camera shake and the lens of every picture (for a calmer camera afterwards)
import sys, json; sys.argv = ['shots.py', 'none']; src = open('/home/claude/p49/shots.py').read(); exec(compile(src, 'shots', 'exec')); R = {}
def shoot(p, look, lens, sh=0.0, roll=0.0, T=0.0, f=None, on=None): R[N_] = (round(sh, 5), round(lens, 3)); cam_set(cam, Vector(p), Vector(look), lens, roll=roll, shake=0, t=T, fstop=None, focus=None)
globals()['shoot'] = shoot
K_ = list(CUT); F_ = [globals()[k] for k in K_]
for N_ in range(396, 527): T = N_ / 24; i = max(j for j in range(len(K_)) if CUT[K_[j]] <= T + 1e-6); park(); F_[i](T, T - CUT[K_[i]], TL['dur'][K_[i]])
from studio import wob
json.dump({str(k): v + tuple(round(wob(k / 24, a, b), 5) for a, b in ((3.0, .3), (3.3, 2.0), (2.7, 4.0))) for k, v in R.items()}, open('/home/claude/p49/build/shake.json', 'w')); print('noted', len(R))
