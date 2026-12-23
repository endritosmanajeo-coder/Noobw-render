# nighttown.py - 23 Dec 2026: THE TOWN OF THE ROPES. An old crooked town in a valley, at night, after rain. New set, nothing of the sunny street (bigtown.py) is used except the shape of the hills.
#   import nighttown as NT;  H = NT.build()                 street along +y (-34 .. 118), house fronts at x = -11.3 / 11.3, round place at (0, 8), gate tower with a clock at y = 118
#   NT.power(H, k, what='all'|'lamps'|'windows', i=None)    0..1;   NT.blackout(H, T, times)   groups go out from the tower to the camera;   NT.flash(H, k)   lightning above the clouds
#   NT.crush(H, k, point, t)   a fingertip lands on roof k (k in H['crush']);   NT.bend(H, i, k)   street lamp i;   NT.shutter(H, t)   green shutters of H['window'];   NT.tick(H, T)   smoke, water
#   H['ropes'] = [(x, y, z_end)], number 0 is Noob W's rope;   H['lampdata']() -> [(position, colour, power, radius)] of the burning lamps;   NT.home(H) = everything as at the start
import math, random, time
import numpy as np
import bpy
from mathutils import Vector, Matrix
import bigtown as BT
from nighttown_kit import *
import nighttown_tex as X, nighttown_street as ST, nighttown_house as HO, nighttown_props as PR, nighttown_fx as FX
from nighttown_fx import crush, bend, shutter

