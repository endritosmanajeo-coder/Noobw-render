
import sys; sys.argv = ['shots.py', 'none']; exec(open('/home/claude/p53/shots.py').read()); import cv2
T = json.load(open(P + '/build/timeline.json')); out = []
_old = slink
for n, fr in (('s2', .8), ('s3', .5), ('s6', .6), ('s8', .4), ('s8b', .5), ('s8c', .7), ('s9', .6), ('s11', .7), ('s12', .5), ('s14', .8)):
    f = int((T['cuts'][n] + fr * T['dur'][n]) * 24); im = []
    for on in (True, False):
        LAST[0] = -1; globals()['slink'] = (lambda q, on=on: _old(on)); render_frames(apply, [f], P + f'/out/st/cp_{n}_{int(on)}'); im.append(cv2.imread(P + f'/out/st/cp_{n}_{int(on)}_{f:04d}.jpg'))
    d = np.abs(im[0].astype(int) - im[1]).mean(); print('CMP', n, f, 'difference', round(float(d), 1), 'bright', [round(float(q.mean()), 1) for q in im], flush=True); out.append(np.vstack(im))
cv2.imwrite(P + '/out/look.jpg', np.hstack(out), [1, 88])
