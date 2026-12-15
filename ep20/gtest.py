import bpy, math, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from rbx import RChar, cloth, dress
from mathutils import Vector
HC = json.load(open(os.path.join(HERE, "hairs", "colors.json")))
src = open(os.path.join(HERE, "scene20.py")).read(); i = src.index("def add_hair"); j = src.index("def main()"); exec(src[i:j])
sc = setup(100); sc.render.resolution_x, sc.render.resolution_y = 1200, 420; sc.render.resolution_percentage = 100; sc.cycles.samples = 16
RZ = sys.argv[-1].split(",")
for k, rz in enumerate(RZ):
    g = RChar(f"g{k}", (0.98, 0.79, 0.12), (0.45, 0.28, 0.16), (0.42, 0.42, 0.45), "npc", face_kind="old"); h = add_hair(g, rz.split(":")[0]); h.location.z = float(rz.split(":")[1]); h.scale = tuple(float(v) for v in rz.split(":")[2].split("/")) if rz.count(":") > 1 else (1, 1, 1)
    if os.environ.get("MUST"):
        mm = mat("must", (0.42, 0.42, 0.45), 0.6)
        for sx in (-1, 1): o = sph("mu", (sx*0.075, -0.3, -0.055), (0.085, 0.04, 0.035), mm, g.head, 16); o.rotation_euler = (0, math.radians(sx*-12), 0)
    g.pose(((k-(len(RZ)-1)/2)*1.4, 0, 0), 0); g.set_expr("oldsmile")
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.location = (1.2, -7, 2.7); cam.rotation_euler = (math.radians(87), 0, math.radians(10)); cam.data.type = "ORTHO"; cam.data.ortho_scale = 1.4*len(RZ)
sc.render.filepath = os.path.join(HERE, "st", "gtest.png"); bpy.ops.render.render(write_still=True)
