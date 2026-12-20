"""Word-pop captions (ASS, 1080x1920) from build/timing.json + episode.json.

Same look as the hand-written per-episode captions.py (Luckiest Guy, pop-in scale,
yellow keywords, colour per speaker, top rule banner, end question), but data-driven:
the end banner starts at the LAST line (no more literal '15' -> KeyError), and
`caption_y` can lift the word band off faces in close-ups.

    python3 -m engine captions <episode_dir>
"""
import re
from .episode import Episode

def hex_to_ass(h):
    h = h.lstrip('#'); r, g, b = h[0:2], h[2:4], h[4:6]; return f'&H00{b}{g}{r}'.upper()

def ts(t):
    t = max(0.0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60; return f'{h}:{m:02d}:{s:05.2f}'

def build(ep: Episode):
    C = ep.cfg.get('captions', {}); W = ep.timing['words']
    KEY = {k.lower() for k in C.get('keywords', [])}; ITAL = set(C.get('italic', []))
    COL = {k: hex_to_ass(v) for k, v in ep.cfg.get('speakers', {}).items()}
    key_col = hex_to_ass(C.get('key_color', '#F5CD30')); size = C.get('size', 150); key_size = C.get('key_size', 175)
    margin_v = C.get('margin_v', 520)
    out = ['[Script Info]', 'ScriptType: v4.00+', 'PlayResX: 1080', 'PlayResY: 1920', 'WrapStyle: 2', '', '[V4+ Styles]',
           'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
           f'Style: W,Luckiest Guy,{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,2,0,1,10,5,2,50,50,{margin_v},1',
           'Style: B,Luckiest Guy,96,&H0030CDF5,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,9,4,8,40,40,210,1', '', '[Events]',
           'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
    ev = []; i = 0
    while i < len(W):                                   # glue a short word to the next one (\"I GOT\", \"SO WHOSE\")
        w, t0, t1, who = W[i]; txt = w
        if len(re.sub(r'\W', '', w)) <= 3 and i + 1 < len(W) and W[i + 1][3] == who and W[i + 1][1] - t1 < 0.25 and len(re.sub(r'\W', '', W[i + 1][0])) <= 6:
            txt = w + ' ' + W[i + 1][0]; t1 = W[i + 1][2]; i += 1
        ev.append([txt, t0, t1, who]); i += 1
    for j, (txt, t0, t1, who) in enumerate(ev):
        nxt = ev[j + 1][1] if j + 1 < len(ev) else t1 + 0.4; end = nxt if nxt - t1 < 0.55 else t1 + 0.3
        end = max(end, t0 + 0.12)                                   # whisper can give zero-length words
        clean = re.sub(r"[^\w' ?!]", '', txt).upper(); key = any(re.sub(r"[^\w']", '', x).lower() in KEY for x in txt.split())
        col = key_col if key else COL.get(who, '&H00FFFFFF'); it = '\\i1' if who in ITAL else ''
        sz = f'\\fs{key_size}' if key else ''
        out.append(f'Dialogue: 0,{ts(t0)},{ts(end)},W,,0,0,0,,{{\\c{col}{it}{sz}\\fscx60\\fscy60\\t(0,80,\\fscx114\\fscy114)\\t(80,160,\\fscx100\\fscy100)}}{clean}')
    hk = C.get('hook')
    if hk:
        sub = f"\\N{{\\c&H003C3CFF\\fs{hk.get('sub_size', 78)}}}{hk['sub']}" if hk.get('sub') else ''
        out.append(f"Dialogue: 1,0:00:00.00,{ts(hk.get('until', 2.9))},B,,0,0,0,,{{\\fad(0,200)}}{hk['text']}{sub}")
    cta = C.get('end_cta')
    if cta:
        out.append(f"Dialogue: 1,{ts(ep.line('last')[0])},{ts(ep.end)},B,,0,0,0,,{{\\fad(200,0)}}{cta}")
    path = ep.d('build', 'captions.ass'); open(path, 'w').write('\n'.join(out) + '\n')
    return path, len(ev)
