"""Ep11 overlay pass (Steal a Brainrot): Steal-an-Egg HUD (RUN!!, Drop, Shop/Index), trap timers, 7-SECONDS-LATER cards, labels, hook, pops, captions, end card."""
import sys, os, json, math, glob, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
FONT = os.path.join(HERE, "Anton-Regular.ttf")
COLD, UNLOCK, HOLDE, GRAB, BONK, TRALA, CHANT, NOOBINI, ELEV = (EV[k] for k in ("cold_end", "unlock", "holde", "grab", "bonk", "trala", "chant", "noobini", "elev"))
TXT = {0: "He said his base is unstealable.", 1: "Chat. Strawberry Elephant. Secret. Base locked. Literally unstealable.", 2: "Bro. Your lock just ran out.", 3: "Then I'll just hold E. Easy.",
       4: "Thanks for the free elephant.", 5: "GET BACK HERE!", 6: "...the log hit me with a bat.", 7: "Should've held the right E, lil bro."}
NOOB = {0, 2, 4, 7}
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
        money = "$1.24B" if t < HOLDE else ("$11.24B" if t < GRAB+0.5 else "$11.24B")
        text(d, (24*u, H*0.885), money, 40*u, (110, 255, 120), 4, anchor="lm"); text(d, (24*u, H*0.92), "+$10B/s" if t < GRAB else "+$0/s", 22*u, (255, 255, 255), 3, anchor="lm")
        if t < UNLOCK+0.05:
            left = max(0, int(math.ceil((UNLOCK-t)*1.2)))
            bb(d, A.get("base"), [("LOCKED %ds" % left, 38, (255, 230, 60))], W, H, u, 1.1)
        elif t < L[4]+D[4]: bb(d, A.get("base"), [("UNLOCKED", 40, (255, 60, 60))], W, H, u, 1.1)
        if t < GRAB: bb(d, A.get("ele"), [("Strawberry Elephant", 24, (255, 255, 255)), ("SECRET", 26, (40, 40, 40) if int(t*4) % 2 else (255, 255, 255)), ("$10B/s", 24, (110, 255, 120))], W, H, u)
        if HOLDE-0.6 <= t < HOLDE+1.4:
            a = A.get("pad")
            if a and a[2] > 0:
                x, y = a[0]*W, a[1]*H-120*u; d.rounded_rectangle((x-90*u, y-28*u, x+90*u, y+28*u), int(10*u), fill=(20, 20, 20, 210)); d.rounded_rectangle((x-82*u, y-20*u, x-42*u, y+20*u), int(6*u), fill=(255, 255, 255)); text(d, (x-62*u, y), "E", 24*u, (0, 0, 0), 1); text(d, (x+20*u, y), "Collect", 24*u, (255, 255, 255), 3)
        if GRAB+0.3 <= t < CHANT:
            k = int(t*4) % 2; d.rounded_rectangle((W*0.06, H*0.16, W*0.94, H*0.16+64*u), int(12*u), fill=(200, 20, 20, 230) if k else (150, 10, 10, 230))
            text(d, (W/2, H*0.16+32*u), "YOUR BRAINROT IS BEING STOLEN!", 28*u, (255, 255, 255), 3)
    if t < COLD:
        text(d, (W/2, H*0.08), "HE SAID HIS BASE", 72*u*pop(t, 0.05), (255, 255, 255), 9); text(d, (W/2, H*0.15), "IS UNSTEALABLE", 76*u*pop(t, 0.2), (255, 220, 40), 9)
    if COLD-0.1 <= t < COLD+1.0: text(d, (W/2, H*0.3), "1 MINUTE EARLIER...", 56*u*pop(t, COLD-0.1), (255, 255, 255), 7)
    POPS = [(L[1]+2.0, UNLOCK-0.1, "UNSTEALABLE", (255, 220, 40)), (HOLDE+0.1, GRAB+0.6, "WRONG E", (255, 70, 70)), 
            (ELEV+0.2, L[4]-0.05, "STRAWBERRY ELEFANTE", (255, 80, 110)), (L[4], TRALA, "YOINK", (255, 255, 255)), (TRALA+0.1, L[5]-0.05, "TRALALERO TRALALA", (90, 170, 255)), (CHANT+0.2, BONK+0.9, "TUNG TUNG TUNG SAHUR", (255, 170, 60)), (NOOBINI, NOOBINI+1.2, "NOOBINI!", (255, 220, 40)), (L[7]+0.4, NOOBINI-0.05, "SKILL ISSUE", (255, 255, 255))]
    if t < COLD: POPS = [(0.0, COLD, "TUNG TUNG TUNG SAHUR", (255, 170, 60))]
    if HOLDE+0.25 <= t < HOLDE+1.3: text(d, (W/2, H*0.5-60*u*(t-HOLDE)), "+$10B", 84*u*pop(t, HOLDE+0.25), (110, 255, 120), 9)
    for t0, t1, s, col in POPS:
        if t0 <= t < t1: jit = 6*math.sin(t*60)*u if t-t0 < 0.35 else 0; text(d, (W/2+jit, H*0.64), s, (62 if len(s) > 12 else 88)*u*pop(t, t0), col, 9)
    for i in range(0, 8):
        if L[i] <= t < L[i]+D[i]+0.15:
            sz = 31*u; tw = d.textlength(TXT[i], font=F(sz))
            if tw > W*0.92: sz = sz*W*0.92/tw
            text(d, (W/2, H*0.78), TXT[i], sz, (255, 255, 255) if i in NOOB else (255, 215, 90), 5)
    im = Image.alpha_composite(im, lay)
    if (BONK <= t < BONK+0.1) or (EV['hookbonk'] <= t < EV['hookbonk']+0.1): im = Image.alpha_composite(im, Image.new("RGBA", im.size, (255, 255, 255, 150)))
    if t >= END-2.4:
        k = clamp((t-END+2.4)/0.3); card = Image.new("RGBA", im.size, (0, 0, 0, int(150*k))); dd = ImageDraw.Draw(card)
        text(dd, (W/2, H*0.36), "W NOOB", 120*u*pop(t, END-2.4), (90, 255, 110), 10); text(dd, (W/2, H*0.47), "or", 60*u, (255, 255, 255), 6)
        text(dd, (W/2, H*0.57), "L PRO?", 120*u*pop(t, END-2.2), (255, 70, 70), 10); text(dd, (W/2, H*0.7), "COMMENT BELOW", 50*u, (255, 255, 255), 6); im = Image.alpha_composite(im, card)
    return im.convert("RGB")

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]; tmp = os.path.join(os.path.dirname(os.path.abspath(out)), "ov11"); os.makedirs(tmp, exist_ok=True)
    files = sorted(glob.glob(os.path.join(src, "[0-9][0-9][0-9][0-9].png")))
    for f in files:
        n = int(os.path.basename(f)[:4]); j = f[:-4]+".json"; A = json.load(open(j)) if os.path.exists(j) else {}
        overlay(Image.open(f), n/FPS, A).save(os.path.join(tmp, f"{n:04d}.jpg"), quality=95)
    subprocess.run([shutil.which("ffmpeg"), "-y", "-loglevel", "error", "-framerate", str(FPS), "-start_number", str(int(os.path.basename(files[0])[:4])), "-i", os.path.join(tmp, "%04d.jpg"), "-i", os.path.join(HERE, "soundtrack.m4a"),
                    "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    shutil.rmtree(tmp, ignore_errors=True); print("DONE", out)
