# nightsky.py - 23 Dec 2026: the sky above the clouds: a real looking full moon (seas, craters, rays, all computed), its glow, stars.
#   import nightsky as NS; S = NS.Sky(d=(-.35, .8, .48), size=7.0); S.use(scene); S.moon_to(d)       # size = half of the angle in degrees; S.world is a normal Blender world
import math, os
import numpy as np
C_ = '/home/claude/p37/build'
def moon_tex(path=C_ + '/moon.png', n=1400, seed=11):
    import cv2, sys
    if os.path.exists(path): return path
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sculpt as SC
    r = np.random.default_rng(seed); y, x = np.mgrid[0:n, 0:n].astype(np.float32); x = (x + .5) / n * 2 - 1; y = 1 - (y + .5) / n * 2; R2 = x * x + y * y; z = np.sqrt(np.clip(1 - R2, 0, 1)); P = np.stack([x, y, z], -1).reshape(-1, 3).astype(np.float32); f = lambda q, o, s=0: SC.noise(P + s, q, o).reshape(n, n)
    sea = f(1.35, 4, 3.1) + .45 * f(3.2, 4, 9) + .22 * (x * -.5 + y * .6); m = np.clip((sea - .02) / .16, 0, 1); m = m * m * (3 - 2 * m); A = .80 - .37 * m * (.85 + .3 * f(4.5, 4, 2)) + .13 * f(7, 5) + .09 * f(26, 5) * (1 - .4 * m) + .05 * f(80, 3); H = np.zeros((n, n), np.float32)
    N = [(4, .050, .085), (26, .022, .045), (170, .009, .022), (1500, .003, .009)]
    for cnt, a, b in N:
        for _ in range(cnt):
            q = r.normal(0, 1, 3); q /= np.linalg.norm(q); q[2] = abs(q[2]); rad = r.uniform(a, b); cx, cy = (q[0] + 1) / 2 * n, (1 - q[1]) / 2 * n; k = int(rad * n * 1.1) + 3; x0, x1, y0, y1 = max(0, int(cx) - k), min(n, int(cx) + k), max(0, int(cy) - k), min(n, int(cy) + k)
            if x1 - x0 < 2 or y1 - y0 < 2: continue
            d = np.sqrt((x[y0:y1, x0:x1] - q[0]) ** 2 + (y[y0:y1, x0:x1] - q[1]) ** 2 + (z[y0:y1, x0:x1] - q[2]) ** 2) / rad; H[y0:y1, x0:x1] += rad * (np.where(d < 1, (d ** 2 - 1) * .55, 0) + .42 * np.exp(-((d - 1) / .20) ** 2)) * (.45 if rad > .02 else .8); A[y0:y1, x0:x1] += (.045 * np.exp(-((d - 1) / .30) ** 2) + .035 * np.exp(-(d / .8) ** 2) * r.uniform(-1.2, 1)) * (1.0 if rad > .01 else 1.4)
    for q, rad, k in (((-.12, -.68, .72), .040, 1.0), ((-.33, .16, .93), .034, .7), ((-.62, .13, .77), .024, .45), ((.48, .55, .68), .02, .4)):     # young craters with bright rays
        q = np.array(q) / np.linalg.norm(q); d = np.sqrt((x - q[0]) ** 2 + (y - q[1]) ** 2 + (z - q[2]) ** 2); e1 = np.cross(q, (0, 1, .2)); e1 /= np.linalg.norm(e1); e2 = np.cross(q, e1); an = np.arctan2((P @ e2).reshape(n, n), (P @ e1).reshape(n, n)); ray = np.zeros_like(d)
        for _ in range(26): a0 = r.uniform(-math.pi, math.pi); w = r.uniform(.02, .07); L = r.uniform(.25, .95) * k; da = np.abs((an - a0 + math.pi) % (2 * math.pi) - math.pi); ray += np.exp(-(da / w) ** 2) * np.exp(-d / L) * (.7 + .5 * f(11, 3))
        A += .30 * k * np.clip(ray, 0, 1.2) * (d > rad * 1.2) + .22 * k * np.exp(-(d / (rad * 2.2)) ** 2)
    gx, gy = np.gradient(H * n / 2)[1], np.gradient(H * n / 2)[0]; sh = np.clip(1 - (gx * .55 + gy * -.35) * .55, .55, 1.45); v = np.clip(A * sh, 0, 1.25) * (.86 + .14 * z ** .5); a = np.clip((1 - np.sqrt(R2)) * n / 2 / 1.6, 0, 1); im = np.stack([v * .97, v * .985, v * 1.0], -1); im = np.clip(im / 1.08, 0, 1) * 255; cv2.imwrite(path, np.dstack([np.clip(im[..., ::-1], 0, 255), a * 255]).astype(np.uint8)); return path
