# cover_render57.py : the picture for the cover: it sits on the bed and looks at you. VAR=name PCT SPP LV
import sys, os; sys.argv = ['x', 'none']; exec(open('/home/claude/p57/shots.py').read())
VARS = dict(final=(POV + Vector((.34, -1.02, -.35)), (1.95, -2.6, 3.72), 37, {}), a=(POV + Vector((.35, -1.35, -.25)), (1.95, -2.6, 4.18), 36, {}), b=(POV + Vector((.30, -.9, -.55)), (1.95, -2.6, 4.25), 42, dict(smile=.55, joker=.42)), c=(POV + Vector((.30, -1.9, -.15)), (1.92, -2.6, 4.30), 34, dict(open=.9)))
os.makedirs(P + '/out/cov', exist_ok=True); i = 5; T = (FB_[i] + 40) / FPS
for v in os.environ.get('VAR', 'a,b,c').split(','):
    p, l, L_, kw = VARS[v]; park(); LAST[0] = i; SHOTS[i][1](T, 1.6, 2.9); thing('bed', T, look=tuple(p), **kw); shoot(p, l, L_, T=T, ap=0); SC.render.filepath = f'{P}/out/cov/{v}.jpg'; bpy.ops.render.render(write_still=True); print('SEC cover', v, flush=True)
