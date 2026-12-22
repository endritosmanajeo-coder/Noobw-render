# facehouse.py: two houses that can act. NoobHouse = Noob W's own home (yellow walls, blue W door, green roof, orange headphones). ExtraHouse = the house that was never on our street:
#   by day an ordinary violet house, then it opens like a mouth (roof and upper floor tip back on a hinge), teeth, carpet tongue, six long legs.
from bigtown import *; import walkers as WK; from walkers import lerp, clamp, ease, ik
from toon import Tube
def slab(K, M, shape, m): K.add(shape, m, M)
class FaceHouse:
    """common: empty e (centre of the floor), eyes = two windows with pupils, roller blinds as lids, lintels as brows, door as mouth"""
    def base(s, H, k, side, y, W, D_, x0=11.3):
        s.H, s.k, s.W, s.D = H, k, W, D_; s.m = H['m']; s.M = T(side * x0, y, 0, rz=(PI / 2 if side < 0 else -PI / 2)) @ T(0, D_ / 2, 0); s.e = empty(f'bt_house{k}', (0, 0, 0)); s.e.rotation_mode = 'QUATERNION'; s.e.matrix_world = s.M; s.h = House(H, k, T(0, -D_ / 2, 0), W, s.m); s.h.D_ = D_; s.eyes = []; s.F = -D_ / 2
    def eye(s, x, z, w, h, parent, glass, pupil='slit', brow='wood', zoff=0.0, depth=0.0):
        """parts live in the frame of `parent` (same axes as e)"""
        m = s.m; y = s.F + depth; K = Kit(f'eyeglass{s.k}'); K.add(cbox(w, .06, h), glass, T(x, y - .235, z)); g = K.make(parent); g['lit'] = 0.0
        K = Kit(f'pupil{s.k}'); K.add(lathe([(0, 0), (1.0, 0), (1.0, .05), (0, .05)], 30), m['pupil'], T(rx=PI / 2)); K.add(lathe([(0, 0), (.30, 0), (0, .02)], 16), m['shine'], T(-.34, -.06, .36, rx=PI / 2)); p = K.make(parent); p.location = (x, y - .28, z)
        K = Kit(f'lid{s.k}'); K.add(rbox(w - .04, .10, h, .03, 1), m['blind'], T(0, 0, -h / 2)); [K.add(cbox(w - .06, .04, .05), m['blind2'], T(0, -.06, -h * i / 7)) for i in range(1, 7)]; l = K.make(parent); l.location = (x, y - .36, z + h / 2)
        K = Kit(f'brow{s.k}'); K.add(rbox(w + 1.0, .62, .52, .10, 2), m[brow], T()); b = K.make(parent); b.location = (x, y - .28, z + h / 2 + .46); s.eyes.append(dict(g=g, p=p, l=l, b=b, x=x, z=z, w=w, h=h, y=y))
    def look(s, lid=0.0, gx=0.0, gz=0.0, pu=1.0, slit=1.0, brow=0.0, up=0.0, glow=.15, wide=0.0):
        """lid 0 open..1 shut, brow > 0 angry, < 0 worried, pu = size of the pupils (0 = plain windows)"""
        for i, q in enumerate(s.eyes):
            sd = -1 if i == 0 else 1; r = q['h'] * .30 * pu; q['p'].scale = (max(.001, r * slit), 1, max(.001, r)); q['p'].hide_render = pu < .02; q['p'].location = (q['x'] + gx * (q['w'] / 2 - r * slit * .8), q['y'] - .28, q['z'] + gz * (q['h'] / 2 - r * .8) - .06 * q['h'])
            L = clamp(lid if not isinstance(lid, (tuple, list)) else lid[i], .02, 1); q['l'].scale = (1, 1, L); q['b'].location.z = q['z'] + q['h'] / 2 + .46 + up; q['b'].rotation_euler = (0, sd * -brow * .42, 0); q['b'].location.x = q['x'] - sd * .12 * brow; q['g']['lit'] = float(glow); q['g'].update_tag()
