"""Ep14 overlay pass (GTA 6 part 3: Officer Chomp). Based on Ep12 (GTA 6 part 2): Steal-an-Egg HUD (RUN!!, Drop, Shop/Index), trap timers, 7-SECONDS-LATER cards, labels, hook, pops, captions, end card."""
import sys, os, json, math, glob, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
FONT = os.path.join(HERE, "Anton-Regular.ttf")
COLD, STARS, GO, JUMP, LAND, REVEAL, CHOMP, DRAG = (EV[k] for k in ("cold_end", "stars", "go", "jump", "land", "reveal", "chomp", "drag")); SHOP = DRAG
TXT = {0: "He said cops can't catch him on water.", 1: "Chat. New plan. Cops can't catch me on water. Watch this.", 2: "Five stars on a jet ski, baby! Untouchable!", 3: "Wait. Is that... the pizza gator?!", 4: "He got promoted, lil bro."}
NOOB = {0, 4}; CASH = set()
_fc = {}
T3MID = L[3]+D[3]*0.45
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
    im = bloom(im).convert("RGBA")
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if COLD <= t < END-2.4 or t < COLD:
        n = 5 if (t < COLD or (STARS+0.75 <= t < CHOMP+1.0)) else (int(clamp((t-STARS)/0.15+1, 0, 5)) if STARS <= t < CHOMP+1.0 else 0)
        for k in range(5):
            cx = W-40*u-(4-k)*52*u; on = k < n; pul = 1+0.12*math.sin(t*12) if on else 1
            star(d, cx, 44*u if t < COLD else 52*u, 22*u*pul, (255, 255, 255, 255) if on else (0, 0, 0, 90), (0, 0, 0, 255), int(3*u))
        if t >= COLD:
            text(d, (W-24*u, 100*u), "$13", 40*u, (120, 230, 120), 4, anchor="rm")
            cx, cy, r = 92*u, H-150*u, 70*u; d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=(30, 40, 50, 200), outline=(0, 0, 0), width=int(4*u))
            d.line((cx-r*0.9, cy+10*u, cx+r*0.9, cy-6*u), fill=(200, 200, 200, 220), width=int(7*u)); d.line((cx-10*u, cy-r*0.8, cx+4*u, cy+r*0.8), fill=(200, 200, 200, 160), width=int(5*u))
            d.polygon([(cx, cy-12*u), (cx-9*u, cy+9*u), (cx+9*u, cy+9*u)], fill=(255, 255, 255))
            if STARS+0.3 <= t < SHOP and int(t*6) % 2 == 0: d.ellipse((cx-r, cy-r, cx+r, cy+r), outline=(255, 40, 40) if int(t*3) % 2 else (60, 90, 255), width=int(6*u))
    if t < COLD:
        text(d, (W/2, H*0.11), "COPS CAN'T CATCH", 74*u*pop(t, 0.05), (255, 255, 255), 9); text(d, (W/2, H*0.18), "HIM ON WATER", 90*u*pop(t, 0.2), (90, 200, 255), 9)
        if A.get("gator") and A["gator"][2] > 0:
            x, y = A["gator"][0]*W, A["gator"][1]*H+40*u; r = 95*u*(1+0.06*math.sin(t*10)); d.ellipse((x-r, y-r, x+r, y+r), outline=(255, 40, 40), width=int(8*u))
    if COLD-0.1 <= t < COLD+1.0: text(d, (W/2, H*0.3), "1 MINUTE EARLIER...", 56*u*pop(t, COLD-0.1), (255, 255, 255), 7)
    if COLD+0.4 <= t < GO and A.get("js") and A["js"][2] > 0:
        x, y = A["js"][0]*W, A["js"][1]*H+60*u; d.rounded_rectangle((x-120*u, y-28*u, x+120*u, y+28*u), int(10*u), fill=(255, 255, 255, 230), outline=(0, 0, 0), width=int(3*u)); text(d, (x, y), "RENTAL  $40/HR", 28*u, (0, 0, 0), 0)
    if GO <= t < STARS+1.2: d.rounded_rectangle((W/2-190*u, H*0.13, W/2+190*u, H*0.13+56*u), int(12*u), fill=(220, 30, 50, 235)); text(d, (W/2, H*0.13+28*u), "VEHICLE STOLEN: JET SKI", 30*u, (255, 255, 255), 3)
    if T3MID <= t < CHOMP+0.2 and A.get("gator") and A["gator"][2] > 0:
        x, y = A["gator"][0]*W, A["gator"][1]*H-40*u; k = clamp((t-T3MID)/0.2); d.rounded_rectangle((x-150*u, y-34*u, x+150*u, y+34*u), int(10*u), fill=(20, 40, 120, int(235*k)), outline=(255, 215, 40), width=int(3*u)); text(d, (x, y), "OFFICER CHOMP", 34*u, (255, 215, 40), 3)
    if DRAG+1.2 <= t < END-2.4 and A.get("gator") and A["gator"][2] > 0:
        x, y = A["gator"][0]*W, A["gator"][1]*H-30*u; d.rounded_rectangle((x-150*u, y-30*u, x+150*u, y+30*u), int(10*u), fill=(255, 215, 40, 235), outline=(0, 0, 0), width=int(3*u)); text(d, (x, y), "PROMOTED: SERGEANT", 26*u, (0, 0, 0), 0)
    if DRAG+0.9 <= t < L[4]+0.3:
        k = pop(t, DRAG+0.9); text(d, (W/2, H*0.24), "BUSTED", 130*u*k, (255, 60, 60), 10)
    POPS = [(JUMP+0.1, LAND+0.3, "UNTOUCHABLE", (90, 200, 255)), (CHOMP, CHOMP+1.0, "CHOMP", (120, 220, 90)), (L[4]+0.5, END-2.4, "L + RATIO", (255, 70, 70))]
    for t0, t1, s, col in POPS:
        if t0 <= t < t1: jit = 6*math.sin(t*60)*u if t-t0 < 0.35 else 0; text(d, (W/2+jit, H*0.64), s, (62 if len(s) > 12 else 88)*u*pop(t, t0), col, 9)
    for i in range(0, 5):
        if L[i] <= t < L[i]+D[i]+0.15:
            sz = 31*u; tw = d.textlength(TXT[i], font=F(sz))
            if tw > W*0.92: sz = sz*W*0.92/tw
            text(d, (W/2, H*0.78), TXT[i], sz, (255, 255, 255) if i in NOOB else ((255, 160, 200) if i in CASH else (255, 215, 90)), 5)
    im = Image.alpha_composite(im, lay)
    if LAND <= t < LAND+0.12: im = Image.alpha_composite(im, Image.new("RGBA", im.size, (255, 255, 255, 160)))
    if t >= END-2.4:
        k = clamp((t-END+2.4)/0.3); card = Image.new("RGBA", im.size, (0, 0, 0, int(150*k))); dd = ImageDraw.Draw(card)
        text(dd, (W/2, H*0.36), "W NOOB", 120*u*pop(t, END-2.4), (90, 255, 110), 10); text(dd, (W/2, H*0.47), "or", 60*u, (255, 255, 255), 6)
        text(dd, (W/2, H*0.57), "L PRO?", 120*u*pop(t, END-2.2), (255, 70, 70), 10); text(dd, (W/2, H*0.7), "COMMENT BELOW", 50*u, (255, 255, 255), 6); im = Image.alpha_composite(im, card)
    return im.convert("RGB")

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]; tmp = os.path.join(os.path.dirname(os.path.abspath(out)), "ov14"); os.makedirs(tmp, exist_ok=True)
    files = sorted(glob.glob(os.path.join(src, "[0-9][0-9][0-9][0-9].png")))
    for f in files:
        n = int(os.path.basename(f)[:4]); j = f[:-4]+".json"; A = json.load(open(j)) if os.path.exists(j) else {}
        overlay(Image.open(f), n/FPS, A).save(os.path.join(tmp, f"{n:04d}.jpg"), quality=95)
    subprocess.run([shutil.which("ffmpeg"), "-y", "-loglevel", "error", "-framerate", str(FPS), "-start_number", str(int(os.path.basename(files[0])[:4])), "-i", os.path.join(tmp, "%04d.jpg"), "-i", os.path.join(HERE, "soundtrack.m4a"),
                    "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    shutil.rmtree(tmp, ignore_errors=True); print("DONE", out)
