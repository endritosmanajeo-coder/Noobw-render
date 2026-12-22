# snippets.py - ready-to-use pieces from the look/speed research for "Mom vs Monster" (own code, 2026-12-21)
# Render side:  render_setup, night_world, night_lights, rich_view, toy, cc0_mat
# Post side:    Upscaler (needs models/ next to this file), calm, and two untested ideas: depth_cool, back_blur
# Motion side:  move, take, double_take, tremble, twos, smear_scale, drift        (all in FRAMES at 24 fps)
#   import sys; sys.path.insert(0, '/home/claude/p29/tech'); import snippets as SN
import math, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); CC0 = HERE + '/cc0/'; MODELS = HERE + '/models/'

# ================================================================= render side (bpy)
def _lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

def render_setup(SC, spp=8, res=(720, 1280), prefilter='ACCURATE', quality='HIGH', fast_gi=False, ao_dist=3.0):
    """Cycles CPU settings. Call it again (it tags the scene) to change spp for one shot: with persistent data ON, Blender silently IGNORES
    changed Cycles settings between frames unless the scene is tagged. fast_gi=True saves 34-50% of the sampling time, but then ALL bounce light
    comes from the world colour: a world that only the camera sees (bedroom.sky) gives black shadows, so set night_world first and re-balance."""
    c = SC.cycles; SC.render.resolution_x, SC.render.resolution_y = res; SC.render.use_persistent_data = True
    for k, v in dict(samples=spp, use_adaptive_sampling=False, use_denoising=True, denoiser='OPENIMAGEDENOISE', denoising_prefilter=prefilter,
                     denoising_quality=quality, denoising_input_passes='RGB_ALBEDO_NORMAL', max_bounces=4, diffuse_bounces=1, glossy_bounces=1,
                     transmission_bounces=2, transparent_max_bounces=8, volume_bounces=0, sample_clamp_direct=0.0, sample_clamp_indirect=4.0,
                     blur_glossy=1.0, caustics_reflective=False, caustics_refractive=False, use_light_tree=True, use_animated_seed=False,
                     use_fast_gi=fast_gi, fast_gi_method='REPLACE', ao_bounces_render=1).items(): setattr(c, k, v)
    SC.world.light_settings.distance = ao_dist; SC.update_tag()

def night_world(SC, color='#6f8fd8', strength=0.45):
    """for fast GI: this colour becomes the colour of every shadow in the room. Too violet (#5b63d6 at 0.55) turned white cloth purple"""
    W = SC.world; W.use_nodes = True; b = W.node_tree.nodes['Background']; b.inputs[0].default_value = (*_lin(color), 1); b.inputs[1].default_value = strength

def rich_view(SC, contrast=True):
    v = SC.view_settings; v.view_transform = 'Khronos PBR Neutral'; v.look = 'Medium High Contrast' if contrast else 'None'; v.exposure = 0.0; v.gamma = 1.0

def _tree(o):
    r = [o]
    for k in o.children: r += _tree(k)
    return r

def night_lights(chars, focus=(0, -1, 3.2), window=(7.2, -3.4, 7.6), lamp=(6.6, 5.8, 4.2), cam=(-1.6, -9.0, 5.4), face=475, moon=1300, warm=500, rim=3300, rim_warm=2000):
    """moon key + warm lamp for the set, plus three lights that touch ONLY the characters (light linking).
    The face light has no shadows: raised arms cannot darken a face and it adds no noise. Aim it again in every shot (light.aim)."""
    import bpy; from mathutils import Vector
    D = bpy.data; C = D.collections.new('cast_only'); out = {}
    for ch in chars:
        for o in _tree(ch.root if hasattr(ch, 'root') else ch):
            if o.type in ('MESH', 'CURVE', 'FONT') and o.name not in C.objects: C.objects.link(o)
    def add(k, kind, p, e, col, size, cast=False, shadow=True):
        L = D.lights.new(k, kind); L.energy = e; L.color = col; L.use_shadow = shadow
        if kind == 'AREA': L.size = size
        else: L.shadow_soft_size = size
        o = D.objects.new(k, L); bpy.context.scene.collection.objects.link(o); o.visible_camera = False; o.visible_glossy = False
        if cast: o.light_linking.receiver_collection = C
        aim(o, p, focus); out[k] = o; return o
    fx = Vector(focus); s = 1 if window[0] >= fx.x else -1                                            # moon side of the room
    add('moon', 'AREA', window, moon, (0.45, 0.64, 1.0), 3.4)
    add('lamp', 'POINT', lamp, warm, (1.0, 0.60, 0.28), 0.55)
    add('face', 'AREA', cam, face, (1.0, 0.86, 0.70), 2.5, cast=True, shadow=False)
    add('rim_cool', 'AREA', fx + Vector((s * 4.2, 4.0, 4.4)), rim, (0.50, 0.74, 1.0), 1.8, cast=True)
    add('rim_warm', 'AREA', fx + Vector((-s * 4.2, 3.4, 2.0)), rim_warm, (1.0, 0.52, 0.20), 1.6, cast=True)
    return out, C

