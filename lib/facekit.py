"""facekit (2026-12-20): the GPT 6.3 face kit (4 transparent 4x4 sheets: eyes, mouths, brows+extras, old/young) turned into
expressive faces for our blocky characters. Every cell keeps its ORIGINAL size and centring (so huge scared eyes stay huge next to
neutral ones); each sheet has one scale onto our 512x512 face texture (same layout as studio.draw_face: eyes y~212, mouth y~350).
  import facekit as FK
  FK.set_face(ch, eyes='teary', mouth='cry', brows='brow_worried', extras=('tear_stream', 'blush'), look=(8, 0), t=T, blink=False)
  FK.set_face(ch, eyes='neutral', mouth=lipsync_shape_or_None, ...)      # mouth 'A'..'H','X' = talking shapes
Sheets live in /home/claude/assets/facekit/src (eyes.png, mouths.png, extras.png, old.png); slice once with FK.build()."""
import os, math, numpy as np
from PIL import Image

KIT = '/home/claude/assets/facekit'
NAMES = {
    'eyes': ['neutral', 'blink', 'happy', 'scared', 'shocked', 'sad', 'teary', 'crying', 'angry', 'determined', 'loving', 'sparkle',
             'suspicious', 'sleepy', 'terrified', 'dizzy'],
    'mouths': ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'X', 'smile', 'grin', 'frown', 'cry', 'scream', 'gasp', 'shy'],
    'extras': ['brow_neutral', 'brow_raised', 'brow_worried', 'brow_angry', 'brow_sad', 'brow_one', 'tear', 'tear_stream', 'sweat',
               'blush', 'anger', 'sparkles', 'shock_lines', 'heart', 'shake_lines', 'dizzy_stars'],
    'old': ['brow_old', 'eyes_old', 'eyes_old_smile', 'eyes_old_teary', 'wrinkles', 'crows_feet', 'smile_lines', 'moustache',
            'mouth_old_smile', 'mouth_old_surprised', 'eyes_young', 'freckles', 'cheeks', 'gold_sparkle', 'gold_swirl', 'glow_heart'],
    'kit2': ['lash_neutral', 'lash_blink', 'lash_happy', 'lash_scared', 'lash_sad', 'lash_teary',
             'L_A', 'L_B', 'L_C', 'L_D', 'L_E', 'L_F', 'L_G', 'L_H', 'L_X', 'L_smile']}
