os.environ.get('CHEAP') and cheap(); fin_materials(); print('built', round(time.time() - t0, 1), 'objects', len(D.objects), flush=True)
_t = _s[_s.index("SHOTS = [(CUT[f.__name__], f) for f in ("):].replace("(s0, s1, s2, s3, s4, s5, s6, s7a, s7b, s7c, s8, s9, s10)", "tuple(globals().get(n_) or stub(n_) for n_ in CUT)")
def stub(n):
    def f(T, t, d): pass
    f.__name__ = n; return f
def _fo(): return next(n for n in SC.compositing_node_group.nodes if n.type == 'OUTPUT_FILE')
def panels(f, base, zname=True):
    """one picture made of two or three small ones"""
    i = max(j for j in range(len(SHOTS)) if FB_[j] <= f); nm = SHOTS[i][1].__name__
    for p, w, h in PAN[nm]:
        fn = f'{base}_{f:04d}_{p}.jpg'
        if os.path.exists(fn) and os.path.getsize(fn) > 0: continue
        PN[0] = p; SC.render.resolution_x, SC.render.resolution_y = w, h; _fo().file_name = f'z{p}_'; studio.APPLY[0] = lambda q: None; SC.frame_set(f); LAST[0] = -1; apply(f); SC.render.filepath = fn; bpy.ops.render.render(write_still=True)
    PN[0] = None; SC.render.resolution_x, SC.render.resolution_y = W_, H_; _fo().file_name = 'z_'
def events():
    R_ = {}; nm = [f.__name__ for _, f in SHOTS]; want = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(len(nm))
    from bpy_extras.object_utils import world_to_camera_view as WCV
    for i in want:
        for p in ([q[0] for q in PAN[nm[i]]] if nm[i] in PAN else [None]):
            LAST[0] = -1; PN[0] = p
            for f in range(FB_[i], FB_[i + 1]): TRK.clear(); apply(f); bpy.context.view_layer.update(); R_[f'{f}{p or ""}'] = dict(m=[round(x, 5) for r in cam.matrix_world for x in r], lens=round(cam.data.lens, 3), foc=round(EV['foc'], 3), ap=round(EV['ap'], 2), trk={k: [round(c, 4) for c in WCV(SC, cam, Vector(q))] for k, q in TRK.items()})
        PN[0] = None
    json.dump(R_, open(f'{P}/build/ev_{SET}.json', 'w')); print('EVENTS', len(R_), flush=True)
def film():
    """every missing picture, shot by shot; ORDER=11,12,0,... first the ones that matter"""
    os.makedirs(P + '/out/fr', exist_ok=True); [os.remove(f'{P}/out/fr/{q}') for q in os.listdir(P + '/out/fr') if q.endswith('.jpg') and os.path.getsize(f'{P}/out/fr/{q}') == 0]; order = [int(q) for q in os.environ.get('ORDER', ','.join(map(str, range(len(SHOTS))))).split(',')]
    for i in order:
        nm = SHOTS[i][1].__name__; t1 = time.time()
        if nm in PAN: [panels(f, f'{P}/out/fr/g') for f in range(FB_[i], FB_[i + 1])]
        else: LAST[0] = -1; SC.frame_start, SC.frame_end = FB_[i], min(FB_[i + 1] - 1, int(os.environ.get('MAXF', 99999))); studio.APPLY[0] = apply; SC.render.use_overwrite = False; SC.render.use_placeholder = True; SC.render.filepath = f'{P}/out/fr/g_'; bpy.ops.render.render(animation=True)
        print('SHOT', nm, FB_[i + 1] - FB_[i], round(time.time() - t1), 's', flush=True)
    open(P + '/out/' + os.environ.get('DONEF', 'done_ok'), 'w').write('ok')
def stills():
    os.makedirs(P + '/out/st', exist_ok=True)
    for i in [int(x) for x in sys.argv[2].split(',')]:
        nm = SHOTS[i][1].__name__
        for fr in [float(x) for x in os.environ.get('FR', '0.1,0.5,0.9').split(',')]:
            f = min(FB_[i + 1] - 1, int(FB_[i] + fr * (FB_[i + 1] - FB_[i]))); t1 = time.time(); [os.remove(q) for q in __import__('glob').glob(f'{P}/out/st/{nm}_{f:04d}*.jpg')]
            if nm in PAN:
                panels(f, f'{P}/out/st/{nm}'); import cv2; I = [cv2.imread(f'{P}/out/st/{nm}_{f:04d}_{p}.jpg') for p, w, h in PAN[nm]]; im = np.vstack([np.hstack(I[:2]), I[2]]) if len(I) == 3 else np.vstack(I); cv2.imwrite(f'{P}/out/st/{nm}_{f:04d}.jpg', im); [os.remove(f'{P}/out/st/{nm}_{f:04d}_{p}.jpg') for p, w, h in PAN[nm]]
            else: LAST[0] = -1; render_frames(apply, [f], f'{P}/out/st/{nm}')
            print('SEC', nm, f, round(time.time() - t1, 1), flush=True)
exec(compile(_t.replace("MODE != 'none'", "MODE == 'list'"), 'runner', 'exec')); depth_out()
if __name__ == '__main__': dict(events=events, film=film, stills=stills).get(MODE, lambda: None)(); print('DONE', flush=True)