def aim(o, pos, target):
    from mathutils import Vector
    o.location = pos; o.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); return o

def toy(m, edge=(0.35, 0.55, 1.0), amount=0.15, coat=0.25):
    """toy plastic: thin clear coat + a soft tint on edges that turn away from the camera. No extra rays, no noise. Keep amount <= 0.2"""
    nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
    if b is None or b.inputs['Emission Strength'].default_value > 0: return m
    L = nt.links.new; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.22; base = b.inputs['Base Color'].default_value[:3]
    f = nt.nodes.new('ShaderNodeLayerWeight'); f.inputs['Blend'].default_value = 0.35; p = nt.nodes.new('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = 2.2
    k = nt.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = amount; L(f.outputs['Facing'], p.inputs[0]); L(p.outputs[0], k.inputs[0])
    b.inputs['Emission Color'].default_value = (*[0.6 * x + 0.4 * y for x, y in zip(base, edge)], 1); L(k.outputs[0], b.inputs['Emission Strength']); return m

def cc0_mat(name, tex, scale=0.2, tint=None, keep=1.0, bump=0.6, rough=None, coat=0.0):
    """material from the CC0 Poly Haven maps in tech/cc0 (box projection, no UVs needed). tint = clean hex colour that replaces the photo's own
    colour but keeps its grain (keep 0..1 = how much grain). tex: floor_oak floor_walnut floor_oak_herringbone floor_carpet_wool fabric_boucle
    fabric_linen fabric_velvet wall_plaster_white wall_plaster_clay wall_oak wall_walnut timber_grey_oak. scale = repeats per Blender unit"""
    import bpy; from PIL import Image
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3; L(tc.outputs['Object'], mp.inputs['Vector'])
    def im(kind, cs):
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{CC0}{tex}_{kind}.jpg', check_existing=True); t.image.colorspace_settings.name = cs
        t.projection = 'BOX'; t.projection_blend = 0.2; L(mp.outputs['Vector'], t.inputs['Vector']); return t.outputs['Color']
    c = im('color', 'sRGB')
    if tint:
        mean = float(((np.asarray(Image.open(f'{CC0}{tex}_color.jpg').convert('L'), np.float32) / 255) ** 2.2).mean())
        g = N.new('ShaderNodeRGBToBW'); L(c, g.inputs[0]); d = N.new('ShaderNodeMath'); d.operation = 'DIVIDE'; d.inputs[1].default_value = mean; L(g.outputs[0], d.inputs[0])
        x = N.new('ShaderNodeMath'); x.operation = 'MULTIPLY_ADD'; x.inputs[1].default_value = keep; x.inputs[2].default_value = 1 - keep; L(d.outputs[0], x.inputs[0])
        v = N.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; v.inputs[0].default_value = _lin(tint); L(x.outputs[0], v.inputs['Scale']); c = v.outputs[0]
    L(c, b.inputs['Base Color']); b.inputs['Specular IOR Level'].default_value = 0.3
    if rough is None: L(im('rough', 'Non-Color'), b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value = rough
    if bump:
        s = N.new('ShaderNodeSeparateColor'); L(im('normal', 'Non-Color'), s.inputs[0]); u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump
        u.inputs['Distance'].default_value = 0.05; L(s.outputs['Green'], u.inputs['Height']); L(u.outputs[0], b.inputs['Normal'])
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.25
    return m

# ================================================================= post side (cv2 / torch), images are BGR uint8 like cv2.imread
class Upscaler:
    """realesr-animevideov3 (BSD-3-Clause, tech/models) in bf16, which uses the AMX unit of this CPU: 0.9 s instead of 4.2 s for 540x960.
    mix < 1 blends plain Lanczos back in to keep more cloth texture (idea, not judged yet). up = Upscaler(); big = up(cv2.imread(f))"""
    def __init__(s, size=(1080, 1920), mix=1.0, threads=2):
        import torch, torch.nn as nn; torch.set_num_threads(threads); s.t = torch; s.size = size; s.mix = mix
        lay = [nn.Conv2d(3, 64, 3, 1, 1), nn.PReLU(64)]
        for _ in range(16): lay += [nn.Conv2d(64, 64, 3, 1, 1), nn.PReLU(64)]
        s.body = nn.Sequential(*lay, nn.Conv2d(64, 48, 3, 1, 1)).eval()
        d = torch.load(MODELS + 'realesr-animevideov3.pth', map_location='cpu', weights_only=True); d = d.get('params_ema', d.get('params', d))
        s.body.load_state_dict({k[5:]: v for k, v in d.items()}); s.body = s.body.to(memory_format=torch.channels_last)
    def __call__(s, bgr):
        import cv2; t = s.t; F = t.nn.functional; x = t.from_numpy(bgr[:, :, ::-1].copy()).permute(2, 0, 1)[None].float().div_(255).to(memory_format=t.channels_last)
        with t.inference_mode(), t.autocast('cpu', dtype=t.bfloat16): y = s.body(x)
        with t.inference_mode(): y = F.pixel_shuffle(y.float(), 4).add_(F.interpolate(x, scale_factor=4, mode='nearest')).clamp_(0, 1)[0].permute(1, 2, 0).numpy()
        o = cv2.resize(y, s.size, interpolation=cv2.INTER_AREA)[:, :, ::-1] * 255
        if s.mix < 1: o = o * s.mix + cv2.resize(bgr, s.size, interpolation=cv2.INTER_LANCZOS4).astype(np.float32) * (1 - s.mix)
        return np.clip(o, 0, 255).round().astype(np.uint8)

_G = {}
def _flow(a, b):
    import cv2
    if 'd' not in _G: _G['d'] = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    return _G['d'].calc(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.cvtColor(b, cv2.COLOR_BGR2GRAY), None)
def calm(prev, cur, nxt, k=9.0):
    """less boiling: averages the flow-aligned neighbour frames in ONLY where they agree with the current one (so it does not ghost).
    Run it before motion blur. Pass None for a neighbour across a cut."""
    import cv2; H, W = cur.shape[:2]
    if _G.get('s') != (H, W): _G['s'] = (H, W); _G['xy'] = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    X, Y = _G['xy']; out = cur.astype(np.float32); ws = np.ones((H, W), np.float32)
    for q in (prev, nxt):
        if q is None: continue
        f = _flow(cur, q); w = cv2.remap(q, X + f[..., 0], Y + f[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        a = np.clip(1.5 - cv2.GaussianBlur(np.abs(w - cur).max(-1), (0, 0), 1.2) / k, 0, 1); out += w * a[..., None]; ws += a
    return np.clip(out / ws[..., None], 0, 255).round().astype(np.uint8)

def depth_cool(bgr, z, near, far, amount=0.18, color=(150, 82, 40)):
    """fog without volumes: pulls the far part toward a dark, saturated blue (BGR) instead of a grey haze. z = Depth pass, near/far in scene units"""
    a = (np.clip((z - near) / (far - near), 0, 1) ** 1.5 * amount)[..., None]; return np.clip(bgr * (1 - a) + np.array(color, np.float32) * a, 0, 255).round().astype(np.uint8)

def back_blur(bgr, z, focus_far, blur=3.0, soft=0.35):
    """depth of field in post for the BACKGROUND only: characters stay razor sharp and nothing bleeds out of them. focus_far = depth just behind the cast"""
    import cv2; far = np.clip((z - focus_far) / soft, 0, 1).astype(np.float32); m = cv2.erode(far, np.ones((3, 3), np.uint8)); im = bgr.astype(np.float32)
    num = cv2.GaussianBlur(im * m[..., None], (0, 0), blur); den = cv2.GaussianBlur(m, (0, 0), blur); bg = num / np.maximum(den, 1e-3)[..., None]
    ok = np.clip(den * 4, 0, 1) * far; return np.clip(im * (1 - ok[..., None]) + bg * ok[..., None], 0, 255).round().astype(np.uint8)

# ================================================================= motion side: everything in frames at 24 fps, f may be fractional
def _s(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def _seg(f, a, n): return 1.0 if n <= 0 and f >= a else min(1.0, max(0.0, (f - a) / n)) if n > 0 else 0.0
def drift(f, amp=1.0, seed=0.0): return amp * (0.6 * math.sin(f * 0.11 + seed) + 0.4 * math.sin(f * 0.23 + 1.7 + seed))

def move(f, a, b, antic=4, go=3, over=2, settle=5, back=0.12, past=0.10, alive=0.012):
    """value from a to b that never 'slides in and stops': wind-up the other way, fast move, overshoot, settle, then a tiny living drift.
    big move: antic 6-8, go 3-4, back .15-.25, past .12-.2 | small move (head turn): antic 2-3, go 4-5, back .06, past .06"""
    d = b - a; x = a - back * d * _s(_seg(f, 0, antic)); f -= antic
    if f <= 0: return x
    x = (a - back * d) + d * (1 + back + past) * (_seg(f, 0, go) ** 1.5 if f < go else 1.0); f -= go
    if f > over: x = (b + past * d) - past * d * _s(_seg(f, over, settle))
    if f > over + settle: x += d * alive * drift(f - over - settle) * _s(_seg(f, over + settle, 8))
    return x

def take(f, squash=0.80, stretch=1.25, down=4, low=2, up=2, hold=10, settle=5, shake=0.015):
    """surprise take: (scale_z, scale_xy, shake -1..1). Squash 4 f + 2 f low (eyes shut), pop up in 2 f, hold ~10 f trembling on twos, settle.
    Volume stays the same: xy = 1/sqrt(z). Open eyes and mouth to maximum on the first 'up' frame, not before."""
    if f < down: z = 1 + (squash - 1) * _s(f / down)
    elif f < down + low: z = squash
    elif f < down + low + up: z = squash + (stretch - squash) * _seg(f, down + low, up)
    else: g = f - down - low - up; z = stretch if g < hold else stretch + (1.04 - stretch) * _s(_seg(g, hold, settle))
    on = down + low + up <= f < down + low + up + hold; return z, 1 / math.sqrt(z), (tremble(f, 1.0) if on else 0.0) * shake

def double_take(f, look=1.0):
    """head yaw factor 0..look: glance 5 f, hold 8 f (it has not sunk in), back to front 5 f, hold 6 f (thinking), whip back in 3 f with overshoot.
    Returns (yaw, whip): start take(f - 22) on the body when whip turns True"""
    k = [(0, 0.0), (5, look), (13, look), (18, 0.0), (22, -0.10 * look), (24, -0.10 * look), (27, 1.12 * look), (29, 1.12 * look), (33, look)]
    if f >= k[-1][0]: return look + 0.02 * look * drift(f), True
    for (f0, v0), (f1, v1) in zip(k, k[1:]):
        if f <= f1: return v0 + (v1 - v0) * _s((f - f0) / (f1 - f0)), f >= 22
def twos(f): return int(f) // 2 * 2                                      # pose on twos, camera and moving props stay on ones
def tremble(f, amp=1.0, seed=0): i = int(f) // 2; return amp * (1 if i % 2 else -1) * (0.7 + 0.3 * math.sin(i * 12.9898 + seed))
def smear_scale(speed, k=0.35, top=1.9):
    """speed in body-widths per frame -> (stretch along the motion, squeeze across). Use on the 1-2 fastest frames only, back to 1 on the pose"""
    s = min(top, 1 + max(0.0, speed - 0.4) * k); return s, 1 / math.sqrt(s)
