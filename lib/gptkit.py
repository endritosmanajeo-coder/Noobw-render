"""gptkit (2026-12-20): assets modelled/painted by the user's GPT Pro, plugged into our studio rig.
3D files (glTF +Y up, +Z front; heads = cylinder r 0.3125 in file units -> our head r 0.62, so hair scales x1.984):
  hair(ch, 'hair_gran_bun', '#e6e6ea', accent='#ff6fae')     hats too: hair(ch, 'hat_beanie', '#6b4226', hat='#c0392b')
  glasses(ch)          cane = prop('cane_w', height=3.2)
2D: vfx sprites in /home/claude/assets/vfx (fire1-4, smoke1-4, sparks, dust, explosion, steam, sparkle, ring, rays, heart),
    billboard(name, loc, size) -> camera-facing card;  backdrop images in /home/claude/assets/facekit/src (sky_golden, sky_night, town_far)."""
import os, math
import bpy
from mathutils import Vector
from studio import D, mat, lin, obj, quad_mesh

G3 = '/home/claude/assets/gpt3d'; VFX = '/home/claude/assets/vfx'
HEAD_K = 0.62 / 0.3125
_MESH = {}

def load_glb(path):
    """import a .glb once; returns a mesh datablock (all parts joined, transforms applied, smooth)"""
    if path in _MESH: return _MESH[path]
    before = set(D.objects); bpy.ops.import_scene.gltf(filepath=path); new = [o for o in D.objects if o not in before]
    names = [o.name for o in new]; meshes = [o for o in new if o.type == 'MESH']
    for o in meshes:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1: bpy.ops.object.join()
    h = bpy.context.view_layer.objects.active; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for p in h.data.polygons: p.use_smooth = True
    me = h.data; me.use_fake_user = True
    for n in names:
        o = D.objects.get(n)
        if o is not None: D.objects.remove(o)
    _MESH[path] = me; return me

