# ---- the bedroom at night
PARK = []
[setattr(o_, 'visible_camera', False) for o_ in H['front']]; LMP = [(k, H[k], H[k].data.energy) for k in ('lamp', 'moon', 'fill', 'glow')]; H['hall'].data.energy = 0
def mood(k=.35, **kw): [setattr(o_.data, 'energy', e_ * kw.get(n, k)) for n, o_, e_ in LMP]
def show_front(on): [setattr(o, 'visible_camera', on) for o in H['front']]
def door(deg): H['door'].rotation_euler = (0, 0, math.radians(deg))
def lamp_to(L_, p, to, e, size=None): L_.location = p; L_.rotation_euler = (Vector(to) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); L_.data.energy = e; size and setattr(L_.data, 'size', size)
LS_ = {n_: light(k_, (0, -900, 0), 0, c_, s_, name=n_) for n_, k_, c_, s_ in (('key', 'AREA', (.60, .76, 1.0), 2.0), ('rim', 'AREA', (.45, .62, 1.0), 3.0), ('low', 'AREA', (1.0, .62, .34), 2.0), ('end', 'AREA', (.50, .68, 1.0), 3.0), ('sky', 'AREA', (.42, .58, .95), 4.0), ('warm', 'AREA', (1.0, .70, .38), 1.2))}
for q_ in LS_.values(): q_.visible_camera = False
def lgt(n, p, to, e, size=None, col=None): lamp_to(LS_[n], p, to, e, size); col and setattr(LS_[n].data, 'color', col)
def park():
    N.root.matrix_parent_inverse = Matrix(); N.root.location = (0, -900, 0); N.free(); [setattr(q_.o, 'hide_render', False) for d_ in (N.arm, N.slv) for q_ in d_.values()]; RG.off(); FACEL.data.color = (.62, .74, 1.0); mood(); door(0); show_front(True); BL.set([], T=0.0); [f_() for f_ in PARK]; TRK.clear(); FACEL.data.energy = WARM.data.energy = EYE.data.energy = 0; [setattr(q_.data, 'energy', 0) for q_ in LS_.values()]
def nsit(T, v, x=2.0, y=2.5, z=1.52):
    """he sits on his bed, legs in front of him"""
    [setattr(q_.o, 'hide_render', False) for d_ in (N.arm, N.slv) for q_ in d_.values()]; q = {**B0, **dict(lL=1.50, lR=1.50, kL=.12, kR=.12, aL=.75, aR=.75, eL=.9, eR=.9, x=x, y=y, z=z), **v}; N.T = T; N.pose(q, T); N.fc.draw(q, T); return q
for n_, e_ in (('bulb', .10), ('glowstar', .10)):
    m_ = D.materials.get('bd_' + n_) or D.materials.get(n_)
    if m_: m_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = e_
# ---- a hallway that is much too long: it goes away from the door exactly in the direction in which he looks
import bedroom as BD; HM_ = H['mats']; POV = Vector((1.5, 2.9, 4.75)); DR = Vector((-8.2, -2.55, 0)); _u = (DR - Vector((POV.x, POV.y, 0))).normalized(); HA = math.atan2(_u.y, _u.x); CC = Matrix.Translation(DR) @ Matrix.Rotation(HA, 4, 'Z'); CW_, CL_, CH_ = 4.7, 31.0, 11.7
[setattr(o_, 'hide_render', True) for o_ in D.objects if o_.name.startswith('bd_hall') and o_.type == 'MESH']
_wm0 = BD.wm
def _wm(side, s=0.0, z=0.0, d=0.0):
    if side == 'CL': return CC @ BD.T(s, CW_ / 2 - d, z)
    if side == 'CR': return CC @ BD.T(-s, -CW_ / 2 + d, z, rz=PI)
    if side == 'CE': return CC @ BD.T(CL_ - d, s, z, rz=-PI / 2)
    return _wm0(side, s, z, d)
