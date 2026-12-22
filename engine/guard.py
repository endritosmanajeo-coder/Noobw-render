#!/usr/bin/env python3
"""guard.py - finds the visible mistakes of an episode, BEFORE the full render (scene) and in the finished video (video).

    python3 guard.py scene EPISODE_DIR [--indoor] [--shots s03,s14] [--sheet FILE.jpg]
    python3 guard.py video FILE.mp4 CUTS_JSON [--sheet FILE.jpg]

scene  builds EPISODE_DIR/shots.py with the argument 'none' (nothing is rendered) and shoots a 27x48 grid of rays through the camera
       at the start, middle and end of every shot:  HOLE  EDGE  BLOCKER  FACE  INSIDE  CROSS
video  looks at 6 pictures per second (and at every frame for flashes and frozen pictures):  BLACK  SEAM  FROZEN  FLASH  FACE

Both print one row per problem (shot, time, problem, size, place) and save out/guard_sheet.jpg with the problem areas in red.
Rows marked "info" are hints (tiny face, no face), not mistakes. Exit code 1 = at least one problem.

Optional settings in episode.json: "guard": {"indoor": true | ["s0", ...],      rays that hit nothing are always holes
                                             "ignore": ["closet*", "HOLE:s3"],    object names, or CHECK:shot, to leave alone
                                             "top_text": [0.06, 0.2] | null, "captions": [0.67, 0.76] | null}
"""
import sys, os, io, re, json, math, time, fnmatch, subprocess, tempfile
import numpy as np

GW, GH = 27, 48                                 # ray grid
LIB = '/home/claude/bl'
UI_X, UI_Y = 0.865, (0.45, 0.86)                # button column of the Shorts app (like, comment, share ...)
FPS = 24
SAME = 1.2e-5                                   # tested in Cycles: only surfaces in EXACTLY the same plane turn black (this is the measuring noise)

# ---------------------------------------------------------------- shared: places, tables, sheet
def place(cx, cy):
    v = 'top' if cy < 0.34 else 'bottom' if cy > 0.66 else 'middle'; h = 'left' if cx < 0.34 else 'right' if cx > 0.66 else 'centre'
    return 'centre' if (v, h) == ('middle', 'centre') else f'{v} {h}'
def mask_place(m):
    """where a problem area sits, in words"""
    ys, xs = np.nonzero(m)
    if not len(xs): return '-'
    H, W = m.shape; p = place((xs.mean() + .5) / W, (ys.mean() + .5) / H); wide = (np.ptp(xs) + 1) / W > 0.8; tall = (np.ptp(ys) + 1) / H > 0.8
    return 'everywhere' if wide and tall else p.split()[0] + ', full width' if wide else p.split()[-1] + ', full height' if tall else p

class Found:
    """collects the findings of one run; the same problem in one shot becomes one row (worst moment kept)"""
    def __init__(s): s.rows = {}
    def add(s, shot, f, kind, what, size, mask, info=False, key=None, pic=None):
        k = (shot, kind, key or what, info); r = s.rows.get(k)
        if r is None: s.rows[k] = dict(shot=shot, kind=kind, what=what, size=size, f0=f, f1=f, f=f, mask=mask, info=info, n=1, pic=pic)
        else:
            r['f0'] = min(r['f0'], f); r['f1'] = max(r['f1'], f); r['n'] += 1
            if size > r['size']: r.update(size=size, f=f, mask=mask, what=what, pic=pic)
    def table(s, order):
        rows = sorted(s.rows.values(), key=lambda r: (order.index(r['shot']), r['info'], r['kind'], r['f']))
        if rows: print(f"{'':5}{'shot':6}{'time':>12}  {'problem':8} {'size':>5}  {'place':20} what")
        for r in rows:
            a, b = r['f0'] / FPS, r['f1'] / FPS; t = f'{a:.1f}-{b:.1f}s' if b - a > 0.05 else f'{a:.1f}s'
            print(f"{'info' if r['info'] else 'FIX':5}{r['shot']:6}{t:>12}  {r['kind']:8} {100 * r['size']:4.0f}%  {mask_place(r['mask']):20} {r['what']}")
        return rows

def sheet(rows, picture, path, title, cols=8, W=216, H=384):
    """one tile per problem picture: the picture, the problem area in red, the findings under it"""
    from PIL import Image, ImageDraw, ImageFont
    import cv2
    try: fn, fb = (ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{b}.ttf', 11) for b in ('', '-Bold'))
    except OSError: fn = fb = ImageFont.load_default()
    by = {}
    for r in rows: by.setdefault(r['f'], []).append(r)
    fs = sorted(by); T = 76; n = max(1, len(fs)); cols = min(cols, n); R = (n + cols - 1) // cols
    sh = Image.new('RGB', (cols * (W + 6) + 6, R * (H + T) + 26), (24, 24, 28)); d = ImageDraw.Draw(sh); d.text((8, 6), title, fill=(255, 255, 255), font=fb)
    for i, f in enumerate(fs):
        x, y = 6 + (i % cols) * (W + 6), 26 + (i // cols) * (H + T); im = cv2.resize(picture(f), (W, H), interpolation=cv2.INTER_NEAREST).astype(np.float32)
        for r in by[f]:
            m = cv2.resize(r['mask'].astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST); e = cv2.dilate(m, np.ones((3, 3))) - cv2.erode(m, np.ones((3, 3)))
            col = np.array((255, 170, 0) if r['info'] else (255, 0, 0), np.float32); a = (0.0 if r['info'] else 0.45) * (m > 0)[..., None]; im = im * (1 - a) + col * a; im[e > 0] = col
        sh.paste(Image.fromarray(im.clip(0, 255).astype(np.uint8)), (x, y)); d.text((x + 2, y + H + 2), f"{by[f][0]['shot']}  {f / FPS:.2f}s  (frame {f})", fill=(255, 255, 0), font=fb)
        ln = []
        for r in by[f]:
            t = f"{r['kind']} {100 * r['size']:.0f}% {r['what']}"
            while t: ln.append((t[:36], r['info'])); t = t[36:]
        for j, (t, inf) in enumerate(ln[:5]): d.text((x + 2, y + H + 15 + 12 * j), t, fill=(255, 190, 90) if inf else (255, 120, 120), font=fn)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True); sh.save(path, quality=86); return path

def blobs(mask, least):
    """connected areas (8 neighbours) of at least `least` of the picture, biggest first"""
    import cv2
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
    return [lab == i for i in sorted(range(1, n), key=lambda i: -st[i, 4]) if st[i, 4] >= least * mask.size]

# ---------------------------------------------------------------- text on screen: which part of the picture is covered by words, and when
class Words:
    """caption boxes from build/captions.ass when it exists, else the bands from episode.json"""
    def __init__(s, ep, cfg):
        g = cfg.get('guard', {}); c = cfg.get('captions', {}); s.ev = []; s.bands = []
        p = f'{ep}/build/captions.ass'
        if 'captions' in g or 'top_text' in g: s.bands = [(k, v) for k, v in (('captions', g.get('captions')), ('top text', g.get('top_text'))) if v]
        elif os.path.exists(p): s._ass(open(p, encoding='utf8').read())
        else:
            s.bands = [('top text', (0.06, 0.20))]
            if c.get('margin_v'): m = c['margin_v']; s.bands.append(('captions', (1 - (m + c.get('size', 150)) / 1920, 1 - m / 1920)))
    def _ass(s, txt):
        from PIL import ImageFont
        num = lambda k, d: float((re.search(k + r':\s*(\d+)', txt) or [0, d])[1]); PW, PH = num('PlayResX', 1080), num('PlayResY', 1920); st = {}; fm = []; fonts = {}
        def width(name, size, t):
            if name not in fonts:
                try: fonts[name] = ImageFont.truetype(subprocess.run(['fc-match', '-f', '%{file}', name], capture_output=True, text=True).stdout, 200)
                except OSError: fonts[name] = None
            ft = fonts[name]; return 0.5 * size * len(t) if ft is None else ft.getlength(t) * size / sum(ft.getmetrics())
        sec = lambda x: sum(float(v) * m for v, m in zip(x.split(':'), (3600, 60, 1)))
        for l in txt.splitlines():
            if l.startswith('Format:') and 'Fontname' in l: fm = [x.strip() for x in l[7:].split(',')]
            elif l.startswith('Style:') and fm: v = dict(zip(fm, l[6:].strip().split(','))); st[v['Name']] = v
            elif l.startswith('Dialogue:'):
                p = l[9:].split(',', 9); z = st.get(p[3].strip())
                if not z: continue
                size = float(z['Fontsize']); rows = []
                for part in re.split(r'\\N', p[9]):
                    q = re.findall(r'\\fs(\d+)', part); size = float(q[-1]) if q else size; rows.append((width(z['Fontname'], size, re.sub(r'\{[^}]*\}', '', part)), size))
                h = sum(r[1] for r in rows); w = max(r[0] for r in rows); al = int(z['Alignment']); mv = float(z['MarginV'])
                y0 = mv if al > 6 else PH - mv - h if al < 4 else (PH - h) / 2; x0 = PW / 2 - w / 2 if al % 3 == 2 else float(z['MarginL']) if al % 3 == 1 else PW - float(z['MarginR']) - w
                s.ev.append((sec(p[1]), sec(p[2]), 'top text' if al > 6 else 'captions', (x0 / PW, (y0 + .1 * h) / PH, (x0 + w) / PW, (y0 + .9 * h) / PH)))
    def boxes(s, t):
        """[(name, (x0, y0, x1, y1))] at second t, the app's buttons included"""
        return [(n, b) for a, e, n, b in s.ev if a <= t < e] + [(n, (0.04, y0, 0.96, y1)) for n, (y0, y1) in s.bands] + [('app buttons', (UI_X, UI_Y[0], 1.0, UI_Y[1]))]

# ================================================================ PART 1: the scene, before rendering
class Mat:
    """what the camera sees of a material: solid, 'ink' (outline shell), 'clear' (glass, fog) or a picture with see-through parts"""
    def __init__(s, kind='solid', col=(.5, .5, .5), emit=0.0, alpha=None, oneway=False): s.kind, s.col, s.emit, s.alpha, s.oneway = kind, np.array(col, float), emit, alpha, oneway
_IMG = {}
def _img(im, chan):
    """small copy of a Blender image: mean colour (linear) or its alpha channel"""
    k = (im.name, chan)
    if k in _IMG: return _IMG[k]
    out = None
    try:
        import bpy
        from PIL import Image
        p = bpy.path.abspath(im.filepath) if im.filepath else ''
        if p and os.path.exists(p):
            q = Image.open(p)
            if chan == 'A': out = np.asarray(q.convert('RGBA').getchannel('A').resize((128, 128)), np.float32)[::-1] / 255 if q.mode in ('RGBA', 'LA', 'PA') or 'transparency' in q.info else None
            else: out = (np.asarray(q.convert('RGB').resize((8, 8)), np.float32) / 255).mean((0, 1)) ** 2.2
        elif 0 < im.size[0] * im.size[1] <= 2048 * 2048:
            a = np.empty(im.size[0] * im.size[1] * im.channels, np.float32); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], im.channels)
            out = (a[..., 3] if im.channels == 4 and a[..., 3].min() < 0.99 else None) if chan == 'A' else a[::8, ::8, :3].mean((0, 1)) ** 2.2
    except Exception: out = None
    _IMG[k] = out; return out
