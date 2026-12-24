import sys; sys.argv = ['shots.py', 'none', '0', '0', '300']
exec(open('/home/claude/p37/shots.py').read())
_d = N.fc.draw; LOGD = []
def spy(p, T=0.0): LOGD.append((round(T, 2), {k: (round(float(p[k]), 2) if isinstance(p.get(k), (int, float)) else p.get(k)) for k in ('w', 'es', 'lu', 'll', 'lt', 'by', 'bt', 'sz', 'gx', 'gy', 'pu')})); return _d(p, T)
N.fc.draw = spy; q = []
for t_ in (.7, 1.3, 1.9): T = CUT['a2'] + t_; LOGD.clear(); q.append(frame(T)); print('FACE', t_, LOGD[-1])
i = src_ = None
cv2.imwrite(P + '/build/f13.jpg', np.hstack(q))
