# looks.py - hair (GPT 22B), face pieces (GPT 16B), outfits (GPT wardrobe2) and random extras for the bendified Char. 2026-12-21
#   import looks as LK
#   ch = Char('mia', dict(shirt='#e84a5f', pants='#f5cd30', face='kid2')); BD.bendify(ch)
#   LK.add_hair(ch, 12, '#3a2418')                   # style number 1-20 or name ('high_ponytail'), colour, optional colour2
#   LK.outfit(ch, 'skirt', colors=None)              # wardrobe preset (see PRESETS); clothes follow pose()/walk()/MC.apply automatically
#   f = LK.add_face(ch, 'giant_teeth_jaw'); LK.set_jaw(f, 30)   # face piece (drawn mouth/eyes under it are hidden automatically)
#   LK.transform(ch, k)                              # 0..1 normal -> monster (cracks, wide smile, hollow sockets + ink, extra eyes, jaw)
#   ex = LK.random_extra('x1', seed=7, kind='kid')   # deterministic crowd extra (body + hair + outfit + colours); ex.size = suggested scale
import bpy, math, random, os, glob, colorsys
from mathutils import Vector, Matrix, Quaternion, Euler
import studio
from studio import mat, lin, Char
import bendy as BD
import mocap as MC

HAIR_DIR = '/home/claude/assets/gpt3d/hair22b'
FACE_DIR = '/home/claude/assets/gpt3d/faces16b'
HAIRS = sorted(os.path.basename(p)[:-4] for p in glob.glob(HAIR_DIR + '/*.glb'))          # '01_wave_quiff' .. '20_victory_rolls'
PIECES = sorted(os.path.basename(p)[:-4] for p in glob.glob(FACE_DIR + '/*.glb'))
# which drawn features each face piece replaces (README 16B: disable painted eyes under sockets / puffy eyes, painted mouth under the 3 mouths)
HIDES = {'hollow_sockets': 'eyes', 'wet_puffy_eyes': 'eyes', 'giant_teeth_jaw': 'mouth', 'stitched_mouth': 'mouth', 'too_wide_smile': 'mouth'}

def _import(path):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path)
    return [o for o in bpy.data.objects if o not in before]

def _attach(objs, ch):
    """the verified 22B/16B attach rule: every imported root goes on the neck pivot with an identity transform"""
    for o in objs:
        if o.parent not in objs:
            o.parent = ch.neck; o.matrix_parent_inverse.identity(); o.location = (0, 0, 0)
            o.rotation_mode = 'XYZ'; o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)

def _hexrgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def _rgbhex(c): return '#%02x%02x%02x' % tuple(max(0, min(255, round(x * 255))) for x in c)
def shade(hexc, l=0.0, s=0.0):
    """lighter (l>0) / darker (l<0) and more / less saturated version of a hex colour"""
    h, L, S = colorsys.rgb_to_hls(*_hexrgb(hexc)); return _rgbhex(colorsys.hls_to_rgb(h, max(0, min(1, L + l)), max(0, min(1, S + s))))

# ---------------------------------------------------------------- hair (22B)
def hair_style(style):
    """1..20, '07', 'flame_mohawk' or '07_flame_mohawk' -> file key"""
    if isinstance(style, int): return HAIRS[style - 1]
    s = str(style)
    for k in HAIRS:
        if s == k or s == k[3:] or s == k[:2] or k.startswith(s + '_'): return k
    raise KeyError(f'unknown hairstyle {style!r}; have {HAIRS}')

_HMESH = {}
def _hair_mesh(key):
    if key not in _HMESH:
        objs = _import(f'{HAIR_DIR}/{key}.glb'); o = next(x for x in objs if x.type == 'MESH'); me = o.data
        for x in objs: bpy.data.objects.remove(x, do_unlink=True)
        me.use_fake_user = True; _HMESH[key] = me
    return _HMESH[key]