MOON = Vector((-.35, .80, .48)).normalized(); MOONC = (.62, .76, 1.0)
SKY, SUN = 1.55, 1.35                                    # strength of the sky and of the moon
# ---------------------------------------------------------------- the houses: 0..11 left, 12..24 right. crush = its roof can be hit
PLAN = [
    dict(side=-1, y=(-34, -22.5), kind='G', fl=[6.4, 5.6, 5.0], col=('#a9b0a4', '#8b958c'), roof='brown', shut='#59687a', chim=[.24]),
    dict(side=-1, y=(-22.5, -11), kind='E', walls=['plaster', 'timber', 'timber'], col=('#cdb98f', '#ad966c'), roof='rust', dorm=[-.2, .22], chim=[-.32], ground='gate'),
    dict(side=-1, y=(-11, .5), kind='G', gable='step', fl=[6.6, 5.5, 5.3], walls=['plaster', 'brick', 'brick'], col=('#8f8a7c', '#746f63'), roof='slate', trim='stone', ground='shop:clock', shopc='#2b4a45', sign=3, chim=[-.24], ori=(1, 2), oric='#54605a'),
    dict(side=-1, y=(.5, 13), kind='E', ground='arcade', fl=[6.9, 5.6, 5.0], jet=[.1, .4], walls=['plaster', 'plaster', 'timber'], col=('#bb8c78', '#9a6a5a'), roof='rust', ori=(1, 2), dorm=[-.22, .22], chim=[.32]),
    dict(side=-1, y=(15.2, 26), kind='E', walls=['ashlar', 'timber', 'timber'], fl=[6.6, 5.5, 5.2], col=('#d8c7a0', '#bca982'), roof='slate', dorm=[-.30], chim=[.34], sign=0, crush=True),
    dict(side=-1, y=(36, 46.5), kind='G', fl=[6.4, 5.4], col=('#a9b0a4', '#8b958c'), roof='brown', shut='#55697c', chim=[.25], balc=(1, 1)),
    dict(side=-1, y=(46.5, 58.5), kind='E', fl=[6.6, 5.8], jet=[.5], col=('#c9ab7c', '#b08f62'), roof='rust', dorm=[.30], chim=[-.34], sign=2, crush=True, pitch=52),
    dict(side=-1, y=(58.5, 69), kind='G', gable='bell', fl=[6.6, 5.6, 5.0], col=('#93a3a8', '#76878e'), roof='slate', trim='stone', chim=[.24]),
    dict(side=-1, y=(71.2, 82), kind='E', walls=['ashlar', 'timber', 'timber'], col=('#cbb893', '#ab9670'), roof='brown', dorm=[-.22, .22], chim=[.34], ori=(1, 0)),
    dict(side=-1, y=(82, 92.5), kind='G', gable='step', walls=['ashlar', 'ashlar', 'ashlar'], tint=(.95, .92, .85), roof='slate', trim='stone', chim=[-.24]),
    dict(side=-1, y=(92.5, 104.5), kind='E', col=('#bb8c78', '#9a6a5a'), roof='rust', shut='#46543f', dorm=[0.0], chim=[.32]),
    dict(side=-1, y=(104.5, 117.6), kind='G', walls=['plaster', 'timber', 'timber'], fl=[6.6, 5.6, 5.6], col=('#d8c7a0', '#bca982'), roof='brown', chim=[.24]),
    dict(side=1, y=(-34, -21), kind='E', col=('#c9ab7c', '#b08f62'), roof='slate', shut='#5b3b36', dorm=[-.2, .2], chim=[.3]),
    dict(side=1, y=(-21, -10), kind='G', gable='bell', fl=[6.6, 5.6, 5.2], col=('#93a3a8', '#76878e'), roof='brown', trim='stone', chim=[.24]),
    dict(side=1, y=(-10, 2), kind='E', walls=['plaster', 'plaster', 'timber'], fl=[6.6, 5.4, 5.0], col=('#c2a57b', '#a28559'), roof='slate', ground='shop:bread', shopc='#5a2f2a', sign=2, signx=-4.4, dorm=[-.24, .24], chim=[.34], balc=(1, 1)),
    dict(side=1, y=(2, 14), kind='G', fl=[6.6, 5.7, 5.2], walls=['plaster', 'timber', 'timber'], col=('#d3c3a0', '#b7a47e'), roof='rust', dad=(1, 0), chim=[-.25], lean=(.12, .10)),
    dict(side=1, y=(14, 25), kind='E', fl=[6.4, 5.4, 5.2], col=('#93a3a8', '#76878e'), roof='slate', shut='#7a3d35', dorm=[.30], chim=[-.34], trim='stone', sign=1, crush=True),
    dict(side=1, y=(27.2, 38), kind='E', fl=[6.8, 5.6, 5.0], walls=['ashlar', 'plaster', 'timber'], col=('#c9ab7c', '#b08f62'), roof='rust', dorm=[-.30], chim=[.34], ori=(1, 2), oric='#5a4a3c', crush=True),
    dict(side=1, y=(38, 48.5), kind='G', gable='step', fl=[6.4, 5.6, 5.4], walls=['ashlar', 'brick', 'brick'], roof='slate', trim='stone', ori=(1, 0), chim=[-.24]),
    dict(side=1, y=(48.5, 60), kind='E', fl=[6.6, 5.6, 5.0], col=('#bb8c78', '#9a6a5a'), roof='brown', shut='#4f5d6a', dorm=[.30], chim=[-.34], sign=4, crush=True),
    dict(side=1, y=(62.2, 73), kind='G', gable='bell', fl=[6.6, 5.6, 5.2], col=('#d3c3a0', '#b7a47e'), roof='slate', trim='stone', balc=(1, 1), chim=[.24]),
    dict(side=1, y=(73, 84), kind='E', walls=['plaster', 'timber', 'timber'], col=('#cdb98f', '#ad966c'), roof='rust', dorm=[-.2, .22], chim=[.34]),
    dict(side=1, y=(84, 95), kind='G', gable='step', walls=['plaster', 'brick', 'brick'], col=('#a9b0a4', '#8b958c'), roof='brown', trim='stone', chim=[.24]),
    dict(side=1, y=(95, 106), kind='E', col=('#93a3a8', '#76878e'), roof='slate', shut='#6b4a3a', dorm=[.0], chim=[-.3]),
    dict(side=1, y=(106, 117.6), kind='G', walls=['ashlar', 'timber', 'timber'], fl=[6.6, 5.6, 5.4], col=('#d8c7a0', '#bca982'), roof='rust', chim=[-.24]),
]
DAD = 15                                                                       # the house with the green shutters
LAMPS = [(7.95, 21.3), (-7.95, 13.9), (-7.95, -4.6), (7.95, -10.8), (-7.95, 37.4), (7.95, 41.5), (-7.95, 58.5), (7.95, 63.0), (-7.95, 81.5), (7.95, 86.0), (-7.95, 104.0), (7.95, 108.0), (-7.95, -22.0), (7.95, -26.0)]        # x, y; number 0 is the one the finger bends
WIRELAMPS = [(3.0, -1.2, 18.3, 17.6, .62), (19.2, 23.6, 17.8, 18.4, .36), (47.8, 44.0, 14.2, 18.6, .60), (61.5, 66.5, 18.6, 17.4, .38), (79.0, 84.0, 17.8, 18.0, .58), (98.5, 97.0, 18.2, 18.0, .42)]                                    # y left, y right, z left, z right, part of the way
WIRES = [(-9, -14, 17.2, 18.2, 1.4), (9.6, 16.8, 20.2, 19.6, 1.8), (22.8, 13.0, 17.4, 18.8, 1.2), (37.2, 33.6, 13.4, 19.0, 1.5), (52.4, 57.2, 13.6, 18.4, 1.3), (57.6, 50.6, 13.2, 17.6, 1.1), (74.4, 70.4, 18.2, 18.8, 1.5), (90.6, 92.8, 18.6, 17.4, 1.2), (108.4, 104.6, 18.8, 18.2, 1.3)]
# ropes in the street: x, y, end over the ground, kind (f0..f3 fence, r ring, d dashed ring), board, turn of the board
STREET = [(1.6, 8.0, 2.1, 'r', None, 0), (-5.0, 4.6, 3.0, 'f3', 0, .25), (5.3, 12.9, 4.4, 'f1', 4, -.30), (-5.4, 19.2, 2.6, 'f2', 1, .2), (4.7, 26.4, 3.6, 'f0', 2, -.2), (-2.4, 30.2, 5.2, 'd', None, 0), (-5.6, 39.6, 3.2, 'f3', 3, .3), (2.6, 37.4, 4.6, 'r', None, 0), (5.5, 46.6, 2.2, 'f2', 0, -.2), (-4.6, 52.6, 4.2, 'f1', 4, .1), (8.55, 5.6, 3.6, 'f3', 5, -.7), (-8.5, -7.6, 3.4, 'f1', 2, .8), (4.2, -7.2, 2.4, 'f2', 3, -.4), (-3.4, -13.6, 4.8, 'f0', 0, .3),
          (8.5, 31.6, 5.4, 'f1', 1, -.8), (-8.5, 47.6, 4.6, 'f2', 2, .7), (8.5, 52.0, 3.0, 'f0', 3, -.7), (1.0, 59.4, 5.8, 'd', None, 0), (-5.2, 64.2, 3.0, 'f3', 1, .1), (5.0, 69.8, 4.2, 'f1', 0, -.1), (-1.4, 74.2, 5.0, 'r', None, 0), (-5.4, 78.6, 2.8, 'f2', 4, .2), (4.9, 81.2, 5.6, 'f0', 2, -.2), (.8, 90.2, 3.8, 'd', None, 0), (-4.8, 92.8, 4.4, 'f1', 3, .1), (5.2, 98.6, 3.2, 'f3', 1, -.2), (-1.8, 105.4, 5.0, 'f2', 0, 0), (3.6, 112.2, 4.0, 'f0', 4, 0), (-6.0, 111.0, 5.6, 'f1', 2, .2), (8.55, 74.6, 4.8, 'f2', 5, -.7),
          (-8.55, 69.8, 3.8, 'f3', 0, .7), (8.5, 94.0, 5.8, 'f1', 3, -.6), (-8.55, 88.0, 5.0, 'f0', 1, .7), (-1.2, -20.4, 5.0, 'r', None, 0), (5.0, -17.4, 3.2, 'f3', 1, -.2), (-5.8, -27.0, 4.6, 'f2', 4, .2), (3.0, -29.6, 5.4, 'f1', 0, 0), (-5.9, 28.6, 5.8, 'f3', 2, .5), (6.0, 57.8, 4.8, 'd', None, 0), (-8.55, 24.2, 4.2, 'f0', 3, .9), (8.5, 17.0, 5.2, 'f3', 0, -.9)]


