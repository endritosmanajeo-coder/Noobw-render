# thor.py - Thor after the free comic from 1940: white hair, big moustache, iron gloves, a stone hammer. Our own modern version.
from heroes import *
class Thor:
    def __init__(s):
        B = s.B = muscles(Body(**{**HERO, 'eyebrows_left_down': .8, 'eyebrows_right_down': .8, 'eyebrows_trans_forward': .8, 'cheek_bones': .6, 'nose_hump': .4})); V = B.rest; z = V[:, 2]; C = np.tile(rgb('#e2a27e'), (len(V), 1))
        gl = np.maximum(B.w('lowerarm', 'wrist', 'finger', 'metacarpal')[:], 0); el = {q: B.R.h[B.R.i['lowerarm01.' + q]] for q in 'LR'}; wr = {q: B.R.h[B.R.i['wrist.' + q]] for q in 'LR'}; g = np.zeros(len(V))
        for q in 'LR': e = nrm(wr[q] - el[q]); s_ = (V - el[q]) @ e / np.linalg.norm(wr[q] - el[q]); side = (V[:, 0] > 0) == (q == 'L'); g = np.maximum(g, hard(s_, .30, .02) * side * (gl > .4))
        N = normals(V, B.F); V2 = V + N * (np.clip(g, 0, 1) * .10)[:, None]; B.V0[B.u] = V2; B.M.v = B.V0; B.rest = V2
        zh = B.R.h[B.R.i['upperleg01.L']][2]; kn = B.R.h[B.R.i['lowerleg01.L']][2]; ankle = B.R.h[B.R.i['foot.L']][2]; armw = B.w('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'); no = np.where(armw > .3, -1.0, 1.0); fg = np.full(len(V), -1.0)
        for q in 'LR': e = nrm(wr[q] - el[q]); L_ = np.linalg.norm(wr[q] - el[q]); sd = (V[:, 0] > 0) == (q == 'L'); fg = np.where(sd & (gl > .3), ((V - el[q]) @ e / L_ - .30) * 3, fg)
        F_ = [(np.minimum(np.minimum(zh + 1.15 - z, z - (zh - 1.15)), no), '#5a1518'), (np.minimum(kn - .75 - z, no), '#4a2f22'), (np.minimum(np.minimum(kn - .75 - z, z - (kn - 1.15)), no), '#e7dcc6'), (fg, '#8d94a6')]
        for i_ in range(4): F_.append((np.minimum(.055 - np.abs(z - (kn - 1.6 - i_ * .55)), no), '#d3a24a'))
        s.o = regions(B.obj('thor', C), '#e2a27e', F_)
        ey = Bag()
        for e in B.eye: f = B.M.f[np.isin(B.M.f, e).all(1)]; u, F = HU.compact(B.V0, f); s.__dict__.setdefault('eu', []).append(u); ey.add((B.V0[u], F), '#d9f4ff', 3.2)
        s.eyes = ey.obj('eyes'); s.eu = np.concatenate(s.eu)
        # leather straps with studs, hanging from the belt; they follow the legs through the skirt shape of the free body
        f = B.M.faces('helper-skirt'); s.ku, _ = HU.compact(B.V0, f); K = B.V0[s.ku]; top = K[K[:, 2] > zh + .9]; cx, cy = K[np.abs(K[:, 2] - zh) < .8][:, :2].mean(0); s.sb = Bag(); s.sP = []; n = 17; rs = np.random.RandomState(3); Kc = K - (cx, cy, 0); th = np.arctan2(Kc[:, 1], Kc[:, 0])
        for i in range(n):
            a = -math.pi / 2 + (i + .5) * 2 * math.pi / n; zz = np.linspace(zh + 1.0, zh - 1.75 - .35 * (i % 2), 7); R_ = []
            for z_ in zz: d_ = np.abs((th - a + math.pi) % (2 * math.pi) - math.pi) + np.abs(K[:, 2] - z_) * .8; j = np.argsort(d_)[:6]; R_.append(np.hypot(Kc[j, 0], Kc[j, 1]).mean() + .12)
            u_, v_ = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0)); hw = .33; P = []
            for q, z_ in enumerate(zz):
                c_ = np.array((cx, cy, 0)) + u_ * R_[q] + np.array((0, 0, z_)); wd = hw * (1.0 if q < 6 else .55); P += [c_ - v_ * wd + u_ * .05, c_ + v_ * wd + u_ * .05, c_ + v_ * wd - u_ * .05, c_ - v_ * wd - u_ * .05]
            F__ = [(4 * q + a_, 4 * q + (a_ + 1) % 4, 4 * q + 4 + (a_ + 1) % 4, 4 * q + 4 + a_) for q in range(6) for a_ in range(4)] + [(24, 25, 26, 27)]; s.sb.add((np.array(P), np.array(F__)), '#a3342b' if i % 2 else '#7f2320')
            for q in (2, 4, 5): c_ = np.array((cx, cy, 0)) + u_ * (R_[q] + .09) + np.array((0, 0, zz[q])); s.sb.add(superbox(.10, .10, .10, 2, 8, 6), '#e6bd55', M=M4(t=c_))
        s.kilt = s.sb.obj('kilt', auto=40); s.kV = s.sb.V.copy(); s.kf = follow(K, s.kV)
        b = Bag(); r = np.linspace(0, 2 * math.pi, 40, endpoint=True); ring = B.V0[s.ku]; tb = V2[(np.abs(V2[:, 2] - zh - 1.15) < .25) & (armw < .2)]; cx, cy = (tb.max(0)[:2] + tb.min(0)[:2]) / 2; ax_, ay = np.ptp(tb[:, 0]) / 2 + .10, np.ptp(tb[:, 1]) / 2 + .10; top = np.array([[0, 0, zh + 1.15]] * 2); s.belt0 = np.array([(cx + ax_ * math.cos(a), cy + ay * math.sin(a), top[:, 2].mean()) for a in r]); q = [(0, -.30), (.12, -.26), (.12, .26), (0, .30)]; VV = np.concatenate([np.stack([s.belt0[:, 0] + np.cos(r) * d, s.belt0[:, 1] + np.sin(r) * d, s.belt0[:, 2] + h], 1) for d, h in q]); n = len(r); FF = np.array([(k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i) for k in range(3) for i in range(n - 1)]); b.add((VV, FF), '#d8a83a'); b.add(superbox(.60, .20, .46, 5, 20, 10), '#f3cf5a', M=M4(t=(cx, cy - ay - .30, s.belt0[0, 2]))); s.belt = b.obj('belt', auto=40); s.bV = b.V.copy()
        # hair and moustache
        hd = B.R.h[B.R.i['head']]; rs = np.random.RandomState(5); hv = V2[(B.w('head') > .6)]; top_ = hv[:, 2].max(); cen = np.array([0, hv[:, 1].mean() + .15, top_ - 1.15]); s.cen = cen; R, D, L, T = [], [], [], []
        for i in range(1500):
            d = nrm(rs.normal(0, 1, 3)); 
            if d[2] < -.75: continue
            j = np.argmax((hv - cen) @ d / np.linalg.norm(hv - cen, axis=1)); p = hv[j]; e = nrm(p - cen)
            front = -e[1]; hl = .52 - .30 * abs(e[0])                                               # hair line
            if front > .25 and e[2] < hl: continue
            if front > -.10 and e[2] < .02 and abs(e[0]) > .75: continue
            if any(np.linalg.norm(p - q) < .27 for q in R): continue
            R.append(p - e * .05); D.append(e * (.55, .55, .9) + np.array([0, .75, .10]) + rs.normal(0, .12, 3)); L.append(rs.uniform(1.6, 2.6) + .5 * max(0, e[1])); T.append(rs.uniform(.30, .42))
        s.H = locks(np.array(R), np.array(D), np.array(L), np.array(T), bend=(0, .55, -.75), seed=3); VV, FF = lockmesh(s.H[0], s.H[1], s.H[2], s.H[4], s.H[5], np.array((0, 0, 1.0))); s.hair = mesh('hair', VV, FF, col=rgb('#fbf7ea'), emi=.012)
        fc = V2[(B.w('head', 'jaw', 'oris', 'levator', 'special', 'risorius') > .5)]; mo = fc[(np.abs(fc[:, 0]) < .12)]; nz = B.V0[B.M.f[B.M.g == 'helper-upper-teeth']].reshape(-1, 3).mean(0); s.mouth = np.array([0, mo[np.abs(mo[:, 2] - nz[2] - .22) < .12][:, 1].min() if len(mo) else -1.6, nz[2] + .20]); R, D, L, T = [], [], [], []
        for q in (-1, 1):
            for i in range(6): a = i / 5; R.append(s.mouth + np.array([q * (.05 + .30 * a), .02 + .10 * a, .05 + .02 * math.sin(i * 2)])); D.append((q * (1.0 - .25 * a), -.10, -.42 - .35 * a)); L.append(1.05 + .25 * math.sin(i * 1.3)); T.append(.17)
        s.Mo = locks(np.array(R), np.array(D, float), np.array(L), np.array(T), bend=(0, 0, -.55), seed=8, curl=.12); VV, FF = lockmesh(s.Mo[0], s.Mo[1], s.Mo[2], .7, s.Mo[5], np.array((0, -1.0, 0.01))); s.mous = mesh('mous', VV, FF, col=rgb('#fbf7ea'), emi=.012)
        R, D = [], []
        for q in (-1, 1):
            e = B.V0[B.eye[0 if q > 0 else 1]]; c = e.mean(0)
            for i in range(6): R.append((q * (abs(c[0]) - .20 + i * .085), e[:, 1].min() - .10 + .012 * i * i * .5, e[:, 2].max() + .10 + .012 * i)); D.append((q * 1.0, .10, .28))
        s.Br = locks(np.array(R), np.array(D, float), np.full(12, .30), np.full(12, .075), bend=(0, 0, .1), seed=1, curl=0); VV, FF = lockmesh(s.Br[0], s.Br[1], s.Br[2], .7, 6, np.array((0, -1.0, .01))); s.brow = mesh('brow', VV, FF, col=rgb('#f6f1e2'), emi=.012)
        hb = hammer(); s.ham = hb.obj('hammer', auto=50); s.hV = hb.V.copy()
        b = Bag()
        for q in 'LR':                                                                                     # iron cuffs with rivets
            e = nrm(wr[q] - el[q]); L_ = np.linalg.norm(wr[q] - el[q]); a = nrm(np.cross(e, (0, 0, 1))); c = np.cross(e, a); p0 = el[q] + e * L_ * .22; prof = [(0, .98), (.10, 1.0), (.55, .80), (1.05, .74), (1.05, .66), (.0, .86)]; n = 26; w = np.arange(n) * 2 * math.pi / n; VV = np.concatenate([p0 + e * h + r_ * (np.cos(w)[:, None] * a + np.sin(w)[:, None] * c) for h, r_ in prof]); FF = np.array([(k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j) for k in range(5) for j in range(n)]); i0 = b.n; b.add((VV, FF), '#767d90')
            for j in range(9): th = j * 2 * math.pi / 9; b.add(superbox(.09, .09, .09, 2, 8, 6), '#c9cfdd', M=M4(t=p0 + e * .32 + .93 * (math.cos(th) * a + math.sin(th) * c)))
            s.__dict__.setdefault('cu', []).append((i0, b.n, 'lowerarm01.' + q))
        s.cuff = b.obj('cuff', auto=40); s.cV = b.V.copy()
    def pose(s, dirs, t=0.0, wind=(0, 1, .2), gust=.35, grip=None, hamM=None, **k):
        B = s.B; V = B.pose(dirs, **k); move(s.o, V); E_ = B.X[s.eu]; h_ = len(E_) // 2; fw = B.frame('head') @ np.array((0, -1.0, 0)); E_ = np.concatenate([(q - q.mean(0)) * 1.10 + q.mean(0) + fw * .05 for q in (E_[:h_], E_[h_:])]); move(s.eyes, E_); D_ = B.X[s.ku] - B.V0[s.ku]; i_, w_ = s.kf; K = s.kV + (D_[i_] * w_[..., None]).sum(1); lowk = np.clip((s.kV[:, 2].max() - s.kV[:, 2]) / 2.6, 0, 1) ** 2; K = K + lowk[:, None] * (np.asarray(wind, float) * gust * .5 * (1 + .6 * np.sin(t * 8 + s.kV[:, 0] * 2.5))[:, None]); move(s.kilt, K)
        def rigid(b, X): i = B.R.i[b]; A = B.R.A[i]; return X @ A[:, :3].T + A[:, 3]
        move(s.belt, rigid('spine05' if False else 'root', s.bV)); H = lambda X: rigid('head', X); Rh = B.R.A[B.R.i['head']][:, :3]
        P, ss, r, ph, fl_, kk = s.H; w = np.asarray(wind, float); q = H(P.reshape(-1, 3)).reshape(P.shape); sway = np.sin(t * 9 + ph)[:, None, None] * .5 + np.sin(t * 5.3 + ph * 2)[:, None, None] * .5; q = q + (ss ** 1.6)[None, :, None] * (w * gust * (1.6 + .7 * sway) + np.array((.25, 0, .35)) * gust * np.sin(t * 7.7 + ph * 3)[:, None, None]); move(s.hair, lockmesh(q, ss, r, fl_, kk, Rh @ np.array((0, 0, 1.0)))[0])
        P, ss, r, ph, fl_, kk = s.Mo; q = H(P.reshape(-1, 3)).reshape(P.shape) + (ss ** 2)[None, :, None] * w * gust * .35 * (1 + .5 * np.sin(t * 8 + ph))[:, None, None]; move(s.mous, lockmesh(q, ss, r, .7, kk, Rh @ np.array((0, -1.0, .01)))[0]); P = s.Br[0]; move(s.brow, lockmesh(H(P.reshape(-1, 3)).reshape(P.shape), s.Br[1], s.Br[2], .7, 6, Rh @ np.array((0, -1.0, .01)))[0])
        X = s.cV.copy()
        for a, b, bn in s.cu: X[a:b] = rigid(bn, s.cV[a:b])
        move(s.cuff, X)
        if hamM is None: hamM = s.grip(grip or 'R')
        s.ham.hide_render = hamM is False
        if hamM is not False: move(s.ham, s.hV @ hamM[:3, :3].T + hamM[:3, 3])
        return V
    def grip(s, q='R', size=1.0, flip=1):
        """the hammer in the fist of this hand: the handle lies across the palm"""
        B = s.B; f = np.mean([B.J[f'finger{k}-1.{q}'][0] for k in (2, 3, 4, 5)], 0); w = B.J[f'wrist.{q}'][0]; Rw = B.frame(f'wrist.{q}'); pal = Rw @ B.pal0[q]; d = nrm(f - w); c = f + pal * .42 + d * .06; z = -nrm(Rw @ B.ax[q]) * flip; y = nrm(pal - z * (pal @ z)); x = np.cross(y, z); return M4(np.stack([x, y, z], 1) * size, c)
    def palm(s, q):
        """direction out of the palm: the way the fingers bend"""
        B = s.B; a, b = B.J[f'finger3-1.{q}'][0], B.J[f'finger3-3.{q}'][1]; w = B.J[f'wrist.{q}'][0]; d = nrm(a - w); v = (b - a); return nrm(v - d * (v @ d) + 1e-6)
