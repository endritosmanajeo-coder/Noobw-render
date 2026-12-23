# titles.py (p36): the title over the chase, one joke on every place, every spoken word at the bottom
_s = open('/home/claude/p32/titles.py').read(); exec(compile(_s[:_s.index('# ---- the rule.')].replace("P = '/home/claude/p32'", "P = '/home/claude/p36'"), 'head', 'exec'))
GI = '&H00A8E36B'                                                              # Socko speaks in his own green
ev(0, C['s2'] - .02, 540, 176, 'WHEN MOM TAKES OFF', 88, W); ev(0, C['s2'] - .02, 540, 282, 'HER SLIPPER', 124, PK)
cap('01', [(0, 'AAAAAAAH!')], 170, Y, .1, till=C['s1']); cap('02', [(0, 'WHAT DID'), (2, 'YOU DO?!')], 140, W, .02, till=L['03'] - .02); cap('03', [(0, 'I ATE...'), (2, 'HER FAVORITE'), (4, 'SOCK.')], 128, GI, .05, till=C['s2'])
ev(C['s2'] + .34, C['s2'] + 1.26, 540, 1500, 'RED LIGHT.', 132, '&H004646FF', POP, 2); ev(C['s2'] + 1.28, C['s3'] - .04, 540, 1500, 'GREEN!', 150, '&H0060F046', POP, 2)
cap('04', [(0, "IT CAN'T"), (2, 'GET IN HERE.')], 124, W, .10, till=C['s3'] + 1.98); ev(C['s3'] + 2.02, C['s3'] + 2.55, 540, 1500, 'KNOCK KNOCK', 132, PK, POP, 2)
cap('05', [(0, 'NOBODY'), (1, 'CAN FIND US'), (4, 'HERE.')], 120, W, .15, till=C['s5'] + 2.45); cap('06', [(0, 'BOYS...'), (1, 'DINNER'), (2, 'IS READY.')], 136, PK, .06, till=L['07'] - .02); cap('07', [(0, 'YES, MOM.')], 130, W, .1, till=C['s7'])
cap('08', [(0, 'SORRY...'), (1, 'MOM.')], 134, GI, .12, till=C['s9']); cap('09', [(0, 'GOOD BOY!'), (2, 'AND WHO...'), (5, 'ATE MY'), (6, 'COOKIES?')], 138, PK, .02, till=L['10'] - .04); cap('10', [(0, 'UH OH.')], 140, W, .1, till=C['s11'])
ev(C['s11'] + .10, C['s11'] + .66, 540, 330, 'MOMS ALWAYS', 118, W, POP, 2); ev(C['s11'] + .66, END - .10, 540, 330, 'HAVE TWO.', 150, PK, POP, 2)
open(P + '/build/captions.ass', 'w').write('\n'.join(out) + '\n'); print(len(out) - H0, 'text events')
