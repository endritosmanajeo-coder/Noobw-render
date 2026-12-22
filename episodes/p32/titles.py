# titles.py (p32): the words on screen (ASS, 1080x1920). The rule builds up in the first seconds, a town clock tells the time (8:04 is a joke), every spoken word is readable.
import json, math, random
P = '/home/claude/p32'; R = json.load(open(P + '/build/timeline.json')); L, C, D, END = R['lines'], R['cuts'], R['dur'], R['end']; V = json.load(open(P + '/build/voices.json'))['lines']
def ts(t): t = max(0, t); return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'
W, Y, K, RED, PK, GR, BL, OR, GN = '&H00FFFFFF', '&H0030CDF5', '&H00101010', '&H003A3AF0', '&H00A05CFF', '&H00C8E6C8', '&H00F5B04A', '&H002E86FF', '&H0070E88C'
out = ['[Script Info]', 'ScriptType: v4.00+', 'PlayResX: 1080', 'PlayResY: 1920', 'WrapStyle: 2', '', '[V4+ Styles]', 'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
       f'Style: T,Luckiest Guy,92,{W},{W},{K},&H96000000,0,0,0,0,100,100,1,0,1,9,3,5,20,20,20,1', '', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']; H0 = len(out)
def ev(a, b, x, y, txt, size=92, col=W, extra='', layer=1): out.append(f'Dialogue: {layer},{ts(a)},{ts(b)},T,,0,0,0,,{{\\pos({x},{y})\\fs{size}\\c{col}{extra}}}{txt}')
POP = '\\fscx60\\fscy60\\t(0,70,\\fscx118\\fscy118)\\t(70,150,\\fscx100\\fscy100)'
def star(rx, ry, n=13, inner=0.70, seed=1):
    r = random.Random(seed); p = []
    for i in range(2 * n): a = math.pi * i / n + 0.1; k = (1.0 + r.uniform(-0.10, 0.14)) if i % 2 == 0 else inner; p.append((round(rx * k * math.cos(a)), round(ry * k * math.sin(a))))
    return f'm {p[0][0]} {p[0][1]} l ' + ' '.join(f'{x} {y}' for x, y in p[1:])
def burst(a, b, x, y, txt, size, col=W, fill=Y, rot=-7, rx=300, ry=165, seed=1):
    """a comic star with a word in it; pops in, trembles once"""
    an = f'\\frz{rot}{POP}\\t(150,200,\\frz{rot + 4})\\t(200,250,\\frz{rot})'
    out.append(f'Dialogue: 3,{ts(a)},{ts(b)},T,,0,0,0,,{{\\an7\\pos({x},{y})\\bord8\\shad5\\c{fill}{an}\\p1}}{star(rx, ry, seed=seed)}{{\\p0}}'); ev(a, b, x, y, txt, size, col, an, 4)
def wt(k, n): return L[k] + V[k]['words'][min(n, len(V[k]['words']) - 1)]['start']
def cap(k, words, size=104, col=W, tail=0.30, y=1430, extra='', till=None):
    """words = [(index of the first spoken word, text)]; each stays until the next one"""
    t0 = L[k]; end = min(t0 + V[k]['words'][-1]['end'] + tail, till or END)
    for i, (n, w) in enumerate(words): a = wt(k, n); b = wt(k, words[i + 1][0]) if i + 1 < len(words) else end; ev(a, b, 540, y, w, size, col, POP + extra, 2)
def rr(w, h, r):
    """rounded plate around (0, 0)"""
    x, y, q = w / 2, h / 2, r * .45; f = lambda *p: ' '.join(str(round(v)) for v in p); return (f'm {f(-x + r, -y)} l {f(x - r, -y)} b {f(x - q, -y, x, -y + q, x, -y + r)} l {f(x, y - r)} b {f(x, y - q, x - q, y, x - r, y)} l {f(-x + r, y)} b {f(-x + q, y, -x, y - q, -x, y - r)} l {f(-x, -y + r)} b {f(-x, -y + q, -x + q, -y, -x + r, -y)}')
def clock(a, b, h, m_, late=False, y=178, pop=False, beat=False):
    """the town clock: a small plate with the time; the colon ticks; late = red"""
    fill = '&H002A2AD8' if late else '&H00583A24'; an = POP if pop else ''
    if beat: an += ''.join(f'\\t({i * 260 + 160},{i * 260 + 220},\\fscx116\\fscy116)\\t({i * 260 + 220},{i * 260 + 330},\\fscx100\\fscy100)' for i in range(int((b - a) / .26) - 1))
    out.append(f'Dialogue: 0,{ts(a)},{ts(b)},T,,0,0,0,,{{\\an7\\pos(540,{y})\\bord7\\shad4\\3c{W}\\c{fill}{an}\\p1}}{rr(300, 118, 40)}{{\\p0}}'); t = a; on = True
    while t < b - .02: q = min(b, (math.floor(t * 2 + 1e-6) + 1) / 2); tick = '' if int(round(t * 2 - .25)) % 2 == 0 or beat else '\\alpha&HA0&'; ev(t, q, 540, y + 5, f'{h}{{{tick}}}:{{\\alpha&H00&}}{m_:02d}', 100, W, '\\bord0\\shad0' + (an if t == a or beat else ''), 1); t = q
# ---- the rule. "IN THIS TOWN" stands there from the first picture; the rest comes with the voice and stays until the cut
ev(0, C['s1'], 540, 176, 'IN THIS TOWN', 96, W); ev(wt('01', 3), C['s1'], 540, 302, 'BE HOME', 138, Y, POP); ev(wt('01', 5), C['s1'], 540, 440, 'BEFORE 8.', 138, Y, POP)
clock(C['s1'], C['s2'], 8, 0, True, pop=True, beat=True); cap('02', [(0, 'BECAUSE'), (1, 'AT 8...'), (3, 'YOUR HOUSE'), (5, 'LEAVES.')], 116, till=C['s2'])
# ---- an evening before that
clock(C['s2'], C['s3'], 7, 52, pop=True); cap('03', [(0, 'I ALWAYS SAY'), (3, 'GOOD NIGHT'), (5, 'TO MINE.')], till=L['04'] - .02); cap('04', [(0, 'GOOD NIGHT,'), (2, 'HOUSE.')], 112, Y)
clock(C['s3'], C['s4'], 7, 53); cap('05', [(0, 'HE TALKS'), (2, 'TO A HOUSE!')], 112, GN, till=C['s4'])
s4 = C['s4']; b8 = s4 + .42; clock(s4, b8, 7, 59); clock(b8, C['s5'], 8, 0, True, pop=True); cap('06', [(0, 'THEN ONE DAY...'), (3, "I DIDN'T HEAR"), (6, 'THE BELL.')], till=s4 + 2.72)
for i, q in enumerate((.42, 1.22, 2.02)): ev(s4 + q, s4 + q + .55, (250, 830, 300)[i], (330, 380, 420)[i], 'DONG', 84 + 8 * i, '&H00D8D8D8', f'\\frz{(8, -8, 6)[i]}\\alpha&H30&\\bord6{POP}\\t(260,550,\\alpha&HFF&)', 2)
clock(C['s5'], C['s6'], 8, 0, True, beat=True)
cap('07', [(0, 'WAIT!'), (1, 'MOM!')], 150, Y, .2, till=C['s7']); cap('08', [(0, 'NOOB!'), (1, 'JUMP!')], 150, PK, .3, till=C['s8']); cap('09', [(0, 'I HAVE'), (2, 'NO HANDS.')], 112, W, .35)
# ---- alone
clock(C['s10'], C['s11'], 8, 1, True); cap('10', [(0, 'AND THEN...'), (2, 'IT WAS QUIET.')], 100)
cap('11', [(0, 'ONE HOUSE'), (2, 'STAYED.'), (3, 'LIGHTS ON.'), (5, 'DOOR OPEN.')], 108, till=C['s12']); clock(C['s12'], C['s14'], 8, 2, True); cap('12', [(0, 'BUT'), (1, 'THAT HOUSE...')], 104, till=C['s13']); cap('13', [(0, 'WAS NEVER'), (2, 'ON OUR STREET.')], 104)
cap('14', [(0, 'THAT'), (1, 'IS WHY'), (3, 'THEY RUN.')], 120)
cap('15', [(0, 'good night...'), (2, 'house.')], 84, '&H00F0E0D0', .5)
for i, q in enumerate((.22, .80)): ev(C['s19'] + q, C['s19'] + q + .42, 540 + (-60, 60)[i], 1430, 'BOOM.', 120 + 26 * i, W, POP, 2)
clock(C['s20'], C['s21'], 8, 3, True); cap('16', [(0, 'NO HOUSE'), (2, 'EVER CAME BACK'), (5, 'FOR ANYONE.')], 104, till=C['s21'])
cap('17', [(0, 'MINE'), (1, 'DID.')], 150, Y, .35, till=C['s22'] + 1.83)
burst(C['s22'] + 1.85, C['s22'] + 2.42, 540, 1330, 'BAM!', 190, W, RED, -7, 400, 220, 5); ev(C['s23'] + .84, C['s24'], 790, 800, 'ting!', 78, Y, POP + '\\frz-8', 2)
# ---- home
clock(C['s25'], C['s26'], 8, 4, True, pop=True, beat=True); cap('18', [(0, "IT'S"), (1, 'EIGHT OH FOUR!')], 118, PK, .3, till=C['s26'])
clock(C['s26'], END - 1.25, 7, 52); cap('19', [(0, 'NOBODY LAUGHS'), (2, 'ANYMORE.')], 104, till=L['20'] - .02); cap('20', [(0, 'GOOD NIGHT,'), (2, 'HOUSE!')], 124, Y, .1, till=END - 1.25)
ev(END - 1.22, END, 540, 1400, 'WHICH HOUSE', 108, W, POP, 6); ev(END - 1.22, END, 540, 1520, 'BLINKED?', 128, Y, POP, 6)
open(P + '/build/captions.ass', 'w').write('\n'.join(out) + '\n'); print(len(out) - H0, 'text events')