def hair_mat(hexc, name='hair', rough=0.34, base=None):
    """sculpted-hair plastic: per-character copy, soft strand streaks, darker underneath, sheen + coat (object space of the 22B meshes:
    origin at the neck pivot, hair spans z ~0.1..2.1)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
    c = lin(hexc) if hexc else tuple(base[:3]); dark = tuple(x * 0.55 for x in c)
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sp.inputs[0])
    wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.inputs['Scale'].default_value = 9.0
    wv.inputs['Distortion'].default_value = 3.0; wv.inputs['Detail'].default_value = 2.0; L(tc.outputs['Object'], wv.inputs['Vector'])
    st = N.new('ShaderNodeValToRGB'); E = st.color_ramp.elements; E[0].position = 0.3; E[0].color = (*[x * 0.84 for x in c], 1); E[1].position = 0.75; E[1].color = (*c, 1)
    L(wv.outputs['Fac'], st.inputs['Fac'])
    mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 0.25; mr.inputs[2].default_value = 1.25; L(sp.outputs['Z'], mr.inputs[0])
    gr = N.new('ShaderNodeValToRGB'); G = gr.color_ramp.elements; G[0].position = 0.0; G[0].color = (*dark, 1); G[1].position = 0.7; G[1].color = (1, 1, 1, 1)
    L(mr.outputs[0], gr.inputs['Fac'])
    mu = N.new('ShaderNodeVectorMath'); mu.operation = 'MULTIPLY'; L(st.outputs['Color'], mu.inputs[0]); L(gr.outputs['Color'], mu.inputs[1])
    L(mu.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = 0.55
    for k, v in (('Coat Weight', 0.3), ('Coat Roughness', 0.15), ('Sheen Weight', 0.25)):
        try: b.inputs[k].default_value = v
        except Exception: pass
    try: b.inputs['Sheen Tint'].default_value = (*[min(1.0, x * 1.5 + 0.05) for x in c], 1)
    except Exception: pass
    return m

def add_hair(ch, style, color=None, color2=None, outline=True, fit=0, phones='auto'):
    """attach a 22B hairstyle to a Char (bendified or not). color: hex for the main hair (None = the model's own colours),
    color2: hex for the second material (None = a lighter tint of color). fit 1 = Clear_Temples shape key (use with extra_eyes).
    With headphones on (spec phones=True) the phones are refitted around the hair (phones='auto'), or the hair is skipped (phones='skip')."""
    if getattr(ch, 'hair_obj', None) is not None: remove_hair(ch)
    if ch.spec.get('phones') and phones == 'skip': return None
    key = hair_style(style); src = _hair_mesh(key); me = src.copy(); me.use_fake_user = False; me.name = f'{ch.name}_hair'
    o = bpy.data.objects.new(f'{ch.name}_hair', me); bpy.context.scene.collection.objects.link(o)
    _attach([o], ch)
    for i, m0 in enumerate(src.materials):
        nm = m0.name.split('.')[0].lower(); b0 = m0.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value
        if nm == 'hair2': col = color2 or (shade(color, 0.16, 0.05) if color else None)
        else: col = color
        me.materials[i] = hair_mat(col, f'{ch.name}_{nm}', base=b0)
    for p in me.polygons: p.use_smooth = True
    if me.shape_keys and 'Clear_Temples' in me.shape_keys.key_blocks: me.shape_keys.key_blocks['Clear_Temples'].value = float(fit)
    if outline and studio.INK_ON[0]: studio.add_ink(o, 0.022); o.modifiers['ink'].use_even_offset = False
    ch.hair_obj = o; ch.hair_key = key
    if ch.spec.get('phones'): fit_phones(ch)
    return o

def remove_hair(ch):
    o = getattr(ch, 'hair_obj', None)
    if o is not None:
        me = o.data; bpy.data.objects.remove(o, do_unlink=True)
        if me.users == 0: bpy.data.meshes.remove(me)
    ch.hair_obj = None
    if ch.spec.get('phones'): fit_phones(ch)

def hair_fit(ch, k, refit=True):
    """0 = default fit, 1 = Clear_Temples (hair swept off the temples / extra eyes); any value in between"""
    o = getattr(ch, 'hair_obj', None)
    if o is not None and o.data.shape_keys and 'Clear_Temples' in o.data.shape_keys.key_blocks:
        o.data.shape_keys.key_blocks['Clear_Temples'].value = k
        if refit and ch.spec.get('phones'): fit_phones(ch)

def _phones(ch):
    """the Char's headphone parts (studio.hair 'phones'): band curve, top pad, and per side cup / cap / ear pad"""
    P = getattr(ch, '_phones', None)
    if P: return P
    n = ch.name; band = bpy.data.objects.get(n + '_band'); bpad = bpy.data.objects.get(n + '_bandpad')
    if band is None or band.type != 'CURVE': return None
    side = [o for o in ch.neck.children if o.type == 'MESH' and abs(o.location.z - 0.6) < 1e-3 and abs(o.location.y) < 1e-3
            and any(abs(abs(o.location.x) - x) < 1e-3 for x in (0.74, 0.865, 0.6)) and o.name.startswith((n + '_cup', n + '_cap', n + '_pad'))]
    P = ch._phones = dict(band=band, bandpad=bpad, side=[(o, o.location.copy()) for o in side],
                          pts=[tuple(p.co) for p in band.data.splines[0].points], loc=band.location.copy(), rot=band.rotation_euler.copy())
    return P

def _rr_radius(phi):
    """distance from the cup axis (0, 0.6) to the original rounded-rectangle band path (sides x=+-0.70, top z=1.30, corner r 0.30)"""
    c, s = math.cos(phi), math.sin(phi)
    def inside(t):
        x, z = abs(t * c), t * s
        return (x <= 0.7 and z <= 0.4) or (x <= 0.4 and z <= 0.7) or math.hypot(x - 0.4, z - 0.4) <= 0.3
    a, b = 0.0, 2.0
    for _ in range(30):
        m = (a + b) / 2; a, b = (m, b) if inside(m) else (a, m)
    return a

def fit_phones(ch, tilts=(0, -15, 15, -30, -45, 30), shapes=None):
    """refit Noob's headphones around the current hair: ear cups slide out until the pads sit on the hair, and the band is rebuilt
    as an arch that clears the hair (tilted back/forward about the cup axis when that needs a smaller arch, e.g. between buns).
    shapes: Clear_Temples values the fit must clear (default: the current one, plus 1 if transform() is in use)."""
    P = _phones(ch)
    if P is None: return None
    phis = [math.radians(a) for a in range(0, 181, 5)]; R0 = [_rr_radius(p) for p in phis]
    hair = getattr(ch, 'hair_obj', None)
    if hair is None:
        ch._pf = dict(phis=phis, R=R0, tilt=0, dx={-1: 0.0, 1: 0.0}, hair=False); _apply_phones(ch); return ch._pf
    from mathutils.bvhtree import BVHTree
    kb = hair.data.shape_keys.key_blocks if hair.data.shape_keys else None; v0 = kb['Clear_Temples'].value if kb and 'Clear_Temples' in kb else 0.0
    if shapes is None: shapes = (v0, 1.0) if getattr(ch, '_tf', None) else (v0,)
    bvhs = []
    for v in shapes:                                                    # hair in neck space (identity attach), ink shell included
        if kb and 'Clear_Temples' in kb: kb['Clear_Temples'].value = v
        bvhs.append(BVHTree.FromObject(hair, bpy.context.evaluated_depsgraph_get()))
    if kb and 'Clear_Temples' in kb: kb['Clear_Temples'].value = v0
    def cast(o, d):
        best = None
        for bv in bvhs:
            h = bv.ray_cast(o, d, 4.0)
            if h[0] is not None and (best is None or h[3] < best[3]): best = h
        return best
    C = Vector((0, 0, 0.6)); dx = {}
    for s in (-1, 1):                                                   # cups: rays along -+X through the cup disk
        xm = 0.0
        for r, k in ((0, 1), (0.15, 6), (0.29, 10)):
            for j in range(k):
                a = 2 * math.pi * j / k; h = cast(Vector((s * 4.0, r * math.cos(a), 0.6 + r * math.sin(a))), Vector((-s, 0, 0)))
                if h is not None: xm = max(xm, abs(h[0].x))
        dx[s] = max(0.0, xm + 0.02 - 0.55)
    best = None
    for tdeg in tilts:
        rot = Euler((math.radians(tdeg), 0, 0)); w = Vector((0, 1, 0)); w.rotate(rot); need = []
        for p in phis:
            d = Vector((math.cos(p), 0, math.sin(p))); d.rotate(rot); rh = 0.0
            for off in (-0.13, 0.0, 0.13):
                base = C + w * off; h = cast(base + d * 4.0, -d)
                if h is not None: rh = max(rh, (h[0] - base).dot(d))
            need.append(rh + 0.09)
        R = [max(r0, nd) for r0, nd in zip(R0, need)]
        R = [max(R[max(0, i - 1):i + 2]) for i in range(len(R))]                      # dilate, then smooth
        for _ in range(2): R = [R[0]] + [(R[i - 1] + 2 * R[i] + R[i + 1]) / 4 for i in range(1, len(R) - 1)] + [R[-1]]
        R = [max(r, nd) for r, nd in zip(R, need)]
        cost = max(max(r - r0 for r, r0 in zip(R, R0)), max(dx.values()) * 0.5) + 0.002 * abs(tdeg)
        if best is None or cost < best[0] - 1e-6: best = (cost, tdeg, R)
    ch._pf = dict(phis=phis, R=best[2], tilt=best[1], dx=dx, hair=True); _apply_phones(ch)
    ch.phones_fit = dict(tilt=best[1], cup_dx=(round(dx[-1], 3), round(dx[1], 3)), lift=round(max(r - r0 for r, r0 in zip(best[2], R0)), 3))
    return ch.phones_fit

def _apply_phones(ch, extra=(0.0, 0.0)):
    """write band + cups from the stored fit; extra = additional outward cup slide (left, right), e.g. for the temple eyes"""
    P = _phones(ch); F = getattr(ch, '_pf', None)
    if P is None: return
    if F is None: fit_phones(ch); F = ch._pf
    dx = {-1: F['dx'][-1] + extra[0], 1: F['dx'][1] + extra[1]}
    R = list(F['R']); phis = F['phis']
    for i, p in enumerate(phis):                                        # band ends always reach the cups; extra widening blends in with cos^2
        c = math.cos(p); s = 1 if c >= 0 else -1; R[i] += (dx[s] - F['dx'][s]) * c * c
    R[0] = max(R[0], 0.70 + dx[1]); R[-1] = max(R[-1], 0.70 + dx[-1])
    band = P['band']; cu = band.data; cu.splines.clear(); sp = cu.splines.new('POLY'); sp.points.add(len(phis) - 1)
    for i, p in enumerate(phis): sp.points[i].co = (R[i] * math.cos(p), 0, R[i] * math.sin(p), 1)
    band.location = (0, 0, 0.6); band.rotation_euler = (math.radians(F['tilt']), 0, 0)
    for o, l in P['side']: o.location = (l.x + (dx[1] if l.x > 0 else -dx[-1]), l.y, l.z)
    if P['bandpad']: hp = F['hair'] or F['tilt'] != 0; P['bandpad'].hide_render = hp; P['bandpad'].hide_viewport = hp

# ---------------------------------------------------------------- drawn face: hide eyes / mouth under face pieces
# The Char's face is a 512x512 image (studio.face_img or facekit.face_image) mapped on the head (v = z/1.05 + 0.53). A small mask is
# inserted in the head material: alpha *= 1 - hide_eyes * [above split] - hide_mouth * [below split]. The split line sits between eyes and
# mouth: image row 285 for studio faces (eyes end <= 264, mouths start >= 304) and row 330 for face-kit faces (eyes end <= 317, mouths >= 332).
SPLIT = {'studio': 285, 'kit': 330}
def _fmask(ch):
    if getattr(ch, '_fm', None): return ch._fm
    t = ch.ftex; nt = t.id_data; N = nt.nodes; L = nt.links.new
    lk = t.outputs['Alpha'].links[0]; dst = lk.to_socket; nt.links.remove(lk)
    src = t.inputs['Vector'].links[0].from_socket
    sp = N.new('ShaderNodeSeparateXYZ'); L(src, sp.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.clamp = True; L(sp.outputs['Y'], mr.inputs[0])  # 1 above the split (eyes)
    e = N.new('ShaderNodeMath'); e.operation = 'MULTIPLY'; L(mr.outputs[0], e.inputs[0]); e.inputs[1].default_value = 0.0            # hide_eyes
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L(mr.outputs[0], inv.inputs[1])
    m = N.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; L(inv.outputs[0], m.inputs[0]); m.inputs[1].default_value = 0.0            # hide_mouth
    ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'; L(e.outputs[0], ad.inputs[0]); L(m.outputs[0], ad.inputs[1])
    keep = N.new('ShaderNodeMath'); keep.operation = 'SUBTRACT'; keep.use_clamp = True; keep.inputs[0].default_value = 1.0; L(ad.outputs[0], keep.inputs[1])
    al = N.new('ShaderNodeMath'); al.operation = 'MULTIPLY'; L(t.outputs['Alpha'], al.inputs[0]); L(keep.outputs[0], al.inputs[1]); L(al.outputs[0], dst)
    ch._fm = dict(mr=mr, eyes=e.inputs[1], mouth=m.inputs[1]); _set_split(ch); return ch._fm

def _set_split(ch, row=None):
    fm = ch._fm
    if row is None:
        im = ch.ftex.image; row = SPLIT['kit' if (im is not None and im.name.startswith('fk_')) else 'studio']
    v = 1.0 - row / 512.0; fm['mr'].inputs[1].default_value = v - 0.018; fm['mr'].inputs[2].default_value = v + 0.018

MODES = {'normal': (0, 0), 'blank': (1, 1), 'no_mouth': (0, 1), 'no_eyes': (1, 0)}
def face_mode(ch, mode='normal', k=1.0, split=None):
    """hide the drawn face features: 'normal', 'blank' (no eyes, brows, mouth), 'no_mouth', 'no_eyes'. k < 1 fades them only partly.
    split: image row between eyes and mouth (None = auto from the face system in use)"""
    fm = _fmask(ch); he, hm = MODES[mode]; fm['eyes'].default_value = he * k; fm['mouth'].default_value = hm * k
    _set_split(ch, split); ch.fmode = (mode, k, split)

def _hide_levels(ch, eyes, mouth):
    fm = _fmask(ch); fm['eyes'].default_value = eyes; fm['mouth'].default_value = mouth; _set_split(ch)

# ---------------------------------------------------------------- face pieces (16B)
def add_face(ch, piece, auto=True):
    """attach a 16B face piece to the head (follows every head turn). Returns its objects (root first).
    auto=True hides the drawn eyes / mouth the piece replaces (face_mode)."""
    if piece not in PIECES: raise KeyError(f'unknown face piece {piece!r}; have {PIECES}')
    F = getattr(ch, 'faces', None)
    if F is None: F = ch.faces = {}
    if piece in F: return F[piece]
    objs = _import(f'{FACE_DIR}/{piece}.glb'); roots = [o for o in objs if o.parent not in objs]
    _attach(objs, ch)
    for o in objs:
        o.name = f'{ch.name}_{piece}_{o.name.split(".")[0]}'
        if o.type == 'MESH':
            for i, m0 in enumerate(o.data.materials):
                if m0 is not None: m1 = m0.copy(); m1.name = f'{ch.name}_{piece}_{m0.name.split(".")[0]}'; o.data.materials[i] = m1
            for p in o.data.polygons: p.use_smooth = True
    out = roots + [o for o in objs if o not in roots]
    for o in objs: o['piece'] = piece
    F[piece] = out; _deep_transparency()
    if auto: _auto_mode(ch); _cups(ch)
    return out

def remove_face(ch, piece):
    F = getattr(ch, 'faces', {})
    for o in F.pop(piece, []): bpy.data.objects.remove(o, do_unlink=True)
    _auto_mode(ch); _cups(ch)

def _deep_transparency():
    """masked / faded face pieces stack several transparent layers over the head's ink shell: give Cycles enough transparent bounces"""
    c = bpy.context.scene.cycles
    if c.transparent_max_bounces < 24: c.transparent_max_bounces = 24

def _cups(ch, need=None):
    """the 16B temple eyes (eye_06/07) sit where the ear pads are: slide the headphone cups out while they are visible"""
    if not ch.spec.get('phones') or _phones(ch) is None: return
    if need is None:
        xe = getattr(ch, 'faces', {}).get('extra_eyes')
        need = 0.215 if xe and not xe[0].hide_render and not getattr(ch, '_tf', None) else 0.0
    if getattr(ch, '_pf', None) is None: fit_phones(ch)
    _apply_phones(ch, (max(0.0, need - ch._pf['dx'][-1]), max(0.0, need - ch._pf['dx'][1])))

def _auto_mode(ch):
    hid = {HIDES.get(p) for p, objs in getattr(ch, 'faces', {}).items() if objs and not objs[0].hide_render}
    _hide_levels(ch, 1.0 if 'eyes' in hid else 0.0, 1.0 if 'mouth' in hid else 0.0)

def show_face(ch, piece, on=True):
    for o in getattr(ch, 'faces', {}).get(piece, []): o.hide_render = not on; o.hide_viewport = not on
    _auto_mode(ch); _cups(ch)

JAW_TABLE = [(0, 0, 0, 0), (10, .5, 0, 0), (20, 1, 0, 0), (27, .65, .35, 0), (30, .5, .5, 0), (40, 0, 1, 0), (50, 0, .5, .5), (60, 0, 0, 1)]
def set_jaw(objs, deg):
    """open the giant_teeth_jaw piece: lower_jaw hinge about its local +X (0..60 degrees) + matching mouth_lining shape keys (README table)"""
    deg = max(0.0, min(60.0, float(deg)))
    for o in objs:
        n = o.name
        if n.endswith('lower_jaw'):
            o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Quaternion((1, 0, 0), math.radians(deg))
        elif n.endswith('mouth_lining') and o.data.shape_keys:
            kb = o.data.shape_keys.key_blocks
            for i in range(1, len(JAW_TABLE)):
                d0, *w0 = JAW_TABLE[i - 1]; d1, *w1 = JAW_TABLE[i]
                if deg <= d1:
                    a = (deg - d0) / (d1 - d0); w = [x0 + (x1 - x0) * a for x0, x1 in zip(w0, w1)]; break
            for k_, v in zip(('open_20', 'open_40', 'open_60'), w): kb[k_].value = v

# ---------------------------------------------------------------- monster transformation (reveal masks + popping eyes)
_RV = []
def _reveal_group():
    """node group: alpha = clamp((R - |(|p - c| - o) * w|) / soft): a growing reveal around c (o mirrors it to +-x, w stretches it)"""
    if _RV and _RV[0].name in bpy.data.node_groups: return _RV[0]
    _RV.clear(); g = bpy.data.node_groups.new('LK_reveal', 'ShaderNodeTree'); I = g.interface
    for n, t in (('c', 'NodeSocketVector'), ('o', 'NodeSocketVector'), ('w', 'NodeSocketVector'), ('R', 'NodeSocketFloat'), ('soft', 'NodeSocketFloat')):
        I.new_socket(n, in_out='INPUT', socket_type=t)
    I.new_socket('alpha', in_out='OUTPUT', socket_type='NodeSocketFloat')
    N = g.nodes; L = g.links.new; gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput'); tc = N.new('ShaderNodeTexCoord')
    def vm(op, a, b=None):
        n = N.new('ShaderNodeVectorMath'); n.operation = op; L(a, n.inputs[0])
        if b is not None: L(b, n.inputs[1])
        return n
    q = vm('SUBTRACT', tc.outputs['Object'], gi.outputs['c']); q = vm('ABSOLUTE', q.outputs[0]); q = vm('SUBTRACT', q.outputs[0], gi.outputs['o'])
    q = vm('MULTIPLY', q.outputs[0], gi.outputs['w']); ln = vm('LENGTH', q.outputs[0])
    s = N.new('ShaderNodeMath'); s.operation = 'SUBTRACT'; L(gi.outputs['R'], s.inputs[0]); L(ln.outputs['Value'], s.inputs[1])
    d = N.new('ShaderNodeMath'); d.operation = 'DIVIDE'; d.use_clamp = True; L(s.outputs[0], d.inputs[0]); L(gi.outputs['soft'], d.inputs[1])
    L(d.outputs[0], go.inputs['alpha']); _RV.append(g); return g

def _reveal(objs, c, o=(0, 0, 0), w=(1, 1, 1), soft=0.06):
    """put a reveal mask on every material of these piece objects (their per-character copies); returns the R sockets"""
    g = _reveal_group(); out = []
    for ob in objs:
        if ob.type != 'MESH': continue
        for m in ob.data.materials:
            if m is None: continue
            nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
            if b is None: continue
            gn = nt.nodes.new('ShaderNodeGroup'); gn.node_tree = g
            gn.inputs['c'].default_value = c; gn.inputs['o'].default_value = o; gn.inputs['w'].default_value = w; gn.inputs['soft'].default_value = soft
            gn.inputs['R'].default_value = 0.0; nt.links.new(gn.outputs['alpha'], b.inputs['Alpha']); out.append(gn.inputs['R'])
    return out

def _sr(x, a, b): return 0.0 if x <= a else 1.0 if x >= b else (lambda t: t * t * (3 - 2 * t))((x - a) / (b - a))
def _pop(x):                                                            # 0..1 with a little overshoot (eyes popping open)
    x = max(0.0, min(1.0, x)); return 0.0 if x == 0 else 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2

TF_STAGES = dict(cracks=(0.0, 0.22), smile=(0.10, 0.33), mouth_off=(0.10, 0.17), sockets=(0.36, 0.56), eyes_off=(0.36, 0.43),
                 ink=(0.46, 0.66), temples=(0.62, 0.70), xeyes=(0.68, 0.92), teeth=(0.88, 1.0), jaw=(0.92, 1.0))
def transform(ch, k, jaw=None, look=(0.0, 0.0)):
    """0..1 normal -> monster (the 16B transformation strip): 0.33 = porcelain cracks + too-wide smile, 0.66 = + hollow sockets + black ink,
    1 = + seven extra eyes popping open and the smile turned into the giant jaw (opens to 27 deg; jaw=deg overrides, 0..60).
    Pieces are added on the first call. look=(x, y) turns the extra eyeballs (radians)."""
    T = getattr(ch, '_tf', None)
    if T is None:
        T = ch._tf = {}
        for p in ('porcelain_cracks', 'too_wide_smile', 'hollow_sockets', 'ink_tears', 'extra_eyes', 'giant_teeth_jaw'):
            T[p] = add_face(ch, p, auto=False)
        T['R'] = dict(cracks=_reveal(T['porcelain_cracks'], (-0.32, -0.62, 1.02), soft=0.1),
                      smile=_reveal(T['too_wide_smile'], (0, -0.62, 0.42), w=(1, 0.25, 0.7), soft=0.05),
                      sockets=_reveal(T['hollow_sockets'], (0, -0.62, 0.70), o=(0.21, 0, 0), soft=0.04),
                      ink=_reveal(T['ink_tears'], (0, -0.6, 0.70), w=(0, 0, 1), soft=0.05),
                      xroot=_reveal(T['extra_eyes'][:1], (0, -0.73, 1.0), soft=0.08),
                      teeth=_reveal(T['giant_teeth_jaw'], (0, -0.6, 0.4), w=(1, 0.2, 0.5), soft=0.05))
        bn = {o.name[len(f'{ch.name}_extra_eyes_'):]: o for o in T['extra_eyes']}
        T['eyes'] = [(bn[f'eye_{i:02d}'], bn[f'eyelid_{i:02d}'], Quaternion(bn[f'eye_{i:02d}'].rotation_quaternion),
                      Quaternion(bn[f'eyelid_{i:02d}'].rotation_quaternion)) for i in range(1, 8)]
        if ch.spec.get('phones') and getattr(ch, 'hair_obj', None) is not None: fit_phones(ch, shapes=(0.0, 1.0))
    S = TF_STAGES; st = lambda n: _sr(k, *S[n])
    for r in T['R']['cracks']: r.default_value = 1.7 * st('cracks')
    sm = st('smile') * (1 - st('teeth'))
    for r in T['R']['smile']: r.default_value = 0.75 * sm
    for r in T['R']['sockets']: r.default_value = 0.32 * st('sockets')
    for r in T['R']['ink']: r.default_value = 0.65 * st('ink')
    for r in T['R']['teeth']: r.default_value = 0.75 * st('teeth')
    xk = st('xeyes')
    for r in T['R']['xroot']: r.default_value = 1.15 * _sr(k, S['xeyes'][0], S['xeyes'][0] + 0.12)
    a0, a1 = S['xeyes']; span = (a1 - a0)
    order = {1: 0, 2: 1, 3: 1, 4: 2, 5: 2, 6: 3, 7: 3}
    for i, (eye, lid, q0, ql) in enumerate(T['eyes'], start=1):
        t0 = a0 + span * 0.18 * order[i]; sc = _pop((k - t0) / (span * 0.3)); op = _sr(k, t0 + span * 0.25, t0 + span * 0.45)
        for o in (eye, lid): o.scale = (sc,) * 3; o.hide_render = sc <= 1e-4
        eye.rotation_quaternion = q0 @ Euler((look[1], 0, look[0])).to_quaternion()
        lid.rotation_quaternion = ql @ Quaternion((1, 0, 0), math.radians(90) * (1 - op))
    hair_fit(ch, st('temples'), refit=False)
    sx = _pop((k - (a0 + span * 0.54)) / (span * 0.3)) if k > a0 else 0.0
    _cups(ch, 0.215 * min(1.0, sx))                                     # temple eyes 06/07 pop at 0.54 of the eye stage: cups slide out with them
    set_jaw(T['giant_teeth_jaw'], 27 * st('jaw') if jaw is None else jaw * (1 if k >= S['teeth'][0] else 0))
    vis = dict(porcelain_cracks=st('cracks'), too_wide_smile=sm, hollow_sockets=st('sockets'), ink_tears=st('ink'), giant_teeth_jaw=st('teeth'))
    for p, v in vis.items():                                            # fully hidden while unrevealed (no needless transparent layers)
        for o in T[p]: o.hide_render = v <= 1e-4
    T['extra_eyes'][0].hide_render = k <= a0
    other = {HIDES.get(p) for p, objs in ch.faces.items() if p not in T and objs and not objs[0].hide_render}
    _hide_levels(ch, max(st('eyes_off'), 1.0 if 'eyes' in other else 0.0), max(st('mouth_off'), 1.0 if 'mouth' in other else 0.0))
    ch.tf_k = k

# ---------------------------------------------------------------- outfits (GPT wardrobe2 on the bendified body)
# Only the Kid size fits a Char: Adult / Old wardrobe pivots sit at 2.2625 / 3.4125 (their bodies are 15% taller), while Char + bendify
# keep the kid joints (hips 2.0, shoulders 3.75). Grown-ups are made the channel's usual way: same body, bigger scale (ch.size).
ITEMS = ('hoodie', 'cardigan', 'puffer', 'track_jacket', 'overalls', 'apron', 'scarf', 'backpack', 'dress_skirt', 'track_pants',
         'shoe_sneaker', 'shoe_dance', 'rain_boot')
TOPS = ('hoodie', 'cardigan', 'puffer', 'track_jacket', 'overalls')
# preset: items (each with its own colours: fabric, fabric2, trim, button, metal, sole), body colours (shirt = torso under open pieces,
# legs = what shows under a skirt), a default face, hairstyle + hair colour for random extras, and a size (root scale vs a kid = 1.0)
PRESETS = {
    'school':  dict(items={'track_jacket': dict(fabric='#24407a', fabric2='#eef0f4', trim='#f2c14e', metal='#c9ced6'),
                           'track_pants': dict(fabric='#3a3f4a', fabric2='#3a3f4a', trim='#eef0f4'),
                           'shoe_sneaker': dict(fabric='#e8e8ec', fabric2='#24407a', trim='#f2c14e', sole='#fafafa', metal='#c9ced6'),
                           'backpack': dict(fabric='#d64545', fabric2='#a12f35', trim='#f2c14e', button='#2b2b30', metal='#c9ced6')},
                    shirt='#eef0f4', legs='#3a3f4a', face='kid1', hair=(1, '#5a3824'), size=1.0, kind='kid'),
    'hoodie':  dict(items={'hoodie': dict(fabric='#2f9e6e', fabric2='#23805a', trim='#f4f4f4', metal='#c9ced6'),
                           'track_pants': dict(fabric='#2b2d33', fabric2='#2b2d33', trim='#f4f4f4'),
                           'shoe_sneaker': dict(fabric='#f4f4f4', fabric2='#2f9e6e', trim='#2b2d33', sole='#fafafa', metal='#c9ced6')},
                    shirt='#2f9e6e', legs='#2b2d33', face='kid3', hair=(3, '#1f2a3a'), size=1.0, kind='kid'),
    'skirt':   dict(items={'cardigan': dict(fabric='#f3b5c9', fabric2='#fff8ef', trim='#ffffff', button='#d9577f'),
                           'dress_skirt': dict(fabric='#8e6bd8', fabric2='#fff3e2', trim='#c9b2ff'),
                           'shoe_dance': dict(fabric='#d9577f', fabric2='#ffffff', trim='#ffffff', sole='#7a2440', button='#f2c14e')},
                    shirt='#fff8ef', legs='#f7f1ea', face='kid2', hair=(4, '#8b3c23'), size=1.0, kind='kid'),
    'rainy':   dict(items={'puffer': dict(fabric='#f2c14e', fabric2='#e0a92e', trim='#2b2d33', metal='#c9ced6'),
                           'dress_skirt': dict(fabric='#3e6fb0', fabric2='#e8eef8', trim='#9cc3f0'),
                           'rain_boot': dict(fabric='#d64545', fabric2='#a12f35', trim='#f4f4f4', sole='#2b2b30', button='#f4f4f4')},
                    shirt='#f2c14e', legs='#2b2d33', face='lily', hair=(9, '#3a2418'), size=1.0, kind='kid'),
    'mom':     dict(items={'cardigan': dict(fabric='#7fa7c9', fabric2='#f4efe6', trim='#f4efe6', button='#5c4033'),
                           'dress_skirt': dict(fabric='#5a4b81', fabric2='#efe6f7', trim='#8a79b8'),
                           'shoe_dance': dict(fabric='#3b2f2f', fabric2='#3b2f2f', trim='#c9a26b', sole='#1e1a1a', button='#c9a26b')},
                    shirt='#f4efe6', legs='#e8c8a8', face='lily', hair=(6, '#4a2e1f'), size=1.18, kind='adult'),
    'dad':     dict(items={'puffer': dict(fabric='#3b5b46', fabric2='#2c4535', trim='#1e1f24', metal='#c9ced6'),
                           'track_pants': dict(fabric='#3d4452', fabric2='#3d4452', trim='#3d4452'),
                           'shoe_sneaker': dict(fabric='#5b4636', fabric2='#3a2c22', trim='#3a2c22', sole='#e9e2d6', metal='#8a8f96')},
                    shirt='#3b5b46', legs='#3d4452', face='mayor', hair=(13, '#2a1d16'), size=1.2, kind='adult'),
    'grandma': dict(items={'cardigan': dict(fabric='#a8607a', fabric2='#f6efe4', trim='#f6efe4', button='#e8d8a8'),
                           'dress_skirt': dict(fabric='#6d6a8a', fabric2='#ece8f4', trim='#a09cc0'),
                           'scarf': dict(fabric='#e8d8a8', fabric2='#c9a86a', trim='#f6efe4'),
                           'shoe_dance': dict(fabric='#4a3a3a', fabric2='#4a3a3a', trim='#d8c8a8', sole='#2a2222', button='#d8c8a8')},
                    shirt='#f6efe4', legs='#d8c0b0', face='grandpa', hair=(8, '#d9dbe0'), size=1.12, kind='old'),
    'nurse':   dict(items={'apron': dict(fabric='#ffffff', fabric2='#e9f4f4', trim='#d64545', button='#d64545'),
                           'track_pants': dict(fabric='#4fb3b0', fabric2='#4fb3b0', trim='#3d9895'),
                           'shoe_sneaker': dict(fabric='#ffffff', fabric2='#e6eeee', trim='#4fb3b0', sole='#ffffff', metal='#c9ced6')},
                    shirt='#4fb3b0', legs='#4fb3b0', face='smile', hair=(12, '#3a2418'), size=1.18, kind='adult'),
    'shop':    dict(items={'apron': dict(fabric='#2e8b57', fabric2='#2e8b57', trim='#f4f4f4', button='#f2c14e'),
                           'track_pants': dict(fabric='#2b2d33', fabric2='#2b2d33', trim='#2b2d33'),
                           'shoe_sneaker': dict(fabric='#2b2d33', fabric2='#2b2d33', trim='#f4f4f4', sole='#f4f4f4', metal='#8a8f96')},
                    shirt='#f2f2f2', legs='#2b2d33', face='kid3', hair=(15, '#3b2a20'), size=1.15, kind='adult'),
    'overalls': dict(items={'overalls': dict(fabric='#3d6fb6', fabric2='#2f5690', trim='#f2c14e', button='#f2c14e', metal='#c9ced6'),
                            'shoe_sneaker': dict(fabric='#d64545', fabric2='#f4f4f4', trim='#f4f4f4', sole='#fafafa', metal='#c9ced6')},
                     shirt='#f2c14e', legs='#3d6fb6', face='freckles', hair=(16, '#c1612c'), size=1.0, kind='kid'),
}
KINDS = {'kid': ('school', 'hoodie', 'skirt', 'rainy', 'overalls'), 'adult': ('mom', 'dad', 'nurse', 'shop'), 'old': ('grandma',)}

def recolor_body(ch, shirt=None, legs=None, shoes=None):
    """recolour the Char's torso (and stripe), the bendy thighs / shins / knee caps, and the bare feet"""
    for o in bpy.data.objects:
        if not o.name.startswith(ch.name + '_') or o.type != 'MESH' or not o.material_slots: continue
        rest = o.name[len(ch.name) + 1:]; m = None
        if shirt and rest == 'torso': m = mat(shirt, 0.6, 0.2)
        elif legs and rest.split('.')[0] in ('thigh', 'shin', 'cap_thigh', 'cap_shin'): m = mat(legs, 0.62, 0.2)
        elif shoes and rest.split('.')[0] in ('foot', 'cap_foot'): m = mat(shoes, 0.5)
        if m is not None: o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = m

def undress(ch):
    for o, _ in getattr(ch, 'cloth', []):
        try: bpy.data.objects.remove(o, do_unlink=True)
        except ReferenceError: pass
    ch.cloth = []

def outfit(ch, preset, colors=None, items=None, body=True):
    """dress a bendified Char in a PRESETS outfit (Kid-size wardrobe2 pieces). colors: {item: {material: hex}} overrides per item
    (materials: fabric, fabric2, trim, button, metal, sole). items: replace the preset's item list. The clothes then follow
    ch.pose()/walk()/MC.apply automatically; call LK.update(ch) after setting joint rotations by hand."""
    if not getattr(ch, 'bendy', False): BD.bendify(ch)
    P = PRESETS[preset]; its = dict(P['items']) if items is None else {i: P['items'].get(i, {}) for i in items}
    undress(ch)
    for it, cols in its.items():
        c = dict(cols); c.update((colors or {}).get(it, {})); BD.dress(ch, [it], 'Kid', colors=c)
    for o, part in ch.cloth:                       # bendy.dress uses add_ink's even-offset shell: it explodes into huge black spikes
        md = o.modifiers.get('ink')                 # on the cardigan / hoodie / puffer chest meshes (bbox 2-3x the piece)
        if md: md.use_even_offset = False; md.thickness = 0.022
    if any(t in its for t in TOPS) or 'dress_skirt' in its:            # README: the track_pants waistband can hide under tops
        for o, part in list(ch.cloth):
            if o.name.endswith('track_pants_belly'): o.hide_render = True; o.hide_viewport = True
    if body: recolor_body(ch, shirt=P.get('shirt'), legs=P.get('legs'))
    ch.outfit = preset; ch.size = P.get('size', 1.0); _register(ch); update(ch)
    return ch.cloth

# ---------------------------------------------------------------- per-frame update
_DRESSED = []
def update(ch):
    """refresh everything that depends on the pose: cloth shape keys (elbow/knee inserts, skirt) and the face split line"""
    if getattr(ch, 'cloth', None): cloth_update(ch)
    if getattr(ch, '_fm', None): _set_split(ch, (ch.fmode[2] if getattr(ch, 'fmode', None) else None))

def _register(ch):
    if ch not in _DRESSED: _DRESSED.append(ch)
    H = bpy.app.handlers.frame_change_pre
    if not any(getattr(h, '__name__', '') == '_lk_frame' for h in H): H.append(_lk_frame)   # runs after studio's APPLY handler

def _lk_frame(scene, *a):
    for ch in list(_DRESSED):
        try: update(ch)
        except ReferenceError: _DRESSED.remove(ch)

def cloth_update(ch):
    """bendy.cloth_update with the skirt fixed: GPT's driver weights (Rest 0-15 deg, Stride 15-25, Seated 60-90) leave ALL keys at 0
    between 25 and 60 degrees of thigh swing, i.e. the raw GLB 'Basis' skirt, which is a flat plate sticking 2.6 units out in front.
    Here Rest (0) -> Stride (15) -> Seated (35..80 deg, lifts the hem over a high knee) always sum to 1. Elbow / knee inserts: GPT's own expression (bend_000..bend_120, Basis at 150 deg)."""
    for o, part in getattr(ch, 'cloth', []):
        sk = o.data.shape_keys
        if not sk: continue
        kb = sk.key_blocks
        if part == 'belly' and 'Rest' in kb:
            l = ch.hip['L'].rotation_euler.x; r = ch.hip['R'].rotation_euler.x
            Q = max(-l, -r, abs(l) * 0.52, abs(r) * 0.52) * 57.2957795
            seat = min(1.0, max(0.0, (Q - 35) / 45)); rest = max(0.0, 1 - Q / 15); kb['Rest'].value = rest
            kb['Stride'].value = max(0.0, 1 - rest - seat); kb['Seated'].value = seat
        elif 'bend_000' in kb:
            j = (ch.el if 'arm' in part else ch.kn)[part[-1]]; f = BD._flex(j.rotation_euler) * 57.2957795 / 30.0
            for i in range(5): kb['bend_%03d' % (i * 30)].value = max(0.0, 1.0 - abs(min(5.0, f) - i))
