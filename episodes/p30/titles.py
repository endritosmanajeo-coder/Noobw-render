# titles.py: the words on screen (ASS, 1080x1920). Top: the joke. Bottom: what they say.
import json
P = '/home/claude/p30'; TL = json.load(open(P + '/build/timeline.json')); L, E, C, END = TL['lines'], TL['events'], TL['cuts'], TL['end']
def ts(t): t = max(0, t); return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'
W, Y, G, K = '&H00FFFFFF', '&H0030CDF5', '&H00B9B9B9', '&H00101010'
out = ['[Script Info]', 'ScriptType: v4.00+', 'PlayResX: 1080', 'PlayResY: 1920', 'WrapStyle: 2', '', '[V4+ Styles]', 'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
       f'Style: T,Luckiest Guy,92,{W},{W},{K},&H96000000,0,0,0,0,100,100,1,0,1,9,3,5,20,20,20,1', '', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
def ev(a, b, x, y, txt, size=92, col=W, extra='', layer=1): out.append(f'Dialogue: {layer},{ts(a)},{ts(b)},T,,0,0,0,,{{\\pos({x},{y})\\fs{size}\\c{col}{extra}}}{txt}')
POP = '\\fscx60\\fscy60\\t(0,70,\\fscx118\\fscy118)\\t(70,150,\\fscx100\\fscy100)'
V = json.load(open(P + '/build/voices.json'))['lines'] if __import__('os').path.exists(P + '/build/voices.json') else {}
def off(k, i, dflt): return V[k]['words'][i]['start'] if k in V and len(V[k]['words']) > i else dflt
PK, GR = '&H00A05CFF', '&H00C8E6C8'
ev(0, END, 540, 190, 'WHEN MOM SAYS', 88); ev(0, END, 540, 300, 'YOUR FULL NAME', 104, Y)
CY = 1530
def cap(k, words, size=112, col=W, dur=None, extra=''):
    """words = [(start offset, text)], each word stays until the next one"""
    t0 = L[k]
    for i, (o, w) in enumerate(words):
        a = t0 + o; b = t0 + (words[i + 1][0] if i + 1 < len(words) else dur); ev(a, b, 540, CY, w, size, col, POP + extra, 2)
shake = ''.join(f'\\t({60 * i},{60 * i + 30},\\frz{3 if i % 2 else -3})' for i in range(2, 14))
cap('01', [(0.0, 'NOOB'), (off('01', 1, 0.42), 'WOBBLEBOTTOM!')], 132, PK, 1.45, shake)
cap('02', [(0.0, 'WHAT DID'), (off('02', 2, 0.42), 'YOU DO?')], 100, GR, 1.25)
CY = 1424
cap('03', [(0.0, 'EVERYTHING.')], 100, W, 0.95)
cap('04', [(0.0, 'I CAN SEE'), (off('04', 3, 0.75), 'YOUR FEET.')], 112, PK, 1.5)
for i, q in enumerate(E['flaps']): ev(q, q + 0.25, 540 + (-90, 90, 0)[i], CY - 60 * i, 'FLAP!', 120 + 20 * i, PK, POP, 2)
open(P + '/build/captions.ass', 'w').write('\n'.join(out) + '\n'); print(len(out) - 11, 'text events')
