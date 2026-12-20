"""Episode manifest: one episode.json per episode folder replaces the hard-coded
'/home/claude/p17' paths, line-id literals and per-episode copies of captions/final.

Minimal episode.json:
{
  "id": "the-whistle", "output": "noobw_the_whistle.mp4", "fps": 24,
  "speakers": {"noob": "#FFFFFF", "benny": "#A0E857"},
  "captions": {"keywords": ["fog"], "italic": ["gp"],
               "hook": {"text": "IN THIS TOWN...", "sub": "NEVER WHISTLE AFTER DARK", "until": 2.9},
               "end_cta": "WOULD YOU HAVE WHISTLED?"}
}
Every path is relative to the episode folder; defaults below match the existing layout.
"""
import json, os

DEFAULTS = dict(fps=24, width=1080, height=1920, render_scale=0.5,
                dirs=dict(build='build', voices='v', frames='out/fr', mb='out/mb', pp='out/pp', out='out'),
                loudness=dict(I=-14.0, TP=-1.2, LRA=11.0), fade_out=0.45, crf=17)

def _merge(a, b):
    out = dict(a)
    for k, v in b.items(): out[k] = _merge(a[k], v) if isinstance(v, dict) and isinstance(a.get(k), dict) else v
    return out

class Episode:
    def __init__(s, folder):
        s.dir = os.path.abspath(folder); mf = os.path.join(s.dir, 'episode.json')
        if not os.path.exists(mf): raise SystemExit(f'no episode.json in {s.dir} (copy episodes/_template/episode.json)')
        s.cfg = _merge(DEFAULTS, json.load(open(mf)))
        s.fps = s.cfg['fps']; s.id = s.cfg.get('id', os.path.basename(s.dir))
        s._timing = None
    def path(s, *parts): return os.path.join(s.dir, *parts)
    def d(s, key, *parts):
        p = s.path(s.cfg['dirs'][key], *parts); return p
    @property
    def output(s): return s.d('out', s.cfg.get('output', f'noobw_{s.id.replace("-", "_")}.mp4'))
    @property
    def timing(s):
        if s._timing is None: s._timing = json.load(open(s.d('build', 'timing.json')))
        return s._timing
    @property
    def end(s): return float(s.timing['end'])
    @property
    def nframes(s): return round(s.end * s.fps)
    def line_ids(s): return sorted(s.timing['lines'], key=lambda k: s.timing['lines'][k][0])
    def line(s, key):
        """line('03') or line('first') / line('last') / line(-2) -> [start, end, speaker].
        Never a KeyError: a missing id raises a message that names the ids that exist."""
        ids = s.line_ids(); L = s.timing['lines']
        if key in ('first', 'last'): key = ids[0] if key == 'first' else ids[-1]
        elif isinstance(key, int): key = ids[key] if key < 0 else f'{key:02d}'
        if key not in L: raise KeyError(f'line {key!r} not in timing.json; lines are {ids}')
        return L[key]
