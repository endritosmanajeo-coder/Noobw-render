# finds the bend of index and middle finger so that both tips lie on his two eyes
import sys, os; sys.path[:0] = ['/home/claude/bl', '/home/claude/p57']; import bpy, math, numpy as np, lidless as LL, flesh as FL, colossus as CO; from scipy.optimize import least_squares
m = bpy.data.materials.new('x'); H = LL.LongHand(-1, m, 1, 'fit', puff=-.010, nail=m); k = .062
for nm, half, tilt, x0, rest in (('touch', .118, 14, (6, 12, 7, -7), [(10, 16, 12), (16, 22, 16)]), ('near', .135, 14, (4, 8, 9, -7), [(8, 12, 10), (13, 16, 12)])):
    dn = (-math.sin(math.radians(tilt)), 0, -math.cos(math.radians(tilt)))
    def tips(q): return H.aim((0, 0, 0), k=k, down=dn, curl=[(q[0], q[0] * 1.4 + 3, q[0] + 3), (q[1], q[1] * 1.4 + 3, q[1] + 3), *rest], thumb=(8, 10, 8), spread=(q[2], q[3], q[3] - 5, q[3] - 11))
    def err(q): o = tips(q); a, b = o[1][1], o[2][1]; d = a - b; return np.r_[(d[0] - 2 * half) * 10, d[2] * 10, d[1] * 3, (np.array(q) - x0) * .01]
    r = least_squares(err, x0, diff_step=.03, max_nfev=30); o = tips(r.x); print(nm, r.x.round(2).tolist(), 'tips', [np.round(b, 3).tolist() for a, b in o])
