# looks where the camera of k1 sees hair and hangs the lost houses there -> build/village.json
import sys; sys.argv = ['shots.py', 'none', '0', '0', '108']
exec(open('/home/claude/p37/shots.py').read()); SC.cycles.samples = 1
VI.show = lambda on: [setattr(o, 'hide_render', True) for o in VI.o]
r = random.Random(11); pos = []; seat = VI.seat
for n, ts, cap in (('k1', (.2, 1.0, 1.9, 2.8, 3.7, 4.6), 7), ('l1', (2.5,), 6)):
    for t_ in ts:
        T = CUT[n] + t_; globals()[n](T, t_, DUR[n]); bpy.context.view_layer.update(); rgb, dist = AI.grab(SC); C_ = AI.camera(cam, SC); D_ = np.asarray(dist); px = [(x, y) for x in range(6, W_ - 6, 4) for y in range(6, H_ - 6, 4)]; r.shuffle(px); got = 0
        for x, y in px:
            if got >= cap: break
            if D_[y, x] > 900: continue
            d = C_['R'][2] + C_['R'][0] * (x + .5 - C_['cx']) / C_['f'] - C_['R'][1] * (y + .5 - C_['cy']) / C_['f']; d /= np.linalg.norm(d); p = Vector(C_['o'] + d * D_[y, x]); cen = Vector((0, 62, p.z)); rad = (p - cen).length
            if not 219 < p.z < 318 or rad < 20 or (abs(p.x) < 16 and p.y < 48) or (p - Vector(tuple(TP_))).length < 21 or (p - Vector((11, 6, 271))).length < 13 or (p - seat).length < 12: continue
            if any(((p.x - q.x) ** 2 + (p.y - q.y) ** 2 + (.66 * (p.z - q.z)) ** 2) ** .5 < 8.6 for q in pos): continue
            pos.append(p); got += 1
        print(n, t_, 'houses', len(pos), flush=True)
json.dump([[round(q, 2) for q in p] for p in pos], open(P + '/build/village.json', 'w')); print('DONE', len(pos))