def hpos(a, b=0.0, z=0.0): return CC @ Vector((a, b, z))                                  # a = how far down the hallway, b = to the left
def _hallway():
    BD.wm = _wm; m = HM_; old = set(D.objects); K = BD.Kit('lh'); a0 = -4.0; seg = [(a0 + 6 * i, a0 + 6 * (i + 1)) for i in range(6)]
    for sd in ('CL', 'CR'):
        sg = 1 if sd == 'CL' else -1; rr = [tuple(sorted((sg * p, sg * q))) for p, q in seg]; rr = [(p, min(q, CL_) if sg > 0 else q) for p, q in rr]; BD.wall(K, sd, m['hallwall'], [(p, q, 0, CH_) for p, q in rr], 1); BD.wainscot(K, sd, rr, m); [K.add(BD.mold([(x_, z_ - 10.5 + CH_) for x_, z_ in BD.CROWN], q - p), m['cream'], _wm(sd, (p + q) / 2)) for p, q in rr]
    BD.wall(K, 'CE', m['hallwall'], [(-CW_ / 2, CW_ / 2, 0, 2.6), (-CW_ / 2, CW_ / 2, 7.4, CH_), (-CW_ / 2, -1.15, 2.6, 7.4), (1.15, CW_ / 2, 2.6, 7.4)], 1); BD.wainscot(K, 'CE', [(-CW_ / 2, CW_ / 2)], m); L = CL_ - a0
    K.add(BD.flat([(a0, -CW_ / 2, .012), (CL_, -CW_ / 2, .012), (CL_, CW_ / 2, .012), (a0, CW_ / 2, .012)], [(0, 0), (0, L / 17), (CW_ / 17, L / 17), (CW_ / 17, 0)]), m['floor'], CC); K.add(BD.flat([(a0, CW_ / 2, CH_), (CL_, CW_ / 2, CH_), (CL_, -CW_ / 2, CH_), (a0, -CW_ / 2, CH_)], [(0, 0), (L, 0), (L, CW_), (0, CW_)]), m['plaster'], CC)
    for i in range(6): K.add(BD.flat([(1 + 5 * i, -1.25, .03), (6 + 5 * i, -1.25, .03), (6 + 5 * i, 1.25, .03), (1 + 5 * i, 1.25, .03)], [(0, 0), (0, 1.0), (1, 1.0), (1, 0)]), m['runner'], CC)
    for sd, s in (('CL', 6.5), ('CR', -12.5), ('CL', 20.0)):                              # doors that are always shut
        BD.casing(K, sd, s - 1.6, s + 1.6, 7.0, m['cream']); K.add(BD.rbox(3.2, .12, 7.0, .02, 1), m['oak'], _wm(sd, s, 3.5, .02)); BD.knob(K, m['brass'], _wm(sd, s + 1.2, 3.2, .08))
        for zz, hh in ((1.7, 2.2), (5.0, 3.2)): K.add(BD.rbox(2.3, .08, hh, .04, 1), m['wood'], _wm(sd, s, zz, .10))
    for sd, s, w, h in (('CR', -4.6, 1.3, 1.6), ('CL', 12.8, 1.5, 1.2), ('CR', -19.0, 1.2, 1.7)): BD.pictureframe(K, _wm(sd, s, 5.7), w, h, m['brass'], m['lake'])
    for sx in (-1.15, 1.15): K.add(BD.rbox(.2, .16, 5.0, .03, 1), m['cream'], _wm('CE', sx, 5.0, .04))
    for z_ in (2.55, 7.45, 5.0): K.add(BD.rbox(2.6, .16 if z_ != 5.0 else .1, .2 if z_ != 5.0 else .1, .03, 1), m['cream'], _wm('CE', 0, z_, .04))
    K.add(BD.rbox(.1, .1, 4.8, .02, 1), m['cream'], _wm('CE', 0, 5.0, .04)); K.make(); BD.wm = _wm0; out = [o_ for o_ in D.objects if o_ not in old]; bpy.context.view_layer.update()
    for o in out:                                                                          # nothing of the hallway stands in his room
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(-8.42, 0, 0), plane_no=(1, 0, 0), clear_outer=True); bm.to_mesh(o.data); bm.free()
    g = mat('#9fc0ff', 1.0); g.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (.26, .42, .80, 1); g.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .55; pn = obj('lh_sky', None, (0, 0, 0)) if False else None; me = D.meshes.new('lh_sky'); me.from_pydata([tuple(hpos(CL_ + .5, s_ * 1.4, z_)) for s_, z_ in ((-1, 2.3), (1, 2.3), (1, 7.7), (-1, 7.7))], [], [(0, 1, 2, 3)]); me.materials.append(g); pn = D.objects.new('lh_sky', me); bpy.context.scene.collection.objects.link(pn); return out + [pn], g
HWO, HSKY = _hallway(); print('hallway', len(HWO), round(time.time() - t0, 1), flush=True)
