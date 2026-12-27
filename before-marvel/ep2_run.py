# python3 ep2_run.py test E02 1,20,40 [width]     python3 ep2_run.py go E02,E04
import sys, time, resource; import ep2_pages as E; import ink
from cut2 import CUT as PLAN
N = {n: k + 6 for n, k in PLAN}; t0 = time.time()
for n in sys.argv[2].split(','):
    fn = getattr(E, n)
    if sys.argv[1] == 'test': ids = [int(v) for v in sys.argv[3].split(',')]; E.run(n, N[n], fn, on=1, only=ids); ink.sheet(n + '_t', ids, f'/home/claude/p44/t/p2_{n}.jpg', w=int(sys.argv[4]) if len(sys.argv) > 4 else 300)
    else: E.run(n, N[n], fn, on=1)
print(round(time.time() - t0, 1), 's', int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024), 'MB')
