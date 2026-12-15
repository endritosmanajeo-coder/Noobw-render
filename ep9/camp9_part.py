def wob(t, f, a, ph=0): return a*math.sin(t*f+ph)
def cube(name, size, loc, m, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = size; o.data.materials.append(m)
    if parent: o.parent = parent
    return o
def cyl(name, r, depth, loc, m, parent=None, rot=(0, 0, 0), v=16):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, vertices=v, location=(0, 0, 0)); o = bpy.context.object; o.name = name; o.data.materials.append(m)
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = rot; return o
def cone(name, r, depth, loc, m, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(radius1=r, depth=depth, vertices=12, location=(0, 0, 0)); o = bpy.context.object; o.name = name; o.data.materials.append(m)
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = rot; return o

def build_camp():
    random.seed(13)
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0)); g = bpy.context.object; g.data.materials.append(ground_mat("forestg", (0.12, 0.3, 0.1), (0.14, 0.33, 0.11), 0.4))
    bark = mat("bark", (0.22, 0.14, 0.09), 0.8); leaf = [mat(f"cl{i}", c, 0.8) for i, c in enumerate(((0.07, 0.22, 0.08), (0.09, 0.27, 0.09), (0.06, 0.18, 0.07)))]
    for i in range(110):
        a = random.uniform(0, 6.283); r = random.uniform(11, 60); x, y = r*math.cos(a), r*math.sin(a)
        def dseg(p, a, b): ab = b-a; u = max(0, min(1, (p-a).dot(ab)/ab.length_squared)); return (p-(a+ab*u)).length
        q = Vector((x, y)); A_, B_, C_ = Vector((0, 0)), Vector((4.5, -7.5)), Vector((16, -9.5))
        if min(dseg(q, A_, B_), dseg(q, B_, C_)) < 4.0: continue
        h = random.uniform(7, 13); cube("trunk", (0.9, 0.9, h), (x, y, h/2), bark); cube("canopy", (4.2, 4.2, 3.2), (x, y, h+0.6), leaf[i % 3]); cube("canopy2", (3.0, 3.0, 2.2), (x, y, h+2.8), leaf[(i+1) % 3])
    log = mat("log", (0.55, 0.32, 0.17), 0.8); logend = mat("logend", (0.82, 0.62, 0.4), 0.7)
    for k in range(4): cyl("flog", 0.22, 1.9, (0, 0, 0.25), log, None, (R(90), 0, R(45*k+20)))
    stone = mat("stone", (0.4, 0.4, 0.42), 0.9)
    for k in range(14): a = k/14*6.283; sph("ring", (0.95*math.cos(a), 0.95*math.sin(a), 0.12), (0.22, 0.22, 0.16), stone, None, 10)
    bpy.ops.mesh.primitive_torus_add(major_radius=4.6, minor_radius=0.05, major_segments=96, location=(0, 0, 0.03)); circ = bpy.context.object; circ.data.materials.append(mat("circle", (1.0, 0.55, 0.2), 0.3, 1.5)); circ.scale = (1, 1, 0.2)
    tents = mat("tg", (0.15, 0.45, 0.2), 0.8), mat("tb", (0.12, 0.25, 0.6), 0.8), mat("tr", (0.6, 0.15, 0.12), 0.8)
    for k, (x, y, rot) in enumerate(((-4.0, 3.2, 20), (3.4, 3.8, -30), (-5.2, -2.2, 70))):
        tp = empty("tent", (x, y, 0)); tp.rotation_euler = (0, 0, R(rot))
        for s in (-1, 1): cube("tside", (1.6, 2.6, 0.06), (s*0.62, 0, 0.75), tents[k], tp, (0, R(s*40), 0))
    cube("choptrunk", (0.9, 0.9, 9), (CHOP.x, CHOP.y, 4.5), bark); cube("chopcan", (4.0, 4.0, 3.0), (CHOP.x, CHOP.y, 9.6), leaf[1])
    for p, rz in (((-2.0, -1.0, 0.3), 70), ((2.3, 1.6, 0.3), -20)): cyl("seatlog", 0.3, 1.8, p, log, None, (R(90), 0, R(rz)))
    for k in range(5): cyl("pile", 0.18, 1.2, (2.6+0.1*k, -2.9+0.3*(k % 2), 0.2+0.3*(k//2)), log, None, (R(90), 0, R(80)))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=3, location=(-40, 70, 45)); bpy.context.object.data.materials.append(mat("moon", (0.9, 0.92, 1.0), 0.5, 5.0))
    for i in range(50):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.25, segments=6, ring_count=4, location=(random.uniform(-90, 90), random.uniform(60, 95), random.uniform(20, 70))); bpy.context.object.data.materials.append(mat("star", (1, 1, 1), 0.5, 8.0) if i == 0 else bpy.data.materials["star"])
    return circ

