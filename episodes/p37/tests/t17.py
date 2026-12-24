import sys; sys.argv = ['shots.py', 'none', '0', '0', '240']
exec(open('/home/claude/p37/shots.py').read())
frame(round((CUT['b3'] + 1.2) * 24) / 24, P + '/build/b3.jpg')
print("SHOE", [(round(o.matrix_world.translation.x,2), round(o.matrix_world.translation.y,2), round(o.matrix_world.translation.z,2)) for o in SHOES], len(SHOEP), MB.o if hasattr(MB,"o") else [k for k in vars(MB)])
print('CAM', cam.location, 'BP', BP); print('MB', [k for k in vars(MB)], type(getattr(MB, 'o', None)))
