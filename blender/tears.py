# tears.py - real tears and wet eyes for our blocky people (30 Dec 2026), and one for the Tall Man
#   import tears as TE; W = TE.Tears(kid); W.set(T, wet=.8, L=(u, size), R=(u, size))     u 0..1 = way from the lower lid to the chin; wet = bright rim of water under the eyes
import math; import numpy as np, bpy
from mathutils import Vector, Matrix
import face3d as F3; from face3d import Patch, _ring; from studio import mat; from cast import obj, sphere_mesh; from toon import add_ink
D = bpy.data; PI = math.pi
def water():
    m = D.materials.get('tear_w')
    if m: return m
    m = D.materials.new('tear_w'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.62, .84, 1.0, 1); b.inputs['Roughness'].default_value = .04; b.inputs['Specular IOR Level'].default_value = 1.0; b.inputs['Alpha'].default_value = .62; b.inputs['Emission Color'].default_value = (.75, .90, 1.0, 1); b.inputs['Emission Strength'].default_value = .22; return m
def drop_mesh(n=22, k=14):
    """a drop with a thin tail on top"""
    V = []
    for i in range(k):
        u = i / (k - 1) * PI; r = math.sin(u) * (1 if u > PI / 2 else (u / (PI / 2)) ** .75); z = math.cos(u) * (1.55 if u < PI / 2 else 1.0)
        for j in range(n): a = 2 * PI * j / n; V.append((r * math.cos(a), r * math.sin(a), z))
    me = D.meshes.new('drop'); me.from_pydata(V, [], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)]); [setattr(p, 'use_smooth', True) for p in me.polygons]; import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return me
class Tears:
    X = (176, 336)                                                          # where they leave the eyes (grid of the drawn face)
    def __init__(s, kid):
        s.k = kid; N = kid.neck; w = water(); s.d = []; s.tr = []; s.rim = []
        for i in (0, 1): o = D.objects.new('tear', drop_mesh()); bpy.context.scene.collection.objects.link(o); o.parent = N; o.data.materials.append(w); s.d.append(o); s.tr.append(Patch('tear_t', 26, 7, w, N)); s.rim.append(Patch('tear_r', 21, 7, w, kid.fc.eyes[i].e))
        s.set(0)
    def _p(s, x, y, r=.632): return s.k.fc._head(np.array([x], float), np.array([y], float), r)[0]
    def set(s, T, wet=0.0, L=None, R=None):
        for i, q in enumerate((L, R)):
            x0 = s.X[i] + (-6 if i == 0 else 6); sd = -1 if i == 0 else 1
            if not q or q[1] <= 0: s.d[i].location = (0, -900, 0); s.tr[i].show(False)
            else:
                u, k = q; f = lambda v: (x0 + sd * (10 * math.sin(v * 2.6) + 4 * v), 292 + 138 * v); p = s._p(*f(u), .640); n = Vector((p[0], p[1], 0)).normalized(); s.d[i].location = Vector(p) + n * .012; s.d[i].scale = (.046 * k, .036 * k, .050 * k); s.d[i].rotation_euler = (0, 0, math.atan2(n.x, -n.y)); v = np.linspace(max(0, u - .85), u, 26); P = np.array([s._p(*f(a), .634) for a in v]); s.tr[i].set(_ring(P, .013 * k, 7, .8, np.linspace(.35, 1, 26)))
            e = s.k.fc.eyes[i]
            if wet > .02 and getattr(e, 'B', 0):
                A, B, C = e.A * 1.02, e.B * 1.04, e.C * 1.02; a = np.linspace(-.95, .95, 21); X = A * np.sin(a); Z = -C * np.cos(a) * .985; Z = Z + .06 * C * (1 + .3 * math.sin(T * 9 + i)); Y = -B * np.sqrt(np.clip(1 - (X / A) ** 2 - (Z / C) ** 2, 0, 1)) - .016; s.rim[i].set(_ring(np.stack([X, Y, Z], -1), .022 * wet * (1 + .12 * math.sin(T * 13 + 2 * i)), 7, .9, np.interp(np.abs(a), (0, .6, .95), (1, .85, .15))))
            else: s.rim[i].show(False)
