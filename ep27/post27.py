"""Ep11 overlay (kit style): one word at a time, bold white with a dark outline, centred low, key words yellow; end card. python3 post22.py fr out.mp4"""
import json, os, sys, math, subprocess, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); FR, OUT = sys.argv[1], sys.argv[2]
W, H = 1080, 1920; u = W/1080; FONT = os.path.join(HERE, "Anton-Regular.ttf"); _fc = {}
END_CARD = 49.0
def F(s):
    s = max(8, int(s))
    if s not in _fc: _fc[s] = ImageFont.truetype(FONT, s)
    return _fc[s]
WS = [(s, e, x) for s, e, x in json.load(open(os.path.join(HERE, "words.json"))) if s < 49.0]
FIX = {"Mr.": "MISTER", "danced": "dance"}
J = []
for s_, e_, x in WS:
    if J and J[-1][2] == "3" and x == "a": J[-1] = (J[-1][0], e_, "3 A"); continue
    if J and J[-1][2] == "3 A" and x.startswith(".m"): J[-1] = (J[-1][0], e_, "3 A.M."); continue
    J.append((s_, e_, FIX.get(x, x)))
WS = J
YEL = (255, 214, 40); RED = (255, 60, 50)
KEY = {"midnight,": YEL, "scarecrow": RED, "dances.": RED, "dance": YEL, "forever.": RED, "twist.": YEL, "moonwalk": YEL, "sleep.": YEL, "rule.": YEL,
       "close": RED, "eyes.": RED, "me?": YEL, "worst": RED, "tripped": YEL, "laugh": YEL, "copy": RED, "sees,": RED, "opened": RED,
       "there.": RED, "ten": RED, "tall.": RED, "dancing.": RED, "move.": RED, "badly...": YEL, "me.": YEL, "wrong": YEL, "tripped.": YEL, "face...": YEL,
       "apart.": RED, "never": RED, "like": YEL, "dance,": YEL, "dance.": RED, "badly,": YEL, "face,": YEL, "tall,": RED, "me,": RED, "tripped,": YEL, "10": RED, "meters": RED}
def norm(x): return x.lower()
def text(d, xy, s, size, fill, stroke=9, anchor="mm"):
    d.text(xy, s, font=F(size), fill=fill, anchor=anchor, stroke_width=int(stroke*u), stroke_fill=(0, 0, 0))
def pop(t, t0, dd=0.1): x = (t-t0)/dd; return 0 if x < 0 else (1+0.22*math.sin(min(1, x)*math.pi) if x < 1 else 1)
def caption(d, t):
    for i, (s, e, x) in enumerate(WS):
        nxt = WS[i+1][0] if i+1 < len(WS) else s+0.7
        if s-0.03 <= t < min(nxt, max(e, s+0.25)+0.35):
            word = x.upper() if x == "3 A.M." else x.upper().rstrip(",.")
            col = KEY.get(norm(x), (255, 255, 255)); text(d, (W/2, H*0.70), word, 132*u*pop(t, s), col, 11); return
def fade(t, a, b, f=0.25): return max(0.0, min(1.0, (t-a)/f, (b-t)/f))
def overlay(img, t):
    img = img.convert("RGB").resize((W, H), Image.LANCZOS)
    b = img.filter(ImageFilter.GaussianBlur(18)); img = Image.blend(img, Image.eval(b, lambda v: min(255, int(v*1.12))), 0.12)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    if t < 2.0:
        a = fade(t, -1, 2.0); text(d, (W/2, H*0.13), "IN THIS TOWN...", 104*u, (255, 255, 255, int(255*a)), 10)
    if t < END_CARD: caption(d, t)
    else:
        k = min(1, (t-END_CARD)/0.35); d.rectangle((0, 0, W, H), fill=(0, 0, 0, int(185*k)))
        text(d, (W/2, H*0.36), "IF YOU DON'T LIKE...", 92*u*pop(t, END_CARD, 0.15), (255, 255, 255), 10)
        if t > END_CARD+0.5: text(d, (W/2, H*0.44), "IT DANCES AT", 112*u*pop(t, END_CARD+0.5, 0.15), RED, 11)
        if t > END_CARD+0.9: text(d, (W/2, H*0.52), "YOUR WINDOW", 92*u*pop(t, END_CARD+0.9, 0.15), (255, 255, 255), 10)
        if t > END_CARD+1.5: text(d, (W/2, H*0.61), "CAN YOU DANCE WORSE THAN HIM?", 56*u, (255, 214, 40), 7)
    img.paste(ov, (0, 0), ov)
    return img
if __name__ == "__main__":
    fs = sorted(f for f in os.listdir(FR) if f.endswith(".png")); tmp = os.path.join(HERE, "ov27"); os.makedirs(tmp, exist_ok=True)
    only = os.environ.get("ONLY")
    for f in fs:
        n = int(f[:4]); out = os.path.join(tmp, f"{n:04d}.jpg")
        if only and n not in [int(x) for x in only.split(",")]: continue
        if os.path.exists(out) and not os.environ.get("FORCE"): continue
        overlay(Image.open(os.path.join(FR, f)), n/30).save(out, quality=93)
    if only: sys.exit()
    subprocess.run(f"ffmpeg -y -loglevel error -framerate 30 -i {tmp}/%04d.jpg -i {HERE}/soundtrack.m4a -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a copy -shortest {OUT}", shell=True)
    print("DONE", OUT)
