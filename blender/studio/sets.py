# sets.py — worlds + the giant for "The Face Shop" (Blender, uses studio.py). 2026-12-13
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector
from studio import *
from studio import _MESH

def prism_mesh(w, h, t):
    key = ('prism', w, h, t)
    if key in _MESH: return _MESH[key]
    bm = bmesh.new(); V = [bm.verts.new(p) for p in [(-t / 2, -w / 2, 0), (-t / 2, w / 2, 0), (-t / 2, 0, h), (t / 2, -w / 2, 0), (t / 2, w / 2, 0), (t / 2, 0, h)]]
    for f in [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]: bm.faces.new([V[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = D.meshes.new('prism'); bm.to_mesh(me); bm.free(); me.materials.append(None); _MESH[key] = me; return me

def checker_mat(h1, h2, scale=0.25, rough=0.35):
    m = D.materials.new('checker'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); ck = N.new('ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = scale; nt.links.new(tc.outputs['Object'], ck.inputs['Vector'])
    ck.inputs['Color1'].default_value = (*lin(h1), 1); ck.inputs['Color2'].default_value = (*lin(h2), 1); nt.links.new(ck.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; return m

def rr(c, x0, y0, x1, y1, r):
    c.new_sub_path(); c.arc(x1 - r, y0 + r, r, -math.pi / 2, 0); c.arc(x1 - r, y1 - r, r, 0, math.pi / 2); c.arc(x0 + r, y1 - r, r, math.pi / 2, math.pi); c.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi); c.close_path()
def txt(c, s, x, y, size, col=(0.1, 0.1, 0.1), bold=True, center=True):
    c.select_font_face('DejaVu Sans', 0, 1 if bold else 0); c.set_font_size(size); xb, yb, ew, eh, xa, ya = c.text_extents(s)
    c.move_to(x - (ew / 2 + xb if center else 0), y); c.set_source_rgb(*col); c.show_text(s)

# ---------------- textures ----------------
def tex_calendar():
    s, c = surf(400, 480); c.set_source_rgb(0.98, 0.97, 0.93); c.paint(); c.set_source_rgb(0.85, 0.15, 0.15); c.rectangle(0, 0, 400, 90); c.fill()
    txt(c, 'DECEMBER', 200, 62, 44, (1, 1, 1))
    for i in range(35):
        r, k = divmod(i, 7); x, y = 18 + k * 52, 110 + r * 70; c.set_source_rgb(0.75, 0.75, 0.75); c.rectangle(x, y, 50, 66); c.set_line_width(2); c.stroke()
        if i < 31: txt(c, str(i + 1), x + 25, y + 30, 22, (0.2, 0.2, 0.2))
    x, y = 18 + 6 * 52 + 25, 110 + 1 * 70 + 30; c.set_source_rgb(0.9, 0.1, 0.1); c.set_line_width(6); c.arc(x, y - 8, 30, 0, 6.3); c.stroke()
    txt(c, '10!', 300, 462, 40, (0.9, 0.1, 0.1)); return bimg('calendar', to_rgba(s))
def tex_photo():
    s, c = surf(360, 440); c.set_source_rgb(0.97, 0.96, 0.92); c.paint(); c.set_source_rgb(0.55, 0.8, 0.98); c.rectangle(24, 24, 312, 330); c.fill()
    c.set_source_rgb(0.42, 0.72, 0.35); c.rectangle(24, 280, 312, 74); c.fill()
    c.set_source_rgb(0.05, 0.41, 0.67); c.rectangle(110, 240, 140, 114); c.fill()
    txt(c, 'W', 180, 315, 52, (1, 1, 1))
    c.set_source_rgb(0.96, 0.8, 0.19); rr(c, 120, 120, 240, 240, 36); c.fill()
    c.save(); c.translate(120, 118); c.scale(120 / 512, 120 / 512); import studio; studio.draw_face(c, 'freckles'); c.restore()
    c.set_source_rgb(0.95, 0.3, 0.5); c.move_to(150, 122); c.line_to(180, 60); c.line_to(210, 122); c.close_path(); c.fill()
    c.set_source_rgb(0.95, 0.3, 0.3); c.arc(290, 110, 34, 0, 6.3); c.fill(); txt(c, '10', 290, 124, 38, (1, 1, 1))
    c.set_source_rgb(0.4, 0.4, 0.4); c.move_to(290, 144); c.line_to(270, 280); c.set_line_width(2); c.stroke()
    txt(c, 'Happy 10th!', 180, 400, 34, (0.25, 0.25, 0.3)); return bimg('photo', to_rgba(s))
def tex_banner(s_txt, w=1024, h=192, bg=(0.85, 0.12, 0.2)):
    s, c = surf(w, h); c.set_source_rgb(*bg); c.paint(); c.set_source_rgb(1, 0.85, 0.2)
    for i in range(0, w, 64): c.move_to(i, 0); c.line_to(i + 32, 26); c.line_to(i + 64, 0); c.fill()
    txt(c, s_txt, w / 2, h * 0.72, h * 0.42, (1, 1, 1)); return bimg('banner_' + s_txt[:6], to_rgba(s))
def tex_sign(lines, w=400, h=300, bg=(0.9, 0.1, 0.1), fg=(1, 1, 1)):
    s, c = surf(w, h); c.set_source_rgb(*bg); rr(c, 4, 4, w - 4, h - 4, 30); c.fill(); c.set_source_rgb(*fg); c.set_line_width(10); rr(c, 20, 20, w - 20, h - 20, 22); c.stroke()
    for i, L in enumerate(lines): txt(c, L, w / 2, h / 2 + (i - (len(lines) - 1) / 2) * h * 0.3 + h * 0.08, h * 0.2, fg)
    return bimg('sign_' + lines[0][:5], to_rgba(s))
def tex_poster(kind, price):
    s, c = surf(300, 380); c.set_source_rgb(0.99, 0.93, 0.75); c.paint(); c.set_source_rgb(0.96, 0.8, 0.19); rr(c, 40, 30, 260, 250, 50); c.fill()
    c.save(); c.translate(40, 22); c.scale(220 / 512, 220 / 512); import studio; studio.draw_face(c, kind); c.restore()
    txt(c, price, 150, 330, 46, (0.75, 0.1, 0.15)); return bimg('poster_' + kind, to_rgba(s))

# ---------------- the giant (the Face Man) ----------------
GS = 7.0      # giant scale vs an R6 kid
PATCH_KINDS = ['smile', 'grin', 'lily', 'worried', 'sad', 'happy', 'smug', 'stare', 'kid1', 'kid2', 'kid3', 'widegrin', 'mayor', 'shocked', 'scared', 'grin']
PATCH_BG = ['#f5cd30', '#f5cd30', '#f5cd30', '#eab892', '#f5cd30', '#cc8e69', '#f5cd30', '#ffcc99']
def patch_mat(ao, ac):
    m = D.materials.new('patches'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; Lk = nt.links.new
    oi = N.new('ShaderNodeObjectInfo'); tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); Lk(tc.outputs['UV'], sp.inputs[0])
    def M(op, a, b=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: Lk(v, n.inputs[i])
        return n.outputs[0]
    idx = M('FLOOR', M('MULTIPLY', oi.outputs['Random'], 15.999)); col = M('FLOORED_MODULO', idx, 4.0); row = M('FLOOR', M('DIVIDE', idx, 4.0))
    u = M('DIVIDE', M('ADD', sp.outputs['X'], col), 4.0); v = M('DIVIDE', M('ADD', sp.outputs['Y'], row), 4.0)
    cb = N.new('ShaderNodeCombineXYZ'); Lk(u, cb.inputs['X']); Lk(v, cb.inputs['Y'])
    to = N.new('ShaderNodeTexImage'); to.image = ao; tcl = N.new('ShaderNodeTexImage'); tcl.image = ac
    for t in (to, tcl): Lk(cb.outputs[0], t.inputs['Vector']); t.extension = 'CLIP'
    bo = N['Principled BSDF']; bc = N.new('ShaderNodeBsdfPrincipled')
    for b, t in ((bo, to), (bc, tcl)):
        Lk(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.45
        Lk(t.outputs['Color'], b.inputs['Emission Color'])
    ov = N.new('ShaderNodeValue'); ov.name = 'OPEN'; ov.outputs[0].default_value = 0.0
    em = N.new('ShaderNodeValue'); em.name = 'GLOW'; em.outputs[0].default_value = 0.0
    for b in (bo, bc): Lk(em.outputs[0], b.inputs['Emission Strength'])
    thr = M('FRACT', M('MULTIPLY', oi.outputs['Random'], 7.31)); op = M('GREATER_THAN', ov.outputs[0], thr)
    mx = N.new('ShaderNodeMixShader'); Lk(op, mx.inputs[0]); Lk(bc.outputs[0], mx.inputs[1]); Lk(bo.outputs[0], mx.inputs[2]); Lk(mx.outputs[0], N['Material Output'].inputs['Surface'])
    return m

def stick_patches(parent, size, center, faces, pm, rng, spacing=1.75, smin=1.2, smax=1.75):
    """cover the box (size, center in parent space) with face stickers on the listed faces: '+x','-x','+y','-y','+z'"""
    sx, sy, sz = size; cx, cy, cz = center; out = []
    for f in faces:
        ax = f[1]; sg = 1 if f[0] == '+' else -1
        if ax == 'x': U, V, nrm, du, dv = (0, 1, 0), (0, 0, 1), (sg, 0, 0), sy, sz
        elif ax == 'y': U, V, nrm, du, dv = (1, 0, 0), (0, 0, 1), (0, sg, 0), sx, sz
        else: U, V, nrm, du, dv = (1, 0, 0), (0, 1, 0), (0, 0, 1), sx, sy
        nu, nv = max(1, int(du / spacing)), max(1, int(dv / spacing))
        for i in range(nu):
            for j in range(nv):
                a = (i + 0.5) / nu - 0.5 + rng.uniform(-0.2, 0.2) / nu; b = (j + 0.5) / nv - 0.5 + rng.uniform(-0.2, 0.2) / nv
                p = Vector((cx, cy, cz)) + Vector(U) * a * du * 0.94 + Vector(V) * b * dv * 0.94 + Vector(nrm) * ((sx, sy, sz)['xyz'.index(ax)] / 2 + 0.03 + rng.uniform(0, 0.02))
                s = rng.uniform(smin, smax); n = Vector(nrm)
                q = (-n).to_track_quat('Y', 'Z') if ax != 'z' else Vector((0, 0, -1)).to_track_quat('Y', 'X')
                o = obj('patch', quad_mesh(1, 1), p, q.to_euler(), parent, pm, scale=(s, s, s))
                o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q @ Quaternion((0, 1, 0), rng.uniform(-0.45, 0.45)); out.append(o)
    return out

def giant_arm(name, root, side, BODY, pm, rng, patches=True):
    """long arm + 4 long fingers. returns dict(sh=shoulder empty, fingers=[(k1,k2)], tip=[empties])"""
    sh = empty(f'{name}_sh{side}', (side * 1.5 * GS, 0, 1.75 * GS), root)
    L = 3.7 * GS; W = 0.95 * GS
    arm = part(f'{name}_arm{side}', (W, W, L), (0, 0, -L / 2 + 0.2 * GS), BODY, sh, bev=0.35)
    if patches: stick_patches(arm, (W, W, L), (0, 0, 0), ['+x', '-x', '+y', '-y'], pm, rng)
    fingers = []
    for i in range(4):
        x = (-1.5 + i) * W / 4.2
        k1 = empty(f'{name}_k1{side}{i}', (x, -W * 0.15, -L + 0.2 * GS), sh); fl = 2.3 + 0.5 * (i in (1, 2))
        part(f'{name}_f1{side}{i}', (0.95, 1.0, fl), (0, 0, -fl / 2), BODY, k1, bev=0.25)
        k2 = empty(f'{name}_k2{side}{i}', (0, 0, -fl), k1); part(f'{name}_f2{side}{i}', (0.85, 0.9, fl * 0.9), (0, 0, -fl * 0.45), BODY, k2, bev=0.25)
        tip = empty(f'{name}_tip{side}{i}', (0, -0.5, -fl * 0.9), k2); fingers.append((k1, k2, tip))
    k1 = empty(f'{name}_th{side}', (side * -W * 0.45, -W * 0.45, -L + 0.6 * GS), sh); part(f'{name}_th1{side}', (0.9, 0.9, 2.4), (0, 0, -1.2), BODY, k1, bev=0.25)
    k1.rotation_euler = (0.5, side * -0.6, 0)
    return dict(sh=sh, fingers=fingers, thumb=k1, arm=arm)

class Giant:
    def __init__(s, name='giant', patches=True):
        rng = random.Random(7); s.name = name
        ao, ac = atlas_pair(PATCH_KINDS, PATCH_BG); s.pm = patch_mat(ao, ac)
        BODY = mat('#26262c', 0.62, 0.25); HEADM = mat('#30303a', 0.35, 0.45)
        s.root = empty(name); s.body = empty(name + '_body', (0, 0, 2 * GS * 1.25), s.root)
        T = (2 * GS, 1 * GS, 2 * GS); s.torso = part(name + '_torso', T, (0, 0, GS), BODY, s.body, bev=0.5)
        if patches: stick_patches(s.torso, T, (0, 0, 0), ['+x', '-x', '+y', '-y'], s.pm, rng)
        s.hip = {}; s.arm = {}
        for side, sg in (('L', -1), ('R', 1)):
            h = empty(f'{name}_hip{side}', (sg * 0.5 * GS, 0, 0), s.body); LL = 2 * GS * 1.25
            leg = part(f'{name}_leg{side}', (GS, GS, LL), (0, 0, -LL / 2), BODY, h, bev=0.45)
            if patches: stick_patches(leg, (GS, GS, LL), (0, 0, 0), ['+x' if sg > 0 else '-x', '-y', '+y'], s.pm, rng)
            s.hip[side] = h; s.arm[side] = giant_arm(name, s.body, sg, BODY, s.pm, rng, patches)
        s.neck = empty(name + '_neck', (0, 0, 2 * GS), s.body)
        s.hmat, s.ftex = head_mat('#30303a', name); s.ftex.image = face_img('stare')
        s.head = obj(name + '_head', cyl_mesh(HEAD_R, 1.2, 48, 0.22), (0, 0, 0.62 * GS * 1.15), (0, 0, 0), s.neck, s.hmat, scale=(GS * 1.05, GS * 1.05, GS * 1.25))
    def open_eyes(s, k): s.pm.node_tree.nodes['OPEN'].outputs[0].default_value = k
    def glow(s, k): s.pm.node_tree.nodes['GLOW'].outputs[0].default_value = k
    def place(s, x, y, z=0.0, yaw=0.0): s.root.location = (x, y, z); s.root.rotation_euler = (0, 0, yaw)
    def pose(s, aL=0.0, aR=0.0, sL=0.0, sR=0.0, lL=0.0, lR=0.0, yaw=0.0, up=0.0, tilt=0.0, lean=0.0, drop=0.0, curl=0.25, curlL=None, curlR=None):
        s.arm['L']['sh'].rotation_euler = (-aL, sL, 0); s.arm['R']['sh'].rotation_euler = (-aR, -sR, 0)
        s.hip['L'].rotation_euler = (-lL, 0, 0); s.hip['R'].rotation_euler = (-lR, 0, 0)
        s.neck.rotation_euler = (-up, tilt, yaw); s.body.rotation_euler = (lean, 0, 0); s.body.location = (0, 0, 2 * GS * 1.25 - drop)
        for side, c in (('L', curlL if curlL is not None else curl), ('R', curlR if curlR is not None else curl)):
            for k1, k2, tip in s.arm[side]['fingers']: k1.rotation_euler = (c, 0, 0); k2.rotation_euler = (c * 1.3, 0, 0)

class Hand:
    """just the giant's arm + hand coming through a ceiling (shop scenes)"""
    def __init__(s, pm):
        rng = random.Random(3); BODY = mat('#26262c', 0.62, 0.25); s.root = empty('hand_root')
        s.a = giant_arm('hand', s.root, 1, BODY, pm, rng, True); s.a['sh'].location = (0, 0, 0)
    def place(s, loc, rot=(0, 0, 0)): s.root.location = loc; s.root.rotation_euler = rot
    def curl(s, c, spread=0.0):
        for i, (k1, k2, tip) in enumerate(s.a['fingers']): k1.rotation_euler = (c, (i - 1.5) * spread, 0); k2.rotation_euler = (c * 1.3, 0, 0)
    def tip(s, i=1): return s.a['fingers'][i][2].matrix_world.translation.copy()

# ---------------- TOWN (origin) ----------------
HOUSE_COLS = [('#c4281c', '#5a3a2e'), ('#0d69ac', '#3c3c44'), ('#f2c94c', '#7b4a2b'), ('#f8f8f8', '#2f5d8a'), ('#7fb3d5', '#5a3a2e'), ('#e59866', '#4a4a52'), ('#a9dfbf', '#7b241c'), ('#d7bde2', '#2e4053')]
def house(x, y, yaw, wallc, roofc, rng, name='house'):
    r = empty(name, (x, y, 0), rot=(0, 0, yaw)); W, Dp, H = 16, 14, 11
    WM = mat(wallc, 0.7, 0.2); RM = mat(roofc, 0.6, 0.2); TR = mat('#f8f8f8', 0.5); GL = mat('#2b4a6b', 0.08, 0.6)
    part('wall', (W, Dp, H), (0, 0, H / 2 + 0.3), WM, r, bev=0.12)
    part('base', (W + 0.6, Dp + 0.6, 0.6), (0, 0, 0.3), mat('#8d8d8d', 0.8), r, bev=0.1)
    ang = math.atan2(5.2, Dp / 2 + 0.8); Lr = math.hypot(5.2, Dp / 2 + 0.8)
    for sg in (-1, 1): part('roof', (W + 1.6, Lr + 0.6, 0.6), (0, sg * (Dp / 2 + 0.8) / 2, H + 0.3 + 2.6), RM, r, rot=(-sg * ang, 0, 0), bev=0.1)
    for sx in (-1, 1): obj('gable', prism_mesh(Dp, 5.2, 0.5), (sx * (W / 2 - 0.25), 0, H + 0.3), (0, 0, 0), r, WM)
    for (wx, wz) in ((-4.5, 3.4), (4.5, 3.4), (-4.5, 8.2), (4.5, 8.2)):
        part('wf', (3.2, 0.4, 3.0), (wx, -Dp / 2 - 0.05, wz), TR, r, bev=0.08); part('wg', (2.6, 0.42, 2.4), (wx, -Dp / 2 - 0.1, wz), GL, r, bev=0.02)
        part('wb', (0.18, 0.46, 2.5), (wx, -Dp / 2 - 0.12, wz), TR, r, bev=0.02); part('wb2', (2.6, 0.46, 0.18), (wx, -Dp / 2 - 0.12, wz), TR, r, bev=0.02)
    part('door', (2.6, 0.35, 4.6), (0, -Dp / 2 - 0.08, 2.6), mat(rng.choice(['#7b4a2b', '#1f618d', '#145a32', '#922b21']), 0.5), r, bev=0.06)
    part('dframe', (3.2, 0.3, 5.0), (0, -Dp / 2 - 0.02, 2.75), TR, r, bev=0.06)
    part('knob', (0.25, 0.3, 0.25), (0.9, -Dp / 2 - 0.3, 2.6), mat('#d4ac0d', 0.25, 0.5, metal=0.8), r, bev=0.05)
    part('step', (4, 1.6, 0.5), (0, -Dp / 2 - 0.9, 0.25), mat('#a3a2a5', 0.8), r, bev=0.06)
    for bx in (-5.5, 5.5): part('bush', (3.2, 2.2, 2.0), (bx, -Dp / 2 - 1.4, 1.0), mat('#3c8d2f', 0.8), r, bev=0.5, seg=3)
    part('chim', (1.6, 1.6, 4), (4.5, 2.5, H + 4.5), mat('#8e4a3a', 0.8), r, bev=0.06)
    return r

def tree(x, y, rng, s=1.0):
    r = empty('tree', (x, y, 0)); part('trunk', (1.2 * s, 1.2 * s, 6 * s), (0, 0, 3 * s), mat('#6e4b2a', 0.85), r, bev=0.1)
    G = [mat('#2f8a3b', 0.8), mat('#3fa34d', 0.8), mat('#267a33', 0.8)]
    for i, (sz, z) in enumerate(((6.5, 7), (5, 9.6), (3.4, 11.6))):
        part('leaf', (sz * s, sz * s, 2.8 * s), (rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), z * s), G[i % 3], r, rot=(0, 0, rng.uniform(0, 1.5)), bev=0.35, seg=3)
    return r
def lamp(x, y, yaw):
    r = empty('lamp', (x, y, 0), rot=(0, 0, yaw)); M = mat('#3a3d44', 0.45, 0.4)
    part('post', (0.45, 0.45, 9.5), (0, 0, 4.75), M, r, bev=0.06); part('arm', (0.35, 2.4, 0.35), (0, -1.0, 9.3), M, r, bev=0.05)
    part('lampbox', (1.1, 1.3, 0.7), (0, -2.1, 9.0), mat('#fff1c4', 0.3, emit=0.0), r, bev=0.12); return r

def build_town(rng):
    T = {}
    G = noise_mat('#5fae45', '#79c454', 0.05, 0.85, 'grass'); obj('ground', box_mesh(900, 900, 1, 0, 0), (0, 60, -0.5), (0, 0, 0), None, G)
    A = noise_mat('#46464e', '#55555e', 0.4, 0.75, 'asphalt'); part('road', (12, 260, 0.2), (0, 40, 0.1), A, bev=0)
    for yy in range(-80, 160, 8): part('dash', (0.5, 3.6, 0.22), (0, yy, 0.12), mat('#f5cd30', 0.6), bev=0)
    SW = mat('#c9c8c2', 0.8)
    for sx in (-1, 1):
        for yy in range(-88, 168, 6): part('slab', (3.8, 5.85, 0.45), (sx * 8, yy + 3, 0.22), SW, bev=0.05)
        part('curb', (0.4, 260, 0.5), (sx * 6.1, 40, 0.25), mat('#9e9d97', 0.8), bev=0.05)
    ys = list(range(-70, 100, 22))
    for i, y in enumerate(ys):
        for sx in (-1, 1):
            wc, rc = HOUSE_COLS[(i * 2 + (sx > 0)) % len(HOUSE_COLS)]; house(sx * 21, y, -sx * math.pi / 2, wc, rc, rng)
            if i % 2 == 0: lamp(sx * 7.5, y + 11, sx * math.pi / 2)
            tree(sx * rng.uniform(33, 40), y + rng.uniform(-6, 6), rng, rng.uniform(0.9, 1.25))
            mb = empty('mbox', (sx * 10.5, y - 4, 0)); part('mpost', (0.3, 0.3, 2.6), (0, 0, 1.3), mat('#5d4037', 0.8), mb, bev=0.04)
            part('mb', (0.9, 1.6, 0.9), (0, 0, 2.9), mat(['#1f618d', '#c0392b', '#f8f8f8'][i % 3], 0.45), mb, bev=0.15)
    T['alley'] = (21, 51)
    light('AREA', (20, 51, 13), 1800, (0.85, 0.9, 1.0), 5, name='alley_fill')   # gap between houses at y=44 and y=66 on the +x side
    bins = [((15.6, 49.6), '#2e7d32'), ((15.9, 52.5), '#1565c0'), ((27.0, 49.3), '#6d4c41')]
    for (bx, by), c in bins: part('bin', (2.2, 2.2, 3.2), (bx, by, 1.6), mat(c, 0.55), bev=0.15); part('lid', (2.4, 2.4, 0.3), (bx, by, 3.3), mat(c, 0.5), bev=0.08)
    for k in range(3): part('crate', (2.4, 2.4, 2.4), (26.8, 52.4 + k * 0.3, 1.2 + k * 2.4 * (k < 2)), mat('#b9770e', 0.75), rot=(0, 0, 0.2 * k), bev=0.1)
    # plaza + stage + banner
    part('plaza', (70, 34, 0.3), (0, 128, 0.15), mat('#b8b0a2', 0.75), bev=0.05)
    part('stage', (16, 7, 1.4), (-18, 128, 0.7), mat('#c0392b', 0.55), bev=0.12); part('stagetop', (16.4, 7.4, 0.3), (-18, 128, 1.5), mat('#f8f8f8', 0.5), bev=0.06)
    part('podium', (2.4, 1.8, 3.4), (-18, 126.4, 3.3), mat('#2e4053', 0.5), bev=0.1)
    bim = tex_banner('HAPPY FACE DAY!')
    for px in (-31, -5): part('pole', (0.5, 0.5, 16), (px, 131, 8), mat('#8d8d8d', 0.5, 0.4, metal=0.6), bev=0.08)
    img_plane('banner', bim, 25, 4.6, (-18, 131, 13.2))
    rngb = random.Random(4)
    for k in range(9):
        bx, by = -30 + k * 3.1, 131.5 + rngb.uniform(-1, 1); bz = 17 + rngb.uniform(0, 3)
        obj('balloon', sphere_mesh(1.0, 20), (bx, by, bz), (0, 0, 0), None, mat(['#e74c3c', '#f1c40f', '#3498db', '#2ecc71', '#e84393'][k % 5], 0.22, 0.5), scale=(1, 1, 1.18))
        obj('string', cyl_mesh(0.03, bz - 13.6, 6, 0, False), (bx, by, (bz + 13.6) / 2 - 0.5), (0, 0, 0), None, mat('#eeeeee', 0.6))
    # the Face Shop (pieces so it can break apart)
    shop = {}; SM = mat('#5b2c6f', 0.65, 0.2); TRM = mat('#f4d03f', 0.4, 0.3)
    shop['root'] = empty('shop', (0, 165, 0)); W, Dp, H = 30, 26, 30
    def wall(nm, pivot, size, off, rot=(0, 0, 0)):
        p = empty('piv_' + nm, pivot, shop['root']); part(nm, size, off, SM, p, rot=rot, bev=0.2); shop[nm] = p; return p
    fw = wall('front', (0, -Dp / 2, 0), (W, 1.2, H), (0, 0, H / 2)); wall('back', (0, Dp / 2, 0), (W, 1.2, H), (0, 0, H / 2))
    wall('left', (-W / 2, 0, 0), (1.2, Dp, H), (0, 0, H / 2)); wall('right', (W / 2, 0, 0), (1.2, Dp, H), (0, 0, H / 2))
    part('door', (5, 0.5, 8), (0, -0.6, 4), mat('#1b1b22', 0.4), fw, bev=0.1); part('doorfr', (6.2, 0.4, 9), (0, -0.4, 4.5), TRM, fw, bev=0.1)
    for wx in (-9, 9):
        for wz in (7, 15, 23): part('sw', (4, 0.4, 5), (wx, -0.7, wz), mat('#1d1135', 0.1, 0.5), fw, bev=0.05); part('swf', (4.6, 0.3, 5.6), (wx, -0.62, wz), TRM, fw, bev=0.06)
    for i, ch in enumerate('FACES'): text('sigl', ch, (-7.2 + i * 3.6, -0.9, 13), 4.4, TRM, fw, extrude=0.35)
    rp = empty('piv_roof', (0, 0, H), shop['root']); shop['roof'] = rp
    obj('roof', cone_mesh(W * 0.74, 0.0, 12, 4), (0, 0, 6), (0, 0, math.pi / 4), rp, mat('#2c1a3a', 0.6), scale=(1, Dp / W, 1))
    sg = empty('piv_sign', (0, -Dp / 2 + 2, H + 8), shop['root']); shop['sign'] = sg
    obj('signdisc', cyl_mesh(5.5, 0.8, 48, 0.2), (0, 0, 0), (math.pi / 2, 0, 0), sg, mat('#f5cd30', 0.4))
    img_plane('signface', face_img('smile'), 9.4, 9.4, (0, -0.45, 0), (0, 0, 0), sg)
    part('signpost', (0.8, 0.8, 8), (0, 0.6, -6), mat('#3a3d44', 0.5), sg, bev=0.1)
    T['shop'] = shop
    tw = empty('tower', (-48, 70, 0)); TM = mat('#8d99ae', 0.5, 0.4, metal=0.3)
    for lx, ly in ((-3, -3), (3, -3), (-3, 3), (3, 3)): part('tleg', (0.8, 0.8, 22), (lx, ly, 11), TM, tw, bev=0.1)
    obj('tank', cyl_mesh(6, 8, 40, 0.4), (0, 0, 26), (0, 0, 0), tw, mat('#d5dbdb', 0.45, 0.4)); obj('troof', cone_mesh(6.6, 0, 3.5, 40), (0, 0, 31.7), (0, 0, 0), tw, mat('#c0392b', 0.5))
    for k in range(7): obj('hill', sphere_mesh(1.0, 24), (rng.uniform(-260, 260), rng.uniform(320, 420), -20), (0, 0, 0), None, G, scale=(rng.uniform(60, 110), rng.uniform(40, 60), rng.uniform(35, 60)))
    return T

# ---------------- interiors ----------------
def room(cx, cy, w, d, h, wallc, floor_m, ceil=True, name='room', door_gap=None):
    WM = mat(wallc, 0.85, 0.15); r = empty(name, (cx, cy, 0))
    obj('floor', box_mesh(w, d, 0.4, 0, 0), (0, 0, -0.2), (0, 0, 0), r, floor_m)
    part('wb', (w, 0.6, h), (0, d / 2, h / 2), WM, r, bev=0); part('wl', (0.6, d, h), (-w / 2, 0, h / 2), WM, r, bev=0); part('wr', (0.6, d, h), (w / 2, 0, h / 2), WM, r, bev=0)
    part('wf', (w, 0.6, h), (0, -d / 2, h / 2), WM, r, bev=0)
    if ceil: part('ceil', (w, d, 0.6), (0, 0, h + 0.3), mat('#ece7de', 0.9), r, bev=0)
    return r

def build_kitchen(X=500):
    K = {}; wood = noise_mat('#a0673a', '#b97a45', 0.9, 0.6, 'wood')
    r = room(X, 0, 26, 22, 13, '#f3dfc1', wood, name='kitchen')
    part('skirt', (26, 0.3, 1.0), (X, 10.6, 0.5), mat('#ffffff', 0.5), bev=0.03)
    part('fridge', (4, 3.4, 8.5), (X + 9.5, 8.5, 4.25), mat('#f4f6f7', 0.25, 0.5), bev=0.25); part('fh', (0.3, 0.4, 2.4), (X + 8.2, 6.7, 5.8), mat('#aab7b8', 0.2, 0.6, metal=0.7), bev=0.08)
    part('counter', (9, 3.6, 4), (X + 1.5, 9, 2), mat('#d35400', 0.55), bev=0.1); part('ctop', (9.4, 4, 0.4), (X + 1.5, 9, 4.2), mat('#ecf0f1', 0.3, 0.4), bev=0.06)
    TX, TY = X + 7, -5
    part('table', (7, 5, 0.5), (TX, TY, 3.4), mat('#8e5b34', 0.5), bev=0.1)
    for lx, ly in ((-3, -2.1), (3, -2.1), (-3, 2.1), (3, 2.1)): part('tleg', (0.45, 0.45, 3.2), (TX + lx, TY + ly, 1.6), mat('#6e4527', 0.6), bev=0.05)
    part('cake', (2.4, 2.4, 1.2), (TX, TY, 4.25), mat('#fdfefe', 0.6), bev=0.3, seg=3); part('cake2', (2.5, 2.5, 0.25), (TX, TY, 4.9), mat('#f1948a', 0.5), bev=0.1)
    part('shelf', (6, 1.4, 0.3), (X - 6, 10.2, 4.45), mat('#7b4a2b', 0.6), bev=0.05)
    fr = empty('photo', (X - 6, 9.9, 5.85)); K['photo'] = fr
    part('pframe', (2.0, 0.3, 2.45), (0, 0, 0), mat('#5d3a1a', 0.45), fr, bev=0.08); K['photo_img'] = img_plane('photoimg', tex_photo(), 1.62, 2.0, (0, -0.17, 0), (0, 0, 0), fr, 0.4)[0]
    img_plane('calendar', tex_calendar(), 3.2, 3.84, (X + 4.5, 10.66, 8.6), (0, 0, 0), None, 0.7)
    for wx in (-1.5,):
        part('win', (6, 0.7, 5), (X + wx - 6.5, -10.7, 7.5), mat('#bfe3ff', 0.1, emit=1.6), bev=0.05); part('winf', (6.6, 0.5, 5.6), (X + wx - 6.5, -10.5, 7.5), mat('#ffffff', 0.5), bev=0.05)
    light('AREA', (X, 0, 12.4), 2600, (1, 0.93, 0.82), 14, name='kitchen_key')
    light('AREA', (X - 8, -9, 7.5), 900, (0.85, 0.92, 1.0), 6, rot=(math.radians(90), 0, 0), name='kitchen_win')
    return K

def build_shop_interior(X=600):
    S = {}; fl = checker_mat('#1c1c1c', '#efefef', 0.22)
    r = room(X, 0, 20, 44, 15, '#4a235a', fl, ceil=False, name='shopin')
    CM = mat('#2b1338', 0.8)
    for (cx, cy, sx, sy) in ((0, -11, 20, 22), (0, 15, 20, 14), (-7, 4, 6, 8), (7, 4, 6, 8)): part('ceil', (sx, sy, 0.6), (X + cx, cy, 15.3), CM, bev=0)
    part('hatchbox', (8.4, 8.4, 0.4), (X, 4, 30), mat('#050505', 1.0), bev=0)
    for sx in (-1, 1): part('hatchwall', (0.3, 8.4, 15), (X + sx * 4.15, 4, 22.6), mat('#0a0a0a', 1.0), bev=0)
    for sy in (-1, 1): part('hatchwall2', (8.4, 0.3, 15), (X, 4 + sy * 4.15, 22.6), mat('#0a0a0a', 1.0), bev=0)
    hp = empty('hatch_piv', (X - 4, 4, 15.0)); part('hatchdoor', (8, 8, 0.3), (4, 0, 0), mat('#c49b2f', 0.4, 0.4, metal=0.5), hp, bev=0.05); S['hatch'] = hp
    part('xmark', (2.6, 2.6, 0.05), (X, 4, 0.03), mat('#c0392b', 0.5), rot=(0, 0, 0.785), bev=0)
    slot = empty('slot', (X + 9.2, 9, 6.0), rot=(0, 0, -math.pi / 2)); S['slot'] = slot
    GM = mat('#c49b2f', 0.3, 0.5, metal=0.8)
    for (sx, sz, x, z) in ((4.4, 0.4, 0, 0.8), (4.4, 0.4, 0, -0.8), (0.4, 2.0, 2.0, 0), (0.4, 2.0, -2.0, 0)): part('slotframe', (sx, 0.5, sz), (x, -0.3, z), GM, slot, bev=0.1)
    part('slothole', (4.4, 0.3, 2.0), (0, 0.3, 0), mat('#020202', 1.0), slot, bev=0.02)
    light('POINT', (X + 7.0, 9, 8.6), 260, (1, 0.75, 0.45), 0.6, name='slot_light')
    img_plane('slotsign', tex_sign(['OLD FACES'], 400, 120, (0.15, 0.15, 0.15), (0.95, 0.8, 0.3)), 3.6, 1.08, (0, -0.3, 1.8), (0, 0, 0), slot)
    dp = empty('door_piv', (X + 2.6, 21.6, 0)); part('bdoor', (5.2, 0.4, 9), (-2.6, 0, 4.5), mat('#3d2b1f', 0.6), dp, bev=0.08); S['door'] = dp
    img_plane('dsign', tex_sign(['DO NOT', 'OPEN'], 400, 300), 2.8, 2.1, (-2.6, -0.3, 6.2), (0, 0, 0), dp)
    part('dframe', (6.4, 0.3, 10), (X, 21.75, 5), mat('#c49b2f', 0.4, 0.4, metal=0.5), bev=0.08)
    part('dark_behind', (8, 1, 12), (X, 23, 5), mat('#000000', 1.0), bev=0)
    for i, (kind, price) in enumerate((('cool', '$10'), ('sparkle', '$10'), ('grin', '$5'), ('smug', '$5'))):
        py = -14 + i * 7.5; img_plane('poster', tex_poster(kind, price), 3.4, 4.3, (X - 9.65, py, 7.5), (0, 0, math.pi / 2), None, 0.6)
        part('pframe', (0.25, 3.8, 4.7), (X - 9.8, py, 7.5), mat('#c49b2f', 0.35, 0.4, metal=0.6), bev=0.05)
    for ly in (-14, -4, 12):
        obj('pend', sphere_mesh(0.45, 16), (X, ly, 12.2), (0, 0, 0), None, mat('#ffd58a', 0.3, emit=3.0)); obj('shade', cone_mesh(1.3, 0.3, 1.1, 24), (X, ly, 12.75), (0, 0, 0), None, mat('#1d1d24', 0.5, 0.3)); obj('cord', cyl_mesh(0.05, 2.4, 6, 0, False), (X, ly, 14.1), (0, 0, 0), None, mat('#111111', 0.5))
        light('POINT', (X, ly, 11.4), 700, (1, 0.78, 0.5), 0.8, name='pend')
    light('AREA', (X, -2, 14.6), 1400, (0.95, 0.85, 1.0), 16, name='shop_fill')
    S['hatch_light'] = light('SPOT', (X, 4, 21), 0, (1.0, 0.92, 0.75), 1.0, name='hatch_spot')
    S['hatch_light'].data.spot_size = math.radians(55)
    return S

def build_backroom(X=700):
    B = {}; fl = noise_mat('#24242a', '#2e2e34', 0.25, 0.9, 'concrete')
    r = room(X, 0, 140, 120, 70, '#1a1a20', fl, name='backroom')
    B['beam'] = light('SPOT', (X, -58, 8), 9000, (1.0, 0.85, 0.6), 1.5, rot=(math.radians(84), 0, 0), name='door_beam'); B['beam'].data.spot_size = math.radians(40)
    B['moon'] = light('AREA', (X + 6, -22, 66), 26000, (0.55, 0.65, 1.0), 36, name='cold_top')
    B['rim'] = light('AREA', (X, 34, 44), 30000, (0.5, 0.62, 1.0), 26, rot=(math.radians(-70), 0, 0), name='rim')
    part('doorlight', (6, 0.5, 10), (X, -59.6, 5), mat('#ffd9a0', 0.5, emit=4), bev=0)
    return B
