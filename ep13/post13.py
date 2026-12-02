import random
"""Ep13 overlay pass (DOORS): Steal-an-Egg HUD (RUN!!, Drop, Shop/Index), trap timers, 7-SECONDS-LATER cards, labels, hook, pops, captions, end card."""
import sys, os, json, math, glob, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
FONT = os.path.join(HERE, "Anton-Regular.ttf")
COLD, FLICK, OPEN1, SHUT1, OPEN2, SLAM2, RUSH, DEATH = (EV[k] for k in ("cold_end", "flick", "open1", "shut1", "open2", "slam2", "rush", "death"))
TXT = {0: "He said DOORS is easy.", 1: "Door fifty, chat. Lights flicker? That's Rush. Just hide in a closet. Easy.", 2: "Occupied.", 3: "There's two more!", 4: "Psst!", 5: "NOPE!", 6: "Door fifty, first try, lil bro."}
NOOB = {0, 2, 6}; SCR = {4}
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
    if DEATH <= t < L[6]:  # Guiding Light death screen
        k = clamp((t-DEATH-0.15)/0.5); im = Image.new("RGBA", im.size, (0, 0, 0, 255)); d = ImageDraw.Draw(im)
        glow = Image.new("RGBA", im.size, (0, 0, 0, 0)); dg = ImageDraw.Draw(glow); dg.ellipse((W*0.15, H*0.15, W*0.85, H*0.45), fill=(60, 140, 255, int(140*k))); glow = glow.filter(ImageFilter.GaussianBlur(W/10)); im = Image.alpha_composite(im, glow); d = ImageDraw.Draw(im)
        rnd = random.Random(7)
        for i in range(40): x, y = rnd.uniform(0, W), (rnd.uniform(0, H)-(t-DEATH)*40*u*rnd.uniform(0.5, 1.5)) % H; r = rnd.uniform(1, 3.5)*u; d.ellipse((x-r, y-r, x+r, y+r), fill=(150, 200, 255, int(200*k)))
        lines = ["You died to who you call Rush...", "Next time, find a closet", "that isn't... occupied."]
        for i, ln in enumerate(lines):
            kk = clamp((t-DEATH-0.4-i*0.7)/0.4)
            if kk > 0: text(d, (W/2, H*0.4+i*62*u), ln, 40*u, (110, 180, 255), 0)
        return im.convert("RGB")
    im = bloom(im).convert("RGBA"); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if COLD <= t < END-2.4:
        text(d, (30*u, 50*u), "0050", 40*u, (235, 210, 160), 4, anchor="lm")
        for i in range(4):
            x = W/2-2*80*u+i*80*u+4*u; y = H*0.9; d.rounded_rectangle((x, y, x+72*u, y+72*u), int(8*u), fill=(20, 15, 10, 200), outline=(200, 170, 120), width=int(2*u)); text(d, (x+10*u, y+14*u), str(i+1), 14*u, (220, 200, 160), 1, anchor="lm")
        text(d, (W-30*u, 50*u), "Knobs: 37", 26*u, (235, 210, 160), 3, anchor="rm")
    if t < COLD:
        text(d, (W/2, H*0.1), "HE SAID DOORS", 80*u*pop(t, 0.05), (255, 255, 255), 9); text(d, (W/2, H*0.17), "IS EASY", 96*u*pop(t, 0.2), (255, 220, 40), 9)
    if COLD-0.1 <= t < COLD+1.0: text(d, (W/2, H*0.3), "1 MINUTE EARLIER...", 56*u*pop(t, COLD-0.1), (255, 255, 255), 7)
    POPS = [(FLICK+0.1, FLICK+1.4, "LIGHTS FLICKER...", (255, 230, 150)), (L[2], SHUT1+0.4, "OCCUPIED", (255, 255, 255)), (L[4], L[5], "PSST", (255, 120, 180)), (L[5], RUSH, "NOPE", (255, 70, 70)),
            (RUSH+0.1, DEATH, "RUSH", (190, 220, 255)), (L[6]+0.4, END-2.4, "FIRST TRY", (120, 255, 140))]
    for t0, t1, s, col in POPS:
        if t0 <= t < t1: jit = 6*math.sin(t*60)*u if t-t0 < 0.35 else 0; text(d, (W/2+jit, H*0.64), s, (62 if len(s) > 12 else 88)*u*pop(t, t0), col, 9)
    for i in range(0, 7):
        if L[i] <= t < L[i]+D[i]+0.15:
            sz = 31*u; tw = d.textlength(TXT[i], font=F(sz))
            if tw > W*0.92: sz = sz*W*0.92/tw
            text(d, (W/2, H*0.78), TXT[i], sz, (255, 255, 255) if i in NOOB else ((255, 140, 190) if i in SCR else (255, 215, 90)), 5)
    im = Image.alpha_composite(im, lay)
    if DEATH-0.15 <= t < DEATH: im = Image.alpha_composite(im, Image.new("RGBA", im.size, (255, 255, 255, int(255*(t-DEATH+0.15)/0.15))))
    if t >= END-2.4:
        k = clamp((t-END+2.4)/0.3); card = Image.new("RGBA", im.size, (0, 0, 0, int(150*k))); dd = ImageDraw.Draw(card)
        text(dd, (W/2, H*0.36), "W NOOB", 120*u*pop(t, END-2.4), (90, 255, 110), 10); text(dd, (W/2, H*0.47), "or", 60*u, (255, 255, 255), 6)
        text(dd, (W/2, H*0.57), "L PRO?", 120*u*pop(t, END-2.2), (255, 70, 70), 10); text(dd, (W/2, H*0.7), "COMMENT BELOW", 50*u, (255, 255, 255), 6); im = Image.alpha_composite(im, card)
    return im.convert("RGB")

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]; tmp = os.path.join(os.path.dirname(os.path.abspath(out)), "ov13"); os.makedirs(tmp, exist_ok=True)
    files = sorted(glob.glob(os.path.join(src, "[0-9][0-9][0-9][0-9].png")))
    for f in files:
        n = int(os.path.basename(f)[:4]); j = f[:-4]+".json"; A = json.load(open(j)) if os.path.exists(j) else {}
        overlay(Image.open(f), n/FPS, A).save(os.path.join(tmp, f"{n:04d}.jpg"), quality=95)
    subprocess.run([shutil.which("ffmpeg"), "-y", "-loglevel", "error", "-framerate", str(FPS), "-start_number", str(int(os.path.basename(files[0])[:4])), "-i", os.path.join(tmp, "%04d.jpg"), "-i", os.path.join(HERE, "soundtrack.m4a"),
                    "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    shutil.rmtree(tmp, ignore_errors=True); print("DONE", out)
