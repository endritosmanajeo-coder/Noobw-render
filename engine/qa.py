#!/usr/bin/env python3
"""Noob W episode QA validator.

Checks a finished Short (and, if given, its frame folder and timing/captions)
and prints a PASS / WARN / FAIL report. Exit code 1 if any FAIL.

    python3 -m engine.qa out/video.mp4
    python3 -m engine.qa out/video.mp4 --frames out/pp --timing build/timing.json \
        --captions build/captions.ass --json build/qa.json --sheet build/qa_hook.jpg

Every check is grounded in a failure we actually had:
  missing/stale frames after a cloud restart, captions.py KeyError on a line id,
  a too-dark first frame (The Whistle), near-blank frames (Face Shop 0:11.5),
  loudness drift, mono audio, wrong fps/size.
"""
import argparse, json, os, re, subprocess, sys, glob, hashlib

TARGET = dict(w=1080, h=1920, fps=24.0, lufs=-14.0, lufs_tol=1.5, tp_max=-1.0,
              max_dur=180.0, ideal_dur=(25.0, 75.0), hook_s=1.5)

VIDEO = [None]

class Report:
    def __init__(s): s.items = []
    def add(s, level, check, msg, **data): s.items.append(dict(level=level, check=check, msg=msg, **data))
    ok = lambda s, c, m, **d: s.add('PASS', c, m, **d)
    warn = lambda s, c, m, **d: s.add('WARN', c, m, **d)
    fail = lambda s, c, m, **d: s.add('FAIL', c, m, **d)
    def counts(s): return {k: sum(1 for i in s.items if i['level'] == k) for k in ('PASS', 'WARN', 'FAIL')}
    def text(s):
        icon = {'PASS': 'ok  ', 'WARN': 'WARN', 'FAIL': 'FAIL'}
        lines = [f"[{icon[i['level']]}] {i['check']}: {i['msg']}" for i in s.items]
        c = s.counts(); lines.append(f"--- {c['PASS']} pass, {c['WARN']} warn, {c['FAIL']} fail -> {'FAILED' if c['FAIL'] else 'OK'}")
        return '\n'.join(lines)

def run(cmd): return subprocess.run(cmd, capture_output=True, text=True)

def probe(path):
    r = run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', path])
    if r.returncode: return None
    return json.loads(r.stdout)

def loudness(path):
    r = run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'])
    t = r.stderr[r.stderr.rfind('Summary:'):]
    g = lambda k: (lambda m: float(m.group(1)) if m else None)(re.search(k + r':\s+(-?[\d.]+)', t))
    return dict(I=g('I'), LRA=g('LRA'), TP=g('Peak'))

