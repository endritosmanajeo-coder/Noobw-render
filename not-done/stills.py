import sys; sys.path.insert(0, '/home/claude/p46'); from nd import *; from words import word
def A():
    o, _ = raw(1080, 1920, 6, simple=1, gas=1.15, gastop=7.6, show=3, time=3.4, lev=-20, hu=-20, cx=7.5, cy=8.5, cz=30, tx=1.05, ty=1.15, fov=29.5); i = finish(o); i = word(i, 'DONE?', 390, 262, 180); return word(i, 'NOPE.', 640, 450, 225, (255, 92, 28), 5)
def B(): o, _ = raw(1080, 1920, 6, cx=13.5, cy=10.5, cz=27.5, tx=-.15, ty=1.25, tz=-1.0, fov=29.5, time=1.1); return finish(o)
if __name__ == '__main__': [cv2.imwrite(f'f/still_{k}.png', globals()[k]()) for k in sys.argv[1:]]