def _hair_mat(col):
    m = D.materials.new('gh_' + col); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']
    c = lin(col); tc = N.new('ShaderNodeTexCoord'); wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'
    wv.inputs['Scale'].default_value = 9; wv.inputs['Distortion'].default_value = 3; L(tc.outputs['Object'], wv.inputs['Vector'])
    st = N.new('ShaderNodeValToRGB'); E = st.color_ramp.elements; E[0].position = 0.35; E[0].color = (*[x * 0.78 for x in c], 1); E[1].position = 0.75; E[1].color = (*c, 1)
    L(wv.outputs['Fac'], st.inputs['Fac']); ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.12; L(st.outputs['Color'], ao.inputs['Color'])
    L(ao.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.32; b.inputs['Specular IOR Level'].default_value = 0.6
    try: b.inputs['Coat Weight'].default_value = 0.3; b.inputs['Coat Roughness'].default_value = 0.15; b.inputs['Sheen Weight'].default_value = 0.25
    except Exception: pass
    return m

def _assign(o, colors):
    for s in o.material_slots:
        n = (s.material.name if s.material else 'hair').lower().split('.')[0]
        s.link = 'OBJECT'; c = colors.get(n) or colors.get('hair')
        s.material = c if not isinstance(c, str) else (_hair_mat(c) if n == 'hair' else mat(c, 0.45 if n != 'lens' else 0.05, alpha=0.25 if n == 'lens' else 1.0))

def hair(ch, name, color, accent='#ffd35c', hat='#c0392b'):
    """GPT hair/hat on a studio.Char (parented to the neck, centred on the head)"""
    me = load_glb(f'{G3}/hair/{name}.glb'); o = obj(f'{ch.name}_gpthair', me, (0, 0, 0.62), (0, 0, 0), ch.neck, None, scale=(HEAD_K,) * 3)
    o.data.materials  # (materials come from the file; we override per object)
    _assign(o, {'hair': color, 'accent': accent, 'hat': hat}); return o

def glasses(ch, frame='#7a4a2a'):
    me = load_glb(f'{G3}/props/glasses_round.glb'); o = obj(f'{ch.name}_glasses', me, (0, 0, 0.62), (0, 0, 0), ch.neck, None, scale=(HEAD_K,) * 3)
    _assign(o, {'frame': mat(frame, 0.3, metal=0.2), 'lens': mat('#dff3ff', 0.05, alpha=0.25)}); return o

def prop(name, height=None, colors=None, loc=(0, 0, 0), parent=None):
    me = load_glb(f'{G3}/props/{name}.glb'); o = obj(name, me, loc, (0, 0, 0), parent, None)
    if height:
        zs = [v.co.z for v in me.vertices]; s = height / max(1e-6, max(zs) - min(zs)); o.scale = (s, s, s)
    _assign(o, colors or {'wood': mat('#7a4a22', 0.6), 'accent': mat('#ffd35c', 0.3, metal=0.4)}); return o

_VM = {}
def vfx_mat(name, emit=1.0):
    if (name, emit) in _VM: return _VM[(name, emit)]
    fn = next(f for f in sorted(os.listdir(VFX)) if f[3:-4] == name)
    m = D.materials.new('vfx_' + name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; b = N['Principled BSDF']
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{VFX}/{fn}'); t.extension = 'CLIP'
    nt.links.new(t.outputs['Color'], b.inputs['Base Color']); nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    if emit: nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    b.inputs['Roughness'].default_value = 1.0; _VM[(name, emit)] = m; return m

def billboard(name, loc, size, cam, emit=1.0, spin=0.0):
    """a camera-facing card with a VFX sprite (call again each frame to re-aim)"""
    key = f'bb_{name}_{len([o for o in D.objects if o.name.startswith("bb_")])}'
    o = obj(key, quad_mesh(1.0, 1.0), loc, (0, 0, 0), None, vfx_mat(name, emit), scale=(size, size, size)); aim(o, cam, spin); return o

def aim(o, cam, spin=0.0):
    bpy.context.view_layer.update(); d = cam.matrix_world.translation - o.matrix_world.translation
    o.rotation_euler = (-math.atan2(d.z, math.hypot(d.x, d.y)), spin, math.atan2(d.x, -d.y))   # quad faces -Y: turn its front to the camera


# ---------------- clothes (GPT wardrobe, block 15/16): pieces follow our rig joints ----------------
WARD = f'{G3}/wardrobe'
def wear(ch, name, where, colors, mirror=False):
    """where: 'body' (torso pieces, skirts, scarf, backpack), 'armL'/'armR' (sleeves), 'legL'/'legR' (trousers, shoes, boots).
    colors: {material_name: '#hex' or a material}; names in the files: fabric, fabric2, trim, button, metal, sole"""
    me = load_glb(f'{WARD}/{name}.glb'); par = {'body': ch.body, 'armL': ch.sh['L'], 'armR': ch.sh['R'], 'legL': ch.hip['L'], 'legR': ch.hip['R']}[where]
    o = obj(f'{ch.name}_{name}_{where}', me, (0, 0, 0), (0, 0, 0), par, None, scale=(-1 if mirror else 1, 1, 1))
    for s in o.material_slots:
        n = (s.material.name if s.material else 'fabric').lower().split('.')[0]; s.link = 'OBJECT'
        c = colors.get(n, colors.get('fabric', '#888888'))
        s.material = c if not isinstance(c, str) else mat(c, 0.7 if n in ('fabric', 'fabric2') else 0.4, metal=0.6 if n == 'metal' else 0.0)
    return o
def outfit(ch, pieces, skin=None):
    """pieces = [(name, ['body'] or ['armL','armR'] or ['legL','legR'], colors), ...]; the arm blocks under the sleeves become skin,
    so the bit below the cuff reads as a hand"""
    if skin:
        for o in D.objects:
            if o.name.startswith(ch.name + '_arm'): o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = mat(skin, 0.42)
    return [wear(ch, n, w, c, mirror=(w in ('armR', 'legR'))) for n, ws, c in pieces for w in ws]

# ---------------- village kit + creatures (blocks 17/18) ----------------
def village(name, loc=(0, 0, 0), yaw=0.0, scale=1.0, colors=None):
    """a village piece (origin bottom-centre); colors maps material names: plaster roof stone wood shutter glass metal leaf bark flower lamp
    fabric ribbon candle flame frosting cake photo"""
    me = load_glb(f'{G3}/village/{name}.glb'); o = obj(name, me, loc, (0, 0, yaw), None, None, scale=(scale,) * 3)
    for s in o.material_slots:
        n = (s.material.name if s.material else 'stone').lower().split('.')[0]; s.link = 'OBJECT'; c = (colors or {}).get(n, '#cccccc')
        s.material = c if not isinstance(c, str) else mat(c, 0.6)
    return o
def creature(name, colors=None):
    """keeps the rig: returns {part_name: object}; parts pivot at their joints (see assets/gpt3d/creatures/Pivots.csv + Readme.txt)"""
    before = set(D.objects); bpy.ops.import_scene.gltf(filepath=f'{G3}/creatures/{name}.glb'); new = [o for o in D.objects if o not in before]
    for o in new:
        if o.type != 'MESH': continue
        for s in o.material_slots:
            n = (s.material.name if s.material else 'fabric').lower().split('.')[0]; c = (colors or {}).get(n)
            if c is not None: s.link = 'OBJECT'; s.material = c if not isinstance(c, str) else mat(c, 0.5)
    return {o.name.split('.')[0]: o for o in new}
