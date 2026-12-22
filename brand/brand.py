# brand.py: the channel's banner (2560x1440, everything important in the middle 1546x423) and the profile picture (800x800), made with our own town and family
#   python3 brand.py banner PCT SPP | face PCT SPP
import sys, os; WHAT, PCT_, SPP_ = sys.argv[1], int(sys.argv[2]), sys.argv[3]; os.environ['SPP'] = SPP_; os.environ['PRE'] = 'ACCURATE'; os.environ['PCT'] = '100'; sys.argv = ['shots.py', 'none']
P32 = open('/home/claude/p32/shots.py').read(); exec(compile(P32[:P32.index('# ================================================================ shots')], 'town', 'exec'))
from cast import Monster
R_ = SC.render; R_.resolution_percentage = PCT_; out = f'/home/claude/brand/{WHAT}_{PCT_}.png'; R_.image_settings.file_format = 'PNG'; R_.filepath = out; SC.cycles.samples = int(SPP_)
def go(): bpy.context.view_layer.update(); t1 = time.time(); bpy.ops.render.render(write_still=True); print('DONE', out, round(time.time() - t1), 's', flush=True)
park()
if WHAT == 'banner':
    TM = Monster(.86); RG.only([o for c in CH for o in c.root.children_recursive] + [PL] + list(PL.children) + [o for o in TM.all]); R_.resolution_x, R_.resolution_y = 2560, 1440; Y0 = 30.0
    sky('gold', lamps=.6, win=.6); nocars(10, 60)
    for o, q in FURN:
        if abs(q.x) < 9.5 and 8 < q.y < 34: hide_([o])
    WA[KN].body(0.6, 74, 0, yaw_to(0, -1)); WA[KN].legs.show(False); NH.look(lid=.02, gx=0, gz=-.35, pu=1.0, brow=-.35, glow=.3); XH.place(-15.5, 66, 0, yaw_to(.75, -1)); XH.open(9); XH.look(pu=.8, slit=.42, glow=.8, lid=.12, gx=.5, gz=-.3, brow=.6); [w.legs.show(False) for w in WA.values()]
    put(N, dict(B0, x=-2.95, y=Y0 - .6, z=.05, ry=.14, w=1.12, es=1.08, pu=.95, by=.55, mc=.95, o=.85, mw=1.25, aL=.5, aR=2.65, sL=.45, sR=.25, tilt=-.06, lean=.04), 1.0)
    put(MO, dict(B0, x=-5.45, y=Y0 + 1.7, z=.05, ry=.22, w=.72, bt=-.7, by=-.2, mc=-.35, mw=.95, sL=.95, eL=1.75, aL=.45, sR=.95, eR=1.75, aR=.45, gx=.35, tilt=.05), 1.0)
    put(DA, dict(B0, x=5.95, y=Y0 + 1.9, z=.05, ry=-.20, w=1.2, es=1.1, pu=.7, by=.9, bt=.8, mc=-.5, o=.35, aR=2.5, sR=.25, aL=.6, lean=-.10, gx=-.55), 1.0); hold(DA, 'R', PL, rx=math.pi - .2)
    TM.pose(dict(x=3.55, y=Y0 - .2, z=0, ry=-.22, s=1.0, bend=.80, mid=.70, hy=6, hp=-52, ht=12, jaw=9, lid=.10, eye=1.12, gx=-.2, reachL=.4, reachR=.9, spread=.5, hs=1.35), 1.0)
    cam.data.clip_end = 3000; cam_set(cam, Vector((0, Y0 - 14.6, 4.45)), Vector((0, Y0, 4.50)), 30); light_((0, Y0, 3.4), (0, Y0 - 15, 6), 900, 1500, 420); RG.key.data.size = 8.0
    bpy.context.view_layer.update(); hd = TM.o['head'].matrix_world.translation; print('monster head at', [round(q, 1) for q in hd]); go()
else:
    R_.resolution_x = R_.resolution_y = 1080; SC.render.film_transparent = True; R_.image_settings.color_mode = 'RGBA'
    keep = set(N.root.children_recursive) | {N.root}
    for o in bpy.context.scene.objects:
        if o.type in ('MESH', 'CURVE') and o not in keep: o.hide_render = True
    put(N, dict(B0, x=0, y=0, z=0, ry=.22, w=1.15, es=1.12, pu=1.0, by=.6, mc=1.0, o=.95, mw=1.35, blush=.35, tilt=-.09, yaw=.02, aL=.25, aR=.25, gx=.05), 1.0)
    bpy.context.view_layer.update(); h = N.neck.matrix_world.translation; c = h + Vector((0, 0, .62)); p = c + Vector((.35, -7.0, .35)); cam_set(cam, p, c + Vector((0, 0, -.10)), 92); light_(tuple(c), tuple(p), 105, 520, 40, rc=(.75, .85, 1.0)); go()
