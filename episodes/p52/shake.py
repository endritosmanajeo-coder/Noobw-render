import cv2, numpy as np, sys, json
c = cv2.VideoCapture(sys.argv[1]); A = []; T = json.load(open('/home/claude/p52/build/timeline.json'))
while True:
    ok, im = c.read()
    if not ok: break
    A.append(cv2.cvtColor(cv2.resize(im, (540, 960), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32))
w = cv2.createHanningWindow((540, 960), cv2.CV_32F); sh = np.array([cv2.phaseCorrelate(a, b, w)[0] for a, b in zip(A, A[1:])]) * 2; print('pictures', len(A))
for k, a in T['cuts'].items(): i, j = round(a * 24), round((a + T['dur'][k]) * 24) - 1; q = np.abs(sh[i + 1:j]); print(k, 'mean', q.mean(0).round(1), 'max', q.max(0).round(1))
print('first second', [tuple(x) for x in sh[:26].round(0).astype(int)])
