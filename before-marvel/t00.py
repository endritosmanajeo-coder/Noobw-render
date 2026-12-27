from ink import *
S, cam = start(w=200, h=200, spp=1); v = bpy.context.view_layer; print(v == S.view_layers[0])
mesh('q', [(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [(0, 1, 2, 3)]); look(cam, (0, -5, 0), (0, 0, 0)); sun('key', (0, -1, .2))
try: v.update_render_passes(); print('updated')
except Exception as e: print('E', e)
S.render.filepath = TMP; bpy.ops.render.render(write_still=True); f = OpenEXR.File(TMP + '.exr', separate_channels=True); print(len(f.parts), [list(p.channels) for p in f.parts][:12])
