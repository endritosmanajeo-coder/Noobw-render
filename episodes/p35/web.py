# a cobweb between Noob and the giant, somebody lives in it (from p34)
_wc = D.curves.new('cobweb', 'CURVE'); _wc.dimensions = '3D'; _wc.bevel_depth = .012; _wc.bevel_resolution = 0; WEBO = D.objects.new('cobweb', _wc); bpy.context.scene.collection.objects.link(WEBO); _wc.materials.append(mat('#f6f6ff', .6)); NW = 9
for _ in range(2 + 8 + 4): _q = _wc.splines.new('POLY'); _q.points.add(NW * 8 if _ >= 10 else NW - 1)
SPI = empty('spider', (0, -900, 0)); _bk = mat('#1a1820', .35, .4); obj('sp_b', sphere_mesh(.10, 20).copy(), (0, 0, 0), (0, 0, 0), SPI, _bk); [obj('sp_e', sphere_mesh(.036, 14).copy(), (sx * .042, -.078, .035), (0, 0, 0), SPI, mat('#ffffff', .3)) for sx in (-1, 1)]; [obj('sp_p', sphere_mesh(.017, 10).copy(), (sx * .040, -.108, .032), (0, 0, 0), SPI, _bk) for sx in (-1, 1)]
[TF.tube('sp_l', [(sx * .06, 0, .02), (sx * (.15 + .02 * i), -.03 + .05 * (i - 1), .09 - .03 * i), (sx * (.19 + .02 * i), -.03 + .07 * (i - 1), -.06 - .02 * i)], .011, _bk, SPI, ink=0) for sx in (-1, 1) for i in range(3)]
def WEB(k, T):
    on = k > .02; WEBO.hide_render = not on; [setattr(c_, 'hide_render', not on) for c_ in SPI.children_recursive]
    if not on: SPI.location = (0, -900, 0); return
    bpy.context.view_layer.update(); A_ = N.neck.matrix_world; a1, a0 = A_ @ Vector((.98, -.05, 1.18)), A_ @ Vector((.94, -.10, .28)); b1, b0 = Vector((2.55, -.55, 4.30)), Vector((2.10, -.75, 2.95)); sg = .03 * math.sin(T * 5)
    top = [a1.lerp(b1, i / (NW - 1)) - Vector((0, 0, (.16 + sg) * math.sin(math.pi * i / (NW - 1)))) for i in range(NW)]; bot = [a0.lerp(b0, i / (NW - 1)) + Vector((0, 0, (.14 - sg) * math.sin(math.pi * i / (NW - 1)))) for i in range(NW)]
    am, bm = a0.lerp(a1, .5), b0.lerp(b1, .5); C_ = am.lerp(bm, .48) - Vector((0, .02, .06)); ends = [a1, top[NW // 2], b1, bm, b0, bot[NW // 2], a0, am]; L_ = [top, bot] + [[C_.lerp(e_, i / (NW - 1)) for i in range(NW)] for e_ in ends]
    for q in (.24, .44, .64, .84):
        R_ = []; K_ = [C_.lerp(e_, q) for e_ in ends]
        for i in range(8):
            for j in range(NW): u_ = j / NW; m_ = K_[i].lerp(K_[(i + 1) % 8], u_); R_.append(m_.lerp(C_, .16 * math.sin(math.pi * u_)))
        L_.append(R_ + [R_[0]])
    for sp, pts in zip(_wc.splines, L_): sp.points.foreach_set('co', [c_ for p_ in pts for c_ in (*p_, 1.0)])
    _wc.bevel_depth = .013 * k; _wc.update_tag(); y_ = .10 + .10 * math.sin(T * 2.3); SPI.location = C_ + Vector((.02, -.10, -y_)); SPI.rotation_euler = (0, .12 * math.sin(T * 3.1), 0); SPI.scale = (k,) * 3
