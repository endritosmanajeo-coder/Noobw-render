import sys, film; from film import *
import f1, f2, f2x, f3, f4, f5; from film import SH as SH_; import __main__
B_ = build(); w = Film(2); O = []
for a in sys.argv[2:]:
    i, u = a.split(':'); i = int(i); N = B_[i][1]; P_ = {}; play(w, i, B_, lambda n, o: P_.__setitem__(n, o.copy()), only=[min(N - 1, int(float(u) * N))]); o = list(P_.values())[0][:, :, ::-1]; cv2.imwrite(f'still_{i}.jpg', o, [1, 93]); O.append(cv2.resize(o, (960, 540), interpolation=cv2.INTER_AREA)); print(i, flush=True)
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(O[j:j + 3]) for j in range(0, len(O), 3)]), [1, 91])
