"""Ep8 overlay pass (Grow a Garden 2): Steal-an-Egg HUD (RUN!!, Drop, Shop/Index), trap timers, 7-SECONDS-LATER cards, labels, hook, pops, captions, end card."""
import sys, os, json, math, glob, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
FONT = os.path.join(HERE, "Anton-Regular.ttf")
COLD, NIGHT, LEAVE, UNLOCK, GRAB, SIT, WHERE, MOON = (EV[k] for k in ("cold_end", "night", "leave", "unlock", "grab", "sit", "where", "moon"))
TXT = {0: "He left his garden for one second.", 1: "Chat. One billion sheckle fruit. And if I stand in my garden, nobody can steal it.", 2: "", 3: "",
       4: "Be right back, chat!", 5: "...he left.", 6: "Sam! Every seed you got!", 7: "Wait. Where's my fruit?!", 8: "What fruit?", 9: "Bro, you're sitting on it!", 10: "Finders keepers, lil bro."}
NOOB = {0, 2, 5, 8, 10}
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
def bb(d, A, lines, W, H, u, s=1.0):
    if not A or A[2] <= 0 or not (-0.05 < A[0] < 1.05 and -0.05 < A[1] < 1.05): return
    x, y = A[0]*W, A[1]*H; sc = clamp(A[3]*7, 0.6, 1.4)*u*s
    for txt, sz, col in lines: text(d, (x, y), txt, sz*sc, col, 5); y += sz*sc*1.1