def audio_onsets(path, dur):
    """Return (first second with clear sound, list of silent spans >0.6 s) using silencedetect."""
    r = run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'silencedetect=noise=-40dB:d=0.6', '-f', 'null', '-'])
    st = [float(x) for x in re.findall(r'silence_start: (-?[\d.]+)', r.stderr)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', r.stderr)]
    spans = [(a, en[i] if i < len(en) else dur) for i, a in enumerate(st)]
    return spans

def frame_stats(img):
    import cv2, numpy as np
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    small = cv2.resize(g, (90, 160), interpolation=cv2.INTER_AREA)
    edges = cv2.Canny(small, 60, 150)
    return dict(mean=float(g.mean()), std=float(g.std()), edges=float((edges > 0).mean()))

def check_video(path, R, opts):
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        R.fail('file', f'{path} missing or empty'); return None
    p = probe(path)
    if p is None: R.fail('file', 'ffprobe cannot read the file (corrupt export?)'); return None
    v = next((s for s in p['streams'] if s['codec_type'] == 'video'), None)
    a = next((s for s in p['streams'] if s['codec_type'] == 'audio'), None)
    dur = float(p['format'].get('duration', 0))
    if v is None: R.fail('video', 'no video stream'); return None
    w, h = int(v['width']), int(v['height']); num, den = map(int, v['r_frame_rate'].split('/')); fps = num / den
    (R.ok if (w, h) == (TARGET['w'], TARGET['h']) else R.fail)('resolution', f'{w}x{h} (want {TARGET["w"]}x{TARGET["h"]} 9:16)')
    (R.ok if abs(fps - TARGET['fps']) < 0.01 else R.warn)('fps', f'{fps:g} fps (pipeline renders at {TARGET["fps"]:g})')
    (R.ok if v.get('pix_fmt') == 'yuv420p' else R.warn)('pix_fmt', f"{v.get('pix_fmt')} (yuv420p plays everywhere)")
    if dur > TARGET['max_dur']: R.fail('duration', f'{dur:.2f}s is over the 3-minute Shorts limit')
    elif TARGET['ideal_dur'][0] <= dur <= TARGET['ideal_dur'][1]: R.ok('duration', f'{dur:.2f}s')
    else: R.warn('duration', f'{dur:.2f}s (our retention sweet spot is {TARGET["ideal_dur"][0]:.0f}-{TARGET["ideal_dur"][1]:.0f}s)')
    if a is None: R.fail('audio', 'no audio stream'); return dict(dur=dur, fps=fps)
    ch = int(a.get('channels', 0)); sr = int(a.get('sample_rate', 0))
    (R.ok if ch == 2 else R.warn)('audio channels', f'{ch} channel(s) (stereo lets SFX/ambience pan; mono is fine but flat)')
    (R.ok if sr in (44100, 48000) else R.warn)('audio rate', f'{sr} Hz')
    vd, ad = float(v.get('duration', dur)), float(a.get('duration', dur))
    (R.ok if abs(vd - ad) < 0.25 else R.fail)('a/v sync length', f'video {vd:.2f}s vs audio {ad:.2f}s')
    L = loudness(path)
    if L['I'] is None: R.fail('loudness', 'could not measure')
    else:
        (R.ok if abs(L['I'] - TARGET['lufs']) <= TARGET['lufs_tol'] else R.warn)('loudness', f"{L['I']:.1f} LUFS integrated (target {TARGET['lufs']:.0f} ±{TARGET['lufs_tol']})")
        (R.ok if L['TP'] is not None and L['TP'] <= TARGET['tp_max'] else R.warn)('true peak', f"{L['TP']} dBTP (max {TARGET['tp_max']})")
    sil = audio_onsets(path, dur)
    head = [s for s in sil if s[0] <= 0.05]
    onset = head[0][1] if head else 0.0
    (R.ok if onset <= 0.3 else R.warn if onset <= TARGET['hook_s'] else R.fail)('hook audio', f'first sound at {onset:.2f}s (dead air in the first second loses swipers)')
    mids = [s for s in sil if s[0] > 0.05 and s[1] < dur - 1.0 and s[1] - s[0] >= 1.2]
    (R.ok if not mids else R.warn)('dead air', 'none' if not mids else ', '.join(f'{a:.1f}-{b:.1f}s' for a, b in mids))
    return dict(dur=dur, fps=fps, loud=L)

def check_hook_visual(path, R, sheet=None):
    """First frames must read instantly: bright enough, contrasty, with a subject (edges)."""
    import cv2, numpy as np
    tmp = '/tmp/_qa_hook'; os.makedirs(tmp, exist_ok=True)
    for f in glob.glob(tmp + '/*.jpg'): os.remove(f)
    run(['ffmpeg', '-loglevel', 'error', '-y', '-t', '3.0', '-i', path, '-vf', 'fps=4,scale=270:480', f'{tmp}/h_%02d.jpg'])
    fs = sorted(glob.glob(tmp + '/h_*.jpg'))
    if not fs: R.fail('hook frame', 'could not extract first frames'); return
    st = frame_stats(cv2.imread(fs[0]))
    lvl = R.ok if st['mean'] >= 70 and st['std'] >= 35 else R.warn if st['mean'] >= 45 else R.fail
    lvl('hook frame', f"frame 1 brightness {st['mean']:.0f}/255, contrast {st['std']:.0f} (dark/flat first frames got swiped 63-65%)")
    if sheet:
        ims = [cv2.imread(f) for f in fs[:12]]
        for i, im in enumerate(ims): cv2.putText(im, f'{i*0.25:.2f}s', (6, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        cv2.imwrite(sheet, np.hstack(ims)); R.ok('hook sheet', f'wrote {sheet} (look at it before posting)')

def check_video_scan(path, R, fps=4):
    """Decode the finished video at a few fps and flag near-black / no-subject stretches."""
    import numpy as np
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', path, '-vf', f'fps={fps},scale=90:160,format=gray', '-f', 'rawvideo', '-'], capture_output=True)
    buf = np.frombuffer(r.stdout, np.uint8)
    if buf.size == 0: R.warn('scan', 'could not decode frames'); return
    fr = buf[: buf.size // (90 * 160) * 90 * 160].reshape(-1, 160, 90)
    import cv2
    bad_dark, bad_flat = [], []
    for i, g in enumerate(fr):
        e = (cv2.Canny(g, 60, 150) > 0).mean()
        if g.mean() < 18: bad_dark.append(i / fps)
        elif g.std() < 9 and e < 0.01: bad_flat.append(i / fps)
    def spans(ts):
        out = []
        for t in ts:
            if out and t - out[-1][1] <= 1.0 / fps + 1e-6: out[-1][1] = t
            else: out.append([t, t])
        return ', '.join(f'{a:.2f}-{b + 1 / fps:.2f}s' for a, b in out)
    (R.ok if not bad_dark else R.warn)('scan: black', 'none' if not bad_dark else spans(bad_dark))
    (R.ok if not bad_flat else R.warn)('scan: no subject', 'none' if not bad_flat else spans(bad_flat) + ' (flat frame, e.g. camera against a wall)')

def check_frames(d, R, expected=None):
    import cv2, numpy as np
    fs = sorted(glob.glob(os.path.join(d, 'g_*.jpg')) + glob.glob(os.path.join(d, 'g_*.png')))
    if not fs: R.fail('frames', f'no g_####.jpg/png in {d}'); return
    nums = sorted(int(re.search(r'g_(\d+)', os.path.basename(f)).group(1)) for f in fs)
    lo, hi = nums[0], nums[-1]; missing = sorted(set(range(lo, hi + 1)) - set(nums))
    (R.ok if not missing else R.fail)('frame sequence', f'{len(nums)} frames {lo}..{hi}' + (f', MISSING {missing[:12]}{"..." if len(missing) > 12 else ""}' if missing else ''))
    if expected is not None:
        (R.ok if abs(len(nums) - expected) <= 2 else R.fail)('frame count vs audio', f'{len(nums)} frames, audio needs {expected}')
    empty = [f for f in fs if os.path.getsize(f) < 2048]
    (R.ok if not empty else R.fail)('empty frames', 'none' if not empty else f'{len(empty)} tiny/zero-byte (render placeholders left behind?): {[os.path.basename(e) for e in empty[:8]]}')
    dark, blank, dup_runs = [], [], []; prev = None; run_len = 0; run_start = None
    for f in fs:
        im = cv2.imread(f, cv2.IMREAD_REDUCED_COLOR_4)
        if im is None: R.fail('corrupt frame', os.path.basename(f)); continue
        st = frame_stats(im); n = int(re.search(r'g_(\d+)', os.path.basename(f)).group(1))
        if st['mean'] < 18: dark.append(n)
        if st['std'] < 6 and st['edges'] < 0.004: blank.append(n)
        h = hashlib.md5(im.tobytes()).hexdigest()
        if h == prev: run_len += 1; run_start = run_start if run_start is not None else n - 1
        else:
            if run_len >= 6: dup_runs.append((run_start, n - 1))
            run_len, run_start = 0, None
        prev = h
    if run_len >= 6: dup_runs.append((run_start, nums[-1]))
    def spans(xs):
        out = []
        for x in xs:
            if out and x == out[-1][1] + 1: out[-1][1] = x
            else: out.append([x, x])
        return ', '.join(f'{a}-{b}' if a != b else f'{a}' for a, b in out)
    (R.ok if not dark else R.warn)('black frames', 'none' if not dark else f'{len(dark)} near-black: {spans(dark)[:120]}')
    (R.ok if not blank else R.warn)('blank frames', 'none' if not blank else f'{len(blank)} flat/no-subject (camera inside a wall?): {spans(blank)[:120]}')
    (R.ok if not dup_runs else R.warn)('frozen frames', 'none' if not dup_runs else f'identical runs (stale render or frozen shot): {dup_runs[:6]}')

def check_timing_captions(timing, captions, R, dur=None):
    if timing:
        T = json.load(open(timing)); W = T.get('words', []); end = T.get('end')
        if dur and end: (R.ok if abs(end - dur) < 0.6 else R.warn)('timing end', f'timing.json end {end:.2f}s vs video {dur:.2f}s')
        bad = [w for w in W if w[2] < w[1] or (dur and w[2] > dur + 0.05)]
        (R.ok if not bad else R.fail)('word timings', f'{len(W)} words' + (f', {len(bad)} out of range' if bad else ''))
        if W and dur:
            try:
                import numpy as np
                sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
                from engine.audiomix import balance
                raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', VIDEO[0], '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
                b = balance(np.frombuffer(raw, np.float32).astype(np.float64), 16000, T)
                if b['diff_db'] is not None:
                    (R.ok if b['diff_db'] >= 6 else R.warn)('voice vs bed', f"speech {b['speech_db']:.1f} dB vs gaps {b['gap_db']:.1f} dB = {b['diff_db']:.1f} dB apart (aim >= 6: music/SFX may be masking the voice)")
            except Exception as e: R.warn('voice vs bed', f'not measured ({e})')
        if W:
            first = W[0][1]
            (R.ok if first <= 0.6 else R.warn)('first word', f'first spoken word at {first:.2f}s')
            lines = T.get('lines', {})
            if lines:
                words_per_s = len(W) / max(1e-6, sum(v[1] - v[0] for v in lines.values()))
                (R.ok if words_per_s <= 3.6 else R.warn)('speech rate', f'{words_per_s:.2f} words/s while talking (above ~3.6 viewers stop reading captions)')
    if captions:
        txt = open(captions, encoding='utf-8').read()
        ev = re.findall(r'^Dialogue: (\d+),([\d:.]+),([\d:.]+),([^,]*),', txt, re.M)
        def sec(t): h, m, s = t.split(':'); return int(h) * 3600 + int(m) * 60 + float(s)
        neg = [e for e in ev if sec(e[2]) <= sec(e[1])]
        late = [e for e in ev if dur and sec(e[1]) > dur]
        (R.ok if ev and not neg and not late else R.fail)('captions', f'{len(ev)} events' + (f', {len(neg)} zero/negative length' if neg else '') + (f', {len(late)} start after the video ends' if late else ''))
        fonts = set(re.findall(r'^Style: [^,]+,([^,]+),', txt, re.M))
        have = run(['fc-list', ':', 'family']).stdout
        missing = [f for f in fonts if f not in have]
        (R.ok if not missing else R.fail)('caption fonts', 'installed: ' + ', '.join(sorted(fonts)) if not missing else f'NOT installed: {missing} (libass silently falls back)')

def check_episode_refs(ep, timing, frames, R):
    """Line ids used in the episode scripts must exist in timing.json (KeyError '15' bug);
    frames older than timing/cuts were rendered for an old cut (stale resume)."""
    T = json.load(open(timing)); ids = set(T.get('lines', {}))
    used = {}
    for f in glob.glob(os.path.join(ep, '*.py')):
        src = open(f, encoding='utf-8', errors='ignore').read()
        for m in re.finditer(r"""lines'?\]?\s*\[\s*['"](\d{2})['"]\]|\bLE?\((\d{1,2})\)""", src):
            k = m.group(1) or f'{int(m.group(2)):02d}'; used.setdefault(k, set()).add(os.path.basename(f))
    bad = {k: sorted(v) for k, v in used.items() if k not in ids}
    (R.ok if not bad else R.fail)('line ids', f'{len(used)} referenced, all in timing.json' if not bad else f'not in timing.json: {bad}')
    if frames:
        ref = max(os.path.getmtime(p) for p in (timing, os.path.join(os.path.dirname(timing), 'cuts.json')) if os.path.exists(p))
        fs = glob.glob(os.path.join(frames, 'g_*.*'))
        old = [f for f in fs if os.path.getmtime(f) < ref - 1]
        (R.ok if not old else R.warn)('stale frames', 'none older than timing/cuts' if not old else f'{len(old)} frames are older than timing.json/cuts.json; re-render them or run with --force')

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('video'); ap.add_argument('--frames'); ap.add_argument('--timing'); ap.add_argument('--captions')
    ap.add_argument('--episode', help='episode folder: checks line ids used by its scripts and stale frames'); ap.add_argument('--json'); ap.add_argument('--sheet'); ap.add_argument('--fps', type=float, default=TARGET['fps'])
    a = ap.parse_args(argv); R = Report(); VIDEO[0] = a.video
    info = check_video(a.video, R, a)
    if info: check_hook_visual(a.video, R, a.sheet); check_video_scan(a.video, R)
    if a.frames:
        exp = None
        if a.timing and os.path.exists(a.timing):
            exp = round(json.load(open(a.timing))['end'] * a.fps)
        check_frames(a.frames, R, exp)
    if a.episode and a.timing: check_episode_refs(a.episode, a.timing, a.frames, R)
    if a.timing or a.captions: check_timing_captions(a.timing, a.captions, R, info and info['dur'])
    print(R.text())
    if a.json:
        json.dump(dict(video=a.video, counts=R.counts(), items=R.items), open(a.json, 'w'), indent=1)
    return 1 if R.counts()['FAIL'] else 0

if __name__ == '__main__':
    sys.exit(main())
