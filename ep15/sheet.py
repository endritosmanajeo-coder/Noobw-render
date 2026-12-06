import bpy, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from rbx import noob, cloth, dress, pro_full, noob_full
H_ = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H_, "sheet"); os.makedirs(OUT, exist_ok=True)
sc = setup(100); sc.cycles.samples = 40; sc.render.resolution_percentage = 100
sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.3
# curved studio backdrop
bpy.ops.mesh.primitive_plane_add(size=1); bd = bpy.context.object; bd.scale = (30, 30, 1); bd.data.materials.append(mat("studio", (0.78, 0.8, 0.83), 0.7))
bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=6, depth=30, location=(0, 6, 6), rotation=(0, math.radians(90), 0)); cyl = bpy.context.object; bpy.ops.object.shade_smooth(); cyl.data.materials.append(bpy.data.materials["studio"])
bpy.ops.mesh.primitive_cube_add(location=(0, 14, 10)); w = bpy.context.object; w.scale = (30, 2, 10); w.data.materials.append(bpy.data.materials["studio"])
WHO = os.environ.get("WHO", "noob"); N = pro_full() if WHO == "pro" else noob_full(); OUT = os.path.join(H_, "sheet_"+WHO); os.makedirs(OUT, exist_ok=True)
N.pose((0, 0, 0), 0, armL=(0, 0, -4), armR=(0, 0, 4)); N.mouth(0)
sun = bpy.data.objects["sun"]; sun.data.energy = 0.8; sun.rotation_euler = (R(50), R(0), R(-25))
for nm, loc, en, col in (("key", (-4, -5, 5), 520, (1, 0.95, 0.9)), ("fill", (5, -4, 3), 180, (0.85, 0.9, 1)), ("rim", (2, 4, 5), 450, (1, 1, 1))):
    L = bpy.data.lights.new(nm, "AREA"); L.energy = en; L.size = 4; L.color = col; o = bpy.data.objects.new(nm, L); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 1.4))-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
def shot(name, yaw, lens, dist, tz, rx, ry, cz):
    a = math.radians(yaw); tgt = Vector((0, 0, tz)); cam.location = Vector((dist*math.sin(a), -dist*math.cos(a), cz))
    cam.rotation_euler = (tgt-cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = rx, ry; sc.render.filepath = os.path.join(OUT, name+".png"); bpy.ops.render.render(write_still=True)
mode = sys.argv[-1]
if mode == "views":
    N.set_expr("happy" if WHO == "noob" else "smug")
    for name, yaw in (("front", 0), ("three_quarter", 0), ("side", 0), ("back", 0)):
        N.root.rotation_euler = (0, 0, math.radians({"front": 0, "three_quarter": 35, "side": 90, "back": 180}[name])); shot(name, yaw, 50, 9.5, 1.45, 600, 960, 1.9)
else:
    for e, lab in (("neutral", "neutral"), ("happy", "happy"), ("angry", "angry"), ("scared", "scared"), ("shock", "surprised"), ("sad", "sad")):
        N.set_expr(e); N.mouth(0.0 if e != "shock" else 0.0); shot("face_"+lab, -12, 85, 4.2, 2.32, 480, 480, 2.45)
