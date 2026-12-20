"""Noob W production engine CLI.

    python3 -m engine <stage> <episode_dir> [options]

stages:
  captions   build/captions.ass from timing.json + episode.json
  mblur      out/fr -> out/mb   (stale-safe; --force, --only 1,2,3)
  post       out/mb -> out/pp   (bloom/grade/FSRCNN; stale-safe)
  final      out/pp + build/mix.wav -> out/<output>.mp4 (refuses on missing frames)
  qa         full QA report on the episode (writes build/qa.json + build/qa_hook.jpg)
  finish     captions -> final -> qa  (after frames and mix exist)
"""
import argparse, os, sys, time
from .episode import Episode

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('stage', choices=['captions', 'mblur', 'post', 'final', 'qa', 'finish'])
    ap.add_argument('episode'); ap.add_argument('--force', action='store_true'); ap.add_argument('--only')
    ap.add_argument('--allow-mismatch', action='store_true')
    a = ap.parse_args(); ep = Episode(a.episode); only = [int(x) for x in a.only.split(',')] if a.only else None
    t0 = time.time(); rc = 0
    if a.stage in ('captions', 'finish'):
        from . import captions; p, n = captions.build(ep); print(f'captions: {n} events -> {p}')
    if a.stage == 'mblur':
        from . import frames; n, tot = frames.mblur(ep, a.force, only); print(f'mblur: processed {n}/{tot} frames')
    if a.stage == 'post':
        from . import frames; n, tot = frames.post(ep, a.force, only); print(f'post: processed {n}/{tot} frames')
    if a.stage in ('final', 'finish'):
        from . import final; out, m = final.run(ep, a.allow_mismatch); print(f"final: {out} (mix measured {m['input_i']} LUFS before norm)")
    if a.stage in ('qa', 'finish'):
        from . import qa
        args = [ep.output, '--episode', ep.dir, '--json', ep.d('build', 'qa.json'), '--sheet', ep.d('build', 'qa_hook.jpg'), '--fps', str(ep.fps)]
        for flag, p in (('--frames', ep.path(ep.cfg['dirs']['final']) if ep.cfg['dirs'].get('final') else ep.d('pp')), ('--timing', ep.d('build', 'timing.json')), ('--captions', ep.d('build', 'captions.ass'))):
            if os.path.exists(p): args += [flag, p]
        rc = qa.main(args)
    print(f'[{a.stage}] {time.time() - t0:.1f}s'); sys.exit(rc)

main()
