# probe.py: numbers without pictures: where are things in the frame (0..1 from the top left)
import sys; sys.argv = ['shots.py', 'none']; exec(open('/home/claude/p33/shots.py').read())
from bpy_extras.object_utils import world_to_camera_view as wc
def at(p): bpy.context.view_layer.update(); q = wc(bpy.context.scene, cam, Vector(p)); return (round(q.x, 2), round(1 - q.y, 2), round(q.z, 1))
def look_(name, t):
    f = dict((g.__name__, (g, d)) for (g, d) in [(g, None) for _, g in SHOTS])[name][0]; i = [g.__name__ for _, g in SHOTS].index(name); a = SHOTS[i][0]; b = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TOTAL_
    park(); f(a + t, t, b - a)
TOTAL_ = json.load(open(P + '/build/timeline.json')).get('total', 21.83)
if __name__ == '__main__':
    look_('s0', 0.0); print('tip', PIPE.tip, 'dir', PIPE.dir)
    for n_, e in (('L', XH.eyes[0]), ('R', XH.eyes[1])): print('eye', n_, e['p'].matrix_world.translation, at(e['p'].matrix_world.translation))
    for nm, q in (('eye top', J(-3, -13, 7.1)), ('eye bottom', J(-3, -13, 2.1)), ('gable top', J(0, -13.75, 14.0)), ('tip', PIPE.tip), ('santa top', PIPE.tip + Vector((0, 0, 6.3))), ('door top', J(0, -7, -1))): print(nm, tuple(round(c, 1) for c in q), at(q))
