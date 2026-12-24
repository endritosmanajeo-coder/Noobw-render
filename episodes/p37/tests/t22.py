import sys; sys.argv = ['shots.py', 'none', '0', '0', '432']
exec(open('/home/claude/p37/shots.py').read()); import between as BT; SC.cycles.samples = 2; out = []
for q in os.environ['S'].split(','):
    n, t_ = q.split(':'); i = round((CUT[n] + float(t_)) * 24); Q = []
    for j in (0, 1, 2): T = (i + j) / 24; _, A = pose_(T); rgb, dist = AI.grab(SC); C_ = AI.camera(cam, SC); Q.append((T, A, rgb, dist, C_, finish_(T, A, rgb, dist, C_)))
    r, d = BT.mid(Q[0][2:4], Q[2][2:4]); T, A = Q[1][:2]; pose_(T); fi = finish_(T, A, r, d, Q[1][4]); e = cv2.blur(cv2.absdiff(fi, Q[1][5]).max(2).astype(np.float32), (24, 24)); print('CAL', q, 'score', round(BT.mid.score, 4), 'move', round(BT.mid.move, 1), '| worst place against the real one', round(float(e.max()), 1), 'PSNR', round(cv2.PSNR(fi, Q[1][5]), 1), flush=True); y, x = np.unravel_index(e.argmax(), e.shape); y, x = int(np.clip(y - 110, 0, 768 - 220)), int(np.clip(x - 110, 0, 432 - 220)); out.append(np.hstack([q_[y:y + 220, x:x + 220] for q_ in (Q[1][5], fi)]))
while len(out) % 4: out.append(np.zeros_like(out[0]))
cv2.imwrite(P + '/build/cal.jpg', np.vstack([np.hstack(out[k:k + 4]) for k in range(0, len(out), 4)]), [cv2.IMWRITE_JPEG_QUALITY, 92])
