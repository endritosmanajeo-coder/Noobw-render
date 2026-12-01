"""Ep4 overlay pass: Steal-an-Egg HUD (RUN!!, Drop, Shop/Index), trap timers, 7-SECONDS-LATER cards, labels, hook, pops, captions, end card."""
import sys, os, json, math, glob, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
FONT = os.path.join(HERE, "Anton-Regular.ttf")
COLD, GRAB, S1, C1, S2, C2, S3, WAKE = (EV[k] for k in ("cold_end", "grab", "snap1", "card1", "snap2", "card2", "snap3", "wake"))
TXT = {0: "He really tried to rob me... at 3 AM.", 1: "3 AM. Noob's asleep. Divine egg. Light work.", 2: "Mmm... skill issue...", 3: "Bro is talking in his sleep.", 4: "Got it. Easy.",
       5: "Nah. Nah, nah, nah.", 6: "Okay, 7 seconds, I'm free... BRO!", 7: "How many traps does this kid have?!", 8: "Three. The max is three.", 9: "I'm actually so cooked.", 10: "Skill issue, lil bro."}
NOOB = {0, 2, 8, 10}
_fc = {}
def F(sz): sz = max(8, int(sz)); _fc.setdefault(sz, ImageFont.truetype(FONT, sz)); return _fc[sz]
def clamp(x, a=0, b=1): return max(a, min(b, x))
def pop(t, t0):
    k = clamp((t-t0)/0.2); c = 1.9; return 1+(c+1)*(k-1)**3+c*(k-1)**2 if k < 1 else 1
def text(d, xy, s, sz, fill=(255, 255, 255), stroke=6, anchor="mm"):
    d.text(xy, s, font=F(sz), fill=fill, stroke_width=max(2, int(stroke*sz/60)), stroke_fill=(0, 0, 0), anchor=anchor)
def bloom(im):
    im = ImageEnhance.Color(im.convert("RGB")).enhance(1.15); im = ImageEnhance.Brightness(im).enhance(1.12)
    br = im.point(lambda v: max(0, v-200)*2).filter(ImageFilter.GaussianBlur(im.size[0]/60)); return ImageChops.add(im, br)
def btn(d, box, fill, label, u):
    d.rounded_rectangle(box, int(10*u), fill=fill, outline=(0, 0, 0), width=int(3*u)); text(d, ((box[0]+box[2])/2, (box[1]+box[3])/2), label, (box[3]-box[1])*0.62, (255, 255, 255), 4)
def label(d, a, lines, W, H, u, base=1.0):
    if not a or a[2] <= 0 or not (-0.1 < a[0] < 1.1 and -0.1 < a[1] < 1.1): return
    s = clamp(a[3]*6*base, 0.75, 1.5)*u; x, y = a[0]*W, a[1]*H; y = max(y-sum(sz for _, sz, _ in lines)*s*1.05, H*0.05)
    for txt, sz, col in lines: text(d, (x, y), txt, sz*s, col, 5); y += sz*s*1.08
