"""Realistic environment helpers: CC0 Poly Haven textures, HDRI skies and models."""
import bpy, os, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); AS = os.path.join(HERE, "assets")

def pbr(name, tex, tint=(1, 1, 1), scale=1.0, rough_mul=1.0, bump=0.6):
    """world-space (object-coords) tiled PBR material with a colour tint"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; d = os.path.join(AS, "tex", tex)
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale); nt.links.new(tc.outputs["Object"], mp.inputs[0])
    def img(fn, non_color=False):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(d, fn), check_existing=True); t.projection = "BOX"; t.projection_blend = 0.2
        if non_color: t.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs[0], t.inputs[0]); return t
    df = img("diff.jpg"); mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 1.0
    nt.links.new(df.outputs["Color"], mul.inputs[6]); mul.inputs[7].default_value = (*tint, 1); nt.links.new(mul.outputs[2], b.inputs["Base Color"])
    if os.path.exists(os.path.join(d, "rough.jpg")):
        r = img("rough.jpg", True); mr = nt.nodes.new("ShaderNodeMath"); mr.operation = "MULTIPLY"; mr.inputs[1].default_value = rough_mul
        nt.links.new(r.outputs["Color"], mr.inputs[0]); nt.links.new(mr.outputs[0], b.inputs["Roughness"])
    if os.path.exists(os.path.join(d, "nor.jpg")):
        n = img("nor.jpg", True); nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = bump
        nt.links.new(n.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
    return m

_cache = {}
def model(name):
    """import a Poly Haven glTF once; returns its root objects (hidden template, moved far away)"""
    if name in _cache: return _cache[name]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(AS, "models", name, name+".gltf"))
    objs = [o for o in bpy.data.objects if o not in before]; roots = [o for o in objs if o.parent is None or o.parent not in objs]
    for r in roots: r.location = (0, 0, -500)
    _cache[name] = (objs, roots); return _cache[name]

def place(name, loc, yaw=0.0, s=1.0):
    """linked duplicate of a model at loc"""
    objs, roots = model(name); new = []
    mapping = {}
    for o in objs:
        c = o.copy(); bpy.context.collection.objects.link(c); mapping[o] = c; new.append(c)
    for o, c in mapping.items():
        if o.parent in mapping: c.parent = mapping[o.parent]; c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
    for o in roots:
        c = mapping[o]; c.location = Vector(loc); c.rotation_euler = (o.rotation_euler.x, o.rotation_euler.y, yaw); c.scale = (o.scale.x*s, o.scale.y*s, o.scale.z*s)
    return new

def hdri_world(sc):
    """day + night HDRI mixed by a factor; day goes through an HSV node so the sky can lose its blue"""
    w = sc.world; nt = w.node_tree; nt.nodes.clear(); N = nt.nodes; L = nt.links.new
    out = N.new("ShaderNodeOutputWorld"); tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); L(tc.outputs["Generated"], mp.inputs[0])
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(200))
    ed = N.new("ShaderNodeTexEnvironment"); ed.image = bpy.data.images.load(os.path.join(AS, "hdri", "kloofendal_38d_partly_cloudy_puresky.hdr")); L(mp.outputs[0], ed.inputs[0])
    en = N.new("ShaderNodeTexEnvironment"); en.image = bpy.data.images.load(os.path.join(AS, "hdri", "qwantani_night_puresky.hdr")); L(mp.outputs[0], en.inputs[0])
    hsv = N.new("ShaderNodeHueSaturation"); L(ed.outputs["Color"], hsv.inputs["Color"])
    bd = N.new("ShaderNodeBackground"); L(hsv.outputs[0], bd.inputs[0]); bd.inputs[1].default_value = 1.0
    bn = N.new("ShaderNodeBackground"); L(en.outputs["Color"], bn.inputs[0]); bn.inputs[1].default_value = 0.3
    mix = N.new("ShaderNodeMixShader"); L(bd.outputs[0], mix.inputs[1]); L(bn.outputs[0], mix.inputs[2]); L(mix.outputs[0], out.inputs[0])
    return hsv, bd, bn, mix
