"""Ep4 overlay pass: Steal-an-Egg HUD (RUN!!, Drop, Shop/Index), trap timers, 7-SECONDS-LATER cards, labels, hook, pops, captions, end card."""
import sys, os, json, math, glob, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
FONT = os.path.join(HERE, "Anton-Regular.ttf")
COLD, BOOM, CRASH, CUFF = (EV[k] for k in ("cold_end", "boom", "crash", "cuff"))
TXT = {0: "3 weeks of planning... ruined by my first day as a cop.", 1: "Green keycard. Bomb backpack. Chat, this is the heist of the century.", 2: "Ooh, police job! Free car!", 3: "Three... two... one...",
       4: "We're rich, chat! +1,000,000 aura!", 5: "Wait, which one is the brake?", 6: "You don't even know how to DRIVE?!", 7: "First day, bro.", 8: "Brookhaven doesn't even have real money!", 9: "Then why'd you rob it?", 10: "Skill issue, lil bro."}
NOOB = {0, 2, 5, 7, 9, 10}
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
def overlay(im, t, A):
    W, H = im.size; u = W/720
    im = bloom(im).convert("RGBA"); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if COLD <= t < END-2.2:  # round menu icons on the left (RP game style)
        for i, (lab, col) in enumerate((("HOME", (80, 170, 255)), ("CARS", (255, 170, 60)), ("JOBS", (90, 210, 110)), ("AVATAR", (200, 120, 255)))):
            y = H*0.34+i*62*u; d.ellipse((12*u, y, 62*u, y+50*u), fill=col+(235,), outline=(0, 0, 0), width=int(3*u)); text(d, (37*u, y+25*u), lab[0], 24*u, (255, 255, 255), 3)
    if L[2]-0.3 <= t < L[3]-0.2:  # job menu
        x0, y0 = 80*u, H*0.42; d.rounded_rectangle((x0, y0, x0+300*u, y0+230*u), int(14*u), fill=(25, 28, 35, 230), outline=(255, 255, 255), width=int(2*u))
        text(d, (x0+150*u, y0+28*u), "JOBS", 30*u, (255, 255, 255), 3)
        for i, j in enumerate(("Police", "Firefighter", "Doctor", "Criminal")):
            yy = y0+60*u+i*42*u; hl = j == "Police" and t > L[2]+0.2
            d.rounded_rectangle((x0+16*u, yy, x0+284*u, yy+34*u), int(8*u), fill=(60, 120, 255, 240) if hl else (50, 54, 62, 230)); text(d, (x0+150*u, yy+17*u), j, 20*u, (255, 255, 255), 2)
    if L[3] <= t < BOOM:  # countdown 3-2-1
        k = (t-L[3])/max(0.5, (BOOM-L[3]))*3; n = 3-int(min(2.99, k)); text(d, (W/2, H*0.42), str(n), 220*u*pop(t, L[3]+(3-n)*(BOOM-L[3])/3), (255, 60, 50), 12)
    if t < COLD:
        text(d, (W/2, H*0.11), "HE PLANNED THIS", 80*u*pop(t, 0.05), (255, 255, 255), 9); text(d, (W/2, H*0.19), "FOR 3 WEEKS", 80*u*pop(t, 0.2), (255, 220, 40), 9)
        if A.get("pro") and A["pro"][2] > 0 and 0 < A["pro"][0] < 1:
            x, y = A["pro"][0]*W, A["pro"][1]*H+80*u; rr = 100*u
            d.ellipse((x-rr, y-rr, x+rr, y+rr), outline=(255, 30, 30, 255), width=int(9*u)); d.line((x-rr-130*u, y+rr+170*u, x-rr*0.7, y+rr*0.7), fill=(255, 30, 30, 255), width=int(14*u))
    if COLD-0.1 <= t < COLD+0.9: text(d, (W/2, H*0.3), "3 WEEKS EARLIER...", 58*u*pop(t, COLD-0.1), (255, 255, 255), 7)
    if CUFF <= t < END-2.2: text(d, (W-16*u, H*0.05), "ARRESTED", 34*u, (255, 80, 70), 4, anchor="rm")
    POPS = [(L[1]+1.6, L[2]-0.2, "HEIST OF THE CENTURY", (255, 220, 40)), (BOOM, BOOM+0.8, "BOOM!", (255, 140, 40)), (L[4]+0.3, L[5]-0.1, "+1,000,000 AURA", (180, 140, 255)),
            (CRASH, CRASH+0.8, "CRASH!", (255, 70, 60)), (L[7]+0.2, L[8]-0.1, "FIRST DAY", (120, 200, 255)), (L[8]+0.3, L[9]-0.1, "NO REAL MONEY", (110, 255, 120)),
            (L[10]+0.4, END-2.2, "SKILL ISSUE", (255, 255, 255))]
    for t0, t1, s, col in POPS:
        if t0 <= t < t1: jit = 6*math.sin(t*60)*u if t-t0 < 0.35 else 0; text(d, (W/2+jit, H*0.22), s, (70 if len(s) > 14 else 90)*u*pop(t, t0), col, 9)
    for i in range(0, 11):
        if L[i] <= t < L[i]+D[i]+0.15:
            sz = 31*u; tw = d.textlength(TXT[i], font=F(sz))
            if tw > W*0.92: sz = sz*W*0.92/tw
            text(d, (W/2, H*0.78), TXT[i], sz, (255, 255, 255) if i in NOOB else (255, 215, 90), 5)
    im = Image.alpha_composite(im, lay)
    if BOOM <= t < BOOM+0.25: im = Image.alpha_composite(im, Image.new("RGBA", im.size, (255, 220, 160, int(220*(1-(t-BOOM)/0.25)))))
    if t >= END-2.2:
        k = clamp((t-END+2.2)/0.3); card = Image.new("RGBA", im.size, (0, 0, 0, int(150*k))); dd = ImageDraw.Draw(card)
        text(dd, (W/2, H*0.36), "W NOOB", 120*u*pop(t, END-2.2), (90, 255, 110), 10); text(dd, (W/2, H*0.47), "or", 60*u, (255, 255, 255), 6)
        text(dd, (W/2, H*0.57), "L PRO?", 120*u*pop(t, END-2.0), (255, 70, 70), 10); text(dd, (W/2, H*0.7), "COMMENT BELOW", 50*u, (255, 255, 255), 6); im = Image.alpha_composite(im, card)
    return im.convert("RGB")

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]; tmp = os.path.join(os.path.dirname(os.path.abspath(out)), "ov5"); os.makedirs(tmp, exist_ok=True)
    files = sorted(glob.glob(os.path.join(src, "[0-9][0-9][0-9][0-9].png")))
    for f in files:
        n = int(os.path.basename(f)[:4]); j = f[:-4]+".json"; A = json.load(open(j)) if os.path.exists(j) else {}
        overlay(Image.open(f), n/FPS, A).save(os.path.join(tmp, f"{n:04d}.jpg"), quality=95)
    subprocess.run([shutil.which("ffmpeg"), "-y", "-loglevel", "error", "-framerate", str(FPS), "-start_number", str(int(os.path.basename(files[0])[:4])), "-i", os.path.join(tmp, "%04d.jpg"), "-i", os.path.join(HERE, "soundtrack.m4a"),
                    "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    shutil.rmtree(tmp, ignore_errors=True); print("DONE", out)
