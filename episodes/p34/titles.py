# titles.py (p34): scoreboard on top like in our best video, every spoken word at the bottom
_s = open('/home/claude/p32/titles.py').read(); exec(compile(_s[:_s.index('# ---- the rule.')].replace("P = '/home/claude/p32'", "P = '/home/claude/p34'"), 'head', 'exec'))
VI, DB, G, TG = '&H00FF9FC8', '&H00F5C878', '&H00B9B9B9', '&H00C8E6C8'; no = L['02'] + .05; tm = C['s2'] + .20; bf = C['s5'] + .02
ev(0, END, 540, 190, "THE MONSTER'S MOM", 96, VI); ev(0, no, 318, 312, 'DAD: ?', 100, Y); ev(no, tm, 318, 312, 'DAD: NOPE', 92, Y, POP); ev(0, tm, 772, 312, 'MOM: ?', 84, G)
ev(tm, bf, 300, 312, 'DAD: NOPE', 76, G); ev(tm, bf, 780, 312, 'MOM: ???', 100, PK, POP); ev(bf, END, 540, 312, 'BEST FRIENDS NOW', 84, PK, POP)
cap('01', [(0, 'WHERE...'), (1, 'IS MY'), (3, 'SON?!')], 138, VI, .06, till=C['s1']); cap('02', [(0, 'WRONG HOUSE.')], 104, DB, .35, till=C['s2']); cap('03', [(0, 'IT IS...'), (2, 'THREE...'), (3, 'A. M.')], 140, PK, .02, till=C['s3'])
cap('04', [(0, 'IS THAT...'), (2, 'AVOCADO?')], 122, VI, .04, till=L['05'] - .02); cap('05', [(0, 'WITH HONEY.')], 116, PK, .08, till=C['s5']); cap('06', [(0, 'AAAAAAH!')], 180, Y, .1, till=C['s6'])
cap('07', [(0, 'LOOK!'), (1, 'MY LITTLE'), (3, 'BABY!')], 130, VI, .3, till=C['s6c']); cap('08', [(0, 'MOOOM!')], 200, TG, .1, till=C['s7']); ev(C['s7'] + .02, C['s7b'], 540, 1430, 'HAHAHA!', 120, W, POP, 2); cap('09', [(0, 'MOOOM!')], 200, W, .1, till=C['s8'])
a = C['s8']; b = L['10'] + .75
for x, y, t in ((a + .02, a + 1.10, '3 HOURS LATER'), (a + 1.10, L['11'] - .05, '7 HOURS LATER')): ev(x, y, 540, 440, t, 92, W, POP, 2)
cap('10', [(0, 'MOM...'), (1, 'CAN WE'), (3, 'GO TO BED?')], 108, W, .02, till=L['11'] - .02); cap('11', [(0, 'FIVE'), (1, 'MINUTES!')], 160, PK, .1, till=C['s9'])
ev(C['s9'] + .66, L['12'] - .08, 540, 1430, 'FREEEE!', 170, Y, POP, 2); cap('12', [(0, 'OH!'), (1, 'DID I'), (3, 'TELL YOU'), (5, 'ABOUT-')], 134, VI, .02, till=L['13'] - .01); ev(L['13'], END, 540, 1430, 'NOOOO!', 200, W, POP, 3)
open(P + '/build/captions.ass', 'w').write('\n'.join(out) + '\n'); print(len(out) - H0, 'text events')
