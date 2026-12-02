"""Ep10 overlay pass (GTA 6 parody): Steal-an-Egg HUD (RUN!!, Drop, Shop/Index), trap timers, 7-SECONDS-LATER cards, labels, hook, pops, captions, end card."""
import sys, os, json, math, glob, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
FONT = os.path.join(HERE, "Anton-Regular.ttf")
COLD, GO, CRASH, STORE, STARS, RED, RAMP, SPLASH = (EV[k] for k in ("cold_end", "go", "crash", "store", "stars", "redlight", "ramp", "splash"))
TXT = {0: "He waited thirteen years for this.", 1: "GTA 6, chat. Thirteen years. Watch a pro steal a supercar.", 2: "...the palm tree came out of nowhere.", 3: "Easy money. Everybody give me the cash!",
       4: "Sir. That's a banana. And you're live.", 5: "Five stars, chat! I'm literally a legend!", 6: "Bro is speedrunning jail.", 7: "...the pool came out of nowhere.", 8: "Thirteen years, lil bro."}
NOOB = {0, 6, 8}; CASH = {4}
_fc = {}
def F(sz): sz = max(8, int(sz)); _fc.setdefault(sz, ImageFont.truetype(FONT, sz)); return _fc[sz]
def clamp(x, a=0, b=1): return max(a, min(b, x))
def pop(t, t0):
    k = clamp((t-t0)/0.2); c = 1.9; return 1+(c+1)*(k-1)**3+c*(k-1)**2 if k < 1 else 1
def text(d, xy, s, sz, fill=(255, 255, 255), stroke=6, anchor="mm"):
    d.text(xy, s, font=F(sz), fill=fill, stroke_width=max(2, int(stroke*sz/60)), stroke_fill=(0, 0, 0), anchor=anchor)
def bloom(im):
    im = ImageEnhance.Color(im.convert("RGB")).enhance(1.15); im = ImageEnhance.Contrast(im).enhance(1.08)
    br = im.point(lambda v: max(0, v-240)*2).filter(ImageFilter.GaussianBlur(im.size[0]/70)); return ImageChops.add(im, br)
def btn(d, box, fill, label, u):
    d.rounded_rectangle(box, int(10*u), fill=fill, outline=(0, 0, 0), width=int(3*u)); text(d, ((box[0]+box[2])/2, (box[1]+box[3])/2), label, (box[3]-box[1])*0.62, (255, 255, 255), 4)
def label(d, a, lines, W, H, u, base=1.0):
    if not a or a[2] <= 0 or not (-0.1 < a[0] < 1.1 and -0.1 < a[1] < 1.1): return
    s = clamp(a[3]*6*base, 0.75, 1.5)*u; x, y = a[0]*W, a[1]*H; y = max(y-sum(sz for _, sz, _ in lines)*s*1.05, H*0.05)
    for txt, sz, col in lines: text(d, (x, y), txt, sz*s, col, 5); y += sz*s*1.08
def star(d, cx, cy, r, fill, outline, w):
    pts = []
    for k in range(10):
        a = -math.pi/2+k*math.pi/5; rr = r if k % 2 == 0 else r*0.45; pts.append((cx+rr*math.cos(a), cy+rr*math.sin(a)))
    d.polygon(pts, fill=fill, outline=outline, width=w)
