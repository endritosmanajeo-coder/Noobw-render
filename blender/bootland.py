# bootland.py - 24 Dec 2026: people and things of the double town (doubletown.py). Everything can be used again.
#   m = BL.mats();  BL.wear(kid, m, fake=True|False)   heavy iron boots (or painted cardboard) for anybody;  kid.boots_on(True|False)  -> without boots he has striped socks
#   v = BL.shin(v)                     the stiff boots follow the lower leg
#   BL.upper('willow')                 yellow people from the town above (W on the shirt);  BL.baby();  BL.Dog(m);  BL.Parcel(m) = balloon with a box;  BL.sneaker(m, s)
import math, random; import numpy as np, bpy; from mathutils import Vector, Matrix
from family import *; import bedroom as B; from bedroom import Kit, T, lathe, ball, torus, curve, prism, cbox; import townsfolk as TF, looks as LK, face3d as F3, doubletown as DT; from PIL import Image, ImageDraw, ImageFont
D = bpy.data; PI = math.pi; FONT = DT.FONT
def mats():
    M = {}
    m, nt, b, L = DT._nt('bl_iron', .40, .5); b.inputs['Metallic'].default_value = .72; tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.6; n.inputs['Detail'].default_value = 5; L(tc.outputs['Object'], n.inputs[0]); r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = .34, (*lin('#5a6272'), 1), .70, (*lin('#97a2b5'), 1); L(n.outputs['Fac'], r.inputs[0]); L(r.outputs[0], b.inputs['Base Color']); q = nt.nodes.new('ShaderNodeMapRange'); q.inputs[3].default_value, q.inputs[4].default_value = .28, .60; L(n.outputs['Fac'], q.inputs[0]); L(q.outputs[0], b.inputs['Roughness']); M['iron'] = m
    M['dark'] = mat('#363c48', .45, .5, metal=.6); M['gold'] = mat('#ffc23a', .28, .5, metal=.75); M['paint'] = DT.two('bl_paint', '#737c8c', '#9099a8', 1.8, .72, .15, 14); M['paintd'] = mat('#474d59', .8, .1); M['card'] = DT.two('bl_card', '#c89a63', '#b88a54', 1.4, .92, .25, 30); M['tape'] = mat('#e8cf9a', .35, .5); M['red'] = mat('#ff3b3b', .45, .4); M['white'] = mat('#fbf8f2', .6, .3); M['blue'] = mat('#2268e2', .5, .4); M['kraft'] = DT.two('bl_kraft', '#d9ab72', '#cb9a60', .9, .85, .2, 24); M['wood'] = DT.two('bl_wood', '#a9713f', '#8f5a30', .8, .75, .3, 5); M['stone'] = DT.two('bl_stone', '#a7a9ad', '#83868c', 1.1, .9, .6, 3); M['black'] = mat('#17151a', .25, .6)
    q = M['balloon'] = mat('#ff2f3f', .12, .6); b = q.node_tree.nodes['Principled BSDF']; b.inputs['Coat Weight'].default_value = .6; b.inputs['Emission Color'].default_value = (*lin('#ff2a30'), 1); b.inputs['Emission Strength'].default_value = .18; return M