def _colour(sock, deep=0):
    """average colour that arrives at a node socket"""
    if not sock.is_linked or deep > 8:
        v = sock.default_value; return np.array(v[:3] if hasattr(v, '__len__') else (v,) * 3, float)
    n = sock.links[0].from_node
    if n.type == 'TEX_IMAGE': c = _img(n.image, 'C') if n.image else None; return np.array((.5, .5, .5)) if c is None else np.array(c, float)
    if n.type == 'VALTORGB': return np.mean([e.color[:3] for e in n.color_ramp.elements], 0)
    q = [i for i in n.inputs if i.type == 'RGBA' and i.enabled]
    if len(q) == 2: a, b = _colour(q[0], deep + 1), _colour(q[1], deep + 1); return a * b if getattr(n, 'blend_type', '') == 'MULTIPLY' else (a + b) / 2
    q = [i for i in n.inputs if i.is_linked and i.type in ('RGBA', 'VECTOR')]; return _colour(q[0], deep + 1) if q else np.array((.5, .5, .5))
def _shader(n, deep=0):
    if n is None or deep > 6: return Mat()
    src = lambda i: n.inputs[i].links[0].from_node if n.inputs[i].is_linked else None
    if n.type == 'BSDF_PRINCIPLED':
        al = n.inputs['Alpha']; em = n.inputs['Emission Strength'].default_value; tr = n.inputs['Transmission Weight'].default_value if 'Transmission Weight' in n.inputs else 0
        m = Mat('solid', _colour(n.inputs['Base Color']), em * float(_colour(n.inputs['Emission Color']).mean()) if em else 0.0)
        if al.is_linked:
            a = al.links[0].from_node
            if a.type == 'TEX_IMAGE' and a.image: m.alpha = a
        elif al.default_value < 0.5: m.kind = 'clear'
        if tr > 0.5: m.kind = 'clear'
        return m
    if n.type == 'MIX_SHADER':
        a, b = (_shader(src(i), deep + 1) if n.inputs[i].is_linked else Mat('clear') for i in (1, 2)); f = n.inputs[0]
        if f.is_linked:
            l = f.links[0]
            if l.from_node.type == 'LIGHT_PATH': return b
            if l.from_node.type == 'NEW_GEOMETRY' and l.from_socket.name == 'Backfacing' and b.kind == 'clear': a.oneway = True; return a
            if 'clear' in (a.kind, b.kind) and l.from_node.type == 'TEX_IMAGE' and l.from_node.image and a.kind == 'clear': b.alpha = l.from_node; return b
            return b if a.kind == 'clear' else a
        k = f.default_value; op = k if a.kind == 'clear' else 1 - k if b.kind == 'clear' else 1.0; return Mat('clear') if op < 0.5 or a.kind == b.kind == 'clear' else (a if (k < 0.5 or b.kind == 'clear') and a.kind != 'clear' else b)
    if n.type == 'ADD_SHADER': a, b = _shader(src(0), deep + 1), _shader(src(1), deep + 1); return a if b.kind == 'clear' else b
    if n.type in ('BSDF_TRANSPARENT', 'BSDF_GLASS', 'BSDF_REFRACTION', 'HOLDOUT'): return Mat('clear')
    if n.type == 'EMISSION': c = _colour(n.inputs['Color']); return Mat('solid', c, n.inputs['Strength'].default_value * float(c.mean()))
    return Mat('solid', _colour(n.inputs[0])) if n.inputs and n.inputs[0].type == 'RGBA' else Mat()
_MAT = {}
def mat_of(m):
    if m is None: return Mat()
    if m.name not in _MAT:
        nt = m.node_tree; out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output), None) if nt else None
        _MAT[m.name] = Mat('ink') if re.match(r'ink(\.\d+)?$', m.name) else Mat('solid', m.diffuse_color[:3]) if nt is None else Mat('clear') if out is None or not out.inputs['Surface'].is_linked else _shader(out.inputs['Surface'].links[0].from_node)
    return _MAT[m.name]

