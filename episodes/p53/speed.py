import sys, os, time; sys.argv = ['shots.py', 'none']; exec(open('/home/claude/p53/shots.py').read())
def go(f, tag):
    LAST[0] = -1; t1 = time.time(); render_frames(apply, [f], f'/home/claude/p53/out/st/sp_{tag}'); return round(time.time() - t1, 1)
C = SC.cycles; print('now', C.max_bounces, C.diffuse_bounces, C.glossy_bounces, C.transparent_max_bounces, C.samples, C.use_adaptive_sampling, C.adaptive_threshold, C.denoising_prefilter, C.denoising_quality if hasattr(C, 'denoising_quality') else '', C.use_light_tree)
go(80, 'w'); print('base s1', go(80, 'a')); L6 = [o for g in (GLK, GLG) for o, *_ in g.L]; [setattr(o, 'hide_render', True) for o in L6]; print('s1 giant lights hidden', go(80, 'b')); [setattr(o, 'hide_render', False) for o in L6]
import bpy
bl = [(o, o.light_linking.blocker_collection) for o in L6]; [setattr(o.light_linking, 'blocker_collection', None) for o in L6]; print('s0 no shadow linking', go(20, 'c')); [setattr(o, 'hide_render', True) for o, *_ in GLG.L]; print('s0 + other giant lights hidden', go(20, 'd')); C.use_light_tree = False; print('s0 + no tree', go(20, 'e')); [setattr(o, 'hide_render', False) for o in L6]; print('s11 no tree, no shadow linking', go(620, 'c'))
