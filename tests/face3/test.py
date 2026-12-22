# face3/test.py OUTDIR old|new [names] : the same expressions with the drawn and with the solid face, in the living room with the character light
import sys, os; OUTD, KIND = sys.argv[1], sys.argv[2]; ONLY = sys.argv[3].split(',') if len(sys.argv) > 3 else None; W0, H0 = (int(q) for q in os.environ.get('SIZE', '480x600').split('x')); sys.argv = ['shots.py', 'none']; os.environ['SPP'] = os.environ.get('SPP', '4')
S = open('/home/claude/p34/shots.py').read(); exec(S)
os.makedirs(OUTD, exist_ok=True)
if KIND == 'new': import face3d as F3; [F3.upgrade(k) for k in (N, MO, DA)]
E = {
 'calm':  (N, dict(w=0, mc=.7, by=.1)),
 'scared': (N, dict(w=1.05, es=1.1, pu=.8, by=.6, bt=.9, mc=-.6, o=.35, mw=.9, gx=.35, sweat=1)),
 'scream': (N, dict(w=1.0, es=1.12, pu=.7, by=.8, bt=.8, mc=-.2, o=1.25, mw=1.35)),
 'pop': (N, dict(w=1.1, es=1.1, pu=.75, by=1.0, bt=.6, mc=-.2, o=1.1, mw=1.1, pp=1.0)),
 'laugh': (N, dict(w=.35, es=1.05, by=.5, mc=1.0, o=1.0, mw=1.35, ll=.25)),
 'annoyed': (N, dict(w=.75, lu=.42, ll=.12, lt=-.3, by=-.2, bt=-.6, mc=-.6, gx=.6)),
 'sleepy': (N, dict(w=.7, lu=.62, ll=.10, lt=.5, by=.1, bt=.6, mc=-.2, bags=.8, gy=.5)),
 'mom':   (MO, dict(w=.70, es=1.0, bt=-1.0, by=-.35, mc=-.8, mw=.95, lt=-.5, lu=.12, gx=-.2, o=.45)),
 'dad':   (DA, dict(w=1.0, bt=.8, by=.6, mc=-.4, o=.30, mw=.9, gx=-.5)),
}
SC.render.resolution_x, SC.render.resolution_y = W0, H0; SC.render.resolution_percentage = 100
for n, (ch, v) in E.items():
    if ONLY and n not in ONLY: continue
    park(); q = dict(B0, x=0, y=-3.0, z=.02, ry=yaw_to(.22, -1), aL=.3, aR=.3); q.update(v); T = 3.21; kid(ch, T, q); bpy.context.view_layer.update(); h = ch.neck.matrix_world @ Vector((0, 0, .62)); SZ = ch.s; p = tuple(h + Vector((.9, -4.4, .15)) * (SZ / .8)); shoot(p, tuple(h + Vector((0, 0, -.02))), float(os.environ.get('LENS', 78)), T=T); RG.set(tuple(h), p, key=340, rim=1000, fill=170, side=1)
    SC.render.filepath = f'{OUTD}/{KIND}_{n}.jpg'; SC.render.image_settings.file_format = 'JPEG'; SC.render.image_settings.quality = 93; t1 = time.time(); bpy.ops.render.render(write_still=True); print('PIC', KIND, n, round(time.time() - t1, 1), 's', flush=True)
os._exit(0)
