"""Ep16 overlay: hook title, day cards, word-pop captions, end card. python3 post16.py fr out.mp4"""
import json, os, sys, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); FR, OUT = sys.argv[1], sys.argv[2]
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
W, H = 1080, 1920; u = W/1080; FONT = os.path.join(HERE, "Anton-Regular.ttf"); _fc = {}
def F(s):
    s = max(8, int(s))
    if s not in _fc: _fc[s] = ImageFont.truetype(FONT, s)
    return _fc[s]
TXT = {0: "In this town, a color disappears every day. Tomorrow, it's yellow... and I'm yellow.", 1: "It started on Monday. Red disappeared.", 2: "Tuesday, blue was gone. Even the sky.",
       3: "Relax, bro. I'm already grey. Can't touch me.", 4: "Wednesday... green.", 5: "Then the news said... tomorrow, yellow.", 6: "At midnight, it came for me.",
       7: "But it forgot one color.", 8: "Orange. And everything came back.", 9: "Bro... why am I pink?"}
KEY = {"red": (255, 70, 60), "blue": (70, 140, 255), "green": (80, 220, 90), "yellow": (255, 215, 40), "orange": (255, 140, 30), "pink": (255, 110, 190), "grey": (170, 170, 175)}
def text(d, xy, s, size, fill, stroke=8, anchor="mm"):
    d.text(xy, s, font=F(size), fill=fill, anchor=anchor, stroke_width=int(stroke*u), stroke_fill=(0, 0, 0))
def pop(t, t0, d=0.18): x = (t-t0)/d; return 0 if x < 0 else (1+0.25*math.sin(min(1, x)*math.pi) if x < 1 else 1)
def chunks(i):
    w = TXT[i].split(); out = []; k = 0
    while k < len(w): n = 3 if len(w)-k > 4 else len(w)-k; out.append(w[k:k+n]); k += n
    return out
def caption(d, t):
    for i in TXT:
        if L[i] <= t < L[i]+D[i]+0.15:
            cs = chunks(i); n = sum(len(c) for c in cs); per = D[i]/n; idx = int((t-L[i])/per); acc = 0
            for c in cs:
                if idx < acc+len(c):
                    t0 = L[i]+acc*per; words = c; break
                acc += len(c)
            else: words, t0 = cs[-1], L[i]
            sz = 92*u*pop(t, t0, 0.12); x = W/2; tot = sum(d.textlength(w_+" ", font=F(sz)) for w_ in words); x0 = x-tot/2
            for w_ in words:
                k = w_.strip(".,!?").lower(); col = KEY.get(k, (255, 255, 255)); text(d, (x0, H*0.70), w_, sz, col, 9, "lm"); x0 += d.textlength(w_+" ", font=F(sz))
def overlay(img, t):
    img = img.convert("RGB").resize((W, H), Image.LANCZOS)
    b = img.filter(ImageFilter.GaussianBlur(18)); img = Image.blend(img, Image.eval(b, lambda v: min(255, int(v*1.15))), 0.12)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    if t < EV["cold_end"]:
        text(d, (W/2, H*0.12), "IN THIS TOWN...", 104*u*pop(t, 0.05), (255, 255, 255), 10)
    cards = [(EV["cold_end"], "MONDAY", KEY["red"]), (L[2], "TUESDAY", KEY["blue"]), (L[4], "WEDNESDAY", KEY["green"]), (L[6], "MIDNIGHT", (210, 210, 230))]
    for t0, s, c in cards:
        if t0 <= t < t0+1.5: k = pop(t, t0); text(d, (W/2, H*0.15), s, 96*u*k, c, 9)
    if EV["burst"]+0.3 <= t < EV["burst"]+1.8: text(d, (W/2, H*0.15), "THURSDAY", 96*u*pop(t, EV["burst"]+0.3), KEY["yellow"], 9)
    caption(d, t)
    if t >= END-2.4:
        k = min(1, (t-(END-2.4))/0.3); d.rectangle((0, 0, W, H), fill=(0, 0, 0, int(150*k)))
        text(d, (W/2, H*0.40), "WHICH COLOR", 120*u*k, (255, 255, 255), 10); text(d, (W/2, H*0.48), "WOULD YOU SAVE?", 110*u*k, KEY["yellow"], 10)
        text(d, (W/2, H*0.58), "COMMENT BELOW", 64*u*k, (230, 230, 230), 7)
    img.paste(ov, (0, 0), ov); return img
if __name__ == "__main__":
    fs = sorted(f for f in os.listdir(FR) if f.endswith(".png")); tmp = os.path.join(HERE, "ov16"); os.makedirs(tmp, exist_ok=True)
    for f in fs:
        n = int(f[:4]); out = os.path.join(tmp, f"{n:04d}.jpg")
        if os.path.exists(out) and not os.environ.get("FORCE"): continue
        overlay(Image.open(os.path.join(FR, f)), n/30).save(out, quality=94)
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    subprocess.run(f"ffmpeg -y -loglevel error -framerate 30 -i {tmp}/%04d.jpg -i {HERE}/soundtrack.m4a -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a copy -shortest {OUT}", shell=True)
    print("DONE", OUT)
