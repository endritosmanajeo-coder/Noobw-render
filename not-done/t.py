import sys, time, json; sys.path.insert(0, '/home/claude/p46'); from nd import *
# t.py name W H aa key=value ..
n_, W, H, aa = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); k = {a.split('=')[0]: float(a.split('=')[1]) for a in sys.argv[5:]}
t = time.time(); o, n = raw(W, H, aa, **k); print(n_, 'time', round(time.time() - t, 2), 's edges', round(n / W / H, 3), 'max', float(np.nanmax(o[..., :3])), 'nan', int(np.isnan(o).sum())); cv2.imwrite(f'/home/claude/p46/f/{n_}.png', finish(o))
