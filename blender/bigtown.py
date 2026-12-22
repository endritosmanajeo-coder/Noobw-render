# NOOB W'S TOWN (22 Dec 2026): one big sunny town for many episodes. Main street along +Y (road x -7..7, pavement to +-11.2, houses behind), town square and vista at the end.
#   H = bigtown.build(signs=[...]) -> H['doors'][k] (rotation_euler.z: 0 = shut, 1.75 = wide open), H['win'][k]['lit'] = 0..1 (window light of house k),
#   H['lamps'][k] (object 'lit' + ['light']), H['cars'][k] (empties, can fly), H['trees'], H['sun'], mood(H, 'day'|'gold'|'dusk'|'night' or a blend 0..3)
import bedroom as B; from bedroom import *; from bedroom import _st, _el, _noise, _hx, _grad
from PIL import ImageFont
import toon as TN
FONT = '/root/.fonts/LuckiestGuy-Regular.ttf'
def fnt(s): return ImageFont.truetype(FONT, s)
# ---------------------------------------------------------------- materials
def _nodes(name, rough=.8, spec=.25):
    x = D.materials.new('bt_' + name); x.use_nodes = True; nt = x.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec; return x, nt, b
def _n(nt, kind, **kw):
    n = nt.nodes.new('ShaderNode' + kind)
    for k, v in kw.items():
        if hasattr(n, k): setattr(n, k, v)
        else: n.inputs[k.replace('_', ' ')].default_value = v
    return n
def tiles(name, c1, c2, mortar, w, h, ms=.035, rough=.85, bump=.35, offset=.5, spec=.25, dirt=.18, squash=1.0):
    """bricks, roof tiles, paving, planks: laid in the uv of the shape (uv = world units)"""
    x, nt, b = _nodes(name, rough, spec); L = nt.links.new; uv = _n(nt, 'TexCoord'); br = _n(nt, 'TexBrick'); br.offset = offset; br.squash = squash
    I = br.inputs; I['Scale'].default_value = 1.0; I['Brick Width'].default_value = w; I['Row Height'].default_value = h; I['Mortar Size'].default_value = ms; I['Mortar Smooth'].default_value = .25; I['Bias'].default_value = 0.0
    for k, c in (('Color1', c1), ('Color2', c2), ('Mortar', mortar)): I[k].default_value = (*lin(c), 1)
    L(uv.outputs['UV'], I['Vector']); no = _n(nt, 'TexNoise'); no.inputs['Scale'].default_value = .55; no.inputs['Detail'].default_value = 5; g = _n(nt, 'NewGeometry'); L(g.outputs['Position'], no.inputs['Vector'])
    r = _n(nt, 'MapRange'); r.inputs['From Min'].default_value = .3; r.inputs['From Max'].default_value = .7; r.inputs['To Min'].default_value = 1 - dirt; r.inputs['To Max'].default_value = 1 + dirt * .6; L(no.outputs['Fac'], r.inputs['Value'])
    mu = _n(nt, 'VectorMath'); mu.operation = 'SCALE'; L(br.outputs['Color'], mu.inputs[0]); L(r.outputs['Result'], mu.inputs['Scale']); L(mu.outputs['Vector'], b.inputs['Base Color'])
    bu = _n(nt, 'Bump'); bu.inputs['Strength'].default_value = bump; bu.inputs['Distance'].default_value = .08; bu.invert = True; L(br.outputs['Fac'], bu.inputs['Height']); L(bu.outputs['Normal'], b.inputs['Normal']); x['uvs'] = 1.0; return x
def rough_(name, c1, c2, scale=.6, detail=6, rough=.9, bump=.25, bs=9.0, spec=.2):
    """plaster, asphalt, grass, bark: two colours clouded into each other in world space, fine bumps"""
    x, nt, b = _nodes(name, rough, spec); L = nt.links.new; g = _n(nt, 'NewGeometry'); no = _n(nt, 'TexNoise'); no.inputs['Scale'].default_value = scale; no.inputs['Detail'].default_value = detail; L(g.outputs['Position'], no.inputs['Vector'])
    r = _n(nt, 'ValToRGB'); e = r.color_ramp.elements; e[0].position, e[1].position = .32, .68; e[0].color = (*lin(c1), 1); e[1].color = (*lin(c2), 1); L(no.outputs['Fac'], r.inputs['Fac']); L(r.outputs['Color'], b.inputs['Base Color'])
    if bump: n2 = _n(nt, 'TexNoise'); n2.inputs['Scale'].default_value = bs; n2.inputs['Detail'].default_value = 4; L(g.outputs['Position'], n2.inputs['Vector']); bu = _n(nt, 'Bump'); bu.inputs['Strength'].default_value = bump; bu.inputs['Distance'].default_value = .05; L(n2.outputs['Fac'], bu.inputs['Height']); L(bu.outputs['Normal'], b.inputs['Normal'])
    x['uvs'] = 1.0; return x
