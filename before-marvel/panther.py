# panther.py - The Black Panther after the free comic from July 1941: half mask with ears, scarf, red sash, fur paws with claws, a tail
from heroes import *
SKIN, BLK, RED = '#d99f7c', '#23273a', '#c2222c'
class Panther:
    def __init__(s):
        P_ = {**HERO, 'upperarm_muscle': 1.1, 'upperarm_shoulder_muscle': 1.2, 'torso_scale_horiz': .45, 'neck_scale_horiz': .6, 'hand_scale': .8, 'eyebrows_left_down': 1.0, 'eyebrows_right_down': 1.0, 'eyebrows_trans_down': .8, 'mouth_depression': .9, 'mouth_retraction': .5, 'nose_left_elevation': .7, 'nose_right_elevation': .7, 'chin_prominent': .5}
        B = s.B = muscles(Body(**P_)); V = B.rest; x, y, z = V.T; J = lambda b: B.R.h[B.R.i[b]]; zh = J('upperleg01.L')[2]; kn = J('lowerleg01.L')[2]; hd = J('head'); armw = B.w('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'); hw = B.w('head', 'jaw', 'neck', 'oris', 'levator', 'special', 'risorius', 'tongue', 'eye', 'temporalis', 'orbicularis'); no = np.where(armw > .35, -1.0, 1.0); N = normals(V, B.F)
        ey = B.V0[B.eye[0]]; ez = ey[:, 2].mean(); chin = V[(hw > .5) & (np.abs(x) < .1) & (y < ey[:, 1].min() + .5)][:, 2]; s.ez = ez
        face = np.minimum(np.minimum(ez - .30 - z + .10 * np.abs(x), .74 - np.abs(x)), -(y - (hd[1] - .35)) * 1.0); cowl = np.where(hw > .45, -np.minimum(face, z - (ez - 2.2)), -1.0)
        el = {q: J('lowerarm01.' + q) for q in 'LR'}; wr = {q: J('wrist.' + q) for q in 'LR'}; fg = np.full(len(V), -1.0)
        for q in 'LR': e = wr[q] - el[q]; L_ = np.linalg.norm(e); sd = (x > 0) == (q == 'L'); fg = np.where(sd & (B.w('lowerarm', 'wrist', 'finger', 'metacarpal') > .3), ((V - el[q]) @ e / L_ ** 2 - .52) * 3, fg)
        chest = np.where(armw + hw < .4, np.minimum(.78 - np.abs(x) + .10 * np.clip(z - zh - 3, 0, 9), z - zh - 1.2), -1.0); trunk = np.minimum(np.minimum(zh + 1.3 - z, z - (zh - .95) + .28 * np.abs(x)), no); sash = np.minimum(np.minimum(zh + 1.75 - z, z - (zh + 1.05)), no); boot = np.minimum(kn - 1.0 - z, no)
        s.o = regions(B.obj('panther', rgb(SKIN)), SKIN, [(chest, BLK), (trunk, BLK), (sash, RED), (boot, BLK), (fg, BLK), (cowl, BLK)])
        eyb = Bag(); s.eu = []
        for e in B.eye: f = B.M.f[np.isin(B.M.f, e).all(1)]; u, F = HU.compact(B.V0, f); s.eu.append(u); eyb.add((B.V0[u], F), '#d6ff3a', 1.35)
        s.eyes = eyb.obj('eyes'); sl = Bag()
        for e in B.eye: c = B.V0[e]; sl.add(superbox(.036, .05, .150, 2, 14, 12), '#0a0a12', M=M4(t=(c[:, 0].mean(), c[:, 1].min() - .13, c[:, 2].mean())))
        s.slit = sl.obj('slit'); s.slV = sl.V.copy(); s.eu = np.concatenate(s.eu); hv = V[B.w('head') > .6]; top = hv[:, 2].max(); cen = np.array([0, hv[:, 1].mean() + .1, top - 1.1]); b = Bag()
        for q in (-1, 1):                                                                                 # small round panther ears low at the sides, like on the page of 1941
            d = nrm((q * .93, .08, .52)); p = hv[np.argmax((hv - cen) @ d)]; ax = nrm((q * .80, .10, .72)); P = [p - ax * .22 + ax * a for a in np.linspace(0, .62, 8)]; b.add(tube(P, [.42 * math.sqrt(max(.02, 1 - (a / 7.0) ** 2.4)) for a in range(8)], 14), BLK); fr = np.array((0, -1.0, 0)); P2 = [p - ax * .10 + ax * a + fr * (.30 - .10 * a) for a in np.linspace(0, .40, 6)]; b.add(tube(P2, [.22 * math.sqrt(max(.02, 1 - (a / 5.0) ** 2.4)) for a in range(6)], 12), '#7a4a66')
        s.ears = b.obj('ears', auto=60); s.eV = b.V.copy(); s.cen = cen
        b = Bag(); nk = J('neck01')                                                                                    # scarf: three soft rolls
        for i, (r, h, w) in enumerate(((1.02, .15, .36), (.90, .55, .34), (.98, -.25, .30))): a = np.linspace(0, 2 * math.pi, 40); b.add(tube([(nk[0] + math.cos(q) * r * 1.12, nk[1] - .10 + math.sin(q) * r * .98 - .15 * (math.sin(q) < 0) * abs(math.sin(q)), nk[2] + h - .42 * max(0, -math.sin(q)) + .07 * math.sin(q * 3 + i * 2)) for q in a], [w * (1 + .16 * math.sin(q * 5 + i)) for q in a], 12, False), '#2b3047')
        s.scarf = b.obj('scarf'); s.sV = b.V.copy()
        # fur around fore arms and shins
        rs = np.random.RandomState(4); s.fur = []; b = Bag()
        for bn, a, c, r0, r1, m in [('lowerarm02.' + q, el[q], wr[q], .55, .80, 54) for q in 'LR'] + [('lowerleg01.' + q, J('lowerleg01.' + q), J('foot.' + q), .70, .85, 60) for q in 'LR']:
            e = nrm(c - a); L_ = np.linalg.norm(c - a); u = nrm(np.cross(e, (0, 1, .01))); w = np.cross(e, u); leg_ = 'leg' in bn; R, D, L, T = [], [], [], []; near = V[(np.abs((V - a) @ e - L_ * .5) < L_ * .5) & (np.linalg.norm(np.cross(V - a, e), axis=1) < 1.6)]
            for i in range(m):
                h = (.42 if leg_ else .50) + (i % 4) * .14 + rs.uniform(-.03, .03); th = i * 2.399; d = math.cos(th) * u + math.sin(th) * w; c0 = a + e * L_ * h; ring = near[np.abs((near - c0) @ e) < .35]; rr = np.percentile((ring - c0) @ d, 97) if len(ring) > 5 else .5; R.append(c0 + d * (rr - .06)); D.append(d * .75 - e * .75 if h < .60 else d * .55 + e * .85); L.append(rs.uniform(.55, .85) * (1.2 if h < .6 else .8)); T.append(rs.uniform(.15, .24))
            P, ss, r, ph, fl, k = locks(np.array(R), np.array(D), np.array(L), np.array(T), bend=tuple(-e * .3), seed=7, n=5, curl=.1); i0 = b.n; VV, FF = lockmesh(P, ss, r, .6, 5, e + 1e-3); b.add((VV, FF), '#2a2f45'); s.fur.append((i0, b.n, bn))
        s.furo = b.obj('fur'); s.fV = b.V.copy()
        s.claws = None; b = Bag(); s.ck = []
        c0 = tube([(0, 0, 0), (0, .02, .22), (0, .10, .45), (0, .26, .66), (0, .46, .80)], [.13, .125, .10, .06, .008], 8)
        for q in 'LR':
            for k in (1, 2, 3, 4, 5): i0 = b.n; b.add(c0, '#f2ead8'); s.ck.append((i0, b.n, f'finger{k}-3.{q}', q))
        s.claws = b.obj('claws', auto=60); s.cV = b.V.copy()
        s.tail = mesh('tail', *tube(np.array([(0, i, 0.) for i in range(26)]), .2, 10), col=rgb(BLK)); s.rib = [mesh('rib%d' % i, np.zeros((36, 3)) + np.arange(36)[:, None] * .01, np.array([(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(17)]), col=rgb(RED)) for i in range(2)]
    def pose(s, dirs, t=0.0, vel=(0, 1, 0), open_=1.0, tailc=0.0, **k):
        B = s.B; V = B.pose(dirs, **k); move(s.o, V); E_ = B.X[s.eu]; h_ = len(E_) // 2; fw = B.frame('head') @ np.array((0, -1.0, 0)); up = B.frame('head') @ np.array((0, 0, 1.0)); E_ = np.concatenate([(q - q.mean(0) - np.outer((q - q.mean(0)) @ up, up) * (1 - .62 * open_)) * 1.25 + q.mean(0) + fw * .12 for q in (E_[:h_], E_[h_:])]); move(s.eyes, E_); s.eyes.hide_render = s.slit.hide_render = bool(open_ < .05)
        rg = lambda b, X: X @ B.R.A[B.R.i[b]][:, :3].T + B.R.A[B.R.i[b]][:, 3]
        move(s.ears, rg('head', s.eV)); move(s.slit, rg('head', s.slV)); move(s.scarf, rg('neck01', s.sV)); X = s.fV.copy()
        for a, b, bn in s.fur: X[a:b] = rg(bn, s.fV[a:b])
        move(s.furo, X); X = s.cV.copy()
        for a, b, bn, q in s.ck: p0, p1 = B.J[bn]; d = nrm(p1 - p0); pal = B.frame('wrist.' + q) @ B.pal0[q]; y_ = nrm(pal - d * (pal @ d)); x_ = np.cross(y_, d); X[a:b] = (s.cV[a:b] * (1.22, 1.35, 1.60)) @ np.stack([x_, y_, d], 1).T + p1 - d * .16
        move(s.claws, X); v = np.asarray(vel, float); Rr = B.frame('root'); base = B.R.A[B.R.i['root']]; p = B.J['pelvis.L'][0] * .5 + B.J['pelvis.R'][0] * .5 + Rr @ np.array((0, .75, .25)); d = nrm(Rr @ np.array((.55, .8, .15)) + v * .15); P = []; side = Rr @ np.array((1.0, 0, 0)); upv = Rr @ np.array((0, 0, 1.0))
        for i in range(26): a = i / 25; P.append(p.copy()); w = math.sin(t * 5 - a * 5.2 + tailc) * (.9 * a + .1); d = nrm(d + side * w * .30 + np.array((0, 0, 1.0)) * (.26 * math.sin(a * 5.0 - .2)) + v * .03); p = p + d * .42
        move(s.tail, tube(np.array(P), [.24 - .10 * i / 25 + (.12 if i > 21 else 0) * math.sin((i - 21) / 4 * math.pi) for i in range(26)], 10)[0])
        hip = p * 0 + B.R.A[B.R.i['root']] @ np.append(s.sashp(), 1)
        for j, r in enumerate(s.rib):
            d = nrm(v + np.array((.35 - .5 * j, 0, -.35))); q = hip.copy(); X = []
            for i in range(18): a = i / 17; nn = nrm(np.cross(d, (0.1, 0.2, 1))); fl = math.sin(t * 13 - i * .75 + j * 2) * .22 * a; wd = nrm(np.cross(d, nn) * .9 + nn * .5 * math.sin(i * .4 + t * 6)) * (.34 + .14 * a); X += [q - wd, q + wd]; d = nrm(d + nn * fl + v * .10); q = q + d * .33
            move(r, np.array(X))
        return V
    def sashp(s): z = s.B.R.h[s.B.R.i['upperleg01.L']][2] + 1.4; W_ = s.B.rest; m = (np.abs(W_[:, 2] - z) < .2) & (s.B.w('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal') < .05); return np.array([W_[m][:, 0].max() + .05, W_[m][:, 1].mean(), z])