def boot_mesh(M, fake=False, lock=False):
    """right or left, the front looks to -y, the ground is z = -.25 (space of the ankle)"""
    I, K_ = (M['paint'], M['paintd']) if fake else (M['iron'], M['dark']); K = Kit('boot' + 'f' * fake + 'l' * lock); A = lambda sh, m, *a, **k: K.add(sh, m, T(*a, **k))
    A(B.rbox(1.12, 1.74, .20, .07, 2), K_, 0, -.22, -.15); A(B.rbox(1.06, 1.44, .50, .19, 3), I, 0, -.18, .10); K.add(ball(28), I, T(0, -.74, .06) @ Matrix.Diagonal((.53, .44, .36, 1))); A(B.rbox(1.04, 1.06, .80, .15, 3), I, 0, .02, .37); A(B.rbox(1.17, 1.19, .17, .07, 2), K_, 0, .02, .73); A(B.rbox(1.10, 1.12, .12, .05), K_, 0, .02, .34); A(B.rbox(.34, .09, .24, .04), M['gold'], 0, -.57, .34); A(cbox(.18, .06, .10), K_, 0, -.62, .34)
    for k in range(12): a = 2 * PI * k / 12 + .26; x, y = .60 * np.sign(math.cos(a)) * abs(math.cos(a)) ** .35, .02 + .61 * np.sign(math.sin(a)) * abs(math.sin(a)) ** .35; A(ball(10), M['gold'] if not fake else M['tape'], x, y, .73, s=.045)
    for k in range(7): u = (k - 3) / 3; A(ball(10), M['gold'] if not fake else M['tape'], u * .46, -.20 - .93 * math.sqrt(max(.05, 1 - (u * .82) ** 2)), -.15, s=.045)
    if fake: A(B.rbox(.16, .012, .62, .004), M['tape'], .30, -.515, .36, 0, .25); A(B.rbox(1.02, 1.04, .05, .02), M['card'], 0, .02, .82)
    if lock: A(B.rbox(.30, .14, .26, .05), M['gold'], .0, -.70, .14); K.add(torus(.10, .030, 16, 8), M['dark'], T(0, -.70, .30, PI / 2))
    return K.mesh()
_BM = {}
def _boot(M, fake, lock):
    k = (fake, lock)
    try: _BM[k].name
    except Exception: _BM[k] = boot_mesh(M, fake, lock)
    return _BM[k]
def vis(o, on): o.hide_render = not on or bool(o.get('off'))
def wear(k, M, fake=True, lock=False, sock=('#ff5148', '#fff6e8')):
    k.boots = {}; k.sock = {}; s1, s2 = mat(sock[0], .85, .1), mat(sock[1], .85, .1); hx = k.c.hip['R'].location.x; w = max(.60, hx); k.hx0 = hx; k.hx1 = w
    for side in 'LR':
        an = k.shoe[side]; [o.__setitem__('off', 1) for o in an.children_recursive]; [vis(o, True) for o in an.children_recursive]; o = obj(k.name + '_boot' + side, _boot(M, fake, lock), (0, 0, 0), (0, 0, 0), an); k.boots[side] = o; K = Kit(k.name + 'sock'); [K.add(B.rbox(.93, 1.10 if i < 2 else .94, .15, .06), (s1, s2)[i % 2], T(0, -.10 if i < 2 else 0, -.17 + .135 * i)) for i in range(5)]; q = K.make(); q.parent = an; q['off'] = 1; q.hide_render = True; k.sock[side] = q
    def on_(on, only='LR'):
        for side in 'LR':
            w_ = on if side in only else not on; k.boots[side]['off'] = int(not w_); k.sock[side]['off'] = int(w_); k.c.hip[side].location.x = (-1 if side == 'L' else 1) * (k.hx1 if w_ else k.hx0)
            for o in (k.boots[side], k.sock[side]): vis(o, True)
    k.boots_on = on_; on_(True); return k
def shin(v, bend=(0.0, 0.0)):
    v = dict(v); v['fL'] = -v.get('lL', 0) + v.get('kL', 0) + bend[0]; v['fR'] = -v.get('lR', 0) + v.get('kR', 0) + bend[1]; return v
def _phones(k, col):
    m = mat(col, .35, .5); [o.data.materials.__setitem__(0, m) for o in k.root.children_recursive if o.type in ('MESH', 'CURVE') and any(q in o.name for q in ('_band', '_cup')) and '_bandpad' not in o.name and o.data.materials]
