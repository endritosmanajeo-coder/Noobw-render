# titles38.py: the words of film 2. Every spoken word is readable, the word he says right now is yellow; the rule stands at the top in the first seconds.
_s = open('/home/claude/p32/titles.py').read(); exec(compile(_s[:_s.index('# ---- the rule.')].replace("P = '/home/claude/p32'", "P = '/home/claude/p38'"), 'head', 'exec'))
import re
WIL, DAD_, BAK, YE, SCR = '&H00D8E86A', '&H00F5B04A', '&H003C9CFF', '&H0030CDF5', '&H0060E8FF'
VL, EV = V, R['events']
KIDS = [k for k in L if re.fullmatch(r'[a-m]\d\w?', k)]
_t = open('/home/claude/p37/titles37.py').read(); exec(_t[_t.index("def chunks("):_t.index("YP = dict(")])
OVR = ("In this town, | nobody takes off | their shoes.", "And then | I saw | their boots.", "They weren't | angry.", "And with my | boots off, | I fall home.", "And with my | boots off | I fall home.", "Then a woman | came running.| And in her hand | was the | other shoe.", "Dad kicked off | his boots | and jumped | after me.", "She ran | as fast | as she could.", "Every year, | on my birthday, | they send | a balloon | with a box.")
_ch = chunks; _n = lambda s: re.sub(r"[^a-z' ]", '', s.lower()).split()
def chunks(ws):
    """by hand where the machine cut badly: no tiny word stands alone"""
    w = [re.sub(r"[^a-z']", '', q['word'].lower()) for q in ws]; cut = set()
    for o in OVR:
        g = [_n(x) for x in o.split('|')]; f = sum(g, [])
        for i in range(len(w) - len(f) + 1):
            if w[i:i + len(f)] == f:
                r, j = [], 0
                for x in g: r.append(ws[i + j:i + j + len(x)]); j += len(x)
                return (chunks(ws[:i]) if i else []) + r + (chunks(ws[i + len(f):]) if i + len(f) < len(ws) else [])
    return _ch(ws)
YP = dict(b4=1330, d1=1400, i3=1500, a1=1420, h3=1420, l1=1452)
for k in KIDS: tell(k, YP.get(k, 1400))
ev(.0, C['a2'] - .04, 540, 178, 'NEVER TAKE OFF', 108, W, '\\bord11'); ev(.0, C['a2'] - .04, 540, 290, f'{{\\c{RED}}}YOUR SHOES', 108, W, '\\bord11')
def shout(t0, t1, txt, size, col, y=1400, x=540, rot=0): ev(t0, t1, x, y, txt, size, col, POP.replace('60', '70').replace('118', '122') + (f'\\frz{rot}' if rot else ''), 3)
shout(.02, L['a1'] - .04, 'AAAAAAAH!', 176, W, 1400); shout(L['a2'] + VL['a2']['len'] + .12, C['b1'] - .02, 'AAAAH!', 176, W, 1400); shout(L['uhoh'], EV['whoosh'], 'UH OH.', 140, W); shout(EV['whoosh'], C['h1'] - .02, 'AAAAH!', 190, W, 1180)
shout(L['no'] + .02, L['no'] + 1.25, 'NOOOOO!', 150, DAD_, 470); shout(L['fit'], L['fit'] + VL['fit']['len'] + .45, 'DO THEY FIT?', 128, WIL); shout(L['what'], L['what'] + .62, 'WHAT?!', 176, BAK); shout(EV['drop'] + 1.02, EV['drop'] + 2.0, 'GOT YOU!', 128, DAD_)
Yl, Rd = '&H003AD4FF', RED
for i, t in enumerate(EV['clunk']): burst(t, t + .42, (250, 830)[i], (980, 1000)[i], 'CLUNK!', 118, W, (Yl, OR)[i], (-9, 8)[i], 270, 150, 5 + i)
burst(EV['lock'], EV['lock'] + .38, 300, 560, 'CLACK!', 128, W, OR, -7, 290, 165, 9); burst(EV['catch'] + .04, EV['catch'] + .52, 300, 520, 'BOING!', 128, W, Yl, 8, 300, 170, 11); burst(EV['pop'] + .01, EV['pop'] + .40, 800, 640, 'POP!', 128, W, OR, 7, 220, 160, 13)
q = (L['k3b'] - .10 - C['k3']) / 3
for i, t in enumerate(('1ST BIRTHDAY', '5TH BIRTHDAY', '9TH BIRTHDAY')): ev(C['k3'] + q * i + .06, C['k3'] + q * (i + 1) - .04, 540, 300, t, 92, W, POP.replace('60', '80').replace('118', '110'), 2)
if __name__ == '__main__': open(P + '/build/captions.ass', 'w').write('\n'.join(out) + '\n'); print(len(out) - H0, 'text events'); FB = [round(C[k] * 24) for k in C] + [round(END * 24)]; json.dump(dict(fb=FB), open(P + '/build/cuts.json', 'w')); print(' | '.join(' '.join(q['word'] for q in g) for k in KIDS for g in chunks(V[k]['words'])))