class World:
    """all visible objects of one frame: world boxes (fast) + exact meshes (Blender's own ray cast per object)"""
    FM = {}
    def __init__(s, bpy, objs):
        from mathutils import Vector
        s.V = Vector; dg = bpy.context.evaluated_depsgraph_get(); s.L = [o for o in objs if not o.hide_render]; s.E = [o.evaluated_get(dg) for o in s.L]
        s.MW = [e.matrix_world.copy() for e in s.E]; mw = np.array(s.MW, np.float64).reshape(-1, 4, 4); bb = np.array([[tuple(c) for c in e.bound_box] for e in s.E], np.float64).reshape(-1, 8, 3)
        w = np.einsum('nij,nkj->nki', mw[:, :3, :3], bb) + mw[:, None, :3, 3]; s.lo, s.hi = w.min(1) - 1e-4, w.max(1) + 1e-4; s.size = s.hi - s.lo
        flat = np.abs(np.linalg.det(mw[:, :3, :3])) < 1e-12; s.lo[flat] = 1e9; s.hi[flat] = 1e9                     # scaled to nothing
        s.IM = [None if z else m.inverted() for m, z in zip(s.MW, flat)]; s.R = [None if m is None else m.to_3x3() for m in s.IM]; s.NM = [None if m is None else m.to_3x3().transposed() for m in s.IM]
        s.ms = [[mat_of(sl.material) for sl in o.material_slots] or [Mat()] for o in s.L]; s.simple = [len({(m.kind, m.alpha is None) for m in q}) == 1 and q[0].alpha is None and not q[0].oneway for q in s.ms]
        s.clear = np.array([all(m.kind in ('clear', 'ink') for m in q) for q in s.ms]); s.cam = np.array([o.visible_camera for o in s.L]); s.shad = np.array([o.visible_shadow for o in s.L]); s.name = [o.name for o in s.L]
    def face(s, k, idx):
        q = s.ms[k]
        if len(q) == 1: return q[0]
        nm = s.name[k]; a = World.FM.get(nm)
        if a is None or idx >= len(a):
            me = s.E[k].data
            if not hasattr(me, 'polygons'): return q[0]
            a = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', a); World.FM[nm] = a
        return q[min(int(a[idx]), len(q) - 1)]
    def _alpha(s, k, m, idx, loc):
        """opacity of a picture material at one point"""
        a = _img(m.alpha.image, 'A') if m.alpha.image else None
        if a is None: return 1.0
        from mathutils.interpolate import poly_3d_calc
        me = s.E[k].data; p = me.polygons[idx]; uv = me.uv_layers.active
        if uv is None: return 1.0
        w = poly_3d_calc([me.vertices[i].co for i in p.vertices], loc); u = sum(uv.data[l].uv[0] * x for l, x in zip(p.loop_indices, w)); v = sum(uv.data[l].uv[1] * x for l, x in zip(p.loop_indices, w))
        return float(a[int((v % 1) * a.shape[0]) % a.shape[0], int((u % 1) * a.shape[1]) % a.shape[1]])
    def hit(s, k, o, d, lim=1e9):
        """first solid face of object k on the ray o + t*d: (t, point, normal, face material)"""
        a = o; ev, im, r = s.E[k], s.IM[k], s.R[k]
        if im is None: return None
        for _ in range(10):
            ok, loc, nor, idx = ev.ray_cast(im @ a, r @ d)
            if not ok: return None
            p = s.MW[k] @ loc; t = (p - o).dot(d)
            if t > lim: return None
            m = s.ms[k][0] if s.simple[k] else s.face(k, idx)
            if m.kind == 'solid':
                n = (s.NM[k] @ nor).normalized()
                if not (m.oneway and n.dot(d) > 0) and (m.alpha is None or s._alpha(k, m, idx, loc) >= 0.5): return t, p, n, m
            a = p + d * 1e-4
        return None
    def cast(s, O, D, far=1e6, shadow=False, any_hit=False):
        """many rays; O and D are (n, 3). -> t (inf = nothing), object index (-1), points, normals, materials"""
        n = len(D); T = np.full(n, np.inf); K = np.full(n, -1); P = np.zeros((n, 3)); N = np.zeros((n, 3)); M = [None] * n; far = np.broadcast_to(np.asarray(far, float), (n,))
        use = np.nonzero(~s.clear & (s.shad if shadow else s.cam) & (s.lo[:, 0] < 1e8))[0]; lo, hi = s.lo[use].astype(np.float32), s.hi[use].astype(np.float32)
        for c0 in range(0, n, 2048):
            o, d = np.asarray(O[c0:c0 + 2048], np.float32), np.asarray(D[c0:c0 + 2048], np.float32); inv = 1 / np.where(np.abs(d) < 1e-9, 1e-9, d); tn = None
            for ax in range(3):
                a = (lo[None, :, ax] - o[:, None, ax]) * inv[:, None, ax]; b = (hi[None, :, ax] - o[:, None, ax]) * inv[:, None, ax]; u, v = np.minimum(a, b), np.maximum(a, b)
                tn, tf = (u, v) if tn is None else (np.maximum(tn, u), np.minimum(tf, v))
            ok = (tf >= np.maximum(tn, 0)) & (tn < far[c0:c0 + 2048, None])
            for i in np.nonzero(ok.any(1))[0]:
                r = c0 + i; c = np.nonzero(ok[i])[0]; c = c[np.argsort(tn[i, c])]; best = far[r]; vo, vd = s.V(O[r]), s.V(D[r])
                for j in c:
                    if tn[i, j] > best + 1e-3: break
                    h = s.hit(use[j], vo, vd, best)
                    if h and h[0] < best:
                        best = h[0]; T[r], K[r], M[r] = h[0], use[j], h[3]; P[r] = h[1]; N[r] = h[2]
                        if any_hit: break
        return T, K, P, N, M

def plain(n): return re.sub(r'\.\d{3}$', '', n)
def norm(a): return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)

class Lamps:
    """rough light at a surface point: enough to know whether ANY light gets there (1 = a white wall in bright light, below DARK = black on screen)"""
    LIT, DARK = 0.02, 0.006
    def __init__(s, bpy, objs):
        s.q = []; W = bpy.context.scene.world; s.world = 0.0
        for o in objs:
            if o.type != 'LIGHT' or o.hide_render or o.data.energy * max(o.data.color) <= 0: continue
            m = np.array(o.matrix_world); rc = o.light_linking.receiver_collection if hasattr(o, 'light_linking') else None
            s.q.append((o.data.type, m[:3, 3], norm(m[:3, 2]), o.data.energy * float(np.mean(o.data.color)), getattr(o.data, 'shadow_soft_size', 0.0) if o.data.type != 'AREA' else 0.1, math.cos(o.data.spot_size / 2) if o.data.type == 'SPOT' else -1, None if rc is None else {x.name for x in rc.all_objects}))
        if W is not None and W.node_tree:
            s.world = max([n.inputs['Strength'].default_value * (0.3 if n.inputs['Color'].is_linked else float(np.mean(n.inputs['Color'].default_value[:3]))) for n in W.node_tree.nodes if n.type == 'BACKGROUND'] or [0.0])
        r = np.random.default_rng(3); a = np.arange(8) * 2.39996; z = np.sqrt(1 - (np.arange(8) + .5) / 8); q = np.sqrt(1 - z * z); s.dome = np.stack([np.cos(a) * q, np.sin(a) * q, z], 1)
    def level(s, w, P, N, who, bounce=True):
        n = len(P); lv = np.zeros(n)
        if not n: return lv
        E = np.zeros((len(s.q), n)); D = np.zeros((len(s.q), n, 3)); F = np.zeros((len(s.q), n))
        for i, (ty, p, z, e, rad, cone, only) in enumerate(s.q):
            if ty == 'SUN': d = np.broadcast_to(z, (n, 3)); f = np.full(n, 1e5); k = np.full(n, e / math.pi)
            else:
                v = p - P; f = np.linalg.norm(v, axis=1); d = v / np.maximum(f, 1e-6)[:, None]; k = e / (4 * math.pi ** 2 * np.maximum(f, 0.3) ** 2)
                if ty == 'AREA': k = 4 * k * np.maximum(0, (d @ z))
                if ty == 'SPOT': k = 4 * k * ((d @ z) > cone)
                f = np.maximum(0.01, f - rad - 0.02)
            if only is not None: k = k * np.array([x in only for x in who])
            E[i], D[i], F[i] = k * np.maximum(0, (d * N).sum(1)), d, f
        if len(s.q):
            od = np.argsort(-E, 0)
            for r in range(len(s.q)):                                                     # strongest lamp first, stop as soon as a point is lit
                e = E[od[r], np.arange(n)]; j = np.nonzero((lv < s.LIT) & (e > s.DARK / 4))[0]
                if not len(j): continue
                t = w.cast(P[j] + N[j] * 2e-3, D[od[r, j], j], F[od[r, j], j], shadow=True, any_hit=True)[0]; lv[j] += np.where(np.isinf(t), e[j], 0)
        j = np.nonzero(lv < s.LIT)[0]
        if bounce and len(j):
            up = np.where(np.abs(N[j][:, 2:3]) < 0.9, [[0, 0, 1.0]], [[1.0, 0, 0]]); a = norm(np.cross(up, N[j])); b = np.cross(N[j], a); B = np.stack([a, b, N[j]], 1)
            d = np.einsum('kc,ncx->nkx', s.dome, B).reshape(-1, 3); o = np.repeat(P[j] + N[j] * 2e-3, 8, 0); T, K, Q, M_, mt = w.cast(o, d, shadow=True); g = np.where(K < 0, s.world, 0.0); h = np.nonzero(K >= 0)[0]
            nn = M_[h] * -np.sign((M_[h] * d[h]).sum(1))[:, None]; g[h] = s.level(w, Q[h], nn, [w.name[k] for k in K[h]], False) * [max(0.05, mt[k].col.mean()) for k in h] + [mt[k].emit for k in h]; lv[j] += g.reshape(-1, 8).mean(1)
        return lv

