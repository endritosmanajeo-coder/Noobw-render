# titles.py: the words on screen (ASS, 1080x1920), comic-book style. Top: the joke. Bottom: what they say. Bursts: BONK! CRASH! HIM!
import json, math, random
P = '/home/claude/p31'; R = json.load(open(P + '/build/real.json')); L, E, C, END = R['lines'], R['events'], R['cuts'], R['end']; V = json.load(open(P + '/build/voices.json'))['lines']
def ts(t): t = max(0, t); return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'
W, Y, K, RED, PK, GR, BL, OR = '&H00FFFFFF', '&H0030CDF5', '&H00101010', '&H003A3AF0', '&H00A05CFF', '&H00C8E6C8', '&H00F5B04A', '&H002E86FF'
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
def cap(k, words, size=104, col=W, tail=0.30, y=1430, extra=''):
    """words = [(index of the first spoken word, text)]; each stays until the next one"""
    t0 = L[k]; end = t0 + V[k]['words'][-1]['end'] + tail
    for i, (n, w) in enumerate(words): a = t0 + V[k]['words'][n]['start']; b = t0 + V[k]['words'][words[i + 1][0]]['start'] if i + 1 < len(words) else end; ev(a, b, 540, y, w, size, col, POP + extra, 2)
ev(0, END, 540, 190, 'WHEN SUPERHEROES', 92); ev(0, END, 540, 302, 'HEAR MOM COMING', 100, Y)
cap('01', [(0, 'I AM'), (2, 'CAPTAIN W!')], 124, Y); cap('02', [(0, "AND I'M"), (2, 'THE PLUNGER!')], 118, Y, 0.12)
burst(E['kick'] + 0.02, E['kick'] + 0.62, 700, 1330, 'POOF!', 128, W, BL, 8, 300, 170, 3)
burst(E['crash'], C['s7'], 400, 1320, 'CRASH!', 142, W, RED, -8, 360, 195, 5)
cap('03', [(0, 'WHAT WAS'), (2, 'THAT?!')], 124, PK, 0.10)
for i, q in enumerate(E['flaps'][:3]): ev(q, q + 0.26, 540 + (-200, 190, -60)[i], (1500, 1400, 1500)[i], 'FLAP!', 118 + 18 * i, PK, POP + f'\\frz{(-8, 8, -4)[i]}', 2)
burst(E['bonk'], E['bonk'] + 0.30, 540, 1440, 'BONK!', 150, W, OR, -6, 350, 185, 7)
ev(E['flaps'][3], C['s9'] + 0.05, 230, 1300, 'FLAP!', 150, PK, POP + '\\frz-10', 5)
for i, q in enumerate(E['mom_steps']): ev(q, q + 0.24, 300, 1560, 'FLAP', 92, PK, POP + '\\frz-6', 2)
ev(C['s10a'] + 0.10, C['s11'], 540, 1430, 'ACT NORMAL.', 104, W, POP, 2)
cap('04', [(0, 'WHO'), (1, 'BROKE'), (2, 'MY VASE?')], 122, PK, 0.42)
ev(L['05'], C['s13'], 215, 800, 'HIM!', 96, Y, POP + '\\frz8', 2); ev(L['06'], C['s13'], 880, 690, 'HIM!', 96, W, POP + '\\frz-8', 2); ev(L['07'], C['s13'], 505, 470, 'HIM!', 118, RED, POP, 2)
q = L['07'] + 0.42; ev(q, END, 540, 1470, 'WHO GETS', 104, W, POP, 6); ev(q, END, 540, 1580, 'THE BLAME?', 124, Y, POP, 6)
open(P + '/build/captions.ass', 'w').write('\n'.join(out) + '\n'); print(len(out) - H0, 'text events')
