# pics.py: single full-size pictures. python3 pics.py outname shot:t shot:t ...   -> build/OUT_shot_t.jpg
import sys; _a = sys.argv[1:]; sys.argv = ['shots.py', 'none', '0', '0', '720']
exec(open('/home/claude/p37/shots.py').read())
for q in _a[1:]: n, t_ = q.split(':'); frame(round((CUT[n] + float(t_)) * 24) / 24, f'{P}/build/{_a[0]}_{n}_{t_}.jpg')
