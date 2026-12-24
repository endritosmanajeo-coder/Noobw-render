# titles37.py: the words of the long film. Every spoken word is readable, the word he says right now is yellow; the rule stands at the top in the first seconds.
_s = open('/home/claude/p32/titles.py').read(); exec(compile(_s[:_s.index('# ---- the rule.')].replace("P = '/home/claude/p32'", "P = '/home/claude/p37'"), 'head', 'exec'))
import re
GI, DAD_, LUL, BAK, YE = '&H00E8D8A8', '&H00F5B04A', '&H00C08CFF', '&H003C9CFF', '&H0030CDF5'
KIDS = [k for k in L if len(k) == 2 and k != 'ow']; JOIN = {'way up': 1}
def chunks(ws, mx=3, ch=15):
    """groups of words that belong together: at most 3 words, a point or comma always ends a group"""
    out_, cur = [], []
    for i, w_ in enumerate(ws):
        t = w_['word']; n = len(' '.join(q['word'] for q in cur + [w_]))
        if cur and (len(cur) >= mx or n > ch): out_.append(cur); cur = []
        cur.append(w_)
        if re.search(r'[.,!?]$', t): out_.append(cur); cur = []
    if cur: out_.append(cur)
    j = []
    for c in out_:                                                                 # no lonely tiny word on its own
        if j and len(c) == 1 and len(c[0]['word'].strip('.,!?')) <= 5 and not re.search(r'[.,!?]$', j[-1][-1]['word']):
            if len(j[-1]) < 4 and len(' '.join(q['word'] for q in j[-1] + c)) <= 15: j[-1] += c
            elif len(j[-1]) >= 2: j.append([j[-1].pop()] + c)                      # "WANTED TO | FIND OUT." reads better than one long line
            else: j.append(c)
        else: j.append(c)
    for a, b in zip(j, j[1:]):                                                     # "AND | EVERY NIGHT" -> "AND EVERY | NIGHT"
        if len(a) == 1 and len(b) >= 2 and a[0]['word'].lower() in ('and', 'the', 'but', 'so', 'a', 'to') and b[0]['start'] - a[0]['start'] < .5: a.append(b.pop(0))
    return j
def tell(k, y=1400, size=112):
    t0 = L[k]; ws = V[k]['words']; G = chunks(ws); end = t0 + V[k]['len'] + .22
    for gi, g in enumerate(G):
        a = t0 + g[0]['start']; b = min(end, t0 + G[gi + 1][0]['start']) if gi + 1 < len(G) else end; txt = [q['word'].upper().strip(',') for q in g]
        if len(g) == 1 and b - a > .55 and gi + 1 < len(G) and not re.search(r'[.,!?]$', g[0]['word']): txt[0] += '...'      # a real pause in the voice
        ln = len(' '.join(txt)); sz = size if ln <= 13 else round(size * 13.4 / ln)
        for wi in range(len(g)):
            u = a if wi == 0 else t0 + g[wi]['start']; v_ = t0 + g[wi + 1]['start'] if wi + 1 < len(g) else b
            if v_ - u < .02: continue
            line = ' '.join((f'{{\\c{YE}}}{q}{{\\c{W}}}' if i == wi else q) for i, q in enumerate(txt)); ev(u, v_, 540, y, line, sz, W, POP.replace('60', '82').replace('118', '106') if wi == 0 else '', 2)
YP = dict(c3=560, f4=330)                                                                  # the town sign must stay readable
for k in KIDS: tell(k, YP.get(k, 1400))
ev(0, C['b1'] - .04, 540, 214, f'NEVER PULL {{\\c{RED}}}THE ROPE', 100, W, '\\bord10')
cap('luow', [(0, 'OW.')], 130, LUL, .35, 1400); cap('luhi', [(0, 'OH!'), (1, 'HI!')], 140, LUL, .30, 1400); cap('fits', [(0, 'IT FITS.')], 146, DAD_, .55, 1400)
cap('ow', [(0, '...OW.')], 170, GI, .25, 1400); cap('who', [(0, 'WHO...'), (1, 'PULLED...'), (2, 'MY...'), (3, 'HAIR?')], 176, GI, .30, 1400); cap('ghi', [(0, 'OH...'), (1, 'HI.')], 160, GI, .30, 1400); cap('shoes', [(0, 'HEY!'), (1, 'WHERE ARE'), (3, 'MY SHOES?!')], 128, BAK, .20, 1400); cap('gow', [(0, 'OW.')], 130, GI, .22, 1400); cap('gnight', [(0, 'GOOD NIGHT.')], 140, GI, .70, 1400)
for i, t in enumerate(R['events']['bonk']): burst(t, t + .36, (330, 760, 420)[i], (560, 640, 470)[i], 'BONK!', 118 + 14 * i, W, (Y, OR, RED)[i], (-9, 7, -5)[i], 250 + 20 * i, 145 + 12 * i, 3 + i)
t = R['events']['fridge']; burst(t, t + .52, 620, 560, 'BONK!', 160, W, RED, -8, 330, 190, 9); t = R['events']['clip']; burst(t, t + .50, 330, 420, 'CLICK!', 150, W, Y, 7, 320, 180, 11)
if __name__ == '__main__': open(P + '/build/captions.ass', 'w').write('\n'.join(out) + '\n'); print(len(out) - H0, 'text events'); FB = [round(C[k] * 24) for k in C] + [round(END * 24)]; json.dump(dict(fb=FB), open(P + '/build/cuts.json', 'w'))
