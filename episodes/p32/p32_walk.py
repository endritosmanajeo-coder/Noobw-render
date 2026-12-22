exec(open('/home/claude/p32_test.py').read().split("for a in sys.argv[1:]")[0])
import walkers as WK; from walkers import *
def path(lane, y0): return lambda d: (lane, y0 + d, WK.yaw_to(0, 1))
WA = {}
for k in H['house']:
    leg, kind, c1, c2 = WK.KINDS[k % 8]; WA[k] = WK.Walker(H, k, WK.Legs(f'h{k}', H['m'], leg, kind, c1, c2))
DU = WK.Dust()
order = sorted(H['house'], key=lambda k: H['house'][k]['M'].translation.y)
def pose(T, face=1):
    ev = []
    for i, k in enumerate(order):
        w = WA[k]; lane = (-7.6, 7.6)[i % 2] ; y0 = 8 + 20 * (i // 2) + (6 if i % 2 else 0); pa = (lambda L, Y: (lambda d: (L, Y - d, WK.yaw_to(0, -1)) if face < 0 else (L, Y + d, WK.yaw_to(0, 1))))(lane, y0); d = 13 * T * 1.25 + 5.1 * i; w.walk(d, pa, .35, T); 
        if i < 6: ev += w.steps(pa, 13 * 1.25, 0, T + .1, 5.1 * i)[-2:]
    DU.set(ev, T); bpy.context.view_layer.update()
print('ready', round(time.time() - t0, 1), len(bpy.data.objects)); pose(1.0, -1)
shot('w1', (0.5, -30, 2.2), (0, 10, 13), 17, 'sunset'); pose(1.0, 1); shot('w2', (-30, -26, 40), (4, 70, 8), 20, 'gold')
