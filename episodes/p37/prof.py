import sys, time; sys.argv = ['shots.py', 'prof', '0', '0', '720']
src = open('/home/claude/p37/shots.py').read(); exec(src)
print('persistent', SC.render.use_persistent_data, 'spp', SC.cycles.samples, 'denoise', SC.cycles.use_denoising, SC.cycles.denoiser, 'thr', SC.render.threads_mode, SC.render.threads, 'curves', SC.render.hair_type if hasattr(SC.render, 'hair_type') else '', 'bounces', SC.cycles.max_bounces, SC.cycles.diffuse_bounces, SC.cycles.glossy_bounces, 'adaptive', SC.cycles.use_adaptive_sampling, 'fast gi', SC.cycles.use_fast_gi, 'bvh', SC.cycles.debug_bvh_type, SC.cycles.debug_use_spatial_splits, flush=True)
print('MB verts', len(MB.o.data.vertices) if hasattr(MB, 'o') and hasattr(MB.o.data, 'vertices') else type(MB), flush=True)

def go(n, dt, tag, i):
    T = CUT[n] + dt + i / 24; A = globals()[n](T, T - CUT[n], DUR[n]); bpy.context.view_layer.update(); t2 = time.time(); r_ = AI.grab(SC); print('PROF', n, tag, round(time.time() - t2, 2), flush=True)
for n, dt in (('e3', .8), ('k1', 1.0)):
    go(n, dt, 'warm', 0); go(n, dt, 'normal', 1); SC.cycles.samples = 1; go(n, dt, 'spp1', 2); SC.cycles.samples = 3; SC.cycles.use_denoising = False; go(n, dt, 'no denoise', 3); SC.render.resolution_percentage = 5; go(n, dt, 'tiny no denoise', 4); SC.cycles.use_denoising = True; SC.render.resolution_percentage = 100; vl = bpy.context.view_layer
    print('passes', [k for k in dir(vl) if k.startswith('use_pass') and getattr(vl, k)], [k for k in dir(vl.cycles) if k.startswith(('use_pass', 'denoising')) and getattr(vl.cycles, k)], SC.cycles.denoising_prefilter, SC.cycles.denoising_quality, SC.cycles.denoising_input_passes)
    SC.cycles.denoising_quality = 'BALANCED'; go(n, dt, 'balanced', 5); SC.cycles.denoising_quality = 'FAST'; go(n, dt, 'fast', 6); SC.cycles.denoising_prefilter = 'NONE'; go(n, dt, 'fast, no prefilter', 7); SC.cycles.denoising_input_passes = 'RGB_ALBEDO'; go(n, dt, 'only albedo', 8); SC.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
