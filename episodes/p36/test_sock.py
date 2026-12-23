import sys, time, os, math; sys.path.insert(0, '/home/claude/bl'); from toon import *; import toon as TN, socks as SO, bpy, numpy as np
t0 = time.time(); SC = reset_scene((480, 640), 3); _s = open('/home/claude/p29/shots.py').read(); exec(_s[_s.index("SC.render.resolution_percentage"):_s.index("import bedroom; H = ")]); SC.render.resolution_x, SC.render.resolution_y, SC.render.resolution_percentage = 480, 640, 100
M = SO.Socko(1.0); SL = SO.Slipper(1.0); N = Kid('noob', TN.NOOB, .8); import face3d as F3; F3.upgrade(N); print('built', round(time.time() - t0, 1))
obj('floor', box_mesh(60, 60, .4), (0, 0, -.2), (0, 0, 0), None, mat('#57507a', .7)); obj('sky', box_mesh(80, .4, 60), (0, 24, 20), (0, 0, 0), None, mat('#ffb27a', .9, .1, .9))
RG = TN.Rig(); cam = make_cam(); B0 = dict(TN.BODY0); B0.update(TN.Face.D0); B = dict(M.B0)
P = [dict(ry=.25, o=.15, gx=.1), dict(ry=-.5, o=.75, lid=0, aL=1.2, aR=2.4, eL=.9, eR=.6, lL=.7, kL=.5, lR=-.5, kR=.9, lean=.15, tb=.6, tg=.9), dict(ry=.1, o=.9, pp=1, lid=0, aL=2.6, aR=2.6, sL=.3, sR=.3, eL=.3, eR=.3, pu=.6), dict(ry=1.35, o=.35, lid=.35, tg=.8)]
for i, v in enumerate(P):
    M.pose({**B, **v}, .3 * i); q = {**B0, 'x': -3.1, 'ry': .2, 'y': -.6}; N.pose(q, .1); N.fc.draw(q, .1); SL.pose((2.9, -2.2, .6), (.5, .3, -.7 + i), .3); cam_set(cam, Vector((.8, -15, 4.6)), Vector((0, 0, 3.7)), 38, roll=0, shake=0, t=0); RG.set((0, -1, 4), (2.6, -13, 3.6), key=520, rim=1100, fill=260, side=1); SC.render.filepath = f'/home/claude/p36/out/so_{i}.jpg'; bpy.ops.render.render(write_still=True)
import cv2; cv2.imwrite('/home/claude/p36/out/sock.jpg', np.hstack([cv2.imread(f'/home/claude/p36/out/so_{i}.jpg') for i in range(4)]), [1, 88]); print('done', round(time.time() - t0, 1))
