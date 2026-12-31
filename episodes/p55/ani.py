import sys, cv2, glob, os, numpy as np
st = os.environ.get('ST', 'st'); W = int(os.environ.get('W', 300)); fs = sorted(glob.glob(f'/home/claude/p55/out/{st}/*.jpg')); sel = sys.argv[2:]
if sel: fs = [f for f in fs if any(os.path.basename(f).startswith(s + '_') for s in sel)]
N = int(os.environ.get('N', 6)); im = []
for f in fs: a = cv2.imread(f); a = cv2.resize(a, (W, int(W * 16 / 9)), interpolation=cv2.INTER_AREA); cv2.putText(a, os.path.basename(f)[:-4], (6, 20), 0, .5, (0, 255, 255), 1); im.append(a)
while len(im) % N and len(im) > N: im.append(np.zeros_like(im[0]))
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(im[i:i + N]) for i in range(0, len(im), N)] if len(im) > N else [np.hstack(im)]), [1, 88])
