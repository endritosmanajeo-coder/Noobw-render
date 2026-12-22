# python3 probe.py FRAME u,v [u,v ...]   -> which object is seen at these picture positions (u from the left, v from the top, 0..1)
import sys; args = sys.argv[1:]; sys.argv = ['shots.py', 'none']; sys.dont_write_bytecode = True
exec(compile(open('/home/claude/p29/shots.py').read(), 'shots.py', 'exec'))
f = int(args[0]); SC.frame_set(f); LAST[0] = -1; apply(f); bpy.context.view_layer.update(); cam_ = SC.camera; dg = bpy.context.evaluated_depsgraph_get()
fr = cam_.data.view_frame(scene=SC); M = cam_.matrix_world; tr, br, bl, tl = fr
for a in args[1:]:
    u, v = map(float, a.split(',')); p = tl + (tr - tl) * u + (bl - tl) * v; o = M.translation; d = ((M @ p) - o).normalized(); hit = SC.ray_cast(dg, o + d * 0.02, d); print('PROBE', f, a, hit[4].name if hit[0] else 'nothing', 'dist %.2f' % ((hit[1] - o).length if hit[0] else -1), tuple(round(x, 2) for x in hit[1]), flush=True)
