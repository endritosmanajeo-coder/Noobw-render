import bpy, bmesh, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from rbx import RChar, cloth, wood
H_ = os.path.dirname(os.path.abspath(__file__))
sc = setup(100); sc.render.resolution_x, sc.render.resolution_y = 1080, 1350; sc.cycles.samples = 48
def cage(name, pts_rings, m, parent, loc):
    """rings: list of (z, half_w, half_d, yoff) -> lofted box cage, smoothed by subdivision"""
    bm = bmesh.new(); R_ = []
    for z, w, d, yo in pts_rings: R_.append([bm.verts.new((x*w, y*d+yo, z)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for i in range(len(R_)-1):
        for k in range(4): bm.faces.new((R_[i][k], R_[i][(k+1) % 4], R_[i+1][(k+1) % 4], R_[i+1][k]))
    bm.faces.new(R_[0][::-1]); bm.faces.new(R_[-1])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.modifiers.new("s", "SUBSURF").levels = 3; o.modifiers["s"].render_levels = 3
    for p in me.polygons: p.use_smooth = True
    o.data.materials.append(m); o.parent = parent; o.location = loc; return o
skin = (0.86, 0.6, 0.42)
B = RChar("buff", skin, (0.55, 0.1, 0.1), (0.08, 0.08, 0.1), "npc", hair=(0.55, 0.18, 0.06))
for o in list(B.torso.children)+[B.torso]: o.hide_render = True
for s in "LR":
    for o in B.arm[s].children: o.hide_render = True
sk = mat("bskin", skin, 0.38); top = cloth("btank", (0.6, 0.08, 0.08), "knit", 0.8)
# V-shaped torso: wide chest/shoulders, narrow waist
cage("btorso", [(1.0, 0.42, 0.3, 0), (1.35, 0.5, 0.36, -0.02), (1.75, 0.82, 0.44, -0.04), (2.05, 0.98, 0.42, 0), (2.2, 0.5, 0.3, 0.03)], top, B.body, (0, 0, 0))
cage("bpecs", [(1.62, 0.7, 0.12, -0.36), (1.85, 0.8, 0.16, -0.38), (2.05, 0.72, 0.12, -0.33)], sk, B.body, (0, 0, 0))
cage("btraps", [(1.95, 0.75, 0.25, 0.05), (2.2, 0.5, 0.2, 0.05), (2.3, 0.25, 0.15, 0.05)], sk, B.body, (0, 0, 0))
for s, sg in (("L", -1), ("R", 1)):
    a = B.arm[s]; a.location.x = sg*1.05; a.location.z = 2.0
    cage("bdelt", [(0.15, 0.34, 0.34, 0), (-0.05, 0.42, 0.4, 0), (-0.3, 0.36, 0.36, 0)], sk, a, (sg*0.08, 0, 0))
    cage("bbi", [(-0.3, 0.3, 0.3, 0), (-0.5, 0.33, 0.38, -0.06), (-0.75, 0.27, 0.3, -0.02)], sk, a, (sg*0.05, 0, 0))
    cage("bfore", [(-0.75, 0.27, 0.28, 0), (-0.95, 0.31, 0.31, 0), (-1.25, 0.24, 0.24, 0)], sk, a, (sg*0.03, 0, 0))
    cage("bfist", [(-1.22, 0.27, 0.27, 0), (-1.55, 0.29, 0.29, 0)], sk, a, (sg*0.03, 0, 0))
B.neck.location.z = 2.18; B.head.scale = (0.9, 0.9, 0.9); B.set_expr("angry"); B.mouth(0)
for s in "LR": B.leg[s].location.x *= 1.3
B.arm["L"].rotation_euler = (R(-10), 0, R(-25)); B.arm["R"].rotation_euler = (R(-70), 0, R(35))
# gym backdrop: brick wall, wood floor, warm light
box_m = mat("brick", (0.55, 0.28, 0.2), 0.8); nt = box_m.node_tree; br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 1.6
br.inputs["Color1"].default_value = (0.5, 0.25, 0.17, 1); br.inputs["Color2"].default_value = (0.62, 0.32, 0.22, 1); br.inputs["Mortar"].default_value = (0.75, 0.72, 0.68, 1); br.inputs["Mortar Size"].default_value = 0.015
tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
bpy.ops.mesh.primitive_cube_add(location=(0, 4, 2.5)); w = bpy.context.object; w.scale = (12, 0.2, 5); w.data.materials.append(box_m)
bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.data.materials.append(wood("floor"))
irm = mat("iron", (0.05, 0.05, 0.06), 0.3)
for x in (-3.2, 3.4):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=3.0, location=(x, 2.4, 1.4)); bpy.context.object.rotation_euler = (0, R(90), 0); bpy.context.object.data.materials.append(irm)
    for dx in (-1.2, 1.2): bpy.ops.mesh.primitive_cylinder_add(radius=0.45, depth=0.18, location=(x+dx, 2.4, 1.4)); bpy.context.object.rotation_euler = (0, R(90), 0); bpy.context.object.data.materials.append(irm)
sun = bpy.data.objects["sun"]; sun.data.energy = 2.0; sun.rotation_euler = (R(55), R(15), R(-35))
al = bpy.data.lights.new("key", "AREA"); al.energy = 1200; al.size = 3; al.color = (1, 0.85, 0.7); k = bpy.data.objects.new("key", al); sc.collection.objects.link(k); k.location = (-3, -3, 4.5); k.rotation_euler = (Vector((0, 0, 1.8))-k.location).to_track_quat("-Z", "Y").to_euler()
al2 = bpy.data.lights.new("rim", "AREA"); al2.energy = 800; al2.size = 2; al2.color = (0.6, 0.75, 1); r2 = bpy.data.objects.new("rim", al2); sc.collection.objects.link(r2); r2.location = (3, 2.5, 3.5); r2.rotation_euler = (Vector((0, 0, 1.8))-r2.location).to_track_quat("-Z", "Y").to_euler()
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (1.2, -5.2, 1.9); tgt = Vector((0, 0, 1.75)); cam.rotation_euler = (tgt-cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 38
cam.data.dof.use_dof = True; cam.data.dof.focus_distance = (tgt-cam.location).length; cam.data.dof.aperture_fstop = 2.8
sc.render.filepath = os.path.join(H_, "buff.png"); bpy.ops.render.render(write_still=True)