def world(H):
    w = bpy.context.scene.world or D.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); L = nt.links.new; tc = nt.nodes.new('ShaderNodeTexCoord'); en = nt.nodes.new('ShaderNodeTexEnvironment'); en.image = image('nt_sky', X.sky(MOON)); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[0].default_value = 0; mx.inputs[7].default_value = (.36, .46, .62, 1); bg = nt.nodes.new('ShaderNodeBackground'); o = nt.nodes.new('ShaderNodeOutputWorld'); L(tc.outputs['Generated'], en.inputs[0]); L(en.outputs[0], mx.inputs[6]); L(mx.outputs[2], bg.inputs[0]); L(bg.outputs[0], o.inputs[0]); bg.inputs[1].default_value = SKY; H['sky'] = (mx, bg)
    try: w.cycles.sampling_method = 'NONE'
    except Exception as e: print(e)
    s = H['sun'] = light('SUN', (0, 0, 60), SUN, MOONC, 1, name='nt_moon'); s.data.angle = rad(1.4); s.rotation_euler = (-MOON).to_track_quat('-Z', 'Y').to_euler(); f = H['flash'] = light('SUN', (0, 0, 80), 0, (.72, .84, 1.0), 1, name='nt_flash'); f.data.angle = rad(38); f.rotation_euler = Vector((.10, -.42, -1)).to_track_quat('-Z', 'Y').to_euler(); f.hide_render = True


