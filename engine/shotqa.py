# shotqa.py - per-shot visual QA on a finished episode (added 21 Dec after "your quality check is shit").
# Samples every shot every 0.5 s and flags: too dark, flat/blank (camera inside something), one colour filling the frame,
# mushy (no detail = a huge out-of-focus blob), and sudden jumps inside a shot. Writes a contact sheet with flagged frames in red.
#   python3 -m engine.shotqa /home/claude/p24
import sys, os, json, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

def frames_at(video, times, w=180, h=320):
    out = []
    for t in times:
        r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1', '-vf', f'scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
        out.append(np.frombuffer(r.stdout, np.uint8).reshape(h, w, 3) if len(r.stdout) == w * h * 3 else None)
    return out

def check(img):
    g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY); y0, y1 = int(0.12 * len(g)), int(0.78 * len(g)); core = g[y0:y1]     # ignore caption/UI bands
    flags = []
    if core.mean() < 55: flags.append(f'dark {core.mean():.0f}')
    if core.std() < 22: flags.append(f'flat {core.std():.0f}')
    q = (img[y0:y1] // 32).reshape(-1, 3); _, cnt = np.unique(q, axis=0, return_counts=True)
    if cnt.max() / len(q) > 0.55: flags.append(f'one colour {100 * cnt.max() / len(q):.0f}%')
    lap = cv2.Laplacian(core, cv2.CV_64F).var()
    if lap < 25: flags.append(f'no detail {lap:.0f}')
    return flags

VIDEO = sys.argv[2] if len(sys.argv) > 2 else None
def run(ep):
    cfg = json.load(open(f"{ep}/episode.json")); video = VIDEO or f"{ep}/out/{cfg['output']}"; cuts = json.load(open(f'{ep}/build/cuts.json'))
    fb, names = cuts['fb'], cuts['names']; rows, sheet_imgs, report = [], [], []
    for i, n in enumerate(names):
        a, b = fb[i] / 24, fb[i + 1] / 24; ts = list(np.arange(a + 0.12, b - 0.05, 0.5)) or [(a + b) / 2]
        imgs = frames_at(video, ts); prev = None; bad = []
        for t, im in zip(ts, imgs):
            if im is None: continue
            f = check(im)
            if prev is not None and np.abs(im.astype(int) - prev.astype(int)).mean() > 70: f.append('jump')
            prev = im; sheet_imgs.append((n, t, im, f))
            if f: bad.append(f'{t:.1f}s: ' + ', '.join(f))
        report.append((n, a, b, bad))
    W, H, cols = 135, 240, 12; rows_n = (len(sheet_imgs) + cols - 1) // cols; sh = Image.new('RGB', (cols * W, rows_n * H), 'black'); d = ImageDraw.Draw(sh)
    for k, (n, t, im, f) in enumerate(sheet_imgs):
        x, y = (k % cols) * W, (k // cols) * H; sh.paste(Image.fromarray(im).resize((W, H)), (x, y)); d.text((x + 3, y + 3), f'{n} {t:.1f}', fill=(255, 255, 0))
        if f: d.rectangle((x, y, x + W - 1, y + H - 1), outline=(255, 0, 0), width=5)
    sh.save(f'{ep}/out/shotqa_sheet.jpg', quality=85)
    nbad = sum(1 for r in report if r[3])
    for n, a, b, bad in report:
        if bad: print(f'[FLAG] {n} ({a:.1f}-{b:.1f}s): ' + ' | '.join(bad))
    print(f'--- {len(report)} shots, {nbad} flagged, {sum(1 for s in sheet_imgs if s[3])}/{len(sheet_imgs)} frames flagged -> {"OK" if nbad == 0 else "FIX"}')
    return nbad

if __name__ == '__main__': sys.exit(1 if run(sys.argv[1]) else 0)
