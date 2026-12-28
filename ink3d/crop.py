import sys, film; from film import *
import f1, f2, f2x, f3, f4, f5; from film import SH as SH_
B_ = build(); w = Film(1); O = []
for a in sys.argv[2:]:
    i, u, x, y = a.split(':'); i, x, y = int(i), int(x), int(y); N = B_[i][1]; P_ = {}; play(w, i, B_, lambda n, o: P_.__setitem__(n, o.copy()), only=[min(N - 1, int(float(u) * N))], pre=6); o = list(P_.values())[0][:, :, ::-1]; O.append(o[y:y + 540, x:x + 960])
O += [np.zeros_like(O[0])] * (len(O) % 2); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(O[j:j + 2]) for j in range(0, len(O), 2)]), [1, 88])
