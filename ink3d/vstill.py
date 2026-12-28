import sys; A = sys.argv[1:]; sys.argv = ['x']; from vert import *                              # vstill.py out.jpg scene:picture ... - full quality, side by side
w = Film.__new__(Film); w.V = VView(VW, VH, ss=2); w.V.space = space_tex(); w.c = {}; w.cl = None; O = []
for q in A[1:]: j, k = [int(x) for x in q.split(':')]; play_v(w, j, lambda n, o: O.append(o[:, :, ::-1].copy()), only=[CUT[j][1] + k])
cv2.imwrite(A[0], np.hstack([cv2.resize(o, (720, 1280), interpolation=cv2.INTER_AREA) for o in O]), [1, 92])
