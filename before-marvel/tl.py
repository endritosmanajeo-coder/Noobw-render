# the timeline: shot name -> (first frame, number of frames) at 24 pictures a second. Every shot is made 8 pictures longer for the change to the next one.
S = [('S01', 70), ('S02', 50), ('P02', 48), ('P03', 42), ('S04a', 36), ('P04', 34), ('S04b', 72), ('S05a', 42), ('P05', 18), ('S05b', 56), ('S06a', 54), ('P06', 64), ('S07', 126), ('S08a', 58), ('S08b', 78), ('S09', 58), ('P10', 128), ('P11', 70)]
T = {}; _a = 0
for _n, _k in S: T[_n] = (_a, _k); _a += _k
TOTAL = _a
