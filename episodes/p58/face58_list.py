SC.render.resolution_x, SC.render.resolution_y = 620, 760
for n, (c, t, kw) in enumerate([((1.0, -17, -6.0), (0, 0, -4.6), dict(gape=1.0, say=.0)), ((-16, -7, -5.0), (0, 0, -4.6), dict(gape=1.0, say=.9)), ((1.0, -17, -6.0), (0, 0, -4.0), dict(gape=.0, say=.0))]):
    G.set(**kw); bpy.context.view_layer.update(); G.hold(kw['gape'] > .5); G.i.look((0, -22, -7)); cam_(c, t); cam.data.lens = 40; SC.render.filepath = f'/home/claude/p58/out/f{n}.png'; bpy.ops.render.render(write_still=True)
