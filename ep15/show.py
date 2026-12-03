import bpy, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from rbx import RChar, noob, pro
sc = setup(100); sc.render.resolution_x, sc.render.resolution_y = 720, 1280; sc.render.resolution_percentage = 100; sc.cycles.samples = 24
# baseplate with studs
bp = mat("bp", (0.45, 0.47, 0.5), 0.6); nt = bp.node_tree; b = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2, 2, 2); nt.links.new(tc.outputs["Object"], mp.inputs[0])
br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Mortar Size"].default_value = 0.0; vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.feature = "DISTANCE_TO_EDGE"
vor.voronoi_dimensions = "2D"; nt.links.new(mp.outputs[0], vor.inputs["Vector"]); vor.inputs["Randomness"].default_value = 0.0
bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.4; nt.links.new(vor.outputs["Distance"], bmp.inputs["Height"]); nt.links.new(bmp.outputs[0], b.inputs["Normal"])
bpy.ops.mesh.primitive_plane_add(size=80); bpy.context.object.data.materials.append(bp)
N = noob(); P = pro()
G = RChar("npc1", (0.85, 0.6, 0.42), (0.95, 0.4, 0.65), (0.25, 0.3, 0.6), "npc", hair=(0.4, 0.22, 0.1))
N.pose((-1.9, 0, 0), -12, armL=(-10, 0, -8), armR=(-160, 0, 25)); N.set_expr("happy"); N.mouth(0.8)
P.pose((1.9, 0.3, 0), 14, armL=(-20, 0, -10), armR=(-75, 0, 15)); P.set_expr("smug"); P.mouth(0)
G.pose((0, 2.2, 0), 0, armL=(-15, 0, -10), armR=(-15, 0, 10)); G.set_expr("shock"); G.mouth(0)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
cam.location = (0.5, -12.5, 2.4); tgt = Vector((0, 0.6, 1.6)); cam.rotation_euler = (tgt-cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 30
sun = bpy.data.objects["sun"]; sun.rotation_euler = (R(50), R(10), R(-30))
sc.render.filepath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "show.png"); bpy.ops.render.render(write_still=True)
# close-up of the face set
cam.location = (1.9-0.5, 0.3-3.2, 2.5); tgt = Vector((1.9, 0.3, 2.2)); cam.rotation_euler = (tgt-cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 50
sc.render.filepath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "show_pro.png"); bpy.ops.render.render(write_still=True)