SNAPS = [(S1, C1+0.5), (S2, C2+0.5), (S3, END)]
def overlay(im, t, A):
    W, H = im.size; u = W/720
    im = bloom(im).convert("RGBA"); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    hud = COLD <= t < END-2.2 and not (C1 <= t < C1+0.8) and not (C2 <= t < C2+0.8)
    if hud:
        btn(d, (10*u, H*0.42, 130*u, H*0.42+44*u), (60, 200, 90, 235), "Shop", u); btn(d, (10*u, H*0.42+54*u, 130*u, H*0.42+98*u), (60, 150, 255, 235), "Index", u)
        text(d, (16*u, H*0.955), "2.4B speed", 28*u, (120, 220, 255), 4, anchor="lm"); text(d, (16*u, H*0.985), "$812T", 30*u, (110, 255, 120), 4, anchor="lm")
        text(d, (W-16*u, H*0.04), "3:00 AM", 30*u, (200, 210, 255), 4, anchor="rm")
    carrying = (GRAB <= t < S1) or (C1+0.5 <= t < S2) or (C2+0.5 <= t < S3)
    if carrying and hud:
        bw = 230*u; d.rounded_rectangle((W/2-bw/2, H*0.035, W/2+bw/2, H*0.035+64*u), int(16*u), fill=(220, 30, 40, 240), outline=(120, 0, 0), width=int(3*u)); text(d, (W/2, H*0.035+32*u), "RUN!!", 50*u, (255, 255, 255), 4)
        btn(d, (W/2-90*u, H*0.88, W/2+90*u, H*0.88+50*u), (225, 35, 45, 240), "Drop", u)
    if COLD <= t < S1+0.3: label(d, A.get("egg"), [("Royal Skywhale Egg", 28, (255, 255, 255)), ("DIVINE", 32, (255, 220, 60)), ("Growing... 17h 59m", 22, (190, 230, 255))], W, H, u)
    if COLD <= t < WAKE and A.get("noob") and A["noob"][2] > 0: label(d, A["noob"], [("AFK", 26, (200, 200, 210))], W, H, u, 0.8)
    for s0, s1 in SNAPS:
        if s0 <= t < s1 and hud:
            rem = max(0.0, 7.0-(t-s0)) if s1 != END else max(0.0, 7.0-(t-s0)); label(d, A.get("pro"), [(f"TRAPPED  {rem:0.1f}s", 30, (255, 80, 70))], W, H, u, 1.2)
    n = sum(1 for s0, _ in SNAPS if t >= s0)
    if S1 <= t < END-2.2 and hud: text(d, (W-16*u, H*0.09), f"TRAPS: {n}/3", 30*u, (255, 200, 80), 4, anchor="rm")
    if t < COLD:
        text(d, (W/2, H*0.11), "HE TRIED TO ROB", 80*u*pop(t, 0.05), (255, 255, 255), 9); text(d, (W/2, H*0.19), "THE NOOB AT 3 AM", 80*u*pop(t, 0.2), (255, 220, 40), 9)
        if A.get("pro") and A["pro"][2] > 0:
            x, y = A["pro"][0]*W, A["pro"][1]*H+90*u; rr = 100*u
            d.ellipse((x-rr, y-rr, x+rr, y+rr), outline=(255, 30, 30, 255), width=int(9*u)); d.line((x+rr+130*u, y+rr+170*u, x+rr*0.7, y+rr*0.7), fill=(255, 30, 30, 255), width=int(14*u))
    if COLD-0.1 <= t < COLD+0.9: text(d, (W/2, H*0.3), "1 MINUTE EARLIER...", 58*u*pop(t, COLD-0.1), (255, 255, 255), 7)
    POPS = [(L[1]+1.4, L[2]-0.1, "LIGHT WORK", (255, 255, 255)), (S1, S1+0.8, "SNAP!", (255, 220, 40)), (S2, S2+0.8, "SNAP!!", (255, 160, 40)), (S3, S3+0.9, "SNAP!!!", (255, 70, 40)),
            (L[8]+0.3, L[9]-0.1, "MAX = 3", (90, 255, 140)), (L[9]+0.2, L[10]-0.1, "COOKED", (255, 120, 40)), (L[10]+0.4, END-2.2, "SKILL ISSUE", (255, 255, 255))]
    for t0, t1, s, col in POPS:
        if t0 <= t < t1: jit = 6*math.sin(t*60)*u if t-t0 < 0.35 else 0; text(d, (W/2+jit, H*0.22), s, 90*u*pop(t, t0), col, 9)
    for i in range(0, 11):
        if L[i] <= t < L[i]+D[i]+0.15: text(d, (W/2, H*0.78), TXT[i], 33*u, (255, 255, 255) if i in NOOB else (255, 215, 90), 5)
    im = Image.alpha_composite(im, lay)
    for c0 in (C1, C2):  # SpongeBob-style time skip card (our own)
        if c0 <= t < c0+0.8:
            card = Image.new("RGBA", im.size, (20, 30, 80, 235)); dd = ImageDraw.Draw(card); text(dd, (W/2, H/2), "7 SECONDS LATER...", 70*u*pop(t, c0), (255, 230, 60), 9); im = Image.alpha_composite(im, card)
    if t >= END-2.2:
        k = clamp((t-END+2.2)/0.3); card = Image.new("RGBA", im.size, (0, 0, 0, int(150*k))); dd = ImageDraw.Draw(card)
        text(dd, (W/2, H*0.36), "W NOOB", 120*u*pop(t, END-2.2), (90, 255, 110), 10); text(dd, (W/2, H*0.47), "or", 60*u, (255, 255, 255), 6)
        text(dd, (W/2, H*0.57), "L PRO?", 120*u*pop(t, END-2.0), (255, 70, 70), 10); text(dd, (W/2, H*0.7), "COMMENT BELOW", 50*u, (255, 255, 255), 6); im = Image.alpha_composite(im, card)
    return im.convert("RGB")

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]; tmp = os.path.join(os.path.dirname(os.path.abspath(out)), "ov4"); os.makedirs(tmp, exist_ok=True)
    files = sorted(glob.glob(os.path.join(src, "[0-9][0-9][0-9][0-9].png")))
    for f in files:
        n = int(os.path.basename(f)[:4]); j = f[:-4]+".json"; A = json.load(open(j)) if os.path.exists(j) else {}
        overlay(Image.open(f), n/FPS, A).save(os.path.join(tmp, f"{n:04d}.jpg"), quality=95)
    subprocess.run([shutil.which("ffmpeg"), "-y", "-loglevel", "error", "-framerate", str(FPS), "-start_number", str(int(os.path.basename(files[0])[:4])), "-i", os.path.join(tmp, "%04d.jpg"), "-i", os.path.join(HERE, "soundtrack.m4a"),
                    "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    shutil.rmtree(tmp, ignore_errors=True); print("DONE", out)
