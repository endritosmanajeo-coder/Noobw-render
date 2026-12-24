import sys; sys.argv = ['shots.py', 'none', '0', '0', '720']
exec(open('/home/claude/p37/shots.py').read())
out = []
for n, t_ in (('g3', 1.0), ('k1', 1.4), ('g5', 1.2)):
    T = round((CUT[n] + t_) * 24) / 24; R = {}
    for s in (12, 3, 2, 1):
        SC.cycles.samples = s; t1 = time.time(); R[s] = frame(T); print('SPP', n, s, round(time.time() - t1, 1), 'PSNR to 12:', round(cv2.PSNR(R[s], R[12]), 2), flush=True)
    y, x = (560, 300) if n != 'k1' else (500, 200); out.append(np.hstack([R[s][y:y + 420, x:x + 420] for s in (12, 3, 2, 1)]))
cv2.imwrite(P + '/build/spp.jpg', np.vstack(out), [cv2.IMWRITE_JPEG_QUALITY, 92])