# eyes that already contain their own brows (don't stack a second pair)
OWN_BROWS = {'sad', 'determined', 'suspicious', 'lash_sad'}
# per item: (sheet scale onto the 512 canvas, centre x, centre y)
PLACE = {'eyes': (1.0, 256, 214), 'mouths': (0.5, 256, 352), 'brows': (0.8, 256, 138),
         'eyes_old': (1.0, 256, 214), 'eyes_old_smile': (1.0, 256, 214), 'eyes_old_teary': (1.0, 256, 214), 'eyes_young': (1.0, 256, 210),
         'brow_old': (0.8, 256, 140), 'wrinkles': (0.6, 256, 92), 'crows_feet': (1.05, 256, 214), 'smile_lines': (0.62, 256, 340),
         'moustache': (0.55, 256, 312), 'mouth_old_smile': (0.5, 256, 352), 'mouth_old_surprised': (0.5, 256, 352),
         'freckles': (0.9, 256, 292), 'kit2': (1.0, 256, 214),
         **{f'L_{k}': (0.42, 256, 352) for k in ('A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'X', 'smile')}, 'cheeks': (0.95, 256, 300), 'blush': (1.0, 256, 296), 'tear': (0.32, 0, 0), 'tear_stream': (0.8, 256, 0),
         'sweat': (0.45, 372, 150), 'anger': (0.4, 360, 112), 'sparkles': (0.5, 386, 118), 'heart': (0.4, 384, 126),
         'shock_lines': (1.25, 256, 214), 'shake_lines': (1.25, 256, 214), 'dizzy_stars': (0.9, 256, 62)}
SHEETS = {'eyes': 'eyes', 'mouths': 'mouths', 'extras': 'extras', 'old': 'old', 'kit2': 'kit2'}
GROW = 1.45                     # features 45% bigger than our old drawn faces (they read much better on a phone)

_CELL = {}
def build():
    """slice the 4 sheets into full cells (keeps transparency, size and centring) -> assets/facekit/<kind>/NN_name.png"""
    for kind in SHEETS:
        im = Image.open(f'{KIT}/src/{kind}.png').convert('RGBA'); W, H = im.size; os.makedirs(f'{KIT}/{kind}', exist_ok=True)
        for i, name in enumerate(NAMES[kind]):
            r, c = divmod(i, 4); cell = im.crop((round(c * W / 4), round(r * H / 4), round((c + 1) * W / 4), round((r + 1) * H / 4)))
            a = np.asarray(cell).copy(); a[..., 3][a[..., 3] < 10] = 0                       # kill faint halo specks
            Image.fromarray(a, 'RGBA').save(f'{KIT}/{kind}/{i:02d}_{name}.png')
    return True

def cell(kind, name):
    k = (kind, name)
    if k not in _CELL:
        p = f'{KIT}/{kind}/{NAMES[kind].index(name):02d}_{name}.png' if name in NAMES.get(kind, []) else None
        if p and os.path.exists(p):
            im = Image.open(p).convert('RGBA'); a = np.asarray(im)[..., 3]; ys, xs = np.where(a > 20)
            _CELL[k] = (im, (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else (0, 0, im.width, im.height))
        else: _CELL[k] = None
    return _CELL[k]

def find(name):
    for kind in ('eyes', 'mouths', 'extras', 'old', 'kit2'):
        if name in NAMES[kind]: return kind
    return None

def _paste(base, name, scale=None, cx=None, cy=None, dx=0.0, dy=0.0, alpha=1.0, top=None, flip=False):
    kind = find(name); c = cell(kind, name) if kind else None
    if c is None: return
    im, bb = c; sc, px, py = PLACE.get(name, PLACE['brows'] if name.startswith('brow_') else PLACE.get(kind, (1.0, 256, 256)))
    sc = scale or sc; cx = px if cx is None else cx; cy = py if cy is None else cy
    sc *= GROW; cx = 256 + (cx - 256) * GROW; cy = 250 + (cy - 250) * GROW; dx *= GROW; dy *= GROW   # bigger, more readable features
    if top is not None: top = 250 + (top - 250) * GROW
    w, h = max(1, int(im.width * sc)), max(1, int(im.height * sc)); s = im.resize((w, h), Image.LANCZOS)
    if flip: s = s.transpose(Image.FLIP_LEFT_RIGHT)
    if alpha < 1: a = np.asarray(s).copy(); a[..., 3] = (a[..., 3] * alpha).astype(np.uint8); s = Image.fromarray(a, 'RGBA')
    oy = cy - h / 2 if top is None else top - bb[1] * sc
    base.alpha_composite(s, (int(round(cx - w / 2 + dx)), int(round(oy + dy))))

def compose(eyes='neutral', mouth='X', brows='brow_neutral', extras=(), look=(0, 0), t=0.0, blink=False, tremble=0.0):
    base = Image.new('RGBA', (512, 512), (0, 0, 0, 0)); lx, ly = look
    jx = tremble * math.sin(t * 61.0) * 4; jy = tremble * math.cos(t * 47.0) * 3
    for e in extras:                                              # things that sit UNDER the features
        if e in ('cheeks', 'blush', 'freckles', 'wrinkles', 'smile_lines', 'crows_feet', 'shock_lines'): _paste(base, e)
    big = eyes in ('scared', 'shocked', 'terrified', 'eyes_young')
    if brows and brows != 'brow_old' and eyes not in OWN_BROWS and not blink: _paste(base, brows, dx=lx * 0.25 + jx, dy=ly * 0.2 - (22 if big else 0))
    if blink and eyes not in ('happy', 'crying', 'eyes_old_smile', 'sleepy', 'dizzy'): _paste(base, 'blink', dy=6)
    else: _paste(base, eyes, dx=lx * 0.45 + jx, dy=ly * 0.35 + jy)
    if brows == 'brow_old': _paste(base, 'brow_old', cy=150, dx=lx * 0.25 + jx)       # bushy white brows sit OVER the old eyes' thin brows
    if mouth: _paste(base, mouth, dx=jx * 0.4)
    for e in extras:
        if e == 'tear':                                           # single drops that roll down from both eyes and fade
            for k_, x_ in enumerate((190, 322)):
                ph = (t * 0.9 + k_ * 0.47) % 1.0; _paste(base, 'tear', cx=x_ + 18, cy=262 + 110 * ph, alpha=1 - ph * 0.8)
        elif e == 'tear_stream':                                  # the streams wobble and run (slide down + fade loop)
            ph = (t * 1.2) % 1.0; _paste(base, 'tear_stream', top=244 + 26 * ph, dx=2 * math.sin(t * 9), alpha=0.95 - 0.25 * ph)
            _paste(base, 'tear_stream', top=244 + 26 * ((ph + 0.5) % 1.0), alpha=0.35)
        elif e == 'sweat': _paste(base, 'sweat', dy=8 * ((t * 0.7) % 1.0))
        elif e == 'shake_lines': _paste(base, e, dx=3 * math.sin(t * 40))
        elif e in ('moustache', 'sparkles', 'heart', 'anger', 'dizzy_stars'):
            _paste(base, e, scale=PLACE[e][0] * (1 + 0.08 * math.sin(t * 8)) if e in ('heart', 'anger', 'sparkles') else None)
    return base

_IMG = {}
def face_image(**kw):
    """Blender image for a face state (cached; animated extras quantised to 12 phases)"""
    import studio
    t = kw.get('t', 0.0); anim = any(e in ('tear', 'tear_stream', 'sweat', 'shake_lines', 'heart', 'anger', 'sparkles') for e in kw.get('extras', ())) or kw.get('tremble', 0)
    kw['t'] = round(t * 12) / 12 if anim else 0.0
    key = tuple(sorted((k, tuple(v) if isinstance(v, (list, tuple)) else v) for k, v in kw.items()))
    if key not in _IMG:
        if len(_IMG) > 900: _IMG.clear()
        arr = np.asarray(compose(**kw)).astype(np.float32) / 255.0
        _IMG[key] = studio.bimg(f'fk_{len(_IMG)}', arr[::-1].copy())
    return _IMG[key]

def set_face(ch, **kw):
    """put a face-kit face on a studio.Char (replaces ch.face for this frame)"""
    ch.ftex.image = face_image(**kw); ch.cur = ('kit',) + tuple(sorted(kw.items(), key=lambda x: x[0]))[:0]

# ---------------- talking: lip-sync shapes (lipsync2: X A B C D E F G H) -> face-kit mouths per character style ----------------
def talk_mouth(shape, style='kid', rest='smile'):
    """style 'kid' = black cartoon mouths, 'lips' = lipstick set, 'old' = cartoon mouths under the white moustache.
    shape None -> the character's resting / emotion mouth"""
    if shape is None: return rest
    if style == 'lips': return 'L_' + shape if shape in 'XABCDEFGH' else 'L_X'
    return shape if shape in 'XABCDEFGH' else 'X'