UP = dict(willow=dict(shirt='#19b5a5', pants='#ffd21f', hair=('11', '#7a3b1c'), phones='#ff8a1f', scale=.98, skirt=True, lashes=True, lip='#e0483e', hp=(.86, 1.12)), wolf=dict(shirt='#e8476a', pants='#3b4a8c', phones='#ffd23f', scale=1.06, hat='#2c3f86', stache='#5a3216'), walt=dict(shirt='#2f86c9', pants='#7a4a2a', phones='#ffffff', scale=.94, hat='#c22b3a', stache='#f4f1ea'), woody=dict(shirt='#7b4fd0', pants='#2f5f3a', phones='#35c26b', scale=1.0, hat='#1f7a45', stache='#d9651e'),
          wanda=dict(shirt='#8d5be0', pants='#5b3fa8', hair=('02', '#d9d4e4'), phones='#ff6fa8', scale=.86, lashes=True, hp=(.84, 1.02)), wim=dict(shirt='#ff7a2f', pants='#2b6cb0', phones='#35c26b', scale=.72), wendy=dict(shirt='#ff5c9d', pants='#7a3fa8', hair=('16', '#b5481e'), phones='#3fa9f5', scale=.70, lashes=True, hp=(.92, 1.06)))
def headphones(k, col, R=.84, H=1.05):
    """headphones for somebody with hair: cups on the ears, the band goes over the hair"""
    m = mat(col, .35, .5); pd = mat('#2a2630', .6); K = Kit(k.name + '_hp2'); K.add(B.tube([(R * math.cos(a), .02, .62 + H * math.sin(a)) for a in np.linspace(.12, PI - .12, 19)], .075, 10), m, Matrix())
    for sx in (-1, 1): K.add(lathe([(0, .13), (.24, .13), (.31, .06), (.31, -.10), (0, -.10)], 28), m, T(sx * (R - .06), 0, .60, 0, sx * PI / 2)); K.add(lathe([(0, .05), (.27, .05), (.27, -.05), (0, -.05)], 24), pd, T(sx * (R - .18), 0, .60, 0, sx * PI / 2))
    o = K.make(); o.parent = k.neck; add_ink(o, .012); return o
def upper(n):
    s = UP[n]; hair = s.get('hair'); st = s.get('stache'); k = Kid('up_' + n, dict(skin='#ffd21f', shirt=s['shirt'], pants=s['pants'], logo='W', phones=not hair, shoes='#fdfaf2', sole='#ffffff', face='smile', brow='#e0b010' if st else '#4a2a12', lashes=s.get('lashes', False), lip=s.get('lip'), head=1.16), s['scale'])
    if hair: TF.add_hair(k, hair[0], hair[1]); headphones(k, s['phones'], *s['hp'])
    else: _phones(k, s['phones'])
    if s.get('skirt'): m = cloth(s['shirt'], n + '_skirt', folds=.5); k.sk = TF.skirt(k, n + '_skirt', m, .50, -1.10, .96, .53, 1.30, .92)
    if st:                                                                        # upside down this moustache looks like angry eyebrows ...
        m = mat(st, .7, .2)
        for sx in (-1, 1): K = Kit(n + '_st'); [K.add(ball(18), m, T(sx * (.10 + .33 * u), -.665 + .16 * u * u, .455 - .15 * u) @ Matrix.Diagonal((.115, .075, .090 * (1.08 - .55 * u), 1))) for u in np.linspace(0, 1, 7)]; o = K.make(); o.parent = k.neck; add_ink(o, .010)
    if s.get('hat'):                                                              # ... and the brim of the cap like an angry mouth
        m = cloth(s['hat'], n + '_cap'); dk = mat('#3a1015', .6, .2); loft(n + '_cap', [(1.10, .67, .67, 0), (1.13, .71, .71, 0), (1.32, .67, .67, 0), (1.46, .46, .46, 0), (1.50, .12, .12, 0)], m, k.neck, e=2.6, ink=.016); K = Kit(n + '_brim'); K.add(B.tube([(.62 * math.sin(a), -.60 - .20 * math.cos(a) ** 2, 1.13 - .125 * math.cos(a * 1.35) ** 2) for a in np.linspace(-1.05, 1.05, 21)], .060, 10), dk, Matrix()); o = K.make(); o.parent = k.neck
        for q in k.root.children_recursive:
            if '_band' in q.name: q['off'] = 1; q.hide_render = True
    F3.upgrade(k); return k