# ---------------------------------------------------------------- light switches
def _set(e, k):
    """one lamp"""
    e['k'] = k = float(k)
    if e['light']: e['light'].data.energy = e['W'] * k; e['light'].hide_render = k < .004
    if e['o'] is not None and e.get('own', True): e['o']['lit'] = k; e['o'].update_tag()
def power(H, k, what='all', i=None):
    """k = 0..1. what = 'lamps' (i = lamp number), 'windows' (i = house number) or 'all' (i = group of the blackout, 0 = at the tower)"""
    if what in ('all', 'lamps'):
        for j, e in enumerate(H['lamps']):
            if i is None or (what == 'lamps' and i == j) or (what == 'all' and e['g'] == i): _set(e, k)
    if what in ('all', 'windows'):
        for j, o in H['win'].items():
            if i is None or (what == 'windows' and i == j) or (what == 'all' and H['wing'][j] == i): o['lit'] = float(k); o.update_tag()
        for b in H['back']:
            if i is None or (what == 'all' and b['g'] == i): b['glass']['lit'] = float(k) * b['lit']; b['glass'].update_tag()
def _flick(u, a=0.0):
    """brightness u seconds after the power failed: a short flicker, then dark"""
    u -= a
    if u <= 0: return 1.0
    for t, v in ((.035, .15), (.075, .85), (.11, .10), (.15, .55), (.20, .22)):
        if u < t: return v
    return max(0.0, .22 * math.exp(-(u - .20) / .05) - .01)
def blackout(H, T, times):
    """times = events.lights_off of the timeline (11 numbers): group i fails at times[i], the group at the tower first"""
    n = len(times); g = lambda q: min(n - 1, int(q * n / GROUPS))
    for j, e in enumerate(H['lamps']): _set(e, _flick(T - times[g(e['g'])], .05 * ((j * 7) % 5) / 4))
    for j, o in H['win'].items(): o['lit'] = _flick(T - times[g(H['wing'][j])], .05 * ((j * 3) % 5) / 4); o.update_tag()
    for j, b in enumerate(H['back']): b['glass']['lit'] = b['lit'] * _flick(T - times[g(b['g'])], .06 * ((j * 5) % 7) / 6); b['glass'].update_tag()