class Head:
    """a face to look for: 12 points on its front (brows, eyes, mouth), a box for its height"""
    def __init__(s, who, ob, group, P, box): s.who, s.ob, s.group, s.P, s.box = who, ob, group, np.array(P, float), np.array(box, float)
def find_heads(bpy, chars):
    out = []; seen = set()
    for c in chars:
        v = np.array([tuple(x.co) for x in c.head.data.vertices]); a, b = v.min(0), v.max(0); rx, ry, hz = (b[0] - a[0]) / 2, (b[1] - a[1]) / 2, (b[2] - a[2]) / 2; m = (a + b) / 2
        P = [(m[0] + rx * math.sin(q), m[1] - ry * math.cos(q), m[2] + hz * z) for z in (0.5, 0.15, -0.53) for q in (-0.52, -0.18, 0.18, 0.52)]
        out.append(Head(c.name, c.head, {o.name for o in c.neck.children_recursive}, P, [(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])])); seen |= out[-1].group
    pair = {}                                                                             # monsters: two eyeballs in one head
    for o in bpy.data.objects:
        if o.type == 'MESH' and 'eyeball' in o.name.lower() and o.name not in seen:
            h = o.parent
            while h is not None and not (h.type == 'MESH' and 'head' in h.name.lower()): h = h.parent
            if h is not None: pair.setdefault(h.name, []).append(o)
    bpy.context.view_layer.update()
    for hn, es in pair.items():
        if len(es) < 2: continue
        h = bpy.data.objects[hn]; I = h.matrix_world.inverted(); e = np.array([tuple(I @ x.matrix_world.translation) for x in es[:2]]); c = e.mean(0); sp = max(1e-3, float(np.linalg.norm(e[0] - e[1]))); v = np.array([tuple(x.co) for x in h.data.vertices]); top = h
        jaw = [tuple(I @ (x.matrix_world @ k.co)) for x in h.children_recursive if x.type == 'MESH' and 'jaw' in x.name.lower() for k in x.data.vertices]; z0 = min([k[2] for k in jaw] or [c[2] - 1.4 * sp]); y = c[1] - 0.4 * sp
        while top.parent is not None: top = top.parent
        P = [(c[0] + sp * x, y, z) for z in (c[2] + 0.3 * sp, c[2], c[2] - 0.45 * sp, max(z0, c[2] - 1.0 * sp)) for x in (-0.5, 0, 0.5)]; hx = min(float(np.abs(v[:, 0]).max()), 1.6 * sp)
        out.append(Head(plain(top.name), h, {hn} | {o.name for o in h.children_recursive}, P, [(x, y, z) for x in (-hx, hx) for z in (z0, float(v[:, 2].max()))]))
    return out

def protect(ep):
    """scene scripts write signs, cuts.json ... again on every run; leave a file alone when nothing in it would change (a render may be reading it)"""
    import builtins
    real = builtins.open
    def later(base):
        class Later(base):
            def close(s):
                if not s.closed and s.to:
                    b = s.getvalue(); b = b.encode() if isinstance(b, str) else b; p, s.to = s.to, None
                    if not (os.path.exists(p) and real(p, 'rb').read() == b):
                        with real(p, 'wb') as f: f.write(b)
                super().close()
        return Later
    T_, B_ = later(io.StringIO), later(io.BytesIO)
    def open_(f, mode='r', *a, **k):
        if 'w' in mode and isinstance(f, (str, os.PathLike)) and os.path.abspath(f).startswith(ep + '/'): b = (B_ if 'b' in mode else T_)(); b.to = os.path.abspath(f); return b
        return real(f, mode, *a, **k)
    builtins.open = open_

class quiet:
    """send everything Blender prints into a log file"""
    def __init__(s, log): s.log = log
    def __enter__(s): sys.stdout.flush(); sys.stderr.flush(); s.keep = os.dup(1), os.dup(2); s.f = open(s.log, 'ab'); os.dup2(s.f.fileno(), 1); os.dup2(s.f.fileno(), 2)
    def __exit__(s, *a): sys.stdout.flush(); sys.stderr.flush(); os.dup2(s.keep[0], 1); os.dup2(s.keep[1], 2); [os.close(k) for k in s.keep]; s.f.close()