def baby(M):
    """Noob W as a baby: big head, small orange headphones, white suit with a W"""
    k = Kid('baby', dict(skin='#ffd21f', shirt='#f7fbff', pants='#f7fbff', logo='W', phones=True, shoes=None, face='smile', head=1.95, leg_w=.44, arm_w=.42, arms='shirt', sleeve=0), .34); F3.upgrade(k)
    for o in k.root.children_recursive:
        if o.name.startswith('baby_logo'): o.data.materials[0] = M['blue']
    return k
def sneaker(M, name='sneaker', letter=True):
    """a red shoe with a W on both sides; same space as the boots (ankle), front -y"""
    K = Kit(name); A = lambda sh, m, *a, **k: K.add(sh, m, T(*a, **k)); A(B.rbox(.98, 1.26, .15, .06, 2), M['white'], 0, -.10, -.175); A(B.rbox(.92, 1.16, .30, .13, 3), M['red'], 0, -.09, .0); A(B.rbox(.90, .74, .34, .13, 3), M['red'], 0, .10, .18); K.add(ball(24), M['white'], T(0, -.52, -.02) @ Matrix.Diagonal((.44, .20, .15, 1))); A(B.rbox(.40, .10, .40, .05, 2), M['white'], 0, -.27, .17, -.75); [A(B.rbox(.52, .07, .06, .02), M['white'], 0, -.44 + .10 * i, .15 + .07 * i, -.3) for i in range(3)]; A(B.rbox(.74, .58, .03, .01), M['black'], 0, .10, .345)
    e = empty(name + '_e'); o = K.make(); o.parent = e
    if letter: [text(name + '_w', 'W', (sx * .468, .13, .13), .40, M['white'], e, (PI / 2, 0, sx * PI / 2), .012) for sx in (-1, 1)]
    return e
