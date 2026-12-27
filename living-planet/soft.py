# soft.py (26 Dec 2026): soft, natural bodies without a skeleton file. Everybody is a soft surface that is melted together anew for every picture,
# so elbows, knees, necks and hugs bend like real ones. Movement goes through springs: eyes first, then the head, then the body, then arms, hair and hood.
import math, numpy as np, bpy
from mathutils import Matrix, Vector
from skimage.measure import marching_cubes
D = bpy.data; FPS = 24; SUB = 4; DT = 1 / (FPS * SUB); PI = math.pi
def hexc(h): h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(((x + .055) / 1.055) ** 2.4 if x > .04045 else x / 12.92 for x in c)
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
def rx(a): c, s = math.cos(a), math.sin(a); return np.array(((1, 0, 0), (0, c, -s), (0, s, c)))
def ry(a): c, s = math.cos(a), math.sin(a); return np.array(((c, 0, s), (0, 1, 0), (-s, 0, c)))
def rz(a): c, s = math.cos(a), math.sin(a); return np.array(((c, -s, 0), (s, c, 0), (0, 0, 1)))
def nrm(v): v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
def V3(*a): return np.array(a, float)
def M4(R, t=(0, 0, 0), s=1.0): m = np.eye(4); m[:3, :3] = R * s if np.isscalar(s) else R @ np.diag(s); m[:3, 3] = t; return Matrix(m.tolist())
# ------------------------------------------------------------------ springs
def so2(x, f, z, r=0.0, dt=DT):
    """second order follow: f = how fast (Hz), z = how damped (<1 overshoots), r < 0 = small wind-up the other way first"""
    x = np.asarray(x, float); k1 = z / (PI * f); k2 = 1 / (2 * PI * f) ** 2; k3 = r * z / (2 * PI * f); k2 = max(k2, dt * dt / 2 + dt * k1 / 2, dt * k1); y = np.empty_like(x); y[0] = x[0]; v = np.zeros_like(y[0]); xd = np.gradient(x, dt, axis=0) if len(x) > 1 else 0 * x
    for i in range(1, len(x)): y[i] = y[i - 1] + dt * v; v = v + dt * (x[i] + k3 * xd[i] - y[i] - k1 * v) / k2
    return y
def track(t, base, keys):
    """keys = [(start, value, duration)]: every change is added on top of the last one"""
    b = np.asarray(base, float); y = np.zeros((len(t),) + b.shape) + b; p = b
    for a, v, d in keys: v = np.asarray(v, float); u = ease((t - a) / max(d, 1e-3)); y += (v - p) * (u if b.ndim == 0 else u[:, None]); p = v
    return y
_NS = {}
def wander(t, rate, seed):
    """soft random way between about -1 and 1"""
    r = np.random.default_rng(seed); n = int(60 * rate) + 8; g = _NS.setdefault((rate, seed), r.uniform(-1, 1, n)); u = (np.asarray(t) + 7.3) * rate; i = np.floor(u).astype(int); f = u - i; f = f * f * (3 - 2 * f); return g[i % n] * (1 - f) + g[(i + 1) % n] * f
# ------------------------------------------------------------------ soft surfaces
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def ball(P, c, r): return np.sqrt(((P - c) ** 2).sum(-1)) - r
def egg(P, c, r, R=None):
    q = P - np.asarray(c); q = q @ R if R is not None else q; r = np.asarray(r, float); k0 = np.sqrt(((q / r) ** 2).sum(-1)); k1 = np.sqrt(((q / r ** 2) ** 2).sum(-1)) + 1e-9; return k0 * (k0 - 1) / k1