GROUPS = 11
def _group(y): return int(min(GROUPS - 1, max(0, (120 - y) / (120 + 14) * GROUPS)))
def flash(H, k):
    """lightning above the clouds: 0 = night, 1 = the strongest moment"""
    k = float(k); mx, bg = H['sky']; mx.inputs[0].default_value = .62 * min(1, k); bg.inputs[1].default_value = SKY * (1 + 1.5 * k); H['flash'].data.energy = 5.5 * k; H['flash'].hide_render = k < .004
def lampdata(H): return [(tuple(e['light'].matrix_world.translation) if e.get('moved') else tuple(e['p']), e['col'], e['W'] * e['k'], e['r']) for e in H['lamps'] if e['k'] > .01 and e['light']]
def tick(H, T):
    """slow things: smoke, water in the gutters. Call it once per picture"""
    H['m']['_flow'].default_value = -.10 * T; cam = bpy.context.scene.camera; c = cam.location if cam else Vector((0, -40, 20))
    for o, p, ph, a, j in H.get('smoke', []):
        u = (T * .11 + ph) % 1.0; q = Vector(p) + Vector((u * 3.4 + .55 * math.sin(6 * u + a), -u * 2.6 + .4 * math.sin(5 * u + 2 * a), 8.2 * u ** .8)); o.location = q; s = .34 + 2.1 * u ** .9; o.scale = (s, s, s); o.data = H['puffme'][min(5, int(u * 6))]; d = q - c; o.rotation_euler = (0, 0, math.atan2(d.y, d.x) - PI / 2)
def wires(H, on, y0=-99, y1=199):
    """hide (on = False) the wires and wire lamps between y0 and y1 when the hand has to pass"""
    for w in H['wires']:
        if y0 <= w['y'] <= y1:
            w['o'].hide_render = not on
            if 'lamp' in w: w['lamp']['o'].hide_render = not on; w['lamp']['light'].hide_render = not on


# ---------------------------------------------------------------- the ropes
def ropes(H, n=170):
    """places where nothing is in the way between the clouds and the end of the rope"""
    sc = bpy.context.scene; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); down = Vector((0, 0, -1)); r = random.Random(21); out, bad = [], []; W = [w['P'][:, :2] for w in H['wires']]
    def free(x, y, z, R=.55):
        for P in W:
            a, b = P[:-1], P[1:]; d = b - a; t = np.clip(((np.array((x, y)) - a) * d).sum(1) / np.maximum((d * d).sum(1), 1e-9), 0, 1);
            if np.hypot(*(a + d * t[:, None] - (x, y)).T).min() < .75: return False
        for i in range(9):
            a = i * PI / 4; q = (0 if i == 8 else R); o = Vector((x + q * math.cos(a), y + q * math.sin(a), 160)); hit, loc, *_ = sc.ray_cast(dg, o, down, distance=160 - z)
            if hit: return False
        return True
    for x, y, z, *_ in STREET:
        if free(x, y, z + .05, .45): out.append((x, y, z))
        else: bad.append((x, y)); [out.append((x + a, y + b, z)) for a, b in [next(((a, b) for d in (.5, .9, 1.4) for a, b in ((d, 0), (-d, 0), (0, d), (0, -d)) if free(x + a, y + b, z + .05, .45)), (0, 0))]]
    c = 0
    while len(out) < n and c < 6000:
        c += 1; k = r.random(); s_ = r.choice((-1, 1))
        if k < .52: x, y = s_ * r.uniform(24.6, 35.0), r.uniform(-34, 122)
        elif k < .70: x, y = s_ * r.uniform(49, 57), r.uniform(-40, 130)
        elif k < .90: x, y = s_ * r.uniform(66, 150), r.uniform(-60, 220)
        else: x, y = r.uniform(-40, 40), r.uniform(134, 230)
        if min(math.hypot(x - a, y - b) for a, b, _ in out) < (6.5 if k < .7 else 13): continue
        z = H['farz'](x, y) + r.uniform(1.6, 6.0)
        if free(x, y, z): out.append((x, y, z))
    H['ropes'] = out; print(f'ropes {len(out)}, moved {len(bad)}: {bad}', flush=True); return out


