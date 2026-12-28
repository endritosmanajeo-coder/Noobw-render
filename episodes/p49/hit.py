# hit.py [every] [shots]: real meshes against real meshes: which ones cut through each other, in how many pictures
import sys; EV = int(sys.argv[1]) if len(sys.argv) > 1 else 4; ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None; sys.argv = ['shots.py', 'none']; exec(open('/home/claude/p49/shots.py').read())
from mathutils.bvhtree import BVHTree; import collections
def tree(o, dg): e = o.evaluated_get(dg); m = e.to_mesh(); M = o.matrix_world; t = BVHTree.FromPolygons([M @ v.co for v in m.vertices], [tuple(q.vertices) for q in m.polygons]); e.to_mesh_clear(); return t
G = dict(hair=[SPK[1], SPK[2], SPK[3]], kid=[N.head], kidbody=[N.torso], tall=[TM.o['head'], TM.o['jaw']], tallbody=[TM.o[k] for k in ('chest', 'belly', 'upperarm.L', 'upperarm.R', 'forearm.L', 'forearm.R')], hand=HANDS, giant=[GH.h, GH.o['jaw']], mom=[MO.torso, MO.head, MO.skirt], blanket=[BL.o], bed=[o for o in D.objects if o.name in ('bd_bed',)], wall=[D.objects['bd_wall_R']], sash=[SASH])
PAIRS = [('hair', 'tall'), ('kid', 'tall'), ('hair', 'hand'), ('kid', 'hand'), ('giant', 'tall'), ('giant', 'tallbody'), ('giant', 'wall'), ('giant', 'sash'), ('mom', 'bed'), ('mom', 'blanket'), ('mom', 'kid'), ('mom', 'hair'), ('tallbody', 'bed'), ('tallbody', 'blanket'), ('tall', 'blanket')]; R = collections.OrderedDict()
for i, (c, f_) in enumerate(SHOTS):
    if ONLY and f_.__name__ not in ONLY: continue
    for f in range(FB_[i], FB_[i + 1], EV):
        apply(f); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); C_ = {}
        for a, b in PAIRS:
            A = [o for o in G[a] if not o.hide_render and o.matrix_world.translation.y > -500]; B_ = [o for o in G[b] if not o.hide_render and o.matrix_world.translation.y > -500]; n = 0
            for x in A:
                for y in B_:
                    for q in (x, y): C_.setdefault(q.name, tree(q, dg) if q.name not in C_ else None)
                    n += len(C_[x.name].overlap(C_[y.name]))
            if n: r = R.setdefault((f_.__name__, a, b), [0, 0, 0]); r[0] += 1; r.__setitem__(1, max(r[1], n)); r.__setitem__(2, f)
print('beds', [o.name for o in D.objects if 'bed' in o.name][:6])
for k, r in R.items(): print('HITS', *k, 'pictures', r[0], 'faces', r[1], 'last', r[2])
print('checked')
