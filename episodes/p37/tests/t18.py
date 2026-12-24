import sys; sys.argv = ['shots.py', 'none', '0', '0', '240']
exec(open('/home/claude/p37/shots.py').read())
T = EV['nose'] + .25; h3(T, T - CUT['h3'], DUR['h3']); bpy.context.view_layer.update()
nz = EV['nose']; x, y, z = 1.05, 9.35, 3.45; pts = []
for o in HN.all:
    if o.type != 'MESH': continue
    v = np.array([o.matrix_world @ q.co for q in o.data.vertices]); d = np.linalg.norm(v - np.array((x, y, z)), axis=1); m = d < 9; 
    if m.any(): q = v[m]; print('OBJ', o.name, len(q), 'low point', q[q[:, 2].argmin()].round(2), 'nearest to boy y', q[q[:, 1].argmin()].round(2))
kids = [o for o in KOB['N'] if o.type == 'MESH' and not o.hide_render]; v = np.concatenate([np.array([o.matrix_world @ q.co for q in o.data.vertices]) for o in kids if len(o.data.vertices)]); print('BOY', v.min(0).round(2), v.max(0).round(2))