def cone(P, A, B, ra, rb): A, B = np.asarray(A, float), np.asarray(B, float); d = B - A; L = d @ d + 1e-9; u = np.clip(((P - A) @ d) / L, 0, 1); return np.sqrt(((P - A - u[..., None] * d) ** 2).sum(-1)) - (ra + (rb - ra) * u)
def melt(fn, lo, hi, h):
    lo, hi = np.asarray(lo, np.float32), np.asarray(hi, np.float32); n = np.maximum(4, np.ceil((hi - lo) / h).astype(int) + 1); ax = [lo[i] + h * np.arange(n[i], dtype=np.float32) for i in range(3)]; P = np.stack(np.meshgrid(*ax, indexing='ij'), -1); F = fn(P).astype(np.float32)
    F[[0, -1]] = np.maximum(F[[0, -1]], h); F[:, [0, -1]] = np.maximum(F[:, [0, -1]], h); F[:, :, [0, -1]] = np.maximum(F[:, :, [0, -1]], h); v, f, nn, _ = marching_cubes(F, 0.0, spacing=(h, h, h), gradient_direction='ascent'); return v + lo, f, nn
SCENE = lambda: bpy.context.scene.collection
class Skin:
    """a surface whose points are given anew for every picture"""
    def __init__(s, name, m, parent=None): s.me = D.meshes.new(name); s.me.materials.append(m); s.o = D.objects.new(name, s.me); SCENE().objects.link(s.o); s.o.parent = parent; s.nf = -1
    def set(s, v, f, n=None):
        me = s.me; v = np.asarray(v, np.float32); f = np.asarray(f, np.int32)
        if s.nf != (len(v), len(f)) or s.nf == -1:
            me.clear_geometry(); k = f.shape[1]; me.vertices.add(len(v)); me.loops.add(f.size); me.polygons.add(len(f)); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.foreach_set('loop_start', np.arange(0, f.size, k, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); s.nf = (len(v), len(f))
        else: me.loops.foreach_set('vertex_index', f.ravel())
        me.vertices.foreach_set('co', v.ravel()); me.update(calc_edges=True)
        if n is not None: me.normals_split_custom_set_from_vertices(np.asarray(n, np.float32))
        s.show(True)
    def show(s, on): s.o.hide_render = s.o.hide_viewport = not on
def grid_faces(nu, nv, wrap=False): i, j = np.meshgrid(np.arange(nu if wrap else nu - 1), np.arange(nv - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); k = (i + 1) % nu; return np.stack([i * nv + j, k * nv + j, k * nv + j + 1, i * nv + j + 1], 1)
class Sheet(Skin):
    def __init__(s, name, m, nu, nv, parent=None, wrap=False): super().__init__(name, m, parent); s.F = grid_faces(nu, nv, wrap); s.nu, s.nv = nu, nv
    def put(s, P): s.set(np.asarray(P).reshape(-1, 3), s.F)
def pipe(P, r, n=10, up=(0, -1., 0)):
    """points of a tube round a path (k,3) -> (k,n,3), r = number or list"""
    P = np.asarray(P, float); T = nrm(np.gradient(P, axis=0)); A = nrm(np.cross(T, up)); B = np.cross(A, T); a = np.linspace(0, 2 * PI, n, endpoint=False); r = np.broadcast_to(np.asarray(r, float), (len(P),)); return P[:, None] + (A[:, None] * np.cos(a)[None, :, None] + B[:, None] * np.sin(a)[None, :, None]) * r[:, None, None]
def empty(name, parent=None): e = D.objects.new(name, None); SCENE().objects.link(e); e.parent = parent; e.rotation_mode = 'XYZ'; return e
def ik(S, W, a, b, pole, stretch=1.12):
    """two bones from S to W -> (middle joint, end). Too far: both grow a little, like a cartoon arm"""
    S, W = np.asarray(S, float), np.asarray(W, float); d = W - S; L = np.linalg.norm(d) + 1e-9; n = d / L; m = a + b
    if L > m * .995: k = min(stretch, L / (m * .995)); a, b = a * k, b * k; L = min(L, (a + b) * .995); W = S + n * L
    ca = np.clip((a * a + L * L - b * b) / (2 * a * L), -1, 1); p = np.asarray(pole, float); p = p - (p @ n) * n; p = nrm(p) if np.linalg.norm(p) > 1e-4 else nrm(np.cross(n, (1, .3, .2))); return S + n * a * ca + p * a * math.sqrt(max(0, 1 - ca * ca)), W
# ------------------------------------------------------------------ materials
def pbr(name, col, rough=.5, spec=.35, coat=0., sss=0., sheen=0., emit=0., alpha=1., bump=None):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; I = b.inputs; c = hexc(col) if isinstance(col, str) else col; I['Base Color'].default_value = (*c, 1); I['Roughness'].default_value = rough; I['Specular IOR Level'].default_value = spec
    if coat: I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .06
    if sss: I['Subsurface Weight'].default_value = sss; I['Subsurface Radius'].default_value = (1.0, .45, .28); I['Subsurface Scale'].default_value = .22
    if sheen: I['Sheen Weight'].default_value = sheen; I['Sheen Roughness'].default_value = .45; I['Sheen Tint'].default_value = (*c, 1)
    if emit: I['Emission Color'].default_value = (*c, 1); I['Emission Strength'].default_value = emit
    if alpha < 1: I['Alpha'].default_value = alpha
    if bump:
        sc, st, det = bump; tc = nt.nodes.new('ShaderNodeTexCoord'); no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = sc; no.inputs['Detail'].default_value = det; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = st; bp.inputs['Distance'].default_value = .02
        nt.links.new(tc.outputs['Object'], no.inputs['Vector']); nt.links.new(no.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], I['Normal'])
    return m
def bs(m): return m.node_tree.nodes['Principled BSDF']
def scene(w=720, h=1280, spp=4):
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; c = S.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'FAST'; c.max_bounces = 4; c.diffuse_bounces = 1; c.glossy_bounces = 1; c.transparent_max_bounces = 6; c.sample_clamp_indirect = 3.0
    c.use_fast_gi = True; c.fast_gi_method = 'REPLACE'; c.ao_bounces = 1; c.ao_bounces_render = 1; S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = w, h, 100; S.render.fps = FPS; S.view_settings.view_transform = 'Standard'; S.render.use_persistent_data = False; S.render.threads_mode = 'FIXED'; S.render.threads = 2
    w_ = D.worlds.new('w'); w_.use_nodes = True; S.world = w_; w_.light_settings.distance = 6.0; w_.light_settings.ao_factor = 1.0; cam = D.cameras.new('cam'); co = D.objects.new('cam', cam); SCENE().objects.link(co); S.camera = co; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36; cam.clip_end = 5000; cam.clip_start = .05; return S, co
def lamp(kind, name, e, col=(1, 1, 1), size=1.0, loc=(0, 0, 0), at=None):
    l = D.lights.new(name, kind); l.energy = e; l.color = col
    if kind == 'AREA': l.size = size
    elif kind == 'SUN': l.angle = size
    else: l.shadow_soft_size = size
    o = D.objects.new(name, l); SCENE().objects.link(o); o.location = loc; o.visible_camera = False
    if at is not None: aim(o, at)
    return o
def aim(o, at): o.rotation_mode = 'XYZ'; o.rotation_euler = (Vector(at) - Vector(o.location)).to_track_quat('-Z', 'Y').to_euler()
def view(cam, p, t, lens=35., roll=0., focus=None, fstop=None):
    cam.location = p; aim(cam, t); cam.rotation_euler.rotate_axis('Z', roll); cam.data.lens = lens
    cam.data.dof.use_dof = fstop is not None
    if fstop is not None: cam.data.dof.focus_distance = (Vector(focus if focus is not None else t) - Vector(p)).length; cam.data.dof.aperture_fstop = fstop
def shoot(S, f='/dev/shm/p40_r.exr'):
    """render -> linear picture (h, w, 3)"""
    import OpenEXR; im = S.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_depth = '16'; im.exr_codec = 'NONE'; im.color_mode = 'RGB'; S.render.filepath = f; bpy.ops.render.render(write_still=True)
    with OpenEXR.File(f) as x: c = x.parts[0].channels; a = c['RGB'].pixels if 'RGB' in c else np.stack([c[k].pixels for k in 'RGB'], -1)
    return np.array(a, np.float32)