def mats(m):
    if 'pupil' in m: return
    m['pupil'] = mk('fh_pupil', '#15121c', .22, .6); m['shine'] = mk('fh_shine', '#ffffff', .3, .3, emit=1.4); m['blind'] = mk('fh_blind', '#efe3c6', .8, .1); m['blind2'] = mk('fh_blind2', '#cdbd99', .8, .1); m['eyeglass'] = lit('eyeglass', '#56697a', '#fff0cc', 1.35); m['badglass'] = lit('badglass', '#3d4a58', '#d8f25a', 2.1)
    m['sid_y'] = tiles('sid_y', '#ffd43b', '#fbca2c', '#c9971c', 30.0, .72, .05, .62, .6, 0.0, .3, .08); m['pl_bad'] = rough_('pl_bad', '#8f86a6', '#776e91', .32, 6, .9, .22, 5); m['roof_noob'] = tiles('roof_noob', '#4bb04e', '#3f9f45', '#2b7033', .95, .72, .05, .7, .9); m['roof_bad'] = tiles('roof_bad', '#434861', '#373b52', '#22243a', .95, .72, .05, .7, 1.0)
    m['phones'] = mk('fh_phones', '#f58a2a', .35, .45); m['phones2'] = mk('fh_phones2', '#2b2730', .55, .3); m['tooth'] = mk('fh_tooth', '#f7efd6', .35, .45); m['gum'] = rough_('gum', '#a3264a', '#7a1838', .9, 4, .30, .3, 3, .6); m['throat'] = mk('fh_throat', '#1b0716', .9, .1); m['tongue'] = mk('fh_tongue', '#c22a3c', .8, .15); m['gold'] = mk('fh_gold', '#f0bd45', .4, .4, .3); m['oldwood'] = mk('fh_oldwood', '#3c2b33', .6, .3)
    im = Image.new('RGB', (256, 256), '#2f7fd6'); d = ImageDraw.Draw(im); d.text((128, 136), 'W', font=fnt(210), fill='#ffffff', anchor='mm'); m['wcard'] = mk('fh_w', img=bim('fh_w', im), rough=.45)
