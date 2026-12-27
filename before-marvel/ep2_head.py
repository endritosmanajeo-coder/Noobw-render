# ep2_head.py - light start for the page shots of film 2: the 3D program is not needed, so it is not loaded (saves 300 MB)
import sys, types
for n in ('bpy', 'OpenEXR', 'mathutils'):
    if n not in sys.modules: sys.modules[n] = types.ModuleType(n)
sys.modules['mathutils'].Vector = sys.modules['mathutils'].Matrix = None
sys.path[:0] = ['/home/claude/p44']
import pages as P
