
tk = lambda k, T, mx=.8, mw=1.0: talk(k, T, mx, mw)
fin_materials(); print('built', round(time.time() - t0, 1), 'objects', len(D.objects), flush=True)
_t = _s[_s.index("SHOTS = [(CUT[f.__name__], f) for f in ("):].replace("(s0, s1, s2, s3, s4, s5, s6, s7a, s7b, s7c, s8, s9, s10)", "tuple(globals().get(n_) or stub(n_) for n_ in CUT)")
def stub(n):
    def f(T, t, d): pass
    f.__name__ = n; return f
def events():
    R_ = {}; nm = [f.__name__ for _, f in SHOTS]; want = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else [i for i, n in enumerate(nm) if n in globals()]
    from bpy_extras.object_utils import world_to_camera_view as WCV
    for i in want:
        LAST[0] = -1
        for f in range(FB_[i], FB_[i + 1]):
            TRK.clear(); apply(f); bpy.context.view_layer.update(); R_[f] = dict(m=[round(x, 5) for r in cam.matrix_world for x in r], lens=round(cam.data.lens, 3), foc=round(EV['foc'], 3), ap=round(EV['ap'], 2), trk={k: [round(c, 4) for c in WCV(SC, cam, Vector(p))] for k, p in TRK.items()})
    json.dump(R_, open(f'{P}/build/ev_{SET}.json', 'w')); print('EVENTS', len(R_), flush=True)
exec(compile(_t.replace("MODE != 'none'", "MODE not in ('none', 'events')").replace("if __name__ == '__main__' and MODE not in", "depth_out()\nif __name__ == '__main__' and MODE not in"), 'runner', 'exec'))
if MODE == 'events': events()
