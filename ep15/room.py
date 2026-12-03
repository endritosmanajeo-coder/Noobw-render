import bpy, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from rbx import RChar, noob, pro, cloth, dress, wood
from world import text3d
H_ = os.path.dirname(os.path.abspath(__file__))
sc = setup(100); sc.render.resolution_x, sc.render.resolution_y = 720, 1280; sc.render.resolution_percentage = 100; sc.cycles.samples = 40
sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.25
wall = mat("wall", (0.86, 0.8, 0.7), 0.8); trim = mat("trim", (0.95, 0.95, 0.93), 0.4)
def bx(n, a, b, m): return box(n, a, b, m)
def box(n, a, b, m):
    a, b = Vector(a), Vector(b); bpy.ops.mesh.primitive_cube_add(size=1, location=(a+b)/2); o = bpy.context.object; o.scale = b-a; o.name = n; o.data.materials.append(m); return o
box("floor", (-4, -4, -0.1), (4, 4, 0), wood("wood"))
# back wall (y=3) with window hole x -1..1, z 1..2.6
box("bw1", (-4, 3, 0), (-1.1, 3.2, 3.4), wall); box("bw2", (1.1, 3, 0), (4, 3.2, 3.4), wall); box("bw3", (-1.1, 3, 0), (1.1, 3.2, 1.0), wall); box("bw4", (-1.1, 3, 2.7), (1.1, 3.2, 3.4), wall)
box("lw", (-3.2, -4, 0), (-3.0, 3.2, 3.4), mat("wall2", (0.55, 0.68, 0.82), 0.8)); box("rw", (3.0, -4, 0), (3.2, 3.2, 3.4), wall); box("ceil", (-4, -4, 3.4), (4, 3.2, 3.5), trim)
for z in (1.0, 2.7): box("sill", (-1.2, 2.9, z-0.05), (1.2, 3.25, z+0.05), trim)
box("mull", (-0.04, 3.05, 1.0), (0.04, 3.15, 2.7), trim)
box("skirt", (-3, 2.95, 0), (3, 3.0, 0.15), trim)
# outside: bright sky plane + tree blobs
sky = mat("skyo", (0.6, 0.8, 1.0), 0.5, 4.0); box("skyp", (-6, 12, -2), (6, 12.1, 8), sky)
for k in range(5): sph("tree", (-3+k*1.6, 9, 1.5+k % 2*0.6), (1.2, 0.8, 1.2), mat("treem", (0.25, 0.55, 0.22), 0.8), None, 16)
# bed against left wall
bw = mat("bedw", (0.32, 0.2, 0.12), 0.5)
box("bedframe", (-3.0, 0.2, 0), (-1.2, 2.9, 0.45), bw); box("headb", (-3.0, 2.75, 0), (-1.2, 2.95, 1.25), bw)
box("matt", (-2.95, 0.25, 0.45), (-1.25, 2.85, 0.72), mat("matt", (0.95, 0.95, 0.95), 0.7))
box("blanket", (-2.98, 0.2, 0.7), (-1.22, 2.0, 0.8), cloth("blank", (0.35, 0.38, 0.45), "knit", 0.6))
box("pillow", (-2.7, 2.2, 0.72), (-1.5, 2.75, 0.95), mat("pil", (0.98, 0.98, 1.0), 0.7))
# nightstand + phone
box("ns", (-1.05, 2.3, 0), (-0.35, 2.9, 0.7), mat("nsw", (0.6, 0.4, 0.22), 0.4)); box("phone", (-0.85, 2.45, 0.7), (-0.55, 2.62, 0.72), mat("ph", (0.02, 0.02, 0.02), 0.2))
text3d("7:00", (-0.7, 2.53, 0.722), 0.07, mat("pht", (1, 1, 1), 0.3, 3.0), rot=(0, 0, 0))
# desk + posters
box("desk", (1.4, 2.2, 0.75), (2.95, 2.95, 0.82), mat("desk", (0.95, 0.95, 0.95), 0.4))
for x in (1.5, 2.85): box("dleg", (x-0.04, 2.25, 0), (x+0.04, 2.9, 0.75), mat("dl", (0.1, 0.1, 0.1), 0.4))
box("mon", (1.8, 2.7, 0.85), (2.6, 2.76, 1.35), mat("monm", (0.03, 0.03, 0.04), 0.2)); box("scr", (1.84, 2.69, 0.89), (2.56, 2.7, 1.31), mat("scrm", (0.3, 0.7, 1.0), 0.2, 2.0))
box("poster", (-2.6, 2.99, 1.6), (-1.6, 3.0, 2.4), mat("post", (0.95, 0.35, 0.2), 0.6))
box("rug", (-1.2, -0.6, 0), (1.4, 1.6, 0.012), cloth("rug", (0.75, 0.2, 0.25), "knit", 0.4))
# characters
N = noob(); dress(N, cloth("noobknit", (0.05, 0.42, 0.85), "knit"), cloth("noobjeans", (0.32, 0.65, 0.2), "denim"))
P = RChar("pro", (0.62, 0.64, 0.68), (0.07, 0.07, 0.09), (0.1, 0.1, 0.12), "pro", hair=(0.05, 0.05, 0.06), shades=True, chain=True)
dress(P, cloth("prohood", (0.08, 0.08, 0.1), "knit"), cloth("projeans", (0.12, 0.16, 0.28), "denim"))
N.pose((-2.05, 1.0, -0.26), 28, armL=(-10, 0, -12), armR=(-10, 0, 12), legL=-85, legR=-85, lean=12, head=(-8, 0, 0)); N.set_expr("sad"); N.mouth(0, True)
P.pose((2.1, 0.4, 0), -118, armL=(-10, 0, -8), armR=(-150, 0, 20)); P.set_expr("smug"); P.mouth(0.8)
# lights: sun through window + window area light + warm lamp
sun = bpy.data.objects["sun"]; sun.data.energy = 6; sun.data.color = (1, 0.92, 0.78); sun.rotation_euler = (R(55), 0, R(160))
al = bpy.data.lights.new("win", "AREA"); al.energy = 900; al.size = 2.2; al.color = (0.85, 0.92, 1.0); ao = bpy.data.objects.new("win", al); sc.collection.objects.link(ao); ao.location = (0, 3.3, 1.9); ao.rotation_euler = (R(-90), 0, 0)
pl = bpy.data.lights.new("lamp", "POINT"); pl.energy = 120; pl.color = (1, 0.75, 0.5); po = bpy.data.objects.new("lamp", pl); sc.collection.objects.link(po); po.location = (2.4, -1.5, 3.0)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
cam.location = (0.3, -3.7, 2.3); tgt = Vector((-0.5, 1.2, 1.35)); cam.rotation_euler = (tgt-cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 15
cam.data.dof.use_dof = True; cam.data.dof.focus_distance = (Vector((-2.0, 1.0, 1.9))-cam.location).length; cam.data.dof.aperture_fstop = 8
sc.view_settings.exposure = 0.0
sc.render.filepath = os.path.join(H_, "room.png"); bpy.ops.render.render(write_still=True)
cam.location = (-1.0, -0.85, 2.15); tgt = Vector((-2.05, 1.0, 1.95)); cam.rotation_euler = (tgt-cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 35; cam.data.dof.focus_distance = (tgt-cam.location).length; cam.data.dof.aperture_fstop = 2.8
sc.render.filepath = os.path.join(H_, "room_close.png"); bpy.ops.render.render(write_still=True)
