
import sys; sys.argv = ['shots.py', 'none']; exec(open('/home/claude/p53/shots.py').read()); bad = []
fb = json.load(open(P + '/build/cuts.json')); names = fb['names']; F_ = fb['fb']
for nm in ('s2', 's6', 's8b', 's8c', 's11', 's12', 's14'):
    i = names.index(nm); n = 0
    for f in range(F_[i], F_[i + 1]):
        LAST[0] = i if f > F_[i] else -1; SC.frame_current = f if False else SC.frame_current; apply(f); q = False
        for M in (K, G):
            if M.r.location.y < -8000: continue
            op = M.v['op']
            if op < .05: continue
            g_ = [clamp((M.U[int(np.argmin(np.abs(M.a_in - a_ * (.55 + .45 * M.v['wd']))))][2] - M.Lw[int(np.argmin(np.abs(M.a_in - a_ * (.55 + .45 * M.v['wd']))))][2]) * .88 / h_) for o, a_, kind_, dy, h_ in M.teeth if kind_ == 0]
            if min(g_) < .93: q = True
        if q: bad.append(f); n += 1
    print('SHOT', nm, n, 'of', F_[i + 1] - F_[i], flush=True)
print('BAD', len(bad), ','.join(map(str, bad)))