def overlay(im, t, A):
    W, H = im.size; u = W/720
    im = bloom(im).convert("RGBA"); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if COLD <= t < END-2.4:
        for i, (lab, col) in enumerate((("SEEDS", (40, 130, 235)), ("GARDEN", (120, 70, 35)), ("SELL", (225, 35, 35)))):
            x = W/2-200*u+i*135*u; d.rounded_rectangle((x, 22*u, x+125*u, 66*u), int(6*u), fill=col+(240,), outline=(0, 0, 0), width=int(3*u)); text(d, (x+62*u, 44*u), lab, 24*u, (255, 255, 255), 3)
        money = "1,000,000,000\u00a2" if t < L[6]+D[6]*0.8 else "12,750\u00a2"
        text(d, (22*u, H*0.86), money, 30*u, (110, 255, 120), 4, anchor="lm")
        if NIGHT+0.8 <= t < L[7]-0.1:
            locked = not (UNLOCK <= t < L[7]+0.9)
            bb(d, A.get("garden"), [("LOCKED" if locked else "UNLOCKED", 40, (90, 255, 110) if locked else (255, 60, 60))], W, H, u, 1.2)
    if t < SIT+0.3: bb(d, A.get("fruit"), [("Candy Blossom", 26, (255, 255, 255)), ("[Gold]", 24, (255, 210, 60))], W, H, u)
    elif t >= MOON: bb(d, A.get("fruit"), [("Candy Blossom", 26, (255, 255, 255)), ("[Gold, Moonlit]", 24, (210, 150, 255)), ("2,000,000,000\u00a2", 24, (110, 255, 120))], W, H, u)
    if L[6]-0.3 <= t < L[6]+D[6]+0.3: bb(d, A.get("sam"), [("Sam", 30, (255, 255, 255))], W, H, u)
    if GRAB-0.9 <= t < GRAB and A.get("fruit"):
        a = A["fruit"]; x, y = a[0]*W, a[1]*H+150*u; d.rounded_rectangle((x-90*u, y-28*u, x+90*u, y+28*u), int(10*u), fill=(20, 20, 20, 210)); d.rounded_rectangle((x-82*u, y-20*u, x-42*u, y+20*u), int(6*u), fill=(255, 255, 255)); text(d, (x-62*u, y), "E", 24*u, (0, 0, 0), 1); text(d, (x+20*u, y), "Steal", 26*u, (255, 255, 255), 3)
    if NIGHT <= t < NIGHT+1.6:
        k = clamp((t-NIGHT)/0.3); d.rounded_rectangle((W/2-230*u, H*0.33, W/2+230*u, H*0.33+110*u), int(12*u), fill=(30, 20, 60, int(220*k)), outline=(0, 0, 0, int(255*k)), width=int(4*u))
        text(d, (W/2, H*0.33+32*u), "Night", 44*u, (255, 230, 90), 4); text(d, (W/2, H*0.33+78*u), "Gardens can be stolen from!", 26*u, (200, 160, 255), 3)
    if t < COLD:
        text(d, (W/2, H*0.1), "HE LEFT HIS GARDEN", 70*u*pop(t, 0.05), (255, 255, 255), 9); text(d, (W/2, H*0.17), "FOR 1 SECOND", 80*u*pop(t, 0.2), (255, 220, 40), 9)
        if A.get("fruit") and A["fruit"][2] > 0:
            x, y = A["fruit"][0]*W, A["fruit"][1]*H+140*u; rr = 150*u
            d.ellipse((x-rr, y-rr, x+rr, y+rr), outline=(255, 30, 30, 255), width=int(9*u)); d.line((x+rr+50*u, y+rr+130*u, x+rr*0.72, y+rr*0.72), fill=(255, 30, 30, 255), width=int(14*u))
    if COLD-0.1 <= t < COLD+1.0: text(d, (W/2, H*0.3), "1 MINUTE EARLIER...", 56*u*pop(t, COLD-0.1), (255, 255, 255), 7)
    POPS = [(L[1]+1.4, L[2]-0.1, "1 BILLION \u00a2", (110, 255, 120)), (L[4]+0.3, UNLOCK-0.05, "SPEEDRUN", (255, 255, 255)), (UNLOCK, UNLOCK+0.9, "UH OH", (255, 60, 60)),
            (GRAB, GRAB+0.8, "YOINK", (255, 220, 40)), (L[6]+0.3, L[6]+D[6]+0.2, "EVERY SEED", (120, 190, 255)), (WHERE, WHERE+1.0, "WHERE'S MY FRUIT", (255, 60, 60)),
            (L[10]+0.3, MOON, "FINDERS KEEPERS", (255, 255, 255)), (MOON, END-2.4, "+MOONLIT x2", (210, 150, 255))]
    for t0, t1, s, col in POPS:
        if t0 <= t < t1: jit = 6*math.sin(t*60)*u if t-t0 < 0.35 else 0; text(d, (W/2+jit, H*0.235), s, (62 if len(s) > 12 else 88)*u*pop(t, t0), col, 9)
    for i in range(0, 11):
        if TXT[i] and L[i] <= t < L[i]+D[i]+0.15:
            sz = 31*u; tw = d.textlength(TXT[i], font=F(sz))
            if tw > W*0.92: sz = sz*W*0.92/tw
            text(d, (W/2, H*0.78), TXT[i], sz, (255, 255, 255) if i in NOOB else (255, 215, 90), 5)
    im = Image.alpha_composite(im, lay)
    if MOON <= t < MOON+0.3: im = Image.alpha_composite(im, Image.new("RGBA", im.size, (200, 150, 255, int(150*(1-(t-MOON)/0.3)))))
    if t >= END-2.4:
        k = clamp((t-END+2.4)/0.3); card = Image.new("RGBA", im.size, (0, 0, 0, int(150*k))); dd = ImageDraw.Draw(card)
        text(dd, (W/2, H*0.36), "W NOOB", 120*u*pop(t, END-2.4), (90, 255, 110), 10); text(dd, (W/2, H*0.47), "or", 60*u, (255, 255, 255), 6)
        text(dd, (W/2, H*0.57), "L PRO?", 120*u*pop(t, END-2.2), (255, 70, 70), 10); text(dd, (W/2, H*0.7), "COMMENT BELOW", 50*u, (255, 255, 255), 6); im = Image.alpha_composite(im, card)
    return im.convert("RGB")

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]; tmp = os.path.join(os.path.dirname(os.path.abspath(out)), "ov8"); os.makedirs(tmp, exist_ok=True)
    files = sorted(glob.glob(os.path.join(src, "[0-9][0-9][0-9][0-9].png")))
    for f in files:
        n = int(os.path.basename(f)[:4]); j = f[:-4]+".json"; A = json.load(open(j)) if os.path.exists(j) else {}
        overlay(Image.open(f), n/FPS, A).save(os.path.join(tmp, f"{n:04d}.jpg"), quality=95)
    subprocess.run([shutil.which("ffmpeg"), "-y", "-loglevel", "error", "-framerate", str(FPS), "-start_number", str(int(os.path.basename(files[0])[:4])), "-i", os.path.join(tmp, "%04d.jpg"), "-i", os.path.join(HERE, "soundtrack.m4a"),
                    "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    shutil.rmtree(tmp, ignore_errors=True); print("DONE", out)
