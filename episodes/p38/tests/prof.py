import sys; sys.argv = ['shots.py', 'none']; exec(open('/home/claude/p38/shots.py').read())
C = SC.cycles; print('objects', len(bpy.data.objects), 'visible', sum(not o.hide_render for o in bpy.data.objects), 'lights', [(l.name, l.type, l.hide_render) for l in bpy.data.objects if l.type == 'LIGHT'][:12], 'tree', C.use_light_tree, 'persist', SC.render.use_persistent_data)
def go(n, T, w=720):
    SC.render.resolution_x, SC.render.resolution_y = w, w * 16 // 9; t = time.time(); m, A = pose_(T); t1 = time.time(); rgb, dist = AI.grab(SC); t2 = time.time(); im = finish_(T, A, rgb, dist, AI.camera(cam, SC)); t3 = time.time(); print(f'{n}: pose {t1 - t:.1f} render {t2 - t1:.1f} finish {t3 - t2:.1f}', flush=True)
e = CUT['e2'] + 1.0; go('warm', e); go('e2 base', e + .04); L = [o for o in bpy.data.objects if o.type == 'LIGHT']
def sv(n): SC.render.resolution_x, SC.render.resolution_y = 720, 1280; m, A = pose_(e + .04); rgb, dist = AI.grab(SC); im = finish_(e + .04, A, rgb, dist, AI.camera(cam, SC)); cv2.imwrite('/home/claude/p38/t/pr_' + n + '.png', im); return im.astype(float)
a = sv('base'); print('mis', [(o.name, o.data.cycles.use_multiple_importance_sampling) for o in L][:5])
for o in L: o.data.cycles.use_multiple_importance_sampling = False
go('e2 no mis', e + .08); b = sv('nomis'); print('e2 diff no mis', abs(a - b).mean(), abs(a - b).max(), a.mean(), b.mean())
for o in L: o.data.cycles.use_multiple_importance_sampling = True
for o in L:
    if o.name == 'dt_sunU': o.light_linking.blocker_collection = None
go('e2 only sunD blocker', e + .12)