class Sky:
    def __init__(s, d=(-.35, .80, .48), size=7.0, bright=2.2, name='nightsky'):
        import bpy
        from mathutils import Vector
        D = bpy.data; w = s.world = D.worlds.new(name); w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); L = nt.links.new; N = lambda k: nt.nodes.new('ShaderNode' + k); tc = N('TexCoord'); nr = N('VectorMath'); nr.operation = 'NORMALIZE'; L(tc.outputs['Generated'], nr.inputs[0]); v = nr.outputs[0]; se = N('SeparateXYZ'); L(v, se.inputs[0]); ra = N('ValToRGB'); L(se.outputs['Z'], ra.inputs[0]); e = ra.color_ramp.elements; e[0].position = 0; e[0].color = (.030, .070, .125, 1); e[1].position = .8; e[1].color = (.0035, .0085, .024, 1); q = e.new(.18); q.color = (.014, .036, .078, 1)
        dt = s.dt = N('VectorMath'); dt.operation = 'DOT_PRODUCT'; L(v, dt.inputs[0]); ac = N('Math'); ac.operation = 'ARCCOSINE'; L(dt.outputs['Value'], ac.inputs[0])
        def glow(sig, k): a = N('Math'); a.operation = 'DIVIDE'; a.inputs[1].default_value = -sig; L(ac.outputs[0], a.inputs[0]); b = N('Math'); b.operation = 'EXPONENT'; L(a.outputs[0], b.inputs[0]); c = N('Math'); c.operation = 'MULTIPLY'; c.inputs[1].default_value = k; L(b.outputs[0], c.inputs[0]); return c.outputs[0]
        g = N('Math'); L(glow(.10, .30), g.inputs[0]); L(glow(.45, .055), g.inputs[1]); gm = N('Mix'); gm.data_type = 'RGBA'; gm.blend_type = 'ADD'; gm.inputs[0].default_value = 1; L(ra.outputs[0], gm.inputs[6]); sc = N('VectorMath'); sc.operation = 'SCALE'; sc.inputs[0].default_value = (.55, .75, 1.0); L(g.outputs[0], sc.inputs['Scale']); L(sc.outputs[0], gm.inputs[7])
        # stars: two sizes, only for the camera
        def stars(scale, r, k): vo = N('TexVoronoi'); vo.inputs['Scale'].default_value = scale; L(v, vo.inputs['Vector']); mr = N('MapRange'); mr.inputs[1].default_value = 0; mr.inputs[2].default_value = r; mr.inputs[3].default_value = 1; mr.inputs[4].default_value = 0; L(vo.outputs['Distance'], mr.inputs[0]); sp = N('SeparateColor'); L(vo.outputs['Color'], sp.inputs[0]); p = N('Math'); p.operation = 'POWER'; p.inputs[1].default_value = 5; L(sp.outputs[0], p.inputs[0]); m = N('Math'); m.operation = 'MULTIPLY'; L(mr.outputs[0], m.inputs[0]); L(p.outputs[0], m.inputs[1]); m2 = N('Math'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = k; L(m.outputs[0], m2.inputs[0]); return m2.outputs[0]
        st = N('Math'); L(stars(95, .085, 2.4), st.inputs[0]); L(stars(38, .045, 7.0), st.inputs[1]); lp = N('LightPath'); sm = N('Math'); sm.operation = 'MULTIPLY'; L(st.outputs[0], sm.inputs[0]); L(lp.outputs['Is Camera Ray'], sm.inputs[1]); sm2 = N('Math'); sm2.operation = 'MULTIPLY'; el = N('MapRange'); el.inputs[1].default_value = .05; el.inputs[2].default_value = .35; L(se.outputs['Z'], el.inputs[0]); L(sm.outputs[0], sm2.inputs[0]); L(el.outputs[0], sm2.inputs[1]); s2 = N('VectorMath'); s2.operation = 'SCALE'; s2.inputs[0].default_value = (.85, .92, 1.0); L(sm2.outputs[0], s2.inputs['Scale']); gm2 = N('Mix'); gm2.data_type = 'RGBA'; gm2.blend_type = 'ADD'; gm2.inputs[0].default_value = 1; L(gm.outputs[2], gm2.inputs[6]); L(s2.outputs[0], gm2.inputs[7]); bg = s.bg = N('Background'); L(gm2.outputs[2], bg.inputs[0]); o = N('OutputWorld'); L(bg.outputs[0], o.inputs[0])
        me = D.meshes.new('moon'); me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='uv'); [setattr(uv.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; m = D.materials.new('moon'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = lambda k: nt.nodes.new('ShaderNode' + k); L = nt.links.new; ti = N('TexImage'); ti.image = D.images.load(moon_tex()); em = s.em = N('Emission'); em.inputs[1].default_value = bright; L(ti.outputs[0], em.inputs[0]); tr = N('BsdfTransparent'); mx = N('MixShader'); L(ti.outputs[1], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); o = N('OutputMaterial'); L(mx.outputs[0], o.inputs[0]); me.materials.append(m); s.o = D.objects.new('moon', me); bpy.context.scene.collection.objects.link(s.o)
        for a in ('diffuse', 'glossy', 'shadow', 'transmission', 'volume_scatter'): setattr(s.o, 'visible_' + a, False)
        s.size = size; s.at((0, 0, 0), d)
    def at(s, cam, d=None, far=60000.0):
        """call once per picture: the moon stays infinitely far away; d = direction to it"""
        from mathutils import Vector
        if d is not None: s.d = Vector(d).normalized(); s.dt.inputs[1].default_value = s.d
        s.o.location = Vector(cam) + s.d * far; k = far * math.tan(math.radians(s.size)); s.o.scale = (k, k, k); s.o.rotation_euler = s.d.to_track_quat('-Z', 'Y').to_euler()
    def show(s, on): s.o.hide_render = not on
