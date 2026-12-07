"""Ep16 overlay: hook title, day cards, word-pop captions, end card. python3 post16.py fr out.mp4"""
import json, os, sys, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); FR, OUT = sys.argv[1], sys.argv[2]
TL = json.load(open(os.path.join(HERE, "timeline_post.json" if os.path.exists(os.path.join(HERE, "timeline_post.json")) else "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
W, H = 1080, 1920; u = W/1080; FONT = os.path.join(HERE, "Anton-Regular.ttf"); _fc = {}
def F(s):
    s = max(8, int(s))
    if s not in _fc: _fc[s] = ImageFont.truetype(FONT, s)
    return _fc[s]
TXT = {15: "Bro... why can't I move my legs?!", 0: "In this town, our building has twelve floors.", 1: "But the elevator has a button for thirteen.",
       2: "Chat. Floor thirteen isn't real. Watch.", 3: "Bro, don't!", 4: "Floor thirteen... is the Roblox we grew up in. Nobody who stayed... ever came back.", 5: "Yo, it's retro. Chill.",
       6: "Bro... why is everybody looking at us?", 16: "Stay...", 7: "The doors only stay open for thirteen seconds.", 17: "You belong here...", 8: "Your drip! It's turning old!", 9: "Not the drip... again!",
       18: "Bro... why can't I move my legs?!", 19: "Stay with us... forever.", 20: "Grab my hand! Don't let go!", 21: "Noob! They won't let go!", 22: "Then I won't either!",
       11: "They made it. Just in time.", 12: "You good, bro?", 13: "Oof.", 14: "You can't go back to the old days... But the next day, there was a button for fourteen.", 23: "See you on fourteen..."}
KEY = {"stay...": (255, 60, 60), "forever.": (255, 60, 60), "here...": (255, 60, 60), "fourteen...": (255, 60, 60), "legs?!": (255, 200, 40), "thirteen": (255, 70, 60), "thirteen.": (255, 70, 60), "fourteen.": (255, 70, 60), "oof": (255, 215, 40), "run": (255, 70, 60), "drip": (255, 200, 40), "old!": (200, 200, 200), "red": (255, 70, 60), "blue": (70, 140, 255), "green": (80, 220, 90), "yellow": (255, 215, 40), "orange": (255, 140, 30), "pink": (255, 110, 190), "grey": (170, 170, 175), "drip!": (255, 200, 40), "pink?": (255, 110, 190)}
def text(d, xy, s, size, fill, stroke=8, anchor="mm"):
    d.text(xy, s, font=F(size), fill=fill, anchor=anchor, stroke_width=int(stroke*u), stroke_fill=(0, 0, 0))
def pop(t, t0, d=0.18): x = (t-t0)/d; return 0 if x < 0 else (1+0.25*math.sin(min(1, x)*math.pi) if x < 1 else 1)
import json as _j
_WS = [tuple(x) for x in _j.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "words.json")))]
STARTS = {}
import difflib as _dl, re as _re
def _nm(x):
    x = _re.sub(r"[^a-z0-9']", "", x.lower()); return {"13": "thirteen", "12": "twelve", "14": "fourteen"}.get(x, x)
for _i in TXT:
    _w = TXT[_i].split(); _n = len(_w); _nx = min([L[j] for j in TXT if L[j] > L[_i]+0.01] or [1e9])
    _c = [(s, x) for s, e, x in _WS if L[_i]-0.4 <= s < min(L[_i]+D[_i]+0.3, _nx+0.2)]
    st = [None]*_n
    sm = _dl.SequenceMatcher(None, [_nm(x) for x in _w], [_nm(x) for s, x in _c], autojunk=False)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size): st[blk.a+k] = _c[blk.b+k][0]
    # fill gaps by interpolation between known anchors (line start / end as fallback anchors)
    known = [(-1, L[_i])]+[(k, s) for k, s in enumerate(st) if s is not None]+[(_n, L[_i]+D[_i])]
    for (k0, s0), (k1, s1) in zip(known, known[1:]):
        for k in range(k0+1, k1): st[k] = s0+(s1-s0)*(k-k0)/(k1-k0)
    st = [max(L[_i]-0.05, s) for s in st]
    for k in range(1, _n): st[k] = max(st[k], st[k-1]+0.08)
    STARTS[_i] = st
