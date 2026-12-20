import sys, math; sys.path.insert(0, '/home/claude/bl')
from studio import *; import facekit as FK
SC = reset_scene((260, 260), 4); SC.view_settings.view_transform = 'AgX'
sky_world(0.7); sun(3.0, 40, 200)
N = Char('noobw', dict(shirt='#0d69ac', pants='#4b974b', logo='W', phones=True, face='smile'))
OLDC = Char('old', dict(skin='#e0ac69', shirt='#7f8c8d', pants='#2c3e50', arms='shirt', hair='glb:gpa', hairc='#d9d9d9', face='grandpa')); OLDC.place(0, 0, -50)
cam = make_cam()
T = [dict(eyes='neutral', mouth='smile'), dict(eyes='blink', mouth='X'), dict(eyes='happy', mouth='grin', extras=('blush',)), dict(eyes='scared', mouth='gasp', brows='brow_worried', extras=('sweat',)),
     dict(eyes='shocked', mouth='scream', brows='brow_raised', extras=('shock_lines',)), dict(eyes='sad', mouth='frown'), dict(eyes='teary', mouth='cry', brows='brow_worried', extras=('tear',)), dict(eyes='crying', mouth='cry', brows='brow_sad', extras=('tear_stream',)),
     dict(eyes='angry', mouth='frown', brows='brow_angry', extras=('anger',)), dict(eyes='determined', mouth='A'), dict(eyes='loving', mouth='smile', extras=('heart', 'blush')), dict(eyes='sparkle', mouth='grin', extras=('sparkles',)),
     dict(eyes='eyes_old', mouth='mouth_old_smile', brows='brow_old', extras=('wrinkles', 'moustache', 'crows_feet')), dict(eyes='eyes_old_teary', mouth='mouth_old_surprised', brows='brow_old', extras=('wrinkles', 'moustache', 'tear')),
     dict(eyes='eyes_young', mouth='smile', brows=None, extras=('freckles', 'cheeks')), dict(eyes='terrified', mouth='D', brows='brow_worried', extras=('shake_lines',))]
for i, kw in enumerate(T):
    N.pose(up=0.05, yaw=0.18 * math.sin(i)); FK.set_face(N, t=0.3, **kw)
    bpy.context.view_layer.update(); hp = N.head.matrix_world.translation
    cam_set(cam, hp + Vector((1.2, -3.6, 0.25)), hp + Vector((0, 0, 0.05)), 50)
    SC.render.filepath = f'/home/claude/p22/out/ft_{i:02d}.png'; bpy.ops.render.render(write_still=True)
print('OK')