def build(parts=None, log=True, back=True):
    t0 = time.time(); P = set((parts or 'all').split(',')); al = 'all' in P; on = lambda q: al or q in P
    H = dict(m={}, lamps=[], wires=[], trees=[], win={}, house={}, back=[], spots=[], smoke_pts=[], alley=[], smoke=[], doors={}, cars=[]); m = H['m']; ST.mats(m); HO.mats(m); PR.mats(m); world(H); H['farz'] = PR.gz
    marks = [dict(r='ring', d='dash').get(k) and (dict(r='ring', d='dash')[k], x, y, 1.55, ('#e9e4d2', '#d8b83e', '#d0482f')[i % 3] if i else '#efe9d8', i * .7) for i, (x, y, z, k, b, t) in enumerate(STREET)]; marks = [q for q in marks if q] + [('words', 1.6, 8.0 - 2.75, 1.45, '#efe9d8', 0), ('words', -2.4, 27.2, 1.6, '#d8b83e', .1), ('words', 2.6, 34.4, 1.6, '#e9e4d2', -.12), ('cross', 1.0, 59.4, .8, '#d0482f', .3), ('cross', -2.4, 30.2, .8, '#d0482f', 0)]
    if on('street'): ST.ground(H, marks)
    if on('houses'):
        for k, sp in enumerate(PLAN):
            if not al and 'few' in P and not -12 < sp['y'][0] < 50: continue
            HO.House(H, k, sp).build()
    if log: print(f'houses {time.time() - t0:.1f}s', flush=True)
    if on('tower'): PR.tower(H); PR.town_wall(H)
    if on('street'): alleys_and_lamps(H, on)
    if on('props'): props(H)
    if on('back'): behind(H)
    lights(H)
    if on('ropes'): ropes(H)
    if on('street'): ST.leaves(H, m, near=[(-8.6, 31), (-7, 28), (-9, 34)])
    if on('smoke'): PR.smoke(H, sorted(H['smoke_pts'], key=lambda p: abs(p[1] - 20))[1:22:2])
    FX.prepare(H, PLAN, DAD); H['lampdata'] = lambda: lampdata(H); H['wing'] = {j: _group(H['house'][j]['y'] if j in H['house'] else (14, 70, 26, 61)[j - 200] if 200 <= j < 204 else 118) for j in H['win']}
    for e in H['lamps']: e['g'] = _group(e['p'].y)
    for b in H['back']: b['g'] = _group(b['xy'][1])
    power(H, 1.0); tick(H, 0.0)
    if log: print(f'nighttown {time.time() - t0:.1f}s, {len(D.objects)} objects, {len([e for e in H["lamps"] if e["light"]])} lamps', flush=True)
    return H


def alleys_and_lamps(H, on):
    if on('houses'): [PR.alley(H, s, a, b, k=i) for i, (s, a, b) in enumerate(((-1, 13, 15.2), (-1, 69, 71.2), (1, 25, 27.2), (1, 60, 62.2)))]
    if on('garden') or on('houses'): PR.garden(H)
    for x, y in LAMPS: PR.street_lamp(H, x, y, 900)
    wall = lambda s, y, z: (s * (10.95 if z < 12 else 10.35), y, z)
    for a, b, za, zb, u in WIRELAMPS: PR.hang_lamp(H, wall(-1, a, za), wall(1, b, zb), u, power=720)
    for a, b, za, zb, sag in WIRES: PR.wire(H, wall(-1, a, za), wall(1, b, zb), sag)