class Scene:
    def __init__(s, ep, indoor=None):
        s.ep = os.path.abspath(ep); s.cfg = json.load(open(s.ep + '/episode.json')) if os.path.exists(s.ep + '/episode.json') else {}; g = s.cfg.get('guard', {})
        s.log = os.path.join(tempfile.gettempdir(), f'guard_{os.path.basename(s.ep)}.log'); open(s.log, 'w').close(); s.look = [None]
        sys.dont_write_bytecode = True; sys.path[:] = [LIB] + [p for p in sys.path if os.path.abspath(p or '.') != os.path.dirname(os.path.abspath(__file__))]
        try:
            with quiet(s.log):
                import bpy, runpy, studio
                protect(s.ep); cs = studio.cam_set
                def cam_set(cam, pos, look, *a, **k): s.look[0] = (tuple(pos), tuple(look)); return cs(cam, pos, look, *a, **k)
                studio.cam_set = cam_set; sys.argv = [s.ep + '/shots.py', 'none']; s.G = runpy.run_path(s.ep + '/shots.py', run_name='guard'); studio.APPLY[0] = None
        except BaseException:
            print('the scene script failed, last lines of ' + s.log); print(''.join(open(s.log, errors='replace').readlines()[-12:])); raise
        G = s.G; s.bpy = bpy; s.S = bpy.context.scene; s.cam = G.get('cam') or s.S.camera; s.names = [x[1].__name__ for x in G['SHOTS']]; s.apply = G['apply']
        global FPS; FPS = G.get('FPS', s.S.render.fps); fit = [v for k, v in G.items() if isinstance(v, (list, tuple)) and len(v) == len(s.names) + 1 and all(isinstance(x, (int, np.integer)) for x in v) and v[0] == 0 and list(v) == sorted(v)]
        s.FB = list(fit[0]) if fit else [round(x[0] * FPS) for x in G['SHOTS']] + [round(G['END'] * FPS)]
        s.indoor = indoor if indoor else g.get('indoor', G.get('INDOOR', False)); s.ignore = list(g.get('ignore', [])) + list(G.get('GUARD_IGNORE', [])); s.words = Words(s.ep, s.cfg)
        s.chars = [c for c in studio.CHARS if getattr(c, 'head', None) is not None and getattr(c, 'root', None) is not None]; s.by_root = {c.root.name: c for c in s.chars}; s.heads = find_heads(bpy, s.chars); s.units = {}; s.sky = {}
        s.geo = [o for o in bpy.data.objects if o.type in ('MESH', 'CURVE', 'FONT', 'SURFACE')]; off = {o.name for c in bpy.data.collections if c.hide_render for o in c.all_objects}; s.geo = [o for o in s.geo if o.name not in off]
        for o in s.geo:
            if o.hide_viewport and not o.hide_render: o.hide_viewport = False
        s.found = Found(); s.pics = {}
    # ---------------------------------------------------------------- who does an object belong to
    def unit(s, o):
        k = (o.name, o.parent.name if o.parent else ''); u = s.units.get(k)
        if u: return u
        path = [o]
        while path[-1].parent is not None: path.append(path[-1].parent)
        nm = [p.name for p in path]; c = next((s.by_root[n] for n in nm if n in s.by_root), None); own = plain(o.name)
        if c is not None: own = own[len(c.name) + 1:] if own.startswith(c.name + '_') else own
        sd = re.search(r'[._]?([LR])$', own); side = ' ' + sd[1] if sd else ''; low = own.lower()
        part = 'arm' + side if re.search(r'arm|hand|slv|sleeve|finger|palm', low) else 'leg' + side if re.search(r'leg|thigh|shin|foot|feet|shoe|sole|slipper', low) else 'head' if re.search(r'head|hair|eye|lid|jaw|teeth|mouth|brow|band|cup|hat', low) else 'body'
        if c is not None:
            if c.neck.name in nm: part = 'head'
            for q in 'LR':
                if c.sh[q].name in nm: part = 'arm ' + q
                if c.hip[q].name in nm: part = 'leg ' + q
        u = (c.name if c else plain(nm[-1]), part if c or len(path) > 1 else '', c is not None, nm[-1]); s.units[k] = u; return u
    def skip(s, kind, shot, *names):
        return any(fnmatch.fnmatch(f'{kind}:{shot}', p) if ':' in p else any(fnmatch.fnmatch(plain(n), p) for n in names) for p in s.ignore)
    # ---------------------------------------------------------------- camera
    def aim(s):
        M = s.cam.matrix_world; s.O = np.array(M.translation); s.RC = np.array(M.to_3x3().normalized()); f = s.cam.data.view_frame(scene=s.S); s.hw, s.hh = abs(f[0].x / f[0].z), abs(f[0].y / f[0].z); s.sx, s.sy = f[0].x + f[2].x, f[0].y + f[2].y
        L = s.look[0]; dof = s.cam.data.dof; s.focus = dof.focus_distance if dof.use_dof and dof.focus_object is None else None
        if s.focus is None and L and np.linalg.norm(np.array(L[0]) - s.O) < 0.5: s.focus = float(np.linalg.norm(np.array(L[1]) - np.array(L[0])))
    def rays(s, w=GW, h=GH):
        x, y = np.meshgrid(((np.arange(w) + .5) / w * 2 - 1) * s.hw, (1 - (np.arange(h) + .5) / h * 2) * s.hh); return norm(np.stack([x, y, -np.ones_like(x)], -1).reshape(-1, 3)) @ s.RC.T
    def uv(s, P):
        q = (np.asarray(P, float) - s.O) @ s.RC; z = np.where(np.abs(q[:, 2]) < 1e-6, -1e-6, q[:, 2]); return .5 - q[:, 0] / z / s.hw / 2, .5 + q[:, 1] / z / s.hh / 2, -q[:, 2]
    # ---------------------------------------------------------------- one picture
    def check(s, i, f, span):
        shot, F, sh = s.names[i], s.found, (GH, GW); s.aim(); w = World(s.bpy, s.geo); D = s.rays(); n = len(D); O = np.broadcast_to(s.O, (n, 3)); V = w.V
        T, K, P, N, M = w.cast(O, D); hit = K >= 0; miss = ~hit; U = [s.unit(w.L[k]) if k >= 0 else ('', '', False, '') for k in K]; grid = lambda m: np.asarray(m).reshape(sh)
        def add(kind, what, mask, size=None, info=False, key=None, names=()):
            if not s.skip(kind, shot, *names): F.add(shot, f, kind, what, float(mask.mean()) if size is None else size, mask, info, key)
        top = lambda m, q=2: ' + '.join(k for k, _ in sorted({x: sum(1 for a in np.nonzero(m)[0] if plain(w.name[K[a]]) == x) for x in {plain(w.name[K[a]]) for a in np.nonzero(m)[0] if K[a] >= 0}}.items(), key=lambda x: -x[1])[:q])
        used = set(K[hit].tolist()); wide = lambda k: float(w.size[k].max())
        # -- EDGE: a flat picture with nothing behind it is a sky picture; its border must stay outside the view
        for k in used:
            q = np.nonzero(K == k)[0]; dim = np.ptp(np.array([tuple(c) for c in w.E[k].bound_box]), 0)
            if w.name[k] in s.sky or dim.min() > 2e-3 * dim.max() or wide(k) < 8 or abs(N[q[0]][2]) > 0.7: continue
            if (w.cast(P[q] + D[q] * 0.05, D[q])[1] < 0).mean() > 0.8: s.sky[w.name[k]] = True
        sky = np.array([k >= 0 and w.name[k] in s.sky for k in K]); indoor = s.indoor is True or (isinstance(s.indoor, (list, tuple, set)) and shot in s.indoor); low = D[:, 2] < -0.004
        import cv2
        by_sky = cv2.dilate(grid(sky).astype(np.uint8), np.ones((3, 3))) > 0; hole = np.zeros(sh, bool); edge = np.zeros(sh, bool)
        for b in blobs(grid(miss & (low | indoor)), 0.004):
            if indoor and (b & by_sky).sum() >= 3: edge |= b
            else: hole |= b
        if sky.mean() > 0.005:
            for b in blobs(grid(miss & ~low & (not indoor)), 0.004): edge |= b
        if edge.any(): add('EDGE', 'the sky picture (' + ', '.join(sorted({plain(w.name[k]) for k in used if w.name[k] in s.sky})) + ') ends here, plain background shows', edge, key='sky')
        if hole.any(): add('HOLE', 'nothing there: the rays leave the world' + ('' if indoor else ' below the horizon'), hole, key='nothing')
        # -- HOLE: two walls in exactly the same plane block each other's light: Cycles draws them solid black
        same = np.zeros(n, bool); pair = {}
        for c0 in range(0, n, 400):
            q = np.nonzero(hit[c0:c0 + 400])[0] + c0; near = ((P[q, None] > w.lo[None] - 2e-3) & (P[q, None] < w.hi[None] + 2e-3)).all(2) & ~w.clear & w.cam
            for a, r in zip(q, near):
                for k in np.nonzero(r)[0]:
                    if k == K[a]: continue
                    h = w.hit(k, V(P[a] - D[a] * .02), V(D[a]), .04)
                    if h and abs((np.array(h[1]) - P[a]) @ N[a]) < SAME and abs(np.array(h[2]) @ N[a]) > .9999: same[a] = True; p = tuple(sorted((plain(w.name[k]), plain(w.name[K[a]])))); pair[p] = pair.get(p, 0) + 1; break
        if same.mean() >= 0.004: p = max(pair, key=pair.get); add('HOLE', f'black: {p[0]} and {p[1]} lie in the same plane (move one by 0.03)', grid(same), key='same plane', names=p)
        # -- HOLE: places no light can reach, and the back of flat walls
        q = np.nonzero(hit & ~sky & ~same & np.array([m is None or m.emit < 0.05 for m in M]))[0]; nf = N[q] * -np.sign((N[q] * D[q]).sum(1))[:, None]; lamps = Lamps(s.bpy, s.bpy.data.objects); dark = np.zeros(n, bool); dark[q] = lamps.level(w, P[q], nf, [w.name[K[a]] for a in q]) < Lamps.DARK
        m = np.zeros(sh, bool)
        for b in blobs(cv2.morphologyEx(grid(dark).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)) > 0, 0.01): m |= b
        if m.any(): z = top(m.ravel()); add('HOLE', f'black: no light reaches {z}', m, key='dark', names=z.split(' + '))
        back = (N * D).sum(1) > 0; back &= np.array([k >= 0 and not sky[a] and wide(k) >= 6 and np.ptp(np.array([tuple(c) for c in w.E[k].bound_box]), 0).min() < 1e-3 for a, k in enumerate(K)]) if back.any() else False
        if back.mean() >= 0.02: z = top(back); add('HOLE', f'the back side of {z}', grid(back), key='back', names=z.split(' + '))
        # -- FACE
        heads = s.faces(w, f, span); best = max([h for h in heads if h['seen']], key=lambda h: h['size'], default=None); seen = {h['who'] for h in heads if h['seen']}
        for h in heads:
            if h['angle'] < 65 and h['size'] >= 0.045 and h['in'] >= 0.6 and h['blocked'] >= 0.4: add('FACE', f"{h['who']}'s face is {100 * h['blocked']:.0f}% covered by {h['by']}", h['mask'], h['size'], key=h['who'] + ' covered', names=(h['who'],))
            elif h['angle'] < 65 and 0.07 <= h['size'] < 0.45 and 0.3 <= h['out'] < 1: add('FACE', f"{h['who']}'s face is cut off by the picture edge", h['mask'], h['size'], key=h['who'] + ' cut', names=(h['who'],))
            elif h['seen'] and h['text'] and h['size'] >= 0.06: add('FACE', f"{h['who']}'s face sits under the {h['text']}", h['mask'], h['size'], key=h['who'] + ' text', names=(h['who'],))
        big = max([h for h in heads if h['in'] >= 0.5], key=lambda h: h['size'], default=None)
        if big and big['size'] < 0.09: add('FACE', f"tiny: the biggest head ({big['who']}) is under 9% of the height" + ('' if best else ', no face to see'), big['mask'], big['size'], True, 'tiny')
        elif best is None: add('FACE', 'no face to see' + (f" ({big['who']} {'looks away' if big['angle'] >= 75 else 'is covered'})" if big else ''), big['mask'] if big else np.zeros(sh, bool), big['size'] if big else 0.0, True, 'none')
        # -- BLOCKER
        flat = np.abs(N[:, 2]) > 0.9; who, part = {}, {}
        for a in np.nonzero(hit & ~sky & ~flat | hit & np.array([u[2] for u in U]))[0]:
            u = U[a]; who.setdefault((u[0], u[2]) if u[2] or u[1] else (w.name[K[a]], False), []).append(a)
            if u[2]: part.setdefault((u[0], u[1]), []).append(a)
        fo = max(s.focus or float(np.median(T[hit]) if hit.any() else 1.0), best['dist'] if best else 0)
        for (x, ch), a in who.items():
            nd = float(np.percentile(T[a], 25))
            if len(a) / n > 0.25 and nd < 0.36 * fo and x not in seen:
                z = np.zeros(n, bool); z[a] = True; ps = sorted(((len(v), p[1]) for p, v in part.items() if p[0] == x), reverse=True); add('BLOCKER', f'{plain(x)} stands in front of the camera' + (f" ({', '.join(f'{p} {100 * c / n:.0f}%' for c, p in ps[:2])})" if ps else ''), grid(z), key=x, names=(x,))
        for (x, p), a in part.items():
            if len(a) / n > 0.30 and not p.startswith('arm') and x not in seen and (shot, 'BLOCKER', x, False) not in F.rows: z = np.zeros(n, bool); z[a] = True; add('BLOCKER', f"{x}'s {p} fills the picture", grid(z), key=x + p, names=(x,))
        z = np.zeros(n, bool); z[[a for (x, p), q in part.items() if p.startswith('arm') for a in q]] = True
        if z.mean() > 0.28: add('BLOCKER', 'arms fill the picture (' + ', '.join(f'{x} {p} {100 * len(q) / n:.0f}%' for (x, p), q in sorted(part.items(), key=lambda v: -len(v[1])) if p.startswith('arm') and len(q) / n > 0.04) + ')', grid(z), key='arms', names=[x for x, _ in part])
        # -- INSIDE
        for k in np.nonzero(((s.O > w.lo - .25) & (s.O < w.hi + .25)).all(1) & ~w.clear & w.cam)[0]:
            ok, loc, nor, idx = w.E[k].closest_point_on_mesh(w.IM[k] @ V(s.O))
            if not ok: continue
            d = float(np.linalg.norm(np.array(w.MW[k] @ loc) - s.O)); q = K == k
            if d < 0.25 and (q.any() or d < 0.06): add('INSIDE', f'camera is {d:.2f} away from {plain(w.name[k])}', grid(q), key=w.name[k], names=(w.name[k],))
            elif w.size[k].min() < 6 and w.size[k].min() > 0.3 and q.mean() > 0.3 and w_inside(w, k, s.O): add('INSIDE', f'camera is inside {plain(w.name[k])}', grid(q), key=w.name[k], names=(w.name[k],))
        s.cross(w, K, P, add, grid)
        # -- small coloured drawing of this moment for the sheet
        c = np.array([(.25, .45, .8) if m_ is None else m_.col for m_ in M]) * np.where(hit, .45 + .55 * np.abs((N * D).sum(1)), 1)[:, None]; c[same | dark] = 0; s.pics[f] = ((c.clip(0, 1) ** (1 / 2.2) * 255).astype(np.uint8).reshape(GH, GW, 3), [h['dots'] for h in heads if h['in'] > 0 and h['angle'] < 85])
    def faces(s, w, f, span):
        """for every head in the view: how much of its front can be seen, how tall it is, where it looks, what covers it"""
        out = []; V = w.V; t0, t1 = span; idx = {x: k for k, x in enumerate(w.name)}
        words = [b for t in np.arange(t0, t1 + 1e-6, 0.08) for b in s.words.boxes(t)]; words = list(dict.fromkeys(words))
        for h in s.heads:
            if h.ob.name not in idx: continue
            m = np.array(w.MW[idx[h.ob.name]]); P = h.P @ m[:3, :3].T + m[:3, 3]; B = h.box @ m[:3, :3].T + m[:3, 3]; c = P.mean(0); fw = norm(m[:3, :3] @ np.array((0, -1.0, 0))); u, v, z = s.uv(P); bu, bv, bz = s.uv(B)
            ins = (u > 0) & (u < 1) & (v > 0) & (v < 1) & (z > 0)
            if not ins.any() or bz.min() <= 0: continue
            d = P - s.O; L = np.linalg.norm(d, axis=1); d = d / L[:, None]; T, K = w.cast(np.broadcast_to(s.O, d.shape), d, L + 0.5)[:2]; tol = 0.22 * np.linalg.norm(np.ptp(B, 0)) / 1.7; ang = math.degrees(math.acos(max(-1, min(1, float(fw @ norm(s.O - c))))))
            cov = ins & (T < L - tol); free = ins & ~cov; by = [s.unit(w.L[k]) for k in K[cov]]; by = [x[0] + ("'s " + x[1] if x[2] and x[1] else '') if x[0] != h.who else 'own ' + x[1] for x in by]
            tx = {}
            for nm, (a0, b0, a1, b1) in words: tx[nm] = max(tx.get(nm, 0), ((u > a0) & (u < a1) & (v > b0) & (v < b1) & free).sum() / 12)
            g = np.zeros((GH, GW), bool); x0, x1, y0, y1 = (int(np.clip(q, 0, r)) for q, r in ((bu.min() * GW, GW - 1), (bu.max() * GW, GW - 1), (bv.min() * GH, GH - 1), (bv.max() * GH, GH - 1))); g[y0:y1 + 1, x0:x1 + 1] = True
            tn = max(tx, key=tx.get) if tx else None
            out.append(dict(who=h.who, size=float(np.ptp(bv)), angle=ang, blocked=float(cov.sum() / max(1, ins.sum())), by=max(set(by), key=by.count) if by else '', out=1 - ins.mean(), seen=bool(free.sum() >= 5 and ang < 75), dist=float(L.mean()), text=tn if tn and tx[tn] >= 0.33 else '', mask=g, dots=(u, v), **{'in': float(ins.mean())}))
        return out
    def cross(s, w, K, P, add, grid):
        """limbs, bodies and heads that are deep inside another character or inside furniture, where the camera can see it"""
        vis = {int(k) for k in np.unique(K) if k >= 0}; solid = [k for k in vis if not w.clear[k] and w.size[k].min() > 0.12]
        for a in vis:
            u = s.unit(w.L[a]); bb = np.array([tuple(c) for c in w.E[a].bound_box]); dim = np.ptp(bb, 0)
            if not u[2] or w.size[a].min() < 0.25 or (u[1] == 'head' and w.L[a].name not in {h.ob.name for h in s.heads}): continue
            q = None
            for b in solid:
                x = s.unit(w.L[b])
                if x[0] == u[0] or (x[2] and x[1] == 'head' and w.L[b].name not in {h.ob.name for h in s.heads}): continue
                ov = np.minimum(w.hi[a], w.hi[b]) - np.maximum(w.lo[a], w.lo[b])
                if ov.min() <= 0.08 or np.prod(ov) < 0.12 * np.prod(w.size[a]): continue
                if q is None:
                    g = np.stack(np.meshgrid(*[np.linspace(-.36, .36, z) for z in (3, 3, 5)], indexing='ij'), -1).reshape(-1, 3) * dim + bb.mean(0); m = np.array(w.MW[a]); q = g @ m[:3, :3].T + m[:3, 3]; q = q[[w_inside(w, a, p) for p in q]]
                if len(q) < 8: break
                r = np.array([w_inside(w, b, p) for p in q])
                if r.mean() < 0.4: continue
                c = q[r].mean(0); z = (np.linalg.norm(P - c, axis=1) < 0.6 * max(0.6, w.size[a].max())) & ((K == a) | (K == b))
                if z.sum() >= 4: add('CROSS', f"{u[0]}'s {u[1]} is {100 * r.mean():.0f}% inside {x[0] + (chr(39) + 's ' + x[1] if x[2] else '')}", grid(z), key=f'{u[0]} {u[1]} {x[0]}', names=(u[0], w.name[b]))
    def picture(s, f):
        import cv2
        c, dots = s.pics[f]; im = cv2.resize(c, (216, 384), interpolation=cv2.INTER_NEAREST)
        for u, v in dots:
            if len(u) < 12: continue
            for q in ((5, 6) if len(u) == 12 else ()): cv2.circle(im, (int(np.clip(u[q], -1, 2) * 216), int(np.clip(v[q], -1, 2) * 384)), max(1, int(abs(u[7] - u[4]) * 216 * 0.12)), (20, 20, 20), -1)
            cv2.line(im, *[(int(np.clip(u[q], -1, 2) * 216), int(np.clip(v[q], -1, 2) * 384)) for q in (9, 10)], (20, 20, 20), 1)
        return im

