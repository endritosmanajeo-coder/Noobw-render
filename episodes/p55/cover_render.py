# cover_render.py : one picture only for the cover -> out/cov/c_0000.jpg     python3 cover_render.py 0,1  (PCT=35 for a test)
import sys, os
WANT = [int(x) for x in (sys.argv[1] if len(sys.argv) > 1 else '0').split(',')]; sys.argv = ['shots.py', 'none']; os.environ['OUT'] = 'cov'
exec(compile(open('/home/claude/p55/shots.py').read(), 'shots', 'exec'))
def cov0(T):
    """the face over the bed looks at you, the boy looks up"""
    cm = A3(2.0, -6.6, 5.75); glight(1.75, 2.0); kid(T, dict(gy=-.34, gx=0, up=.13, w=1.35, es=1.36, pu=.62, o=.34, mw=.72, mc=-1.0, by=1.3, bt=1.1, tr=.2, wv=.55)); giant(T, hd=(2.0, 4.1, 7.90), to=(2.0, -13, 6.4), roll=.07, eL=cm, eR=cm, warts_to=cm, jL=.25, jR=.45, jaw=8, teeth=.22, crown=.75, wide=1.05); G.draw(); shoot(cm, (2.0, 4.0, 6.85), 54, T=T, ap=3, on=(2, 3.6, 6.6))
def cov1(T):
    """nearer and lower: it is huge"""
    cm = A3(2.0, -5.4, 4.7); glight(1.35, 1.8); kid(T, dict(gy=-.80, gx=0, up=.12, w=1.35, es=1.36, o=.42, mw=.9, by=1.2, bt=1.0, tr=.2, wv=.2)); giant(T, hd=(2.0, 3.7, 8.05), to=(2.0, -10, 4.2), roll=-.08, eL=cm, eR=cm, warts_to=cm, jL=.25, jR=.45, jaw=10, teeth=.30, crown=.85, wide=1.05); G.draw(); shoot(cm, (2.0, 4.0, 6.60), 48, T=T, ap=3, on=(2, 3.4, 6.4))
def cov2(T):
    """under the bed: only the face, the teeth reach out to you"""
    plight(1.35, 2.2); pov(T, z=5.50, y=-1.75, roll=.05, eL=PV, eR=PV, jL=.35, jR=.5, jaw=26, teeth=.62, reach=1.35, crown=.55, wide=1.06); G.draw(); shoot(PV, (2.0, -1.75, 5.28), 25, T=T, ap=4, on=(2, -2.6, 5.4))
os.makedirs(P + '/out/cov', exist_ok=True)
for w in WANT:
    def ap(f): park(); FACING.clear(); globals()[f'cov{w}'](18.0)
    fn = f'{P}/out/cov/c{w}_0000.jpg'
    if os.path.exists(fn): os.remove(fn)
    render_frames(ap, [0], f'{P}/out/cov/c{w}'); print('cover', w, os.path.exists(fn), flush=True)