def props(H):
    m = H['m']; K = Kit('props'); A = at(K); z = .42; r = random.Random(17)
    for i, (x, y, ze, k, b, t) in enumerate(STREET):                                                          # fences and boards
        g = .42 if abs(x) > 7.3 else float(ST.height(x, y)); R = 1.45 if abs(x) < 7.4 else 1.25
        if k[0] == 'f': PR.fence(H, A, x, y, g, R, int(k[1]), i)
        if b is not None: sx = -1 if x > 0 else 1; q = (x + sx * (R + .35) * (.75 if abs(x) < 7.4 else .3), y - R - .15); PR.board(H, A, q[0], q[1], .42 if abs(q[0]) > 7.3 else float(ST.height(*q)), t, b, 2.2, 2.0, r.gauss(0, .05))
    PR.board(H, A, 3.95, 9.75, 0, -.16, 0, 2.9, 2.35, .035); PR.board(H, A, -4.35, 27.6, 0, .12, 3, 2.2, 1.9, -.05); PR.board(H, A, 4.7, 38.2, 0, -.2, 1, 2.2, 1.9, .05); PR.board(H, A, 3.0, 60.2, 0, -.1, 0, 2.2, 1.9, .05); PR.board(H, A, .8, 74.9, 0, 0, 3, 2.2, 1.9, .05); PR.board(H, A, 2.8, 90.8, 0, 0, 1, 2.2, 1.9, 0); PR.board(H, A, 8.6, 58.6, .42, -.5, 2, 2.0, 1.9, 0); PR.board(H, A, .9, -21.0, 0, 0, 4, 2.2, 1.9, 0)
    PR.bicycle(H, A, 8.52, 21.0, z, PI / 2, .16); PR.bin_(H, A, -10.3, 14.1, z, .3); PR.bin_(H, A, -9.5, 15.3, z, 1.3, lid=1); PR.bin_(H, A, 10.2, 25.6, z, .3); PR.bin_(H, A, 10.3, -9.4, z, .3); PR.bin_(H, A, -10.4, 45.8, z, .3)
    for x, y, zz, rz, s in ((-10.25, -.2, z, .15, 1.0), (-10.35, .0, z + 1.5, -.2, .8), (-9.0, -.7, z, .5, .8), (10.2, 1.6, z, .1, 1.0), (10.1, 13.6, z, -.2, .9), (10.35, 13.8, z + 1.35, .25, .7), (-10.3, 36.6, z, .1, 1.0), (10.3, 39.0, z, .2, 1.0), (10.2, 37.6, z, -.3, .8)): PR.crate(H, A, x, y, zz, rz, s)
    PR.barrel(H, A, 10.25, 3.1, z, 0); PR.barrel(H, A, -10.4, 16.6, z, 1); PR.barrel(H, A, -10.35, 25.0, z, 2); PR.barrel(H, A, 10.3, 47.4, z, 2)
    PR.firewood(H, A, -11.0, 18.6, z, PI / 2, 6, 6); PR.firewood(H, A, 11.0, 31.2, z, -PI / 2, 6, 5); PR.broom(H, A, 10.55, 10.6, z, -PI / 2, .16); PR.handcart(H, A, -9.2, -14.2, z, .25); PR.handcart(H, A, 9.0, 34.6, z, 2.9); PR.bench(H, A, -10.1, 41.2, z, PI / 2); PR.bench(H, A, 10.1, -14.6, z, -PI / 2); PR.bench(H, A, 9.9, 44.0, z, -PI / 2)
    for x, y, k in ((10.3, 9.6, 0), (10.35, 5.0, 0), (-10.3, 22.9, 1), (-10.3, 19.9, 1), (10.35, 20.7, 0), (-10.3, 39.2, 1), (10.4, 29.4, 0), (-10.4, -12.0, 1), (10.4, -4.0, 0), (10.4, -2.2, 0)): PR.pot(H, A, x, y, z, r.uniform(.8, 1.1), k)
    K.make()
    if 15 in H['house']: PR.poster(H, 15, -4.1, 3.7, 0, 1.25, .03) if False else None; PR.poster(H, 16, 3.0, 3.9, 0, 1.2, .04); PR.poster(H, 16, 1.75, 3.5, 1, 1.0, -.05); PR.poster(H, 4, -3.55, 3.8, 0, 1.2, -.03); PR.poster(H, 4, 3.6, 3.5, 3, 1.0, .06); PR.poster(H, 5, 3.4, 3.7, 2, 1.0, .02); PR.poster(H, 14, -5.4, 3.6, 0, 1.1, 0.02)