def w_inside(w, k, p):
    """is the point inside a closed mesh? odd number of walls in two opposite directions"""
    for d in ((0.013, 0.007, 1.0), (-0.013, -0.007, -1.0)):
        d = w.V(d).normalized(); a = w.V(p); n = 0
        while n < 14:
            h = w.hit(k, a, d)
            if h is None: break
            n += 1; a = h[1] + d * 2e-4
        if n % 2 == 0: return False
    return True

def run_scene(ep, indoor=None, shots=None, out=None):
    t0 = time.time(); s = Scene(ep, indoor); tb = time.time() - t0; n = 0
    for i, nm in enumerate(s.names):
        if shots and nm not in shots: continue
        a, b = s.FB[i], s.FB[i + 1]; fs = sorted({a + 2, (a + b) // 2, b - 3}) if b - a >= 8 else [(a + b) // 2]
        for j, f in enumerate(fs):
            with quiet(s.log): s.S.frame_set(f); s.apply(f); s.bpy.context.view_layer.update()
            lo = a if j == 0 else (fs[j - 1] + f) // 2; hi = b - 1 if j == len(fs) - 1 else (f + fs[j + 1]) // 2; s.check(i, f, (lo / FPS, hi / FPS)); n += 1
    rows = s.found.table(s.names); bad = [r for r in rows if not r['info']]; out = out or s.ep + '/out/guard_sheet.jpg'
    if rows: sheet(rows, s.picture, out, f'SCENE CHECK {os.path.basename(s.ep)}: red = problem, orange = info')
    print(f"--- scene: {len(shots or s.names)} shots, {n} moments, {len(bad)} problems, {len(rows) - len(bad)} infos, {time.time() - t0:.0f}s (build {tb:.0f}s)" + (f' -> {out}' if rows else ' -> OK')); return 1 if bad else 0

# ================================================================ PART 2: the finished video
VW, VH = 270, 480
def read_frames(path):
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'quiet', '-i', path, '-vf', f'scale={VW}:{VH}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    try:
        while True:
            b = p.stdout.read(VW * VH * 3)
            if len(b) < VW * VH * 3: break
            yield np.frombuffer(b, np.uint8).reshape(VH, VW, 3)
    finally: p.kill(); p.wait()
def luma(im): return im.astype(np.float32) @ np.array([.299, .587, .114], np.float32)

def black_areas(Y, words):
    """solid black with a sharp border: holes, double walls. -> (those areas, everything that is nearly black). Outlines are thin and vanish, captions are left out"""
    import cv2
    m = cv2.morphologyEx((Y < 10).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0; m &= ~words; out = np.zeros(Y.shape, bool)
    def hole(b):                                                                          # no shading at all inside, clearly brighter things right next to it
        b8 = b.astype(np.uint8); ring = (cv2.dilate(b8, np.ones((13, 13), np.uint8)) > 0) & ~(cv2.dilate(b8, np.ones((9, 9), np.uint8)) > 0) & ~words; return (Y[b] < 1.5).mean() > 0.82 and cv2.distanceTransform(b8, cv2.DIST_L2, 3).max() > 5.5 and ring.sum() > 20 and (Y[ring] > 30).mean() >= 0.6
    for b in blobs(m, 0.01):
        if hole(b): out |= b
    if out.any():
        for b in blobs(m & ~out, 0.003):                                                  # its smaller neighbours of the same kind
            if hole(b): out |= b
    return out, m

def sky_seam(im):
    """a dead straight edge in the upper half between a smooth blue area (plain background colour) and the brighter sky picture"""
    import cv2
    lab = cv2.cvtColor(im, cv2.COLOR_RGB2LAB).astype(np.float32); lab[..., 0] /= 2.55; lab[..., 1:] -= 128; soft = cv2.GaussianBlur(lab, (0, 0), 1.0); hf = np.abs(lab - cv2.GaussianBlur(lab, (0, 0), 2.0)).sum(2); e = np.zeros((VH, VW), np.uint8)
    for c, k, o in ((0, 2.55, 0), (1, 1, 128), (2, 1, 128)): e |= cv2.Canny(np.clip(soft[..., c] * k + o, 0, 255).astype(np.uint8), 12, 30)
    L = cv2.HoughLinesP(e[:VH // 2 + 8], 1, np.pi / 360, 40, minLineLength=int(0.17 * VW), maxLineGap=4)
    if L is None: return None
    for x0, y0, x1, y1 in sorted(np.asarray(L).reshape(-1, 4).astype(float).tolist(), key=lambda l: -math.hypot(l[2] - l[0], l[3] - l[1]))[:40]:
        if abs(y1 - y0) > 0.36 * abs(x1 - x0): continue                                   # sky pictures stand upright: their top edge is level or slightly tilted, steep edges are buildings
        n = np.array([y0 - y1, x1 - x0]) / math.hypot(x1 - x0, y1 - y0); q = np.linspace(.05, .95, 48)
        def strip(a, off):
            r = []
            for o in off:
                x = x0 + (x1 - x0) * q + n[0] * o; y = y0 + (y1 - y0) * q + n[1] * o; k = (x >= 0) & (x < VW - 1) & (y >= 0) & (y < VH - 1); r.append(a[y[k].astype(int), x[k].astype(int)])
            return np.concatenate(r)
        s = [(strip(lab, o), strip(hf, h)) for o, h in (((-10, -7, -5), (-12, -9, -7)), ((5, 7, 10), (7, 9, 12)))]
        if min(len(a) for a, _ in s) < 100: continue
        (ca, ha), (cb, hb) = [(np.median(a, 0), float(h.mean())) for a, h in s]
        for (a, h, st), (b, g) in (((ca, ha, s[0][0]), (cb, hb)), ((cb, hb, s[1][0]), (ca, ha))):   # a = plain background, b = sky picture
            if a[2] < -14 and a[0] > 12 and h < 1.15 and b[0] > 28 and b[2] < 12 and abs(b[1]) < 16 and g < 4.5 and np.linalg.norm(a - b) > 14:
                m = (np.linalg.norm(soft - a, axis=2) < 11).astype(np.uint8); k, lb = cv2.connectedComponents(m); sd = -7 if a is ca else 7
                px, py = (np.clip(x0 + (x1 - x0) * q + n[0] * sd, 0, VW - 1).astype(int), np.clip(y0 + (y1 - y0) * q + n[1] * sd, 0, VH - 1).astype(int)); ids = lb[py, px]; ids = ids[ids > 0]
                if not len(ids): continue
                r = lb == np.bincount(ids).argmax()
                if r.mean() > 0.008 and (r[0].any() or r[:, 0].any() or r[:, -1].any()) and hf[r].mean() < 1.6: return r
    return None

def dull_face(im, Y):
    """Noob's face = the biggest compact yellow area with orange headphones on both sides and two eyes -> (area, contrast between eyes and skin 0..255) or None"""
    import cv2
    h = cv2.cvtColor(im, cv2.COLOR_RGB2HSV); m = ((h[..., 0] > 18) & (h[..., 0] < 34) & (h[..., 1] > 60) & (h[..., 2] > 25)).astype(np.uint8); orange = (h[..., 0] > 6) & (h[..., 0] < 17) & (h[..., 1] > 90) & (h[..., 2] > 40)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    for i in sorted(range(1, n), key=lambda i: -st[i, 4]):
        x, y, w, hh, a = [int(v) for v in st[i]]
        if a < 0.006 * m.size: return None
        if not 0.75 < w / hh < 1.4: continue
        c, _ = cv2.findContours((lab == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(c, key=cv2.contourArea); f = np.zeros(m.shape, np.uint8); cv2.drawContours(f, [c], -1, 1, -1); k = max(2, int(.16 * w)); y0, y1 = y + int(.25 * hh), y + int(.8 * hh)
        if f.sum() < 0.88 * cv2.contourArea(cv2.convexHull(c)) or orange[y0:y1, max(0, x - k):x + k].mean() < .12 or orange[y0:y1, x + w - k:x + w + k].mean() < .12: continue
        z = cv2.erode(f, np.ones((3, 3), np.uint8)) > 0; box = np.zeros(m.shape, bool); box[y0:y + int(.72 * hh), x + int(.12 * w):x + int(.88 * w)] = True; z &= box; skin = float(np.median(Y[z])); d = np.abs(Y - skin); best = (0, None)
        eye = [(b, np.nonzero(b)[0].mean(), np.nonzero(b)[1].mean(), b.sum()) for b in blobs(z & (d > max(6, 0.10 * skin)), 0) if 0.003 < b.sum() / a < 0.16]
        for p, (bp, yp, xp, ap) in enumerate(eye):
            for bq, yq, xq, aq in eye[:p]:
                if abs(yp - yq) < .12 * hh and .15 * w < abs(xp - xq) < .6 * w and .4 < ap / aq < 2.5 and abs((xp + xq) / 2 - x - w / 2) < .28 * w: best = max(best, (float(ap + aq), float(np.mean([np.percentile(d[b], 80) for b in (bp, bq)]))))
        if best[1] is not None: return lab == i, best[1]
    return None

def run_video(path, cuts, out=None):
    global FPS
    import cv2
    t0 = time.time(); C = json.load(open(cuts)); fb, names = C['fb'], C['names']; ep = os.path.dirname(os.path.dirname(os.path.abspath(cuts))); cfg = json.load(open(ep + '/episode.json')) if os.path.exists(ep + '/episode.json') else {}
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip().split('/'); FPS = float(r[0]) / float(r[1] if len(r) > 1 else 1)
    words = Words(ep, cfg); indoor = cfg.get('guard', {}).get('indoor', False); F = Found(); G = []; light, dark = {}, {}; step = max(1, round(FPS / 6)); near = {c + d for c in fb[1:-1] for d in range(-3, 4)}; shot = lambda f: names[max(j for j in range(len(names)) if fb[j] <= f)]; yy, xx = np.mgrid[0:VH, 0:VW]
    ig = cfg.get('guard', {}).get('ignore', []); add = lambda f, kind, *a, **k: None if any(':' in p and fnmatch.fnmatch(f'{kind}:{shot(f)}', p) for p in ig) else F.add(shot(f), f, kind, *a, **k)
    for f, im in enumerate(read_frames(path)):
        G.append(cv2.resize(cv2.cvtColor(im, cv2.COLOR_RGB2GRAY), (90, 160), interpolation=cv2.INTER_AREA))
        if f % step or f in near or f > fb[-1] - 0.4 * FPS: continue                      # cuts carry flashes, dips and zooms on purpose, the end fades out
        Y = luma(im); w = np.zeros((VH, VW), bool)
        if Y.mean() < 14: continue                                                         # fade to black
        for nm, (a, b, c, d) in words.boxes(f / FPS):
            if nm != 'app buttons': w[int(b * VH) - 4:int(d * VH) + 5, int(max(0, a) * VW):int(c * VW) + 1] = True
        m, dim = black_areas(Y, w); light.setdefault(shot(f), []).append(float(Y.mean())); dark.setdefault(shot(f), []).append(float(dim.mean()))
        if m.any(): add(f, 'BLACK', 'solid black area with a sharp border (hole or double wall?)', float(m.mean()), m, pic=im)
        if indoor is not True and not (isinstance(indoor, list) and shot(f) in indoor):
            m = sky_seam(im)
            if m is not None: add(f, 'SEAM', 'hard straight edge: plain blue next to the sky picture', float(m.mean()), m, pic=im)
        q = dull_face(im, Y)
        if q and q[1] < 30: add(f, 'FACE', 'the face is hard to read (weak contrast)', float(q[0].mean()), q[0], pic=im)
    G = np.array(G, np.uint8); n = len(G); ok = np.ones((160, 90), bool)
    for y0, y1 in ((.06, .24), (.62, .80)): ok[int(y0 * 160):int(y1 * 160)] = False       # words may move on a frozen picture
    full = lambda m: cv2.resize(np.asarray(m, np.uint8), (VW, VH), interpolation=cv2.INTER_NEAREST) > 0; g = G[:, ok].astype(np.int16); i = 0
    while i < n - 1:
        j = i + 1
        while j < n and np.abs(g[j] - g[i]).mean() < 0.6 and np.percentile(np.abs(g[j] - g[i]), 99.5) < 6: j += 1
        if (j - 1 - i) / FPS >= 0.6: F.add(shot(i), i, 'FROZEN', 'the picture stands still', 1.0, np.ones((VH, VW), bool), key=f'{i}'); add_end(F, shot(i), f'{i}', j - 1); i = j
        else: i += 1
    d = np.array([0.0] + [float(np.abs(g[k] - g[k - 1]).mean()) for k in range(1, n)])
    for k in range(1, n - 1):
        lo = min(d[k], d[k + 1])
        if lo > 5 and not (k in near and (g[k] > g[k - 1]).mean() > 0.9) and np.abs(g[k + 1] - g[k - 1]).mean() < 0.45 * lo: m = np.abs(G[k].astype(int) - G[k - 1]) > 12; add(k, 'FLASH', 'one single different frame', float(m.mean()), full(m), key=f'{k}')
    keep = {r['f']: r['pic'] for r in F.rows.values() if r['pic'] is not None}; want = {r['f'] for r in F.rows.values()} - set(keep)
    if want:                                                                               # second look, only to fetch pictures for the sheet
        for f, im in enumerate(read_frames(path)):
            if f in want: keep[f] = im
            if f >= max(want): break
    rows = F.table(names); out = out or os.path.dirname(os.path.abspath(path)) + '/guard_sheet.jpg'; bad = [r for r in rows if not r['info']]
    if rows: sheet(rows, lambda f: keep[f], out, f'VIDEO CHECK {os.path.basename(path)}: problem areas in red')
    q = {s: np.median(v) for s, v in light.items()}; dk = [(s, np.median(v)) for s, v in dark.items() if np.median(v) > 0.2]
    if q: print(f'info brightness {np.mean(list(q.values())):.0f} of 255 (goal 75-120), darkest shot {min(q, key=q.get)} {min(q.values()):.0f}' + (', nearly black over a big part: ' + ', '.join(f'{s} {100 * v:.0f}%' for s, v in sorted(dk, key=lambda x: -x[1])[:8]) if dk else ''))
    print(f'--- video: {len(names)} shots, {n} frames, {len(bad)} problems, {time.time() - t0:.0f}s' + (f' -> {out}' if rows else ' -> OK')); return 1 if bad else 0
def add_end(F, shot, key, f): r = F.rows[(shot, 'FROZEN', key, False)]; r['f1'] = f

def main(a):
    if len(a) < 2 or a[0] not in ('scene', 'video'): print(__doc__); return 2
    opt = lambda k: a[a.index(k) + 1] if k in a else None
    if a[0] == 'scene': return run_scene(a[1], '--indoor' in a or None, opt('--shots').split(',') if '--shots' in a else None, opt('--sheet'))
    return run_video(a[1], a[2], opt('--sheet'))

if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
