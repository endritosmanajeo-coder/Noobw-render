import sys; sys.argv = ['shots.py', 'none', '0', '0', '720']
exec(open('/home/claude/p37/shots.py').read()); import between as BT; SC.cycles.samples = 2; out = []
for n, t_ in [(q.split(':')[0], float(q.split(':')[1])) for q in os.environ['S'].split(',')]:
    i = round((CUT[n] + t_) * 24); Q = []
    for j in (0, 1, 2): T = (i + j) / 24; _, A = pose_(T); rgb, dist = AI.grab(SC); C_ = AI.camera(cam, SC); Q.append((T, A, rgb, dist, C_, finish_(T, A, rgb, dist, C_)))
    t1 = time.time(); r, d = BT.mid(Q[0][2:4], Q[2][2:4]); t2 = time.time(); T, A = Q[1][:2]; pose_(T); fi = finish_(T, A, r, d, Q[1][4]); SC.cycles.seed = 77; pose_(T); rgb, dist = AI.grab(SC); SC.cycles.seed = 0; other = finish_(T, A, rgb, dist, Q[1][4]); P_ = lambda a, b: round(cv2.PSNR(a, b), 1)
    print('MID', n, 'made vs real', P_(fi, Q[1][5]), '| real vs real with other noise', P_(other, Q[1][5]), '| neighbour vs real', P_(Q[0][5], Q[1][5]), 'time', round(t2 - t1, 2), flush=True); e = cv2.absdiff(fi, Q[1][5]).max(2); y, x = np.unravel_index(cv2.blur(e, (90, 90)).argmax(), e.shape); y, x = int(np.clip(y - 210, 0, 860)), int(np.clip(x - 210, 0, 300)); out.append(np.hstack([q[y:y + 420, x:x + 420] for q in (Q[1][5], fi)]))
cv2.imwrite(P + '/build/mid_' + os.environ['S'][:2] + '.jpg', np.vstack(out), [cv2.IMWRITE_JPEG_QUALITY, 92])