def caption(d, t):
    """SensBlox-style: one big word at a time, centered"""
    for i in TXT:
        if L[i] <= t < L[i]+D[i]+0.1:
            w = TXT[i].split(); st = STARTS[i]; idx = max(0, sum(1 for s_ in st if s_ <= t)-1); t0 = st[idx]; word = w[idx]
            if t < st[0]: continue
            k = word.strip(".,!?").lower(); col = KEY.get(k, (255, 255, 255))
            text(d, (W/2, H*0.60), word, 120*u*pop(t, t0, 0.1), col, 10)
def overlay(img, t):
    img = img.convert("RGB").resize((W, H), Image.LANCZOS)
    b = img.filter(ImageFilter.GaussianBlur(18)); img = Image.blend(img, Image.eval(b, lambda v: min(255, int(v*1.15))), 0.12)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    if EV["cold_end"] <= t < EV["cold_end"]+2.7:
        text(d, (W/2, H*0.12), "IN THIS TOWN...", 104*u*pop(t, EV["cold_end"]+0.05), (255, 255, 255), 10)
        pass
    if EV["count"] <= t < EV["run"]+0.2:  # 13-second countdown, compressed to the scene
        sec = max(0, 13-int(13*(t-EV["count"])/(EV["run"]-EV["count"]))); k = pop(t, EV["count"]+(13-sec)*(EV["run"]-EV["count"])/13, 0.12)
        text(d, (W/2, H*0.16), f"0:{sec:02d}", 120*u*k, (255, 60, 50) if sec <= 5 else (255, 255, 255), 10)
    if EV["press"] <= t < EV["press"]+1.0: text(d, (W/2, H*0.16), "FLOOR 13", 100*u*pop(t, EV["press"]), (255, 70, 60), 10)
    caption(d, t)
    if t >= END-2.4:
        k = min(1, (t-(END-2.4))/0.3); d.rectangle((0, 0, W, H), fill=(0, 0, 0, int(150*k)))
        text(d, (W/2, H*0.38), "WOULD YOU PRESS", 110*u*k, (255, 255, 255), 10); text(d, (W/2, H*0.46), "FLOOR 14?", 130*u*k, (255, 70, 60), 10)
        text(d, (W/2, H*0.56), "COMMENT BELOW", 60*u*k, (230, 230, 230), 7)
    if (EV["stuck"] <= t < EV["run"] or t < EV["cold_end"]) and int(t*24) % 7 in (0, 3):
        r, g, b_ = img.split(); sh = int(14*u); img = Image.merge("RGB", (r.transform(img.size, Image.AFFINE, (1, 0, sh, 0, 1, 0)), g, b_.transform(img.size, Image.AFFINE, (1, 0, -sh, 0, 1, 0))))
        import random as _r; rr = _r.Random(int(t*30))
        for _ in range(5):
            y0 = rr.randint(0, H-80); hgt = rr.randint(20, 90); sl = img.crop((0, y0, W, y0+hgt)); img.paste(sl, (rr.randint(-60, 60), y0))
    img.paste(ov, (0, 0), ov); return img
if __name__ == "__main__":
    fs = sorted(f for f in os.listdir(FR) if f.endswith(".png")); tmp = os.path.join(HERE, "ov17"); os.makedirs(tmp, exist_ok=True)
    for f in fs:
        n = int(f[:4]); out = os.path.join(tmp, f"{n:04d}.jpg")
        if os.path.exists(out) and not os.environ.get("FORCE"): continue
        overlay(Image.open(os.path.join(FR, f)), n/30).save(out, quality=94)
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    subprocess.run(f"ffmpeg -y -loglevel error -framerate 30 -i {tmp}/%04d.jpg -i {HERE}/soundtrack.m4a -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a copy -shortest {OUT}", shell=True)
    print("DONE", OUT)