class Carpet:
    """a carpet (or tongue) that rolls out over the doorstep: u = how much is out"""
    def __init__(s, name, parent, m, edge, w=2.6, L=16.0, n=40): s.w, s.L, s.n = w, L, n; K = Kit(name); P = np.zeros((5, n, 3)); P[..., 0] = np.array([-.5, -.40, 0, .40, .5])[:, None] * w; P[..., 1] = -np.arange(n)[None] * .1; K.add(grid(P, uv=(1, 1)), m); s.o = K.make(parent); s.o.data.materials.append(edge); [setattr(p, 'material_index', 1) for i, p in enumerate(s.o.data.polygons) if i // (n - 1) in (0, 3)]; s.X = P[..., 0].copy(); s.show(False)
    def show(s, on): s.o.hide_render = not on
    def set(s, path, u, wave=0.0, T_=0.0):
        """path(q) for q = 0..1 along the full length -> (y, z) in the frame of the house"""
        s.show(u > .02)
        if u <= .02: return
        q = np.linspace(0, u, s.n); yz = np.array([path(float(a)) for a in q]); r = .9 * (1 - u) + .22; tip = q > u - .10; ang = np.where(tip, (q - (u - .10)) / .10 * 5.2 * (1 if u < .995 else .25), 0); Y = yz[:, 0].copy(); Z = yz[:, 1].copy(); i0 = int(np.argmax(tip)); Y[tip] = Y[i0] - r * np.sin(ang[tip]); Z[tip] = Z[i0] + r * (1 - np.cos(ang[tip])); Z += wave * np.sin(q * 16 - T_ * 11) * np.minimum(1, q * 6) * .5
        P = np.stack([s.X, np.tile(Y, (5, 1)), np.tile(Z, (5, 1)) + .04], -1); s.o.data.vertices.foreach_set('co', P.astype(np.float32).ravel()); s.o.data.update()
class NoobHouse(FaceHouse):
    def __init__(s, H, k, side, y):
        mats(H['m']); s.base(H, k, side, y, 12.4, 12.0); m = s.m; h = s.h; A = h.A; W, D_ = s.W, s.D; HH = 16.6; h.K.add(cbox(W, D_, HH), m['sid_y'], h.M0 @ T(0, D_ / 2, HH / 2)); A(rbox(W + .3, D_ + .3, 1.0, .1, 1), m['stone'], 0, D_ / 2, .5)
        for q in (-1, 1): A(rbox(.55, .5, HH, .1, 1), m['trim'], q * (W / 2 - .1), -.02, HH / 2)
        A(rbox(W + .3, .4, .5, .08, 1), m['trim'], 0, -.08, 8.6); h.gable(HH, 1.1, 'roof_noob', .66, 'sid_y', win=False); g0 = HH + W / 2 * .66 * .36; A(lathe([(0, 0), (1.15, 0), (1.15, .3), (.85, .34), (.85, .2), (0, .2)], 30), m['trim'], 0, -.3, g0, rx=PI / 2); A(lathe([(0, 0), (.84, 0), (0, .02)], 30), m['cglass'], 0, -.52, g0, rx=PI / 2)
        for x in (-4.35, 4.35): h.window(x, 4.6, 1.7, 2.5, 'trim', None, box=True)
        # headphones: two orange cups on the side walls and a band over the roof
        for q in (-1, 1): A(lathe([(0, 0), (2.35, 0), (2.5, .35), (2.35, .75), (0, .75)], 34), m['phones2'], q * W / 2, D_ / 2, 11.6, ry=q * PI / 2); A(lathe([(0, .7), (2.15, .7), (2.3, 1.1), (2.0, 1.7), (1.2, 1.9), (0, 1.9)], 34), m['phones'], q * W / 2, D_ / 2, 11.6, ry=q * PI / 2)
        top = HH + W / 2 * .66 + 1.5; A(tube(curve([(-W / 2 - 1.2, D_ / 2, 12.8), (-W / 2 - 1.5, D_ / 2, 17.2), (-W * .27, D_ / 2, top - .3), (0, D_ / 2, top + .5), (W * .27, D_ / 2, top - .3), (W / 2 + 1.5, D_ / 2, 17.2), (W / 2 + 1.2, D_ / 2, 12.8)], 8), .52, 12), m['phones']); A(rbox(1.6, 1.6, 4.2, .1, 1), m['brick_red'], W * .30, D_ * .74, top - 1.0); A(rbox(1.95, 1.95, .4, .1, 1), m['stone'], W * .30, D_ * .74, top + 1.2)
        # door (mouth)
        A(rbox(4.5, .5, 7.3, .1, 1), m['trim'], 0, -.10, 4.35); A(cbox(3.5, .05, 6.4), m['hall'], 0, -.36, 3.95); A(rbox(5.6, 2.0, .6, .1, 1), m['stone'], 0, -1.0, .3); s.door = empty(f'bt_door{k}', (-1.75, s.F - .44, .72), s.e); K = Kit('noobdoor'); a = on_(K, T(1.75, 0, 3.2)); a(rbox(3.44, .22, 6.36, .06, 1), m['blue']); a(card(2.5, 2.5), m['wcard'], 0, -.12, 1.3); a(rbox(2.5, .10, 1.7, .05, 2), m['blue'], 0, -.12, -1.75); a(ball(12), m['gold'], 1.3, -.24, -.3, s=.17); K.make(s.door); H['doors'][k] = s.door
        for q in (-1, 1): h.g(ball(14), m['lamp'], q * 3.0, -.7, 6.4, s=(.26, .26, .34)); A(tube([(q * 3.0, 0, 6.9), (q * 3.0, -.7, 6.9)], .06, 6), m['black'])
        for x in (-2.95, 2.95): A(rbox(4.0, .34, 4.5, .1, 1), m['trim'], x, -.05, 12.1); A(rbox(4.4, .8, .3, .06, 1), m['stone'], x, -.25, 9.7)
        h.K.make(s.e); o = h.G.make(s.e); o['lit'] = 0.0; H['win'][k] = o
        for x in (-2.95, 2.95): s.eye(x, 12.1, 3.4, 3.9, s.e, m['eyeglass'], brow='wood')
        s.carpet = Carpet('doormat', s.e, m['tongue'], m['gold'], 2.5, 15.0); H['house'][k] = dict(e=s.e, M=s.M, W=W, D=D_, top=top + 1, o=s); H['tops'][k] = (side, y, W, top); s.look(pu=0)
    def mat_(s, u, z0=0.0, T_=0.0, reach=9.0):
        """the doormat rolls down to the ground like a tongue; z0 = height of the floor over the street"""
        def p(q):
            d = q * 15.0; y0 = s.F - 1.0
            if d < 1.2: return y0 - d, .66
            v = min(1.0, (d - 1.2) / max(.5, math.hypot(z0, 3.0))); return (y0 - 1.2 - 3.0 * v - max(0, d - 1.2 - math.hypot(z0, 3.0)), .66 - (z0 + .6) * v)
        s.carpet.set(p, u, .0, T_)
class ExtraHouse(FaceHouse):
    def __init__(s, H, k, side, y):
        mats(H['m']); s.base(H, k, side, y, 12.6, 12.6); m = s.m; W, D_ = s.W, s.D; zs = s.zs = 8.6; h = s.h; A = h.A; r = random.Random(4)
        # lower floor = lower jaw
        h.K.add(cbox(W, D_, zs - .5), m['pl_bad'], h.M0 @ T(0, D_ / 2, (zs - .5) / 2)); A(rbox(W + .3, D_ + .3, .9, .1, 1), m['stone'], 0, D_ / 2, .45)
        for yy, rz, L in ((-.02, 0, W + .3), (D_ + .02, 0, W + .3)): A(rbox(L, .7, .62, .1, 1), m['oldwood'], 0, yy, zs - .32)
        for q in (-1, 1): A(rbox(.7, D_ + .3, .62, .1, 1), m['oldwood'], q * W / 2, D_ / 2, zs - .32)
        A(rbox(W - 1.0, D_ - 1.0, .4, .15, 2), m['gum'], 0, D_ / 2, zs - .42); A(lathe([(0, 0), (3.1, 0), (3.5, .12), (3.2, .30), (0, .02)], 36), m['throat'], 0, D_ * .62, zs - .30)
        for x in (-4.4, 4.4): h.window(x, 4.5, 1.8, 2.7, 'stone', None)
        A(rbox(5.0, .5, 7.0, .1, 1), m['oldwood'], 0, -.10, 4.0); A(cbox(4.1, .05, 6.2), m['hall'], 0, -.36, 3.7); A(rbox(6.0, 2.0, .5, .1, 1), m['stone'], 0, -1.0, .25); s.doors = []
        for q in (-1, 1):
            e = empty(f'bt_door{k}{q}', (q * 2.05, s.F - .44, .6), s.e); K = Kit('baddoor'); a = on_(K, T(-q * 1.02, 0, 3.1)); a(rbox(2.0, .22, 6.16, .06, 1), m['oldwood']); [a(rbox(1.3, .10, 2.3, .05, 2), m['oldwood'], 0, -.12, zz) for zz in (-1.5, 1.4)]; a(ball(12), m['gold'], -q * .72, -.24, -.2, s=.16); K.make(e); s.doors.append(e)
        H['doors'][k] = s.doors[0]; tooth = lambda s_, hh: lathe([(0, -.3), (.62 * s_, -.3), (.60 * s_, 0), (.36 * s_, hh * .55), (.0, hh)], 14)
        def row(add, up, z):
            for i in range(11): x = (i - 5) * (W - 1.9) / 10; add(tooth(r.uniform(.8, 1.1), r.uniform(1.5, 2.7)), m['tooth'], x, .95, z, rx=0 if up else PI)
            for i in range(7):
                for q in (-1, 1): add(tooth(r.uniform(.7, 1.0), r.uniform(1.2, 2.1)), m['tooth'], q * (W / 2 - .95), 2.7 + i * 1.35, z, rx=0 if up else PI)
        K = s.TL = Kit('teeth_low'); row(on_(K, h.M0), True, zs - .3); s.tl = K.make(s.e); h.K.make(s.e); o = h.G.make(s.e); o['lit'] = 0.0; H['win'][k] = o
        # upper floor and roof = upper jaw, on a hinge at the back
        s.jaw = empty('extra_jaw', (0, D_ / 2, zs), s.e); s.jaw.rotation_mode = 'XYZ'; fr = T(0, -D_ / 2, -zs); h2 = House(H, 900 + k, fr @ T(0, -D_ / 2, 0), W, m); h2.D_ = D_; A2 = h2.A; H2 = 8.2; h2.K.add(cbox(W, D_, H2 - .5), m['pl_bad'], fr @ T(0, 0, zs + .5 + (H2 - .5) / 2)); [A2(rbox(W + .3, .7, .62, .1, 1), m['oldwood'], 0, yy, zs + .32) for yy in (-.02, D_ + .02)]; [A2(rbox(.7, D_ + .3, .62, .1, 1), m['oldwood'], q * W / 2, D_ / 2, zs + .32) for q in (-1, 1)]
        A2(rbox(W - 1.0, D_ - 1.0, .4, .15, 2), m['gum'], 0, D_ / 2, zs + .42); h2.gable(zs + H2, 1.0, 'roof_bad', .86, 'pl_bad', win=False, trim='oldwood'); A2(rbox(1.5, 1.5, 5.2, .1, 1), m['oldwood'], -W * .28, D_ * .6, zs + H2 + 5.0, ry=-.10)
        for x in (-3.0, 3.0): A2(rbox(4.1, .34, 4.7, .1, 1), m['oldwood'], x, -.05, zs + 4.6); A2(rbox(4.5, .8, .3, .06, 1), m['stone'], x, -.25, zs + 2.1)
        K = Kit('teeth_up'); row(on_(K, fr @ T(0, -D_ / 2, 0)), False, zs + .3); s.tu = K.make(s.jaw); h2.K.make(s.jaw)
        F0 = s.F; s.F = F0 - D_ / 2; [s.eye(x, 4.6, 3.5, 4.1, s.jaw, m['badglass'], brow='oldwood') for x in (-3.0, 3.0)]; s.F = F0
        s.tongue = Carpet('badtongue', s.e, m['tongue'], m['gold'], 3.6, 24.0); s.legs = [Tube(f'badleg{i}', None, m['oldwood'], lambda u: (.80 * (1 - .72 * u ** 1.4), .80 * (1 - .72 * u ** 1.4)), n=16, rings=26, e=3, end='round', cap=.6, ink=.05, cut=.55, cmax=.5) for i in range(6)]
        for t in s.legs: [setattr(c, 'parent', t.o) for c in t.o.children]
        s.top = zs + H2 + W / 2 * .86; H['house'][k] = dict(e=s.e, M=s.M, W=W, D=D_, top=s.top, o=s); H['tops'][k] = (side, y, W, s.top); s.legshow(False); s.open(0); s.look(pu=0)
    def legshow(s, on):
        for t in s.legs:
            for o in [t.o] + list(t.o.children): o.hide_render = not on
    def open(s, a, teeth=1.0): s.jaw.rotation_euler = (-rad(a), 0, 0)                                          # degrees: the upper floor tips back
    def place(s, x, y, z, yaw, pitch=0.0, roll=0.0, sq=0.0): k = 1 - sq; j = 1 / math.sqrt(max(.2, k)); s.Mx = Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(pitch, 4, 'X') @ Matrix.Rotation(roll, 4, 'Y'); s.e.matrix_world = s.Mx @ Matrix.Diagonal((j, j, k, 1)); return s.Mx
    def home(s): s.place(*s.M.translation, s.M.to_euler().z); s.e.matrix_world = s.M; s.legshow(False); s.open(0); s.tongue.show(False); [setattr(d, 'rotation_euler', (0, 0, 0)) for d in s.doors]; s.look(pu=0)
    def crawl(s, feet, out=1.0, knee=15.0):
        """feet = six world points (left front, left mid, left back, right front ...); out = how far the legs are unfolded"""
        s.legshow(out > .02)
        if out <= .02: return
        for i, t in enumerate(s.legs):
            q = -1 if i < 3 else 1; j = i % 3; hp = s.Mx @ Vector((q * (s.W / 2 - .3), (j - 1) * s.D * .33, 2.2)); f = Vector(feet[i]); f = hp.lerp(f, clamp(out)); d = s.Mx.to_3x3() @ Vector((q * .55, (j - 1) * .3, 1.0)); kn, an = ik(hp, f, knee * .92, knee * 1.05, d); t.follow([tuple(hp), tuple(kn), tuple(an)], tuple(s.Mx.to_3x3() @ Vector((0, 1, 0))), tuple(s.Mx.to_3x3() @ Vector((0, 1, 0))))
    def lick(s, u, z0=0.0, T_=0.0, wave=.6):
        L = 24.0
        def p(q):
            d = q * L; y0 = s.D * .10
            if d < s.D / 2 + 1.6: return y0 - d, s.zs - .05
            v = min(1.0, (d - s.D / 2 - 1.6) / 9.0); return y0 - s.D / 2 - 1.6 - 4.2 * v - max(0, d - s.D / 2 - 10.6), s.zs - (s.zs + z0 - .1) * ease(v)
        s.tongue.set(p, u, wave, T_)
