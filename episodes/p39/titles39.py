# titles39.py N: the words of part N -> N/build/captions.ass : every spoken word, a big PART number, what this part is about, and where the next one is
import sys, re; NP = int(sys.argv[1]); _h = open('/home/claude/p32/titles.py').read(); exec(compile(_h[:_h.index('# ---- the rule.')].replace("P = '/home/claude/p32'", f"P = '/home/claude/p39/{NP}'"), 'head', 'exec'))
_t = open('/home/claude/p37/titles37.py').read(); GI, DAD_, LUL, BAK, YE = '&H00E8D8A8', '&H00F5B04A', '&H00C08CFF', '&H003C9CFF', '&H0030CDF5'; exec(_t[_t.index('def chunks('):_t.index('YP = dict(')]); KIDS = [k for k in L if len(k) == 2 and k != 'ow']; YP = dict(c3=560, f4=330); EV = R['events']; END_ = R['end']
for k in KIDS: tell(k, YP.get(k, 1400))
def c_(k, *a): (cap(k, *a) if k in L else None)
c_('luow', [(0, 'OW.')], 130, LUL, .35, 1400); c_('luhi', [(0, 'OH!'), (1, 'HI!')], 140, LUL, .30, 1400); c_('fits', [(0, 'IT FITS.')], 170, DAD_, .50, 1400); c_('ow', [(0, '...OW.')], 190, GI, .25, 1400)
c_('who', [(0, 'WHO...'), (1, 'PULLED...'), (2, 'MY...')] + ([(3, 'HAIR?')] if NP == 4 else []), 184, GI, .30 if NP == 4 else .10, 1400); c_('ghi', [(0, 'OH...'), (1, 'HI.')], 170, GI, .30, 1400); c_('shoes', [(0, 'HEY!'), (1, 'WHERE ARE'), (3, 'MY SHOES?!')], 128, BAK, .20, 1400); c_('gow', [(0, 'OW.')], 130, GI, .22, 1400); c_('gnight', [(0, 'GOOD NIGHT.')], 140, GI, .70, 1400)
if NP == 2:
    for i, t in enumerate(EV['bonk']): burst(t, t + .36, (330, 760, 420)[i], (640, 720, 600)[i], 'BONK!', 118 + 14 * i, W, (Y, OR, RED)[i], (-9, 7, -5)[i], 250 + 20 * i, 145 + 12 * i, 3 + i)
    t = EV['fridge']; burst(t, t + .52, 620, 640, 'BONK!', 160, W, RED, -8, 330, 190, 9)
if NP == 4: t = EV['clip']; burst(t, t + .50, 330, 420, 'CLICK!', 150, W, Y, 7, 320, 180, 11)
T1 = {1: ('SOMETHING WALKS', 'ABOVE OUR TOWN'), 2: ('IT LEFT', 'FOOTPRINTS'), 3: ('I DID THE ONE THING', 'YOU NEVER DO'), 4: ('WE FINALLY', 'SAW HIS FACE')}[NP]; te = {1: 3.05, 2: 2.35, 3: 3.0, 4: 3.55}[NP]; t0_ = .02
ev(t0_, te, 540, 190, f'PART {{\\c{RED}}}{NP}', 176, W, '\\bord13' + POP.replace('60', '70').replace('118', '118'), 3); ev(t0_ + .10, te, 540, 328, T1[0], 88, W, '\\bord10', 3); ev(t0_ + .10, te, 540, 422, f'{{\\c{YE}}}{T1[1]}', 88, W, '\\bord10', 3)
last = {1: 28.0, 2: 25.25, 3: 33.64, 4: 43.45}[NP]; ev(te, last - .02, 540, 150, f'PART {NP}', 58, W, '\\bord6\\1a&H28&\\3a&H40&', 1)
if NP < 4: ev(last + .04, END_, 540, 880, f'PART {{\\c{RED}}}{NP + 1}', 250, W, '\\bord16' + POP.replace('60', '60').replace('118', '122'), 4); ev(last + .16, END_, 540, 1060, 'IS ON MY CHANNEL', 96, W, '\\bord11' + POP.replace('60', '80').replace('118', '108'), 4)
else: ev(last, END_, 540, 880, 'THE END', 190, W, '\\bord14' + POP.replace('60', '80').replace('118', '108'), 4)
if __name__ == '__main__': open(P + '/build/captions.ass', 'w').write('\n'.join(out) + '\n'); print('part', NP, len(out) - H0, 'text events')