def print_mat(name, draw, w, h, rough=.8): im = Image.new('RGB', (w, h)); draw(ImageDraw.Draw(im), im); return B.mk(name, img=B.bim(name, im), rough=rough, spec=.15)
def quad(name, w, h, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    me = D.meshes.new(name); me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap'); [setattr(uv.data[i], 'uv', c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m); return obj(name, me, loc, rot, parent)
class CardBoot:
    """Dad's boot from inside: painted cardboard, brown, open at the top, THIS SIDE UP on the sole"""
    def __init__(s, M):
        s.e = empty('cardboot'); K = Kit('cardboot'); A = lambda sh, m, *a, **k: K.add(sh, m, T(*a, **k)); g, c = M['paint'], M['card']
        for x, y, w, d in ((0, -.50, 1.06, .05), (0, .54, 1.06, .05), (-.51, .02, .05, 1.06), (.51, .02, .05, 1.06)): A(B.rbox(w, d, .86, .02), g, x, y, .38); ix, iy = x * .93, .02 + (y - .02) * .93; A(B.rbox(max(.03, w - .10), max(.03, d - .10), .84, .01), c, ix, iy, .39)
        for k in range(26): u = k / 25; A(cbox(.030, .055, .02), c, -.50 + u, -.50, .82); A(cbox(.030, .055, .02), c, -.50 + u, .54, .82)
        A(B.rbox(1.06, .98, .48, .12, 2), g, 0, -.62, .06); A(B.rbox(1.12, 1.74, .10, .03), c, 0, -.22, -.17); A(B.rbox(.30, .02, .70, .006), M['tape'], .22, -.533, .36, 0, .3); A(B.rbox(.26, 1.0, .02, .006), M['tape'], -.20, -.62, .305, 0, 0, .2); s.o = K.make(); s.o.parent = s.e
        def d(q, im):
            q.rectangle((0, 0, 512, 800), fill='#c89a63'); f = ImageFont.truetype(FONT, 92)
            for i, t in enumerate(('THIS', 'SIDE', 'UP')): q.text((256 - q.textlength(t, font=f) / 2, 60 + i * 100), t, font=f, fill='#7a2a1c')
            for cx in (150, 362): q.polygon([(cx, 400), (cx + 80, 510), (cx + 32, 510), (cx + 32, 690), (cx - 32, 690), (cx - 32, 510), (cx - 80, 510)], fill='#7a2a1c')
            q.rectangle((40, 726, 472, 740), fill='#7a2a1c')
        s.p = quad('thisside', 1.02, 1.6, print_mat('thisside', d, 512, 800), s.e, (0, -.22, -.226), (PI / 2, 0, 0)); s.all = [s.o, s.p]
class Dog:
    """Biscuit: small white and brown block dog with four little boots"""
    def __init__(s, M, k=.62):
        s.e = empty('dog'); w, b_, dk = DT.two('dogw', '#fff7ea', '#f3e4cd', 1.5, .95, .6, 18), DT.two('dogb', '#a8693a', '#8f5429', 1.5, .95, .6, 18), M['black']; s.e.scale = (k,) * 3; s.b = empty('dog_b', (0, 0, 1.15), s.e); ob = lambda n, sh, m, loc=(0, 0, 0), p=None, rot=(0, 0, 0): (lambda K: (K.add(sh, m, Matrix()), add_ink(o := K.make(), .02), setattr(o, 'parent', p or s.b), setattr(o, 'location', loc), setattr(o, 'rotation_euler', rot), o)[-1])(Kit('dog_' + n)); s.ob = ob
        ob('body', B.rbox(1.15, 2.1, 1.0, .34, 4), w); ob('patch', B.rbox(1.18, .95, .72, .30, 4), b_, (0, .42, .18)); s.h = empty('dog_h', (0, -1.05, .62), s.b); ob('head', B.rbox(1.18, 1.0, 1.02, .30, 4), w, (0, -.18, .28), s.h); ob('muz', B.rbox(.72, .56, .46, .20, 4), w, (0, -.80, .06), s.h); ob('nose', (ball(16)[0] * .13, ball(16)[1]), dk, (0, -1.10, .22), s.h)
        s.ear = [ob('ear', B.rbox(.42, .16, .78, .08, 2), b_, (sx * .60, -.10, .46), s.h, (0, sx * .30, 0)) for sx in (-1, 1)]; ob('spot', (ball(16)[0] * np.array((.27, .10, .30)), ball(16)[1]), b_, (.28, -.62, .50), s.h)
        for sx in (-1, 1): ob('eye', (ball(16)[0] * np.array((.12, .07, .15)), ball(16)[1]), dk, (sx * .27, -.69, .48), s.h); ob('glint', (ball(8)[0] * .042, ball(8)[1]), M['white'], (sx * .27 + .03, -.76, .54), s.h)
        s.tail = empty('dog_t', (0, 1.0, .34), s.b); ob('tail', B.rbox(.24, .24, .85, .10, 3), b_, (0, .06, .38), s.tail); s.leg = []; bm = _boot(M, True, False)
        for x, y in ((-.36, -.68), (.36, -.68), (-.36, .70), (.36, .70)):
            l = empty('dog_l', (x, y, -.30), s.b); ob('leg', B.rbox(.36, .38, .72, .10, 2), w, (0, 0, -.26), l); o = obj('dog_boot', bm, (0, 0, -.68), (0, 0, 0), l); o.scale = (.44, .44, .50); s.leg.append(l)
        s.mouth = empty('dog_m', (0, -1.02, -.10), s.h); s.all = [o for o in s.e.children_recursive]
    def pose(s, p, rz, t, run=0.0, up=0.0, yaw=0.0, wag=1.0, f=2.6):
        s.e.location = p; s.e.rotation_euler = (0, 0, rz); a = 2 * PI * f * t; s.b.location.z = 1.15 + run * .10 * abs(math.sin(a)); s.b.rotation_euler = (run * .07 * math.sin(a), 0, 0); s.h.rotation_euler = (-up + run * .06 * math.sin(a + 1), .05 * math.sin(t * 1.3), yaw); s.tail.rotation_euler = (-.5, .55 * wag * math.sin(t * 15), 0); [setattr(e, 'rotation_euler', (0, sx * (.30 + run * .5 * max(0, math.sin(a))), 0)) for e, sx in zip(s.ear, (-1, 1))]
        for i, l in enumerate(s.leg): l.rotation_euler = (run * .75 * math.sin(a + (0, PI, PI, 0)[i]), 0, 0)
class Parcel:
    """from up there: a red balloon with a box. For us the balloon is below and the box floats above it"""
    def __init__(s, M, name='parcel'):
        s.e = empty(name); K = Kit(name + '_box'); K.add(B.rbox(1.7, 1.7, 1.25, .05), M['kraft'], T()); [K.add(B.rbox(*q, .02), M['red'], T()) for q in ((.24, 1.73, 1.28), (1.73, .24, 1.28))]; K.add(torus(.24, .07, 16, 8), M['red'], T(-.22, 0, -.80, PI / 2, .5)); K.add(torus(.24, .07, 16, 8), M['red'], T(.22, 0, -.80, PI / 2, -.5)); s.box = K.make(); s.box.parent = s.e; s.lt = []
        for rz, (x, y) in ((0, (-.45, -.856)), (PI, (.45, .856))): c = quad(name + '_lab', .70, .82, M['white'], s.e, (x, y, .02), (0, 0, rz)); t = text(name + '_M', 'W', (x, y + (-.012 if rz == 0 else .012), .02), .80, M['blue'], s.e, (PI / 2, PI, rz), .008); s.lt += [c, t]
        for o in s.lt[1::2]: o.data.align_y = 'CENTER'
        s.name = name
        s.st = D.objects.new(name + '_string', D.meshes.new(name + '_string')); bpy.context.scene.collection.objects.link(s.st); s.st.data.materials.append(M['white']); K = Kit(name + '_bal'); V, F = ball(32); V = V.copy(); V[:, 2] = np.where(V[:, 2] > 0, V[:, 2] * 1.22, V[:, 2] * 1.05); V[:, :2] *= (1 - .10 * np.clip(V[:, 2:3], 0, 2)); K.add((V, F), M['balloon'], T(0, 0, 0, 0, 0, 0, 1.25)); K.add(lathe([(0, .16), (.10, .16), (.05, 0), (.14, -.12), (0, -.12)], 12), M['balloon'], T(0, 0, 1.58, PI)); s.ba = K.make(); s.all = [s.box, s.st, s.ba] + s.lt
    def set(s, p, T_=0.0, L=3.4, rz=0.0, sway=1.0, flip=False):
        """p = the box. flip: the right way round (scenes in the town above)"""
        p = Vector(p); g = -1 if not flip else 1; q = p + Vector((sway * .45 * math.sin(T_ * 1.3), sway * .35 * math.sin(T_ * 1.0 + 1), g * L)); s.e.location = p; s.e.rotation_euler = (PI * flip + .05 * math.sin(T_ * 1.7), .06 * math.sin(T_ * 1.2), rz); s.ba.location = q; s.ba.rotation_euler = (PI if flip else 0, 0, 0); s.ba.rotation_euler.x += .10 * math.sin(T_ * 1.1); a = p + Vector((0, 0, g * .75)); b = q - Vector((0, 0, g * 1.72)); V = []; n = 10
        for i in range(n + 1): u = i / n; c = a.lerp(b, u) + Vector((.10 * math.sin(u * PI + T_), .06 * math.sin(u * 5 + T_ * 1.3) * math.sin(u * PI), 0)); V += [c + Vector((.022 * math.cos(k * 2 * PI / 5), .022 * math.sin(k * 2 * PI / 5), 0)) for k in range(5)]
        me = s.st.data; me.clear_geometry(); me.from_pydata(V, [], [(5 * i + k, 5 * i + (k + 1) % 5, 5 * i + 5 + (k + 1) % 5, 5 * i + 5 + k) for i in range(n) for k in range(5)]); me.update()
def crowd(c, on): [vis(o, on) for o in c.root.children_recursive]
