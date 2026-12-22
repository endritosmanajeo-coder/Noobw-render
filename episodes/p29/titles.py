# titles.py: the words on screen (ASS, 1080x1920). Top: the joke. Bottom: what they say.
import json
P = '/home/claude/p29'; TL = json.load(open(P + '/build/timeline.json')); L, E, C, END = TL['lines'], TL['events'], TL['cuts'], TL['end']
def ts(t): t = max(0, t); return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'
W, Y, G, K = '&H00FFFFFF', '&H0030CDF5', '&H00B9B9B9', '&H00101010'
out = ['[Script Info]', 'ScriptType: v4.00+', 'PlayResX: 1080', 'PlayResY: 1920', 'WrapStyle: 2', '', '[V4+ Styles]', 'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
       f'Style: T,Luckiest Guy,92,{W},{W},{K},&H96000000,0,0,0,0,100,100,1,0,1,9,3,5,20,20,20,1', '', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
def ev(a, b, x, y, txt, size=92, col=W, extra='', layer=1): out.append(f'Dialogue: {layer},{ts(a)},{ts(b)},T,,0,0,0,,{{\\pos({x},{y})\\fs{size}\\c{col}{extra}}}{txt}')
POP = '\\fscx60\\fscy60\\t(0,70,\\fscx118\\fscy118)\\t(70,150,\\fscx100\\fscy100)'
tm = E['text_mom']; nope = L['03'] + 0.05
ev(0, END, 540, 196, 'MONSTER IN MY ROOM', 88)
ev(0, nope, 318, 312, 'DAD:', 104, Y); ev(nope, tm, 318, 312, 'DAD: NOPE', 92, Y, POP)
ev(0, tm, 772, 312, 'MOM: ?', 84, G)
ev(tm, END, 300, 312, 'DAD: NOPE', 76, G); ev(tm, END, 780, 312, 'MOM:', 118, '&H00A05CFF', POP)
CY = 1424
def cap(k, words, size=112, col=W, dur=None, extra=''):
    """words = [(start offset, text)], each word stays until the next one"""
    t0 = L[k]
    for i, (o, w) in enumerate(words):
        a = t0 + o; b = t0 + (words[i + 1][0] if i + 1 < len(words) else dur); ev(a, b, 540, CY, w, size, col, POP + extra, 2)
shake = ''.join(f'\\t({60 * i},{60 * i + 30},\\frz{3 if i % 2 else -3})' for i in range(2, 14))
cap('01', [(0.0, 'DAAAD!')], 176, W, 0.68, shake)
cap('02', [(0.02, 'I GOT THIS,'), (0.72, 'BUDDY!')], 116, '&H00F5C878', 1.24)
cap('03', [(0.03, 'NOPE.')], 104, '&H00F5C878', 0.44)
cap('04', [(0.0, 'IS HE GONE?')], 84, '&H00F5C878', 0.78)
cap('05', [(0.0, 'MOOOM!')], 210, W, 1.0, shake)
cap('06', [(0.0, 'WHO.'), (0.86, 'WALKED.'), (1.88, 'ON MY'), (2.24, 'CARPET?')], 132, '&H00A05CFF', 3.0)
cap('07', [(0.0, 'IS SHE GONE?')], 92, '&H00C8E6C8', 1.0)
open(P + '/build/captions.ass', 'w').write('\n'.join(out) + '\n'); print(len(out) - 11, 'text events')
