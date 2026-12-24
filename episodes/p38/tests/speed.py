import sys; sys.argv = ['shots.py', 'none']; exec(open('/home/claude/p38/shots.py').read())
SC.render.resolution_x, SC.render.resolution_y = 720, 1280; C = SC.cycles; print('persist', SC.render.use_persistent_data, 'adaptive', C.use_adaptive_sampling, 'tree', C.use_light_tree, 'bounces', C.max_bounces, C.diffuse_bounces, C.glossy_bounces, C.transmission_bounces, C.transparent_max_bounces, 'clamp', C.sample_clamp_indirect, 'den', C.use_denoising, C.denoiser, C.denoising_prefilter, C.denoising_input_passes, getattr(C, 'denoising_quality', '?'), 'fastgi', C.use_fast_gi)
def go(n, T=CUT['c1'] + 1.0):
    t = time.time(); m, A = pose_(T); rgb, dist = AI.grab(SC); dt = time.time() - t; im = finish_(T, A, rgb, dist, AI.camera(cam, SC)); cv2.imwrite(f'/home/claude/p38/t/v_{n}.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 94]); print(n, round(dt, 1), 's mean', im.mean().round(1), flush=True)
C.samples = 2; go('warm'); go('base'); C.denoising_prefilter = 'FAST'; C.transparent_max_bounces = 4
bg = SW.node_tree.nodes[SW['bg']]
C.max_bounces = 0; C.diffuse_bounces = 0; C.glossy_bounces = 0; go('b0'); bg.inputs[1].default_value = 1.32; go('b0sky'); bg.inputs[1].default_value = 1.0
C.max_bounces = 4; C.diffuse_bounces = 1; C.glossy_bounces = 1; C.use_fast_gi = True; C.fast_gi_method = 'REPLACE'; C.ao_bounces_render = 1; go('gi1'); C.ao_bounces_render = 0
try: go('gi0')
except Exception as e: print(e)
C.use_fast_gi = False; go('a1base', 1.0); C.max_bounces = 0; C.diffuse_bounces = 0; C.glossy_bounces = 0; bg.inputs[1].default_value = 1.32; go('a1b0sky', 1.0)
