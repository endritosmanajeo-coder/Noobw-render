"""Ep3 overlay: title on the first line, whisper-synced one-word captions, time cards, end card. python3 post18.py fr out.mp4"""
import json, os, sys, math, subprocess, difflib, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); FR, OUT = sys.argv[1], sys.argv[2]
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
W, H = 1080, 1920; u = W/1080; FONT = os.path.join(HERE, "Anton-Regular.ttf"); _fc = {}
def F(s):
    s = max(8, int(s))
    if s not in _fc: _fc[s] = ImageFont.truetype(FONT, s)
    return _fc[s]
TXT = {0: "In this town... one minute in space is ten years at home.", 1: "Promise you'll come back for my birthday?", 2: "I promise, buddy. Five minutes. That's all.",
       3: "He was gone for five minutes.", 4: "Fifty years passed.", 5: "Where... where is everyone?", 6: "Dad...? You... came back.", 7: "You made it... for my birthday.",
       8: "I'm sorry... I'm so sorry, buddy.", 9: "He kept his promise... just fifty years too late.", 10: "Grandpa...? Can you take me to space?"}
KEY = {"space": (120, 200, 255), "space?": (120, 200, 255), "ten": (255, 210, 80), "years": (255, 210, 80), "promise?": (255, 210, 80), "promise,": (255, 210, 80), "promise...": (255, 210, 80),
       "five": (255, 210, 80), "minutes.": (255, 210, 80), "fifty": (255, 90, 80), "birthday?": (255, 150, 200), "birthday.": (255, 150, 200), "late.": (255, 90, 80), "dad...?": (255, 255, 255)}
# ---- word timings from whisper on the clean voice track, aligned to the script ----
_WS = [tuple(x) for x in json.load(open(os.path.join(HERE, "words.json")))]
def _nm(x):
    x = re.sub(r"[^a-z0-9']", "", x.lower()); return {"50": "fifty", "10": "ten", "5": "five"}.get(x, x)
STARTS = {}
for i in TXT:
    w = TXT[i].split(); n = len(w); nx = min([L[j] for j in TXT if L[j] > L[i]+0.01] or [1e9])
    c = [(s, x) for s, e, x in _WS if L[i]-0.4 <= s < min(L[i]+D[i]+0.3, nx-0.1)]
    words = []
    for j, (s, x) in enumerate(c):  # whisper glues "You...made": spread the glued parts toward the next word
        parts = [p for p in re.split(r"\.\.\.", x) if p]; nxt = c[j+1][0] if j+1 < len(c) else s+0.6*len(parts)
        words += [(s+(nxt-s)*0.7*k/max(1, len(parts)-1) if len(parts) > 1 else s, p) for k, p in enumerate(parts)]
    st = [None]*n; sm = difflib.SequenceMatcher(None, [_nm(x) for x in w], [_nm(x) for s, x in words], autojunk=False)
    for b in sm.get_matching_blocks():
        for k in range(b.size): st[b.a+k] = words[b.b+k][0]
    known = [(-1, L[i])]+[(k, s) for k, s in enumerate(st) if s is not None]+[(n, L[i]+D[i])]
    for (k0, s0), (k1, s1) in zip(known, known[1:]):
        for k in range(k0+1, k1): st[k] = s0+(s1-s0)*(k-k0)/(k1-k0)
    st = [max(L[i]-0.05, s) for s in st]
    for k in range(1, n): st[k] = max(st[k], st[k-1]+0.1)
    STARTS[i] = st
def text(d, xy, s, size, fill, stroke=8, anchor="mm"):
    d.text(xy, s, font=F(size), fill=fill, anchor=anchor, stroke_width=int(stroke*u), stroke_fill=(0, 0, 0))
def pop(t, t0, dd=0.18): x = (t-t0)/dd; return 0 if x < 0 else (1+0.25*math.sin(min(1, x)*math.pi) if x < 1 else 1)
def caption(d, t):
    for i in TXT:
        if L[i]-0.05 <= t < L[i]+D[i]+0.15:
            w = TXT[i].split(); st = STARTS[i]
            if t < st[0]: continue
            idx = max(0, sum(1 for s_ in st if s_ <= t)-1); word = w[idx]
            col = KEY.get(word.lower(), (255, 255, 255)); text(d, (W/2, H*0.66), word, 118*u*pop(t, st[idx], 0.1), col, 10)
def fade(t, a, b, f=0.25): return max(0.0, min(1.0, (t-a)/f, (b-t)/f))
def overlay(img, t):
    img = img.convert("RGB").resize((W, H), Image.LANCZOS)
    b = img.filter(ImageFilter.GaussianBlur(18)); img = Image.blend(img, Image.eval(b, lambda v: min(255, int(v*1.12))), 0.12)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    if L[0]-0.1 <= t < L[0]+D[0]+0.3:  # title appears exactly with "In this town..."
        a = fade(t, L[0]-0.1, L[0]+D[0]+0.3); text(d, (W/2, H*0.12), "IN THIS TOWN...", 104*u*pop(t, L[0]-0.05)*(0.9+0.1*a), (255, 255, 255, int(255*a)), 10)
    if EV["space"]+0.3 <= t < EV["lapse"]:  # mission clock
        k = fade(t, EV["space"]+0.3, EV["lapse"]); text(d, (W/2, H*0.12), "IN SPACE: 5 MINUTES", 76*u, (130, 210, 255, int(255*k)), 8)
    if EV["lapse"] <= t < EV["street"]:  # years flying by at home
        uu = (t-EV["lapse"])/(EV["street"]-EV["lapse"]); yrs = int(round(50*min(1, uu*1.15)))
        text(d, (W/2, H*0.12), "AT HOME:", 70*u, (255, 255, 255), 8); text(d, (W/2, H*0.19), f"{yrs} YEARS", 130*u*(1+0.04*math.sin(t*20)), (255, 90, 80), 10)
    caption(d, t)
    if t >= EV["endcard"]:
        k = min(1, (t-EV["endcard"])/0.4); d.rectangle((0, 0, W, H), fill=(0, 0, 0, int(160*k)))
        text(d, (W/2, H*0.36), "1 MINUTE THERE", 100*u*k, (130, 210, 255), 10); text(d, (W/2, H*0.43), "= 10 YEARS HERE", 100*u*k, (255, 210, 80), 10)
        text(d, (W/2, H*0.53), "WOULD YOU GO?", 120*u*k, (255, 255, 255), 10); text(d, (W/2, H*0.61), "COMMENT BELOW", 60*u*k, (230, 230, 230), 7)
    img.paste(ov, (0, 0), ov); return img
if __name__ == "__main__":
    fs = sorted(f for f in os.listdir(FR) if f.endswith(".png")); tmp = os.path.join(HERE, "ov18"); os.makedirs(tmp, exist_ok=True)
    for f in fs:
        n = int(f[:4]); out = os.path.join(tmp, f"{n:04d}.jpg")
        if os.path.exists(out) and not os.environ.get("FORCE"): continue
        overlay(Image.open(os.path.join(FR, f)), n/30).save(out, quality=94)
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    subprocess.run(f"ffmpeg -y -loglevel error -framerate 30 -i {tmp}/%04d.jpg -i {HERE}/soundtrack.m4a -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a copy -shortest {OUT}", shell=True)
    print("DONE", OUT)
