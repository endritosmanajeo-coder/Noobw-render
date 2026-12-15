"""NOOB W 'In this town' Ep4 — The sky whale.  python3 scene19.py stills t1,t2 | frames a b"""
import bpy, math, json, os, sys, random
from mathutils import Vector, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from rbx import RChar, noob_full, cloth, dress, wood, HR, HH
from world import text3d
import env
TL = json.load(open(os.path.join(HERE, "timeline.json"))); AMP = json.load(open(os.path.join(HERE, "amp.json")))
L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
HERO = Vector((0.0, 0.0, 0.0))

def box(name, a, b, m, bevel=0.03, parent=None):
    a, b = Vector(a), Vector(b); return rbox(name, tuple(b-a), tuple((a+b)/2), m, bevel, parent)
def cyl(name, r, h, loc, m, rot=(0, 0, 0), v=32, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o
def cone(name, r1, r2, h, loc, m, rot=(0, 0, 0), v=32, parent=None):
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r1, radius2=r2, depth=h, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.data.materials.append(m); bpy.ops.object.shade_smooth()
    if parent: o.parent = parent
    return o
def emit_mat(name, col, strength):
    m = mat(name, col, 0.5); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = strength; return m
def glass_mat(name, tint=(0.85, 0.92, 1.0), rough=0.02):
    m = mat(name, tint, rough); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = 1.2; return m
def tint_mix(m, col):
    """returns a setter u->[0..1] that fades a material's base colour toward col (aging / fading paint)"""
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; inp = b.inputs["Base Color"]
    if inp.is_linked: src = inp.links[0].from_socket
    else: rgb = nt.nodes.new("ShaderNodeRGB"); rgb.outputs[0].default_value = inp.default_value[:]; src = rgb.outputs[0]
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; nt.links.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*col, 1); nt.links.new(mx.outputs[2], inp)
    return lambda u: mx.inputs[0].__setattr__("default_value", u)
def texture_img(path, size, draw):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", size, (250, 248, 240)); d = ImageDraw.Draw(im); F = lambda s: ImageFont.truetype(os.path.join(HERE, "Anton-Regular.ttf"), s)
    draw(im, d, F); im.save(path); return path
def plane_img(name, path, w, h, loc, rot, emit=0.0, parent=None, rough=0.8):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = (w, h, 1)
    m = bpy.data.materials.new(name+"m"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path); nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    if emit: nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    o.data.materials.append(m)
    if parent: o.parent = parent
    return o, b

