# pages.py [dir] : prints the photos on the pages of the album   (dir = out/fr or a test folder)
import sys, os, cv2, json; sys.path[:0] = ['/home/claude/bl', '/home/claude/p29']; sys.argv, a_ = [sys.argv[0]], sys.argv[1:]
import album as AL
P = '/home/claude/p54'; src = a_[0] if a_ else P + '/out/fr'; C = json.load(open(P + '/build/cuts.json')); F = dict(zip(C['names'], C['fb'])); only = [int(x) for x in a_[1].split(',')] if len(a_) > 1 else range(1, 7)
PG = {1: ('s13', .13, '12 JAN 2015', 'MY 1ST BIRTHDAY', None, 1.2), 2: ('s7', .17, '3 MAR 2015', 'FIRST STEPS!', None, -1.4), 3: ('s8', .115, '1 SEP 2020', 'SCHOOL, DAY 1', None, .9), 4: ('s9', .015, '5 JUN 2022', 'NO TRAINING WHEELS!', None, -1.0), 5: ('s10', .09, '3:07 AM', None, 'YOU + ME', 2.6), 6: ('s16b', .14, '3:19 AM', 'ME + YOU', None, -1.2)}
for i in only:
    sh, top, st, cap, cl, rot = PG[i]; f = f'{src}/g_{F[sh]:04d}.jpg'; im = cv2.imread(f)
    if im is None or im.size < 1000: print('missing', f); continue
    ph = AL.snapshot(cv2.cvtColor(im, cv2.COLOR_BGR2RGB), top, st, fade={1: .75, 2: .7, 3: .5, 4: .45, 5: .3, 6: .15}[i], warm=1.0 if i < 5 else .3); ph.save(f'{P}/build/photo{i}.png'); AL.page(ph, cap, f'{P}/build/page{i}.png', seed=i, rot=rot, claws=cl, fnt='PermanentMarker-Regular.ttf' if i == 6 else 'GloriaHallelujah.ttf', col='#d8262c' if i == 6 else '#2f3f70', size=150 if i == 6 else 118); print('page', i, im.shape)
