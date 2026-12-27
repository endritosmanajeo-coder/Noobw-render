from ink import *
S, cam = start(w=200, h=200, spp=1); v = S.view_layers[0]; print(v.name, v.use_pass_z, v.use_pass_diffuse_color, S.render.image_settings.file_format, S.render.engine)
mesh('q', [(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [(0, 1, 2, 3)]); look(cam, (0, -5, 0), (0, 0, 0)); sun('key', (0, -1, .2))
S.render.filepath = TMP; bpy.ops.render.render(write_still=True); import glob; print(glob.glob(TMP + '*'))
print(list(OpenEXR.File(TMP + '.exr', separate_channels=True).channels())); print([a.identifier for a in S.render.image_settings.bl_rna.properties['file_format'].enum_items_static][:20]); print([p for p in dir(S.render.image_settings) if 'layer' in p or 'media' in p or 'exr' in p])
r = bpy.data.images.get('Render Result'); print(r, r.type if r else None)
