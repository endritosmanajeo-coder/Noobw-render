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
TXT = {0: "In this town, a color disappears every day.", 1: "Tomorrow it's yellow... and I'm yellow!", 2: "Monday. Red was gone.", 3: "Wait, where did the red go?!",
       4: "Tuesday. Blue.", 5: "Bro! My shirt!", 6: "Relax, bro. I'm already grey. Can't touch me.", 7: "Wednesday. Green.", 8: "Not my pants!",
       9: "Breaking news. Tomorrow... yellow.", 10: "No no no no no!", 11: "Bye bye, banana boy.", 12: "At midnight, it came for him.", 13: "Nah! Not the drip!",
       14: "But it forgot one color.", 15: "Orange! My headphones!", 16: "And every color came back.", 17: "Bro... why am I pink?", 18: "Lucky. Because tomorrow... grey disappears.", 19: "...Wait."}
KEY = {"red": (255, 70, 60), "blue": (70, 140, 255), "green": (80, 220, 90), "yellow": (255, 215, 40), "orange": (255, 140, 30), "pink": (255, 110, 190), "grey": (170, 170, 175), "drip!": (255, 200, 40), "pink?": (255, 110, 190)}
def text(d, xy, s, size, fill, stroke=8, anchor="mm"):
    d.text(xy, s, font=F(size), fill=fill, anchor=anchor, stroke_width=int(stroke*u), stroke_fill=(0, 0, 0))
def pop(t, t0, d=0.18): x = (t-t0)/d; return 0 if x < 0 else (1+0.25*math.sin(min(1, x)*math.pi) if x < 1 else 1)
def caption(d, t):
    """SensBlox-style: one big word at a time, centered"""
    for i in TXT:
        if L[i] <= t < L[i]+D[i]+0.1:
            w = TXT[i].split(); per = D[i]/len(w); idx = min(len(w)-1, int((t-L[i])/per)); t0 = L[i]+idx*per; word = w[idx]
            k = word.strip(".,!?").lower(); col = KEY.get(k, (255, 255, 255))
            text(d, (W/2, H*0.60), word, 120*u*pop(t, t0, 0.1), col, 10)
def overlay(img, t):
    img = img.convert("RGB").resize((W, H), Image.LANCZOS)
    b = img.filter(ImageFilter.GaussianBlur(18)); img = Image.blend(img, Image.eval(b, lambda v: min(255, int(v*1.15))), 0.12)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    if t < EV["cold_end"]:
        text(d, (W/2, H*0.12), "IN THIS TOWN...", 104*u*pop(t, 0.05), (255, 255, 255), 10)
        if t >= L[1]: text(d, (W/2, H*0.19), "YELLOW IS NEXT", 80*u*pop(t, L[1]), KEY["yellow"], 9)
    cards = [(L[2], "MONDAY", KEY["red"]), (L[4], "TUESDAY", KEY["blue"]), (L[7], "WEDNESDAY", KEY["green"]), (L[12], "MIDNIGHT", (210, 210, 230))]
    for t0, s, c in cards:
        if t0 <= t < t0+1.5: k = pop(t, t0); text(d, (W/2, H*0.15), s, 96*u*k, c, 9)
    if EV["burst"]+0.3 <= t < EV["burst"]+1.8: text(d, (W/2, H*0.15), "THURSDAY", 96*u*pop(t, EV["burst"]+0.3), KEY["yellow"], 9)
    caption(d, t)
    if t >= END-2.4:
        k = min(1, (t-(END-2.4))/0.3); d.rectangle((0, 0, W, H), fill=(0, 0, 0, int(150*k)))
        text(d, (W/2, H*0.38), "SHOULD THE PRO", 110*u*k, (255, 255, 255), 10); text(d, (W/2, H*0.46), "DISAPPEAR?", 130*u*k, KEY["grey"], 10)
        text(d, (W/2, H*0.56), "PART 2 IF YOU WANT IT", 60*u*k, KEY["yellow"], 7)
    img.paste(ov, (0, 0), ov); return img
if __name__ == "__main__":
    fs = sorted(f for f in os.listdir(FR) if f.endswith(".png")); tmp = os.path.join(HERE, "ov16b"); os.makedirs(tmp, exist_ok=True)
    for f in fs:
        n = int(f[:4]); out = os.path.join(tmp, f"{n:04d}.jpg")
        if os.path.exists(out) and not os.environ.get("FORCE"): continue
        overlay(Image.open(os.path.join(FR, f)), n/30).save(out, quality=94)
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    subprocess.run(f"ffmpeg -y -loglevel error -framerate 30 -i {tmp}/%04d.jpg -i {HERE}/soundtrack.m4a -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a copy -shortest {OUT}", shell=True)
    print("DONE", OUT)