def lit(name, base, glow, k, rough=.08, spec=.6, img=None):
    """glass or lantern: how strongly it glows is the OBJECT property 'lit' (0..1)"""
    x, nt, b = _nodes(name, rough, spec); L = nt.links.new; b.inputs['Base Color'].default_value = (*lin(base), 1); at = _n(nt, 'Attribute'); at.attribute_type = 'OBJECT'; at.attribute_name = 'lit'; mu = _n(nt, 'Math'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = k
    L(at.outputs['Fac'], mu.inputs[0]); L(mu.outputs[0], b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (*lin(glow), 1); x['uvs'] = 1.0; return x
def t_text(s, bg, fg, w=1024, h=192, edge='#fff4dc'):
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); d.rounded_rectangle([10, 10, w - 10, h - 10], 30, outline=edge, width=8); f = fnt(130)
    while d.textlength(s, font=f) > w - 90: f = fnt(f.size - 6)
    d.text((w / 2, h / 2 + 8), s, font=f, fill=fg, anchor='mm'); return im
def t_shelf(kind, seed=1):
    """what stands in the shop window"""
    W, Hh = 640, 400; r = random.Random(seed); im = _grad(W, Hh, '#ffe9bd', '#f6bd72'); d = ImageDraw.Draw(im)
    for y in (135, 265, 392): d.rectangle([0, y, W, y + 12], fill='#8a5330'); d.rectangle([0, y + 12, W, y + 20], fill='#5e3520')
    P = ['#e2483d', '#f2b632', '#3f8fd6', '#58b368', '#f08bb0', '#8c62c4', '#fff6e4', '#f08a2c']
    for row, y in enumerate((135, 265, 392)):
        x = 26
        while x < W - 60:
            c = r.choice(P); w = r.randint(48, 86); h = r.randint(46, 96)
            if kind == 'pillow': d.rounded_rectangle([x, y - h * .8, x + w * 1.25, y], 24, fill=c, outline='#fff6e4', width=5); w *= 1.25
            elif kind == 'bread': d.ellipse([x, y - h * .62, x + w, y + 6], fill=r.choice(['#c9813c', '#d99a4e', '#b36a2c'])); [d.line([(x + w * k, y - h * .5), (x + w * (k + .1), y - 10)], fill='#f2cf94', width=5) for k in (.3, .5, .7)]
            elif kind == 'book': w = r.randint(16, 30); d.rectangle([x, y - h, x + w, y], fill=c); d.rectangle([x + 4, y - h * .8, x + w - 4, y - h * .7], fill='#fff6e4')
            elif kind == 'sock': d.rounded_rectangle([x + 10, y - h, x + 36, y - 8], 10, fill=c); d.rounded_rectangle([x + 10, y - 30, x + 66, y - 4], 14, fill=c); d.rectangle([x + 10, y - h, x + 36, y - h + 14], fill='#fff6e4')
            elif kind == 'cake': d.rounded_rectangle([x, y - h * .55, x + w, y], 8, fill=c); d.ellipse([x - 4, y - h * .55 - 12, x + w + 4, y - h * .55 + 14], fill='#fff6e4'); _el(d, x + w / 2, y - h * .55 - 14, 9, fill='#e2483d')
            else: _el(d, x + w / 2, y - 26, 26, fill=c); _el(d, x + w / 2, y - 62, 20, fill=c); [_el(d, x + w / 2 + q * 15, y - 80, 8, fill=c) for q in (-1, 1)]; [_el(d, x + w / 2 + q * 7, y - 64, 3, fill='#2a2030') for q in (-1, 1)]
            x += w + r.randint(8, 22)
    return im
def t_stripes(a, b, n=8): im = Image.new('RGB', (512, 64), a); d = ImageDraw.Draw(im); [d.rectangle([i * 512 / n, 0, (i + .5) * 512 / n, 64], fill=b) for i in range(n)]; return im
def t_leaf():
    N = 256; r = random.Random(3); im = Image.new('RGB', (N, N), '#3f8f3e'); d = ImageDraw.Draw(im)
    for _ in range(520): x, y, a = r.randrange(N), r.randrange(N), r.uniform(0, 3.1); c = r.choice(['#2f7a35', '#4da24a', '#67b954', '#3a8a3c', '#86c95f']); dx, dy = 13 * math.cos(a), 13 * math.sin(a); d.polygon([(x - dx, y - dy), (x + dy * .4, y - dx * .4), (x + dx, y + dy), (x - dy * .4, y + dx * .4)], fill=c)
    return im
WALLS = {'red': ('#b5553f', '#a24836', '#d8c6ae'), 'ochre': ('#d39a4e', '#c58a40', '#e9d9b8'), 'blue': ('#5f86ad', '#54799f', '#d5dfe6'), 'white': ('#e9e2d2', '#ddd5c2', '#bdb49f'), 'green': ('#7fa67a', '#73996e', '#dbe4cf'), 'pink': ('#dd8f86', '#d08078', '#f0dccf')}
def materials():
    m = {}
    for k, (a, b, c) in WALLS.items(): m['brick_' + k] = tiles('brick_' + k, a, b, c, 1.05, .42)
    for k, a, b in (('cream', '#efe0c0', '#e2cfa8'), ('mint', '#a9d8c4', '#97c9b4'), ('peach', '#f3b590', '#e7a37c'), ('sky', '#9cc6e6', '#89b6d9'), ('rose', '#eda2a8', '#df9097'), ('lemon', '#f4d678', '#e8c661'), ('lilac', '#c3aede', '#b49dd2')): m['pl_' + k] = rough_('pl_' + k, a, b, .35, 5, .88, .12, 6)
    m['roof_r'] = tiles('roof_r', '#b4503a', '#9b4030', '#6e2c22', .95, .72, .05, .75, .9); m['roof_b'] = tiles('roof_b', '#4d6784', '#40576f', '#2c3d50', .95, .72, .05, .7, .9); m['roof_g'] = tiles('roof_g', '#5b7f5c', '#4b6c4e', '#334c37', .95, .72, .05, .75, .9)
    m['pave'] = tiles('pave', '#c9bfae', '#bcb09d', '#8f8576', 1.6, 1.6, .035, .82, .35, 0.0); m['asphalt'] = rough_('asphalt', '#5a5c63', '#6a6c72', .22, 7, .82, .35, 14, .3); m['curb'] = rough_('curb', '#d8d0c0', '#c7bdab', .8, 4, .8, .2); m['stone'] = rough_('stone', '#e6dcc8', '#d6cab2', .7, 4, .75, .12)
    m['grass'] = rough_('grass', '#6fae4a', '#8cc55a', .10, 6, .95, .5, 5); m['bark'] = rough_('bark', '#7a5236', '#5d3d28', 1.2, 5, .95, .5, 6); m['earth'] = rough_('earth', '#6f4c33', '#8a6343', .5, 6, .97, .6, 4); m['line'] = mk('line', '#f6f1e2', .7); m['leaf'] = mk('leaf', img=bim('leaf', t_leaf()), rough=.75, spec=.2, uvs=2.2)
    g = B.bim('grain2', B.t_grain(), True); w = dict(img=g, uvs=.25, shift=True); m['wood'] = mk('btwood', ramp=('#6b3c20', '#b9774a'), rough=.55, **w); m['beam'] = mk('beam', ramp=('#3f2619', '#6b452d'), rough=.7, **w); m['trim'] = mk('trim', '#fbf4e4', .5, .35)
    for n, c in dict(red='#d9443a', orange='#ee8530', yellow='#f5c23a', green='#4fa35a', blue='#3a7fcb', teal='#23939a', navy='#2c4470', pink='#ef8cab', white='#f7f1e3', black='#23212b', grey='#9298a5', mint='#74cdb3', purple='#8a5fc2').items(): m[n] = mk('bt_' + n, c, .42, .4)
    for n in ('red', 'yellow', 'blue', 'mint', 'white', 'orange', 'pink'): m['car_' + n] = mk('car_' + n, {'red': '#d8382f', 'yellow': '#f6bd2c', 'blue': '#2f78c9', 'mint': '#5cc4ab', 'white': '#f3eee2', 'orange': '#ef7d2b', 'pink': '#ee86a8'}[n], .22, .55)
    m['steel'] = mk('btsteel', '#c9ced8', .28, .5, .85); m['glass'] = lit('glass', '#2a3f55', '#ffc56e', 1.7); m['cglass'] = mk('cglass', '#22303f', .08, .65); m['lamp'] = lit('lampglass', '#fff1cf', '#ffc766', 7.0, .3); m['hall'] = mk('bthall', '#ffc87a', .8, .1, emit=1.2)
    for k, a, b in (('r', '#d9443a', '#fbf4e4'), ('g', '#3f9a62', '#fbf4e4'), ('b', '#3a7fcb', '#fbf4e4'), ('y', '#f2b632', '#fbf4e4')): m['awn_' + k] = mk('awn_' + k, img=bim('awn_' + k, t_stripes(a, b)), rough=.85)
    return m
# ---------------------------------------------------------------- parts of a house (front looks to -y, foot at z = 0)
class House:
    def __init__(s, H, k, M0, W, m): s.H, s.k, s.M0, s.W, s.m = H, k, M0, W, m; s.K = Kit(f'house{k}'); s.G = Kit(f'house{k}_glass'); s.A = on_(s.K, M0); s.g = on_(s.G, M0); s.r = random.Random(100 + k)
    def window(s, x, z, w=2.3, h=3.3, trim='trim', shutter=None, box=False, arch=False):
        m = s.m; A = s.A; A(rbox(w + .55, .34, h + .55, .07, 1), m[trim], x, -.05, z); s.g(cbox(w, .06, h), m['glass'], x, -.235, z); A(rbox(.15, .14, h, .03, 1), m[trim], x, -.26, z); A(rbox(w, .14, .15, .03, 1), m[trim], x, -.26, z + h * .14)
        A(rbox(w + 1.0, .66, .24, .05, 1), m['stone'], x, -.22, z - h / 2 - .36); A(rbox(w + .85, .46, .34, .06, 1), m['stone'], x, -.12, z + h / 2 + .42)
        if shutter:
            for q in (-1, 1):
                X = x + q * (w * .74 + .30); A(rbox(w * .46, .16, h + .35, .04, 1), m[shutter], X, -.13, z); [A(rbox(w * .36, .08, .16, .02, 1), m[shutter], X, -.23, z - h * .38 + i * h * .125) for i in range(7)]
        if box:
            A(rbox(w + .5, .75, .55, .08, 1), m['wood'], x, -.72, z - h / 2 - .12)
            for i in range(8): u = (i + .5) / 8 - .5; A(ball(10), m['leaf'], x + u * (w + .3), -.76, z - h / 2 + .20, s=(.24, .28, .24)); A(ball(8), m[s.r.choice(['red', 'pink', 'yellow', 'white'])], x + u * (w + .3) + .08, -.90, z - h / 2 + .38 + .1 * (i % 2), s=.13)
    def door(s, x, w=3.0, h=6.3, col='red', z0=.42, hinge=-1):
        m = s.m; A = s.A; A(rbox(w + .9, .5, h + .55, .08, 1), m['trim'], x, -.10, z0 + h / 2 + .12); A(cbox(w, .05, h), m['hall'], x, -.36, z0 + h / 2); A(rbox(w + 2.0, 1.9, .42, .08, 1), m['stone'], x, -1.0, .21)
        e = empty(f'bt_door{s.k}', (0, 0, 0)); e.matrix_world = s.M0 @ T(x + hinge * w / 2, -.44, z0); k = Kit(f'door{s.k}'); q = -hinge; a = on_(k, T(q * w / 2, 0, h / 2)); a(rbox(w - .06, .20, h - .06, .05, 1), m[col])
        for zz, hh in ((-h * .27, h * .32), (h * .02, h * .12)): a(rbox(w * .72, .10, hh, .05, 2), m[col], 0, -.12, zz)
        a(cbox(w * .66, .03, h * .26), m['cglass'], 0, -.115, h * .30); a(rbox(.10, .06, h * .26, .02, 1), m[col], 0, -.14, h * .30); a(ball(12), m['steel'], q * w * .36, -.24, -h * .06, s=.15); k.make(e); s.H['doors'][s.k] = e
        A(tube(curve([(x + w * .5 + .75, 0, h * .92), (x + w * .5 + .75, -.7, h * .98), (x + w * .5 + .75, -.95, h * .90)], 5), .06, 8), m['black']); s.g(ball(14), m['lamp'], x + w * .5 + .75, -.95, h * .82, s=(.26, .26, .34))
    def gable(s, H0, over=.9, roof='roof_r', pitch=.62, wall=None, win=True, trim='trim'):
        W, D_ = s.W, s.D_; g = W / 2 * pitch; m = s.m; A = s.A; A(prism([(-W / 2, 0), (W / 2, 0), (0, g)], .5, .02, 1, back=True), m[wall], 0, .25, H0); a = math.atan2(g, W / 2); Ls = math.hypot(g, W / 2) + over
        for q in (-1, 1):
            cx = q * (W / 4 + over * .5 * math.cos(a)); cz = H0 + g / 2 - over * .5 * math.sin(a) + .16; A(rbox(round(Ls, 3), D_ + 1.3, .34, .08, 1, g=1), m[roof], cx, D_ / 2 - .2, cz, ry=q * a)
            A(rbox(round(Ls, 3), .30, .62, .06, 1), m[trim], cx, -.92, cz - .05, ry=q * a)
        A(rbox(.5, D_ + 1.4, .4, .15, 2), m[roof], 0, D_ / 2 - .2, H0 + g + .32)
        if win: s.window(0, H0 + g * .34, 1.7, 2.2, trim)
        s.top = H0 + g
    def flat(s, H0, col='trim', roof='grey'):
        W, D_ = s.W, s.D_; m = s.m; A = s.A; P = [(0.0, 0), (.25, .05), (.30, .35), (.55, .55), (.62, .95), (.80, 1.05), (.80, 1.35), (0, 1.35)]; A(mold(P, W + .3), m[col], 0, 0, H0 - .4)
        n = int(W / 1.5); [A(rbox(.42, .55, .55, .06, 1), m[col], (i + .5) * W / n - W / 2, -.32, H0 - .75) for i in range(n)]; A(rbox(W + .1, .5, 1.5, .08, 1), m[col], 0, .15, H0 + 1.5); A(cbox(W - .2, D_ - .3, .1), m[roof], 0, D_ / 2, H0 + .9)
        c = s.r.uniform(-.3, .3) * W; A(rbox(1.7, 1.7, 3.4, .1, 1), m['brick_red'], c, D_ * .55, H0 + 2.4); A(rbox(2.0, 2.0, .4, .08, 1), m['stone'], c, D_ * .55, H0 + 4.2); s.top = H0 + 2.2
    def shop(s, sign, kind, wood='green', awn='r', H1=8.2, side=0):
        W = s.W; m = s.m; A = s.A; w = W - 1.0; A(rbox(w, .7, H1 - .2, .10, 1), m[wood], 0, -.12, H1 / 2); dw = 3.0; gw = (w - dw - 2.2) / 2; key = f'shelf_{kind}'
        if key not in m: m[key] = mk(key, img=bim(key, t_shelf(kind, len(kind))), rough=.5, spec=.4); nt = m[key].node_tree; b = nt.nodes['Principled BSDF']; nt.links.new(next(n for n in nt.nodes if n.type == 'TEX_IMAGE').outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .35
        for q in (-1, 1):
            X = q * (dw / 2 + .5 + gw / 2); A(rbox(gw + .4, .30, 4.9, .08, 1), m['trim'], X, -.42, 4.05); A(card(gw, 4.5), m[key], X, -.585, 4.05); A(rbox(gw + .2, .36, 1.1, .08, 1), m[wood], X, -.45, 1.0)
        s.door(0, dw, 5.9, s.r.choice(['red', 'yellow', 'blue', 'teal']), .42)
        k = 'sign_' + sign
        if k not in m: c = {'green': '#2f6b4a', 'red': '#9c2f2a', 'navy': '#2c4470', 'purple': '#6a4697', 'teal': '#1d7076', 'orange': '#c05f1c', 'blue': '#2a5c9b'}.get(wood, '#5a3a24'); m[k] = mk(k, img=bim(k, t_text(sign, c, '#ffe9a8')), rough=.5)
        A(rbox(w, .55, 1.9, .12, 2), m[wood], 0, -.42, H1 + .75); A(card(w - .6, 1.55), m[k], 0, -.70, H1 + .75)
        n = 24; P = [[((i / n - .5) * w, -.45 - 3.1 * u, 7.35 - 1.5 * u ** 1.25 - (.16 * abs(math.sin(i * math.pi / 2 * .5)) if j == 5 else 0)) for j, u in enumerate((0, .25, .5, .75, .99, 1.0))] for i in range(n + 1)]; P = [[(x_, y_, z_ - (.55 if j == 5 else 0)) for j, (x_, y_, z_) in enumerate(q)] for q in P]
        A(grid(P, uv=(1, 1)), m['awn_' + awn]); P2 = [[(x_, y_ + .02, z_ - .05) for x_, y_, z_ in q[::-1]] for q in P]; A(grid(P2, uv=(1, 1)), m['awn_' + awn]); s.H1 = H1 + 1.7
    def sign(s, x, z, icon, col='wood'):
        """a little board that hangs over the pavement, readable when you look down the street"""
        m = s.m; A = s.A; A(tube([(x, 0, z + 1.6), (x, -2.9, z + 1.6)], .08, 8), m['black']); A(tube(curve([(x, 0, z + .3), (x, -1.1, z + .7), (x, -1.9, z + 1.55)], 5), .05, 6), m['black']); A(rbox(.26, 2.3, 2.3, .25, 2), m[col], x, -1.75, z + .1)
        k = 'icon_' + icon
        if k not in m: im = Image.new('RGB', (256, 256), '#fbeecb'); d = ImageDraw.Draw(im); B_ = dict(pillow='#5b8fd0', bread='#c9813c', book='#c23f38', sock='#3f9a62', cake='#ef8cab', toy='#8a5fc2'); c = B_.get(icon, '#333333'); {'pillow': lambda: d.rounded_rectangle([40, 70, 216, 186], 40, fill=c), 'bread': lambda: d.ellipse([34, 74, 222, 184], fill=c), 'book': lambda: (d.rectangle([54, 50, 202, 206], fill=c), d.rectangle([74, 50, 84, 206], fill='#fbeecb')), 'sock': lambda: (d.rounded_rectangle([90, 40, 140, 180], 14, fill=c), d.rounded_rectangle([90, 140, 210, 200], 26, fill=c)), 'cake': lambda: (d.rectangle([54, 120, 202, 200], fill=c), d.ellipse([44, 92, 212, 148], fill='#ffffff'), _el(d, 128, 84, 16, fill='#d9443a')), 'toy': lambda: (_el(d, 128, 150, 56, fill=c), _el(d, 128, 88, 40, fill=c), _el(d, 98, 56, 16, fill=c), _el(d, 158, 56, 16, fill=c))}.get(icon, lambda: None)(); m[k] = mk(k, img=bim(k, im), rough=.6)
        for q in (-1, 1): A(card(1.9, 1.9), m[k], x + q * .125, -1.75, z + .1, rz=q * PI / 2)
    def make(s):
        o = s.G.make() if s.G.nv else None; k = s.K.make(); M = s.M0 @ T(0, s.D_ / 2, 0); e = empty(f'bt_house{s.k}', (0, 0, 0)); e.rotation_mode = 'QUATERNION'; e.matrix_world = M; s.parts = [q for q in (k, o, s.H['doors'].get(s.k)) if q is not None] + getattr(s, 'extra', [])
        for q in s.parts: q.parent = e; q.matrix_parent_inverse = M.inverted()
        if o: o['lit'] = 0.0; s.H['win'][s.k] = o
        s.H['house'][s.k] = dict(e=e, M=M, W=s.W, D=s.D_, top=s.top, o=s); return s
def house(H, k, side, y, W, floors, style, col, m, roof='roof_r', shop=None, D_=13.0, x0=11.3, shutter=None, icon=None, fh=6.6):
    """side -1 = left of the street, +1 = right"""
    M0 = T(side * x0, y, 0, rz=(PI / 2 if side < 0 else -PI / 2)); h = House(H, k, M0, W, m); h.D_ = D_; H1 = 9.9 if shop else 0.0; HH = (H1 if shop else 1.0) + floors * fh; wall = ('brick_' if style == 'brick' else 'pl_') + col
    h.K.add(cbox(W, D_, HH), m[wall], M0 @ T(0, D_ / 2, HH / 2)); A = h.A
    if style == 'timber':
        for x in np.linspace(-W / 2 + .2, W / 2 - .2, 5): A(rbox(.42, .22, HH - H1, .04, 1), m['beam'], float(x), -.08, (HH + H1) / 2)
        for f in range(floors + 1): A(rbox(W + .1, .26, .48, .04, 1), m['beam'], 0, -.10, H1 + f * fh * ((HH - H1) / (floors * fh)) + (.2 if f == 0 else -.1))
        for x in (-W * .37, W * .37): [A(rbox(.32, .18, fh * .95, .04, 1), m['beam'], x, -.07, H1 + (f + .5) * fh, ry=.5 * (1 if x > 0 else -1)) for f in range(floors)]
    else:
        A(rbox(W + .16, .4, .5, .06, 1), m['stone'], 0, -.10, H1 + .1 if shop else .8)
        for q in (-1, 1): [A(rbox(.9 if i % 2 else 1.25, .22, .74, .05, 1), m['stone'], q * (W / 2 - (.36 if i % 2 else .52)), -.05, H1 + .8 + i * .84) for i in range(int((HH - H1 - 1) / .84))] if style == 'brick' else None
    if shop: h.shop(*shop); 
    n = 2 if W < 11 else 3; xs = [(i - (n - 1) / 2) * W / (n + .15) for i in range(n)]
    for f in range(floors):
        for i, x in enumerate(xs):
            if not shop and f == 0 and i == (n // 2): h.door(x, 3.0, 6.0, h.r.choice(['red', 'blue', 'yellow', 'teal', 'green'])); continue
            h.window(x, H1 + (f + .52) * fh + (.6 if not shop else 0), 2.2, 3.2, 'trim', shutter, box=(f == (0 if shop else 1) and (i + k) % 2 == 0))
    if style == 'brick': h.flat(HH, 'trim' if k % 2 else 'stone')
    else: h.gable(HH, roof=roof, wall=wall)
    A0 = h.A; g0 = h.g
    for q, WW, base in ((-1, D_, T(-W / 2, D_ / 2, 0, rz=-PI / 2)), (1, D_, T(W / 2, D_ / 2, 0, rz=PI / 2)), (0, W, T(0, D_, 0, rz=PI))):
        h.A = on_(h.K, M0 @ base); h.g = on_(h.G, M0 @ base)
        for f in range(floors + (1 if shop else 0)):
            zc = (f + .55) * fh + (.6 if not shop else 0) if not shop else (5.0 if f == 0 else H1 + (f - .48) * fh)
            for x in ((-WW * .24, WW * .24) if (f + k) % 3 else (0.0,)): h.window(x, zc, 2.0, 3.0, 'trim', shutter if q == 0 else None)
        if style != 'brick': h.A(rbox(WW + .1, .22, .42, .04, 1), m['beam' if style == 'timber' else 'trim'], 0, -.07, H1 if shop else fh + 1.0)
    h.A, h.g = A0, g0
    if icon: h.sign(W * .34, 11.4 if shop else 9.0, icon)
    H['tops'][k] = (side, y, W, h.top); return h.make()
# ---------------------------------------------------------------- street things
def lamp(H, x, y, m):
    q = -1 if x > 0 else 1; K = Kit('lamp'); A = on_(K, T(x, y, .4)); A(lathe([(0, 0), (.42, 0), (.42, .5), (.26, .7), (.20, 1.2), (.13, 1.5), (.10, 9.6), (.18, 9.7), (.18, 9.9), (0, 9.9)], 16), m['black']); A(tube(curve([(0, 0, 9.2), (q * .8, 0, 10.3), (q * 1.7, 0, 10.0)], 6), .07, 8), m['black']); A(lathe([(.10, 0), (.52, .28), (.06, .55), (0, .75)], 8), m['black'], q * 1.7, 0, 9.55); H.setdefault('poles', []).append(K.make())
    G = Kit('lampglass'); G.add(lathe([(.0, 0), (.30, 0), (.46, .95), (.0, .95)], 8), m['lamp'], T(x + q * 1.7, y, 9.0)); o = G.make(); o['lit'] = 0.0; L_ = light('POINT', (x + q * 1.7, y, 8.9), 0, (1.0, .72, .38), .35, name='bt_lamp'); L_.visible_camera = False; H['lamps'].append((o, L_))
def tree_mesh(seed, m):
    r = random.Random(seed); K = Kit(f'tree{seed}'); K.add(tube(curve([(0, 0, 0), (.1, .05, 2.2), (-.08, .1, 4.6), (.05, 0, 6.6)], 5), [.42, .34, .30, .28, .26] * 3 + [.2], 10), m['bark']) if False else K.add(lathe([(0, 0), (.55, 0), (.36, .7), (.28, 3.2), (.24, 6.4), (0, 6.4)], 12), m['bark'])
    for i in range(9):
        a = i * 2.4; R = 0 if i == 0 else r.uniform(1.1, 2.1); z = 8.2 if i == 0 else r.uniform(6.2, 9.4); s = 2.5 if i == 0 else r.uniform(1.35, 1.95); V, bl = ball(22); n = V.copy(); d = 1 + .10 * np.sin(5 * n[:, 0] + i) * np.cos(6 * n[:, 1] + 2 * i) + .07 * np.sin(11 * n[:, 2] + 7 * n[:, 0]); K.add((V * d[:, None], bl), m['leaf'], T(math.cos(a) * R, math.sin(a) * R, z, rz=a, s=(s, s, s * .88)))
    return K.mesh()
def tree(H, x, y, m, s=1.0, k=0):
    if 'treeme' not in H: H['treeme'] = [tree_mesh(q, m) for q in (1, 2, 3)]
    o = place('bt_tree', H['treeme'][k % 3], None, T(x, y, .4, rz=k * 1.7, s=s)); H['trees'].append(o); return o
def car(H, x, y, rz, col, m, taxi=False):
    e = empty('bt_car', (x, y, 0), rot=(0, 0, rz)); K = Kit('car'); c = m['car_' + col]; A = on_(K, T(0, 0, 0))
    A(rbox(4.1, 8.6, 1.55, .55, 5), c, 0, 0, 1.75); A(rbox(4.16, 7.9, .30, .12, 2), m['black'], 0, 0, 1.12)
    P = [[(q * (1.62 - .26 * u), y0 + (y1 - y0) * t_, 2.35 + 1.75 * u) for u in (0, .5, 1)] for q, y0, y1, t_ in ()]
    V = lambda z, hx, y0, y1: [(-hx, y0, z), (hx, y0, z), (hx, y1, z), (-hx, y1, z)]
    A(rbox(3.5, 4.5, 1.9, .62, 5), c, 0, .35, 3.05); A(rbox(3.56, 3.5, .98, .25, 3), m['cglass'], 0, .35, 3.18); A(rbox(2.9, 4.56, .98, .25, 3), m['cglass'], 0, .35, 3.18)
    for q in (-1, 1):
        A(rbox(.75, .30, .52, .14, 3), m['line'], q * 1.35, -4.22, 1.95); A(rbox(.62, .22, .40, .1, 2), m['red'], q * 1.45, 4.26, 1.95)
        for yy in (-2.65, 2.65): A(lathe([(0, 0), (.95, 0), (1.05, .12), (1.05, .60), (.95, .72), (0, .72)], 26), m['black'], q * 2.0 + (.36 if q < 0 else -.36), yy, 1.05, ry=q * PI / 2); A(lathe([(0, 0), (.50, 0), (.46, .06), (.18, .10), (0, .12)], 20), m['steel'], q * 2.02 + (.36 * 0), yy, 1.05, ry=q * PI / 2)
    A(rbox(3.4, .3, .42, .12, 2), m['steel'], 0, -4.30, 1.22); A(rbox(3.4, .3, .42, .12, 2), m['steel'], 0, 4.30, 1.22)
    if taxi: A(rbox(1.4, .7, .5, .12, 2), m['white'], 0, .2, 4.2)
    K.make(e); H['cars'].append(e); return e
def flags(H, y, z, m, k=0):
    K = Kit(f'flags{k}'); pts = [(x, y + .3 * math.sin(k + x), z - 2.6 * (1 - (x / 11.5) ** 2)) for x in np.linspace(-11.5, 11.5, 19)]; K.add(tube(pts, .035, 5), m['black']); C = ['red', 'yellow', 'blue', 'green', 'pink', 'orange']
    for i in range(1, 18): x, yy, zz = pts[i]; K.add(prism([(-.48, 0), (.48, 0), (0, -1.15)], .05, .01, 1, back=True), m[C[(i + k) % 6]], T(x, yy, zz - .03, rx=.12 * math.sin(i * 1.7 + k)))
    K.make()
def pavement(H, m, y0, y1):
    L = y1 - y0; c = (y0 + y1) / 2; K = Kit('road'); K.add(cbox(14.4, L, .2), m['asphalt'], T(0, c, -.1)); y = y0 + 2
    while y < y1: K.add(cbox(.30, 2.6, .02), m['line'], T(0, y, .012)) if not (14 < y < 24) else None; y += 5.2
    for i in range(9): K.add(cbox(.95, 5.4, .02), m['line'], T(-5.6 + i * 1.4, 19, .013))
    for q in (-1, 1): K.add(cbox(4.6, L, .40), m['pave'], T(q * 9.6, c, .20)); K.add(rbox(.55, L, .52, .10, 2), m['curb'], T(q * 7.15, c, .20))
    K.make()
def ground(x, y):
    """height of the hills; the town itself is flat"""
    st = lambda u: np.clip(u, 0, 1) ** 2 * (3 - 2 * np.clip(u, 0, 1)); k = np.maximum(np.maximum(st((np.abs(x) - 46) / 70), st((y - 150) / 80)), st((-70 - y) / 60))
    return k * (13 + 9 * np.sin(x * .021 + 1.3) * np.cos(y * .017 + .4) + 6 * np.sin(x * .043 + y * .031) + np.clip((y - 200) * .055, 0, 24)) - .06
def terrain(H, m):
    x = np.linspace(-430, 430, 131); y = np.linspace(-190, 640, 131); X, Y = np.meshgrid(x, y, indexing='ij'); K = Kit('hills'); K.add(grid(np.stack([X, Y, ground(X, Y)], -1), uv=(1, 1)), m['grass']); K.make(); r = random.Random(12)
    if 'treeme' not in H: H['treeme'] = [tree_mesh(q, m) for q in (1, 2, 3)]
    for i in range(150):
        X_, Y_ = r.uniform(-250, 250), r.uniform(-70, 430)
        if abs(X_) < 34 and Y_ < 160 or (abs(X_) < 9): continue
        place('bt_tree_far', H['treeme'][i % 3], None, T(X_, Y_, float(ground(np.array(X_), np.array(Y_))) - .3, rz=r.uniform(0, 6), s=r.uniform(.9, 1.9)))
    K = Kit('path'); P = [(3.5 * math.sin(q * .03), 118 + q, .05 + float(ground(np.array(3.5 * math.sin(q * .03)), np.array(118. + q)))) for q in range(0, 260, 6)]; K.add(grid([[(x_ + w, y_, z_ + .02 + .23 * min(1., max(0., (y_ - 124) / 18))) for x_, y_, z_ in P] for w in (6.5, 0, -6.5)][::-1], uv=(1, 1)), m['asphalt']); K.make()
def lots(H, m, plan):
    """what stays when a house gets up and leaves: earth, a few bricks, a pipe"""
    K = Kit('lots'); r = random.Random(5)
    for sd, y, W, *_ in plan:
        c = sd * (11.3 + 6.4); K.add(cbox(12.4, W - .6, .14), m['earth'], T(c, y, .03))
        for _ in range(16): K.add(rbox(.9, .5, .4, .06, 1), m[r.choice(['brick_red', 'stone', 'earth'])], T(c + r.uniform(-5.6, 5.6), y + r.uniform(-W * .44, W * .44), .25, rz=r.uniform(0, 3), rx=r.uniform(-.3, .3)))
        K.add(tube(curve([(c + 2, y - 1, 0), (c + 2, y - 1, 1.8), (c + 2.8, y - .6, 2.5)], 5), .22, 8), m['steel'])
    K.make()
def clouds(H, seed=2, n=11):
    r = random.Random(seed); x, nt, b = _nodes('cloud', 1.0, 0.0); b.inputs['Base Color'].default_value = (.62, .62, .64, 1); b.inputs['Emission Color'].default_value = (1, .93, .90, 1); b.inputs['Emission Strength'].default_value = .55; H['cloud_m'] = x; H['clouds'] = []
    for i in range(n):
        K = Kit(f'cloud{i}')
        for j in range(9): a = (j - 4) / 4; K.add(ball(18), x, T(a * 17, r.uniform(-4, 4), r.uniform(-1, 1) + 5.5 * (1 - a * a), s=(r.uniform(6.5, 9), r.uniform(6, 8), r.uniform(4.5, 6.5) * (1.15 - .5 * a * a))))
        o = K.make(None, T(r.uniform(-190, 190), r.uniform(230, 420), r.uniform(62, 150), s=r.uniform(.8, 1.5))); H['clouds'].append(o)
def sky(H):
    w = bpy.context.scene.world or D.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); L = nt.links.new; tc = _n(nt, 'TexCoord'); sp = _n(nt, 'SeparateXYZ'); L(tc.outputs['Generated'], sp.inputs[0]); r = _n(nt, 'ValToRGB'); L(sp.outputs['Z'], r.inputs['Fac']); bg = _n(nt, 'Background'); L(r.outputs['Color'], bg.inputs['Color']); o = _n(nt, 'OutputWorld'); L(bg.outputs[0], o.inputs['Surface'])
    e = r.color_ramp.elements; e[0].position = 0.0; e[1].position = .75; q = e.new(.16); H['sky'] = (r.color_ramp, bg); H['sun'] = light('SUN', (0, 0, 60), 3.0, (1, .9, .75), .03, name='bt_sun'); K = Kit('sundisc'); K.add(ball(40), mk('sundisc', '#fff3c4', 1, 0, emit=5.0), T(s=46)); d = H['disc'] = K.make(); d.location = (118, 900, 128); d.visible_diffuse = d.visible_glossy = d.visible_shadow = d.visible_transmission = False
MOODS = dict(day=(('#d9ecf7', '#8fc6ee', '#2f7fd0'), 1.0, (1.0, .95, .86), 3.8, (46, -24)), gold=(('#ffd9a0', '#f7b98c', '#5b8fd0'), .95, (1.0, .74, .44), 5.0, (24, -20)), sunset=(('#ffcf7d', '#ff9a68', '#4d62b0'), .9, (1.0, .66, .34), 5.5, (9, 172)), dusk=(('#ffa27e', '#b57cc0', '#3a55ad'), .95, (1.0, .58, .46), 1.3, (12, 160)), night=(('#5a78c8', '#34509c', '#182a63'), .95, (.60, .74, 1.0), 1.3, (42, 35)))
def mood(H, name='day', b=None, k=0.0):
    A = MOODS[name]; Bm = MOODS[b] if b else A; mix = lambda p, q: p * (1 - k) + q * k; ramp, bg = H['sky']
    for e, c, d in zip(sorted(ramp.elements, key=lambda q: q.position), A[0], Bm[0]): e.color = (*[mix(p, q) for p, q in zip(lin(c), lin(d))], 1)
    bg.inputs['Strength'].default_value = mix(A[1], Bm[1]); s = H['sun']; s.data.color = [mix(p, q) for p, q in zip(A[2], Bm[2])]; s.data.energy = mix(A[3], Bm[3]); s.data.angle = rad(2.5); el, az = [mix(p, q) for p, q in zip(A[4], Bm[4])]; s.rotation_euler = (rad(90 - el), 0, rad(az)); d = H['disc']; d.hide_render = not (abs(az) > 90 and el < 25); q = 930; d.location = (q * math.sin(rad(az)) * math.cos(rad(el)), -q * math.cos(rad(az)) * math.cos(rad(el)), q * math.sin(rad(el)) * .92 + 6)
def lamps(H, k, i=None):
    for j, (o, L_) in enumerate(H['lamps']):
        if i is None or i == j: o['lit'] = float(k); o.update_tag(); L_.data.energy = 900 * k
def windows(H, k, i=None):
    for j, o in H['win'].items():
        if i is None or i == j: o['lit'] = float(k); o.update_tag()
PLAN = [  # side, y, width, floors, style, colour, roof, shop(sign, goods, wood, awning), shutters, icon
    (-1, 4, 12.5, 2, 'brick', 'red', None, ('PILLOWS', 'pillow', 'navy', 'b'), None, 'pillow'), (1, 2, 12.4, 2, 'NOOB', '', None, None, None, None), (-1, 17.4, 13, 2, 'timber', 'cream', 'roof_r', ('SOCKS', 'sock', 'green', 'g'), None, 'sock'), (1, 15, 13, 3, 'brick', 'white', None, ('BAKERY', 'bread', 'red', 'r'), 'green', 'bread'),
    (-1, 31, 12.5, 3, 'plaster', 'sky', 'roof_b', None, 'navy', None), (1, 28.6, 12.5, 2, 'plaster', 'rose', 'roof_b', ('TOYS', 'toy', 'purple', 'y'), None, 'toy'), (-1, 44.4, 12.6, 2, 'EXTRA', '', None, None, None, None), (1, 42, 12.5, 3, 'timber', 'cream', 'roof_g', ('BOOKS', 'book', 'orange', 'g'), None, 'book'),
    (-1, 58, 12.5, 2, 'plaster', 'peach', 'roof_r', None, 'green', None), (1, 55.4, 13, 2, 'brick', 'green', None, None, 'red', None), (-1, 71.4, 13, 3, 'brick', 'blue', None, None, None, None), (1, 69, 12.5, 2, 'plaster', 'mint', 'roof_r', None, 'blue', None), (-1, 85, 12.5, 2, 'timber', 'cream', 'roof_b', None, None, None), (1, 82.4, 13, 3, 'plaster', 'lilac', 'roof_b', None, 'navy', None),
    (-1, 98.4, 13, 2, 'plaster', 'lemon', 'roof_g', None, 'red', None), (1, 96, 12.5, 2, 'brick', 'red', None, None, 'teal', None), (-1, -9.6, 13, 3, 'plaster', 'mint', 'roof_g', None, 'red', None), (1, -11.4, 13, 2, 'brick', 'blue', None, ('LIBRARY', 'book', 'navy', 'y'), None, 'book')]
def build(plan=PLAN, cars=True):
    B.RND = np.random.default_rng(7); H = dict(doors={}, win={}, lamps=[], cars=[], trees=[], tops={}, house={}); m = H['m'] = materials()
    import facehouse as FH
    for k, (sd, y, W, fl, st, col, roof, shop, sh, ic) in enumerate(plan):
        if st == 'NOOB': H['noob'] = FH.NoobHouse(H, k, sd, y); continue
        if st == 'EXTRA': H['extra'] = FH.ExtraHouse(H, k, sd, y); continue
        house(H, k, sd, y, W, fl, 'brick' if st == 'brick' else st, col, m, roof or 'roof_r', shop, shutter=sh, icon=ic)
    pavement(H, m, -30, 118); terrain(H, m); lots(H, m, plan)
    for y in (-3, 24.3, 51.0, 78.2, 105): lamp(H, -7.9, y, m)
    for y in (-17.9, 21.6, 48.4, 75.4, 102.6): lamp(H, 7.9, y, m)
    for i, y in enumerate((10.5, 37.4, 64.4, 91.6)): tree(H, -8.9, y, m, .84 + .08 * (i % 3), i)
    for i, y in enumerate((8.6, 35.0, 62.1, 89.0)): tree(H, 8.9, y, m, .80 + .08 * (i % 2), i + 1)
    for i, y in enumerate((9, 37, 63, 89)): flags(H, y, 19.5 + (i % 2), m, i)
    if cars:
        for x, y, rz, c, t in ((-5.0, 27, 0, 'red', 0), (5.0, 34, PI, 'mint', 0), (-5.0, 52, 0, 'yellow', 1), (5.0, 60, PI, 'blue', 0), (-5.0, 80, 0, 'white', 0), (5.0, 88, PI, 'orange', 0)): car(H, x, y, rz, c, m, t)
    sky(H); clouds(H); mood(H, 'day'); return H
