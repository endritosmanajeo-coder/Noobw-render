# test_break.py: a brick wall and a steel door, hit by something that flies through
import sys, time, os; sys.path.insert(0, '/home/claude/bl'); from toon import *; import toon as TN, breaker as BR, bpy, math, numpy as np
from PIL import Image, ImageDraw, ImageFont
t0 = time.time(); SC = reset_scene((360, 640), 3); SC.render.resolution_percentage = 100
exec(open('/home/claude/p29/shots.py').read()[(_s := open('/home/claude/p29/shots.py').read()).index("SC.render.resolution_percentage"):_s.index("import bedroom; H = ")].replace("os.environ.get('PCT', '100')", "'100'"))
SC.render.resolution_x, SC.render.resolution_y = 360, 640; SC.render.resolution_percentage = 100
W = BR.wall('wall', 10, 9, .5); W.place((0, 0, 0)); W.bake(hit=(0, 3.4), dirn=(0, -1, .12), power=17, hole=2.2); print('wall', W.n, 'bricks', round(time.time() - t0, 1), 's')
im = Image.new('RGB', (704, 1152), '#7c8796'); d = ImageDraw.Draw(im); [d.rectangle((40 + 0, y, 664, y + 12), fill='#596371') for y in range(60, 1152, 180)]; [d.ellipse((x - 14, y - 14, x + 14, y + 14), fill='#cdd5df', outline='#3d4552', width=4) for x in (28, 676) for y in range(40, 1152, 90)]
for i in range(-2, 12): d.polygon([(i * 110, 560), (i * 110 + 55, 560), (i * 110 + 155, 660), (i * 110 + 100, 660)], fill='#f2c230')
d.text((352, 420), 'MOM-PROOF', font=ImageFont.truetype(BT.FONT if 'BT' in globals() else '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 84), fill='#e23b3b', anchor='mm')
P_ = BR.panel('door', 4.4, 7.2, .35, img=im, n=110, hit=(0, 3.4), chips=40, metal=.3); P_.place((0, 0, 0)); P_.bake(hit=(0, 3.4), dirn=(0, -1, .1), power=15, hole=2.6); print('door', P_.n, 'pieces', round(time.time() - t0, 1), 's')
obj('floor', box_mesh(60, 60, .4), (0, 0, -.2), (0, 0, 0), None, mat('#6f6a86', .7)); obj('sky', box_mesh(80, .4, 60), (0, 24, 20), (0, 0, 0), None, mat('#ffb27a', .9, .1, .9))
RG = TN.Rig(); cam = make_cam(); cam_set(cam, Vector((2.6, -13, 3.6)), Vector((0, 0, 3.0)), 26, roll=0, shake=0, t=0); RG.set((0, -2, 3), (2.6, -13, 3.6), key=700, rim=1100, fill=300, side=1)
for k, (A, B, seq) in enumerate(((W, P_, (-1, .04, .12, .25, .5, 1.0, 2.6)), (P_, W, ('b', .04, .12, .25, .5, 1.0, 2.6)))):
    B.park(); A.place((0, 0, 0))
    for i, t in enumerate(seq): (A.bulge(.8) if t == 'b' else A.set(t)); SC.render.filepath = f'/home/claude/p36/out/tb_{k}{i}.jpg'; bpy.ops.render.render(write_still=True)
print('done', round(time.time() - t0, 1))
import cv2; cv2.imwrite('/home/claude/p36/out/break.jpg', np.vstack([np.hstack([cv2.resize(cv2.imread(f'/home/claude/p36/out/tb_{k}{i}.jpg'), (252, 448), interpolation=cv2.INTER_AREA) for i in range(7)]) for k in range(2)]), [1, 88])