def behind(H):
    """second and third rows (the same houses once more), gardens, forest, hills"""
    r = random.Random(33); ks = [k for k in H['house']]; g = PI / 2
    def put_(k, x, y, rz): PR.copy_house(H, k, x, y, rz, 1.0 if r.random() < .8 else .0)
    for s in (-1, 1):
        y = -30.0; i = 0
        while y < 116: k = ks[(i * 7 + (3 if s < 0 else 11)) % len(ks)]; w = H['house'][k]['W']; put_(k, s * 42.6, y + w / 2, s * g) if (i * 5 + s) % 6 != 0 else None; y += w + r.choice((.4, .6, 3.5)); i += 1
        y = -24.0; i = 0
        while y < 108: k = ks[(i * 5 + (8 if s < 0 else 1)) % len(ks)]; w = H['house'][k]['W']; put_(k, s * (65 + r.uniform(0, 3)), y + w / 2, -s * g + r.uniform(-.08, .08)); y += w + r.choice((1.5, 5, 9)); i += 1
        for x, y, a in ((88, 22, .5), (96, 70, -.4), (84, -34, .2), (110, 118, .3), (18, 150, 1.6), (22, 172, 1.4), (70, 138, .8), (128, 40, .1), (100, 170, .6)): put_(ks[int(x * 3 + y) % len(ks)], s * x * (1 + .03 * s), y + 3 * s, (-s * g + a * s))
    for i, (x, y) in enumerate(((-7.2, -47.5), (7.6, -48.5), (-20.8, -46.5), (21.4, -47.0))): put_(ks[(i * 5 + 2) % len(ks)], x, y, PI + r.uniform(-.05, .05))
    PR.yards(H, [(s * 34.6, y, s * 24.6, y + r.uniform(-1, 1), r.uniform(2.6, 3.8)) for s in (-1, 1) for y in (-22, -9, 4, 17, 47, 60, 73, 86, 99, 111)] + [(s * 35.4, a, s * 35.4, b, 3.0) for s in (-1, 1) for a, b in ((-30, 14), (20, 62), (70, 116))])
    for i, (x, y, s) in enumerate(((-29, -14, 1.0), (30, -2, 1.1), (-30, 9, .9), (29, 22, 1.0), (-28.5, 53, 1.1), (30.5, 40, .95), (29, 55, 1.15), (-30, 68, 1.0), (30, 80, 1.05), (-29, 92, 1.1), (29.5, 105, 1.0), (-53, 6, 1.0), (54, 30, 1.0), (-54, 62, 1.1), (53, 84, 1.0), (-15, 141, 1.2), (14, 146, 1.1), (-78, 40, 1.3), (80, 8, 1.2), (76, 60, 1.2), (-82, 90, 1.3), (-26, 178, 1.2), (30, 190, 1.2))): PR.tree(H, x, y, 1 + i % 3, s, i * 1.7)
    PR.hills(H)


def lights(H):
    """lights for the lanterns on the walls, in the arcade, shops, alleys and in the gate"""
    W = dict(wall=(150, .16, (1, .60, .27)), hall=(420, .30, (1, .62, .30)), shop=(240, .6, (1, .72, .42)), alley=(330, .25, (1, .58, .25)), gate=(1500, .4, (1, .60, .27)))
    for kind, p, k in H['spots']:
        w, rr, c = W[kind]; o = H['house'][k]['lantern'] if k in H['house'] else H['tower']['lantern'] if k == 99 else next((a['lantern'] for a in H['alley'] if a['h'].k == k), None)
        if kind == 'shop': e = PR.lampobj(H, None, kind, p, w, rr, c)
        else: e = PR.lampobj(H, o, kind, p, w, rr, c, light_=kind != 'wall' or -14 < p[1] < 62)


def home(H):
    """everything back as it was"""
    power(H, 1.0); flash(H, 0); FX.home(H); wires(H, True)
