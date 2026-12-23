# titles.py (p35): what he waits for stands on top, a stamp says how long, every spoken word at the bottom
_s = open('/home/claude/p32/titles.py').read(); exec(compile(_s[:_s.index('# ---- the rule.')].replace("P = '/home/claude/p32'", "P = '/home/claude/p35'"), 'head', 'exec'))
GI, G = '&H007C8CFF', '&H00B9B9B9'; S_ = lambda k: C[k]
ev(0, C['s4'] + .02, 540, 170, 'WAITING FOR THE SCENE', 78, W); ev(0, C['s4'] + .02, 540, 268, 'AFTER THE CREDITS', 104, Y)
ev(C['s3'] + .02, C['s4'], 540, 1500, '3 HOURS LATER', 120, W, POP, 2); ev(C['s4'] + .02, C['s5'], 540, 330, '3 DAYS LATER', 124, W, POP, 2); ev(C['s5'] + .02, C['s6'], 540, 330, '1 YEAR LATER', 140, Y, POP, 2)
cap('01', [(0, 'HEY, KID...'), (2, 'THE MOVIE'), (4, 'IS OVER.')], 118, GI, .10, till=C['s1']); cap('02', [(0, 'SHHH!'), (1, 'AFTER'), (2, 'THE CREDITS!')], 124, W, .03, till=C['s2'])
cap('03', [(0, 'WHO...'), (1, 'IS GARY?')], 128, GI, .02, till=L['04'] - .02); cap('04', [(0, 'NOBODY KNOWS.')], 112, W, .05, till=C['s4'])
cap('05', [(0, 'IS IT...'), (2, 'NOW?')], 130, GI, .02, till=L['06'] - .02); cap('06', [(0, 'ALMOST.')], 130, W, .2, till=C['s6']); ev(C['s6'] + .50, C['s7'], 540, 1430, '...', 170, W)
cap('07', [(0, 'NOOB...'), (1, "IT'S..."), (2, 'BEDTIME.')], 158, PK, .03, till=C['s9']); cap('10', [(0, 'AAAAAAAH!')], 190, Y, .1, till=C['s10'])
cap('08', [(0, 'EVERY.'), (1, 'SINGLE.'), (2, 'TIME.')], 150, GI, .02, till=C['s12']); cap('09', [(0, 'WAIT!'), (1, "THERE'S A"), (3, 'SECOND ONE!')], 132, W, .25)
open(P + '/build/captions.ass', 'w').write('\n'.join(out) + '\n'); print(len(out) - H0, 'text events')
