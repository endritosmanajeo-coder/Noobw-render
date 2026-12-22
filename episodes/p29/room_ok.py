import sys, time; sys.path.insert(0, '/home/claude/bl')
from studio import *
reset_scene((100, 100), 1); t = time.time(); import bedroom; H = bedroom.build(); print('ROOM' + '_OK', len(D.objects), round(time.time() - t, 1), sorted(H))