def overlay(im, t, A):
    W, H = im.size; u = W/720
    if CRASH+0.15 <= t < CRASH+1.0: im = ImageEnhance.Color(im).enhance(0.15)
    im = bloom(im).convert("RGBA")
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if COLD <= t < END-2.4 or t < COLD:
        n = 5 if (t < COLD or t >= STARS+0.75) else (int(clamp((t-STARS)/0.15+1, 0, 5)) if t >= STARS else 0)
        for k in range(5):
            cx = W-40*u-(4-k)*52*u; on = k < n; pul = 1+0.12*math.sin(t*12) if on else 1
            star(d, cx, 150*u if t < COLD else 52*u, 22*u*pul, (255, 255, 255, 255) if on else (0, 0, 0, 90), (0, 0, 0, 255), int(3*u))
        if t >= COLD:
            text(d, (W-24*u, 100*u), "$13", 40*u, (120, 230, 120), 4, anchor="rm")
            cx, cy, r = 92*u, H-150*u, 70*u; d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=(30, 40, 50, 200), outline=(0, 0, 0), width=int(4*u))
            d.line((cx-r*0.9, cy+10*u, cx+r*0.9, cy-6*u), fill=(200, 200, 200, 220), width=int(7*u)); d.line((cx-10*u, cy-r*0.8, cx+4*u, cy+r*0.8), fill=(200, 200, 200, 160), width=int(5*u))
            d.polygon([(cx, cy-12*u), (cx-9*u, cy+9*u), (cx+9*u, cy+9*u)], fill=(255, 255, 255))
            if t >= STARS+0.3 and int(t*6) % 2 == 0: d.ellipse((cx-r, cy-r, cx+r, cy+r), outline=(255, 40, 40) if int(t*3) % 2 else (60, 90, 255), width=int(6*u))
    if L[4]-0.3 <= t < STARS:
        d.rounded_rectangle((W/2-150*u, H*0.13, W/2+150*u, H*0.13+56*u), int(12*u), fill=(220, 30, 50, 235)); text(d, (W/2, H*0.13+28*u), "LIVE  %s.%dM" % (1+int((t-L[4])*2), int(t*37) % 10), 32*u, (255, 255, 255), 3)
    if t < COLD:
        text(d, (W/2, H*0.23), "HE WAITED 13 YEARS", 70*u*pop(t, 0.05), (255, 255, 255), 9); text(d, (W/2, H*0.3), "FOR THIS", 90*u*pop(t, 0.2), (255, 120, 200), 9)
    if COLD-0.1 <= t < COLD+1.0: text(d, (W/2, H*0.3), "1 MINUTE EARLIER...", 56*u*pop(t, COLD-0.1), (255, 255, 255), 7)
    if CRASH+0.15 <= t < CRASH+1.0: text(d, (W/2, H*0.45), "WASTED", 130*u*pop(t, CRASH+0.15), (220, 30, 30), 10)
    POPS = [(L[1]+0.6, GO-0.1, "13 YEARS", (255, 120, 200)), (L[4]+0.5, STARS-0.1, "IT'S A BANANA", (255, 230, 60)), (STARS+0.8, L[5]+D[5], "5 STARS", (255, 255, 255)),
            (L[6]+0.2, RAMP-0.1, "SPEEDRUNNING JAIL", (120, 220, 255)), (SPLASH, SPLASH+0.9, "SPLASH", (80, 200, 255)), (L[8]+0.3, END-2.4, "BUSTED", (60, 120, 255))]
    for t0, t1, s, col in POPS:
        if t0 <= t < t1: jit = 6*math.sin(t*60)*u if t-t0 < 0.35 else 0; text(d, (W/2+jit, H*0.64), s, (62 if len(s) > 12 else 88)*u*pop(t, t0), col, 9)
    for i in range(0, 9):
        if L[i] <= t < L[i]+D[i]+0.15:
            sz = 31*u; tw = d.textlength(TXT[i], font=F(sz))
            if tw > W*0.92: sz = sz*W*0.92/tw
            text(d, (W/2, H*0.78), TXT[i], sz, (255, 255, 255) if i in NOOB else ((255, 160, 200) if i in CASH else (255, 215, 90)), 5)
    im = Image.alpha_composite(im, lay)
    if CRASH <= t < CRASH+0.12: im = Image.alpha_composite(im, Image.new("RGBA", im.size, (255, 255, 255, 180)))
    if t >= END-2.4:
        k = clamp((t-END+2.4)/0.3); card = Image.new("RGBA", im.size, (0, 0, 0, int(150*k))); dd = ImageDraw.Draw(card)
        text(dd, (W/2, H*0.36), "W NOOB", 120*u*pop(t, END-2.4), (90, 255, 110), 10); text(dd, (W/2, H*0.47), "or", 60*u, (255, 255, 255), 6)
        text(dd, (W/2, H*0.57), "L PRO?", 120*u*pop(t, END-2.2), (255, 70, 70), 10); text(dd, (W/2, H*0.7), "COMMENT BELOW", 50*u, (255, 255, 255), 6); im = Image.alpha_composite(im, card)
    return im.convert("RGB")

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]; tmp = os.path.join(os.path.dirname(os.path.abspath(out)), "ov10"); os.makedirs(tmp, exist_ok=True)
    files = sorted(glob.glob(os.path.join(src, "[0-9][0-9][0-9][0-9].png")))
    for f in files:
        n = int(os.path.basename(f)[:4]); j = f[:-4]+".json"; A = json.load(open(j)) if os.path.exists(j) else {}
        overlay(Image.open(f), n/FPS, A).save(os.path.join(tmp, f"{n:04d}.jpg"), quality=95)
    subprocess.run([shutil.which("ffmpeg"), "-y", "-loglevel", "error", "-framerate", str(FPS), "-start_number", str(int(os.path.basename(files[0])[:4])), "-i", os.path.join(tmp, "%04d.jpg"), "-i", os.path.join(HERE, "soundtrack.m4a"),
                    "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    shutil.rmtree(tmp, ignore_errors=True); print("DONE", out)
