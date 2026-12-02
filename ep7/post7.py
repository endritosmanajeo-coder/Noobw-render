"""Ep7 overlay pass (Animal Hospital): Steal-an-Egg HUD (RUN!!, Drop, Shop/Index), trap timers, 7-SECONDS-LATER cards, labels, hook, pops, captions, end card."""
import sys, os, json, math, glob, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
FONT = os.path.join(HERE, "Anton-Regular.ttf")
COLD, HS, SL1, ST2, ST3, FLK, CCTV, KICK, SL2 = (EV[k] for k in ("cold_end", "hookstamp", "slam1", "stamp2", "stamp3", "flick", "cctv", "kick", "slam2"))
TXT = {0: "He said he could spot any anomaly.", 1: "Chat. Best doctor in the hospital. I spot anomalies instantly.", 2: "ANOMALY! SHUTTERS DOWN!", 3: "Bro. It has a broken leg.",
       4: "Three eyes? That's just better vision. Approved.", 5: "He's smiling 'cause he loves the hospital! Approved!", 6: "Bro, our sanity is at zero.", 7: "Sanity is a mindset, lil bro.",
       8: "Bro... check the camera.", 9: "What? I look normal.", 10: "Rejected.", 11: "Chat, that's fake! Let me in!"}
NOOB = {0, 3, 6, 8, 10}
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
import random
def stamp(im, t, t0, word, col, W, H, u):
    k = t-t0
    if not (0 <= k < 0.9): return im
    sc = 1.0+0.8*max(0, 1-k/0.12)**2; a = 255 if k < 0.7 else int(255*(1-(k-0.7)/0.2))
    lay = Image.new("RGBA", (int(W*0.9), int(H*0.2)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); w_, h_ = lay.size
    d.rounded_rectangle((10*u, 10*u, w_-10*u, h_-10*u), int(18*u), outline=col+(a,), width=int(12*u))
    d.text((w_/2, h_/2), word, font=F(min(h_*0.62, w_*0.95/ max(1, len(word))*1.7)), fill=col+(a,), anchor="mm")
    lay = lay.rotate(12, expand=True, resample=Image.BICUBIC); lay = lay.resize((int(lay.width*sc), int(lay.height*sc)), Image.BICUBIC)
    im.alpha_composite(lay, (int(W/2-lay.width/2), int(H*(0.7 if t < COLD else 0.45)-lay.height/2))); return im
def cctv_fx(im, t, W, H, u):
    g = ImageEnhance.Color(im.convert("RGB")).enhance(0.15); g = ImageChops.multiply(g, Image.new("RGB", im.size, (170, 255, 190)))
    rnd = random.Random(int(t*30)); n = Image.effect_noise((W//3, H//3), 60).resize((W, H)).convert("RGB"); g = Image.blend(g, n, 0.13)
    g = g.convert("RGBA"); d = ImageDraw.Draw(g)
    for y in range(0, H, int(6*u)): d.line((0, y, W, y), fill=(0, 0, 0, 55), width=max(1, int(2*u)))
    yb = int((t*0.9 % 1)*H); d.rectangle((0, yb, W, yb+int(30*u)), fill=(255, 255, 255, 25))
    text(d, (24*u, 60*u), "CAM 02 - FRONT DESK", 30*u, (230, 255, 230), 3, anchor="lm")
    if int(t*2) % 2 == 0: d.ellipse((W-150*u, 46*u, W-126*u, 70*u), fill=(255, 30, 30))
    text(d, (W-115*u, 60*u), "REC", 30*u, (255, 255, 255), 3, anchor="lm"); text(d, (24*u, H-60*u), "03:13:%02d AM" % (int(t*7) % 60), 28*u, (230, 255, 230), 3, anchor="lm")
    return g
def overlay(im, t, A):
    W, H = im.size; u = W/720
    im = bloom(im).convert("RGBA")
    if A.get("cctv"): im = cctv_fx(im, t, W, H, u)
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if COLD <= t < END-2.4 and not A.get("cctv"):
        d.rounded_rectangle((W/2-120*u, 18*u, W/2+120*u, 70*u), int(14*u), fill=(15, 25, 50, 215), outline=(255, 255, 255), width=int(2*u))
        text(d, (W/2, 44*u), "NIGHT SHIFT 3", 30*u, (255, 255, 255), 3)
        san = 1.0 if t < ST2 else (0.68 if t < ST3 else (0.36 if t < FLK else 0.0)); col = (170, 120, 255) if san > 0.3 else (255, 60, 60)
        x0, y0 = 18*u, 90*u; d.rounded_rectangle((x0, y0, x0+250*u, y0+28*u), int(9*u), fill=(20, 20, 30, 210), outline=(0, 0, 0), width=int(2*u))
        if san > 0: d.rounded_rectangle((x0+3*u, y0+3*u, x0+3*u+244*u*san, y0+25*u), int(7*u), fill=col)
        blink = san == 0 and int(t*4) % 2 == 0
        text(d, (x0+125*u, y0+14*u), f"SANITY {int(san*100)}%", 17*u, (255, 80, 80) if blink else (255, 255, 255), 2)
        pt = 1 if t < ST2 else (2 if t < ST3 else 3); text(d, (W-18*u, 104*u), f"PATIENTS {pt}/8", 22*u, (255, 255, 255), 3, anchor="rm")
        for i, lab in enumerate(("PHOTO", "CCTV", "SHUTTER")):
            x = W-3*104*u-12*u+i*104*u; y = H*0.885; hl = (lab == "SHUTTER" and (SL1-0.6 <= t < SL1+0.3 or SL2-0.6 <= t < SL2+0.3)) or (lab == "CCTV" and L[8] <= t < CCTV)
            d.rounded_rectangle((x, y, x+96*u, y+52*u), int(10*u), fill=(255, 210, 60, 235) if hl else (30, 40, 60, 215), outline=(255, 255, 255), width=int(2*u)); text(d, (x+48*u, y+26*u), lab, 17*u, (0, 0, 0) if hl else (255, 255, 255), 2)
    if t < COLD:
        text(d, (W/2, H*0.1), "HE SAID HE CAN", 74*u*pop(t, 0.05), (255, 255, 255), 9); text(d, (W/2, H*0.17), "SPOT ANY ANOMALY", 74*u*pop(t, 0.2), (255, 220, 40), 9)
        if A.get("p3") and A["p3"][2] > 0 and 0 < A["p3"][0] < 1:
            x, y = A["p3"][0]*W, A["p3"][1]*H+70*u; rr = 105*u
            d.ellipse((x-rr, y-rr, x+rr, y+rr), outline=(255, 30, 30, 255), width=int(9*u)); d.line((x-rr-40*u, y+rr+150*u, x-rr*0.72, y+rr*0.72), fill=(255, 30, 30, 255), width=int(14*u))
    if COLD-0.1 <= t < COLD+1.0: text(d, (W/2, H*0.3), "10 MINUTES EARLIER...", 56*u*pop(t, COLD-0.1), (255, 255, 255), 7)
    POPS = [(L[4]+0.5, ST2-0.1, "BETTER VISION", (120, 255, 140)), (L[5]+0.4, ST3-0.1, "HE LOVES IT HERE", (255, 150, 200)), (FLK+0.3, L[6]-0.1, "SANITY: 0", (255, 60, 60)),
            (L[7]+0.3, L[8]-0.1, "MINDSET", (170, 140, 255)), (CCTV+0.9, L[9]-0.1, "HE WAS THE ANOMALY", (255, 50, 50)), (KICK, KICK+0.9, "YEET", (255, 255, 255)), (L[11]+0.2, END-2.4, "LET ME IN", (255, 220, 40))]
    for t0, t1, s, col in POPS:
        if t0 <= t < t1: jit = 6*math.sin(t*60)*u if t-t0 < 0.35 else 0; text(d, (W/2+jit, H*0.235), s, (62 if len(s) > 12 else 88)*u*pop(t, t0), col, 9)
    for i in range(0, 12):
        if L[i] <= t < L[i]+D[i]+0.15:
            sz = 31*u; tw = d.textlength(TXT[i], font=F(sz))
            if tw > W*0.92: sz = sz*W*0.92/tw
            text(d, (W/2, H*0.78), TXT[i], sz, (255, 255, 255) if i in NOOB else (255, 215, 90), 5)
    im = Image.alpha_composite(im, lay)
    for t0, word, col in ((HS, "APPROVED", (40, 220, 90)), (ST2, "APPROVED", (40, 220, 90)), (ST3, "APPROVED", (40, 220, 90)), (SL1, "DENIED", (240, 40, 40)), (SL2+0.05, "REJECTED", (240, 40, 40))):
        im = stamp(im, t, t0, word, col, W, H, u)
    if CCTV-0.08 <= t < CCTV+0.12: im = Image.alpha_composite(im, Image.new("RGBA", im.size, (255, 255, 255, 160)))
    if t >= END-2.4:
        k = clamp((t-END+2.4)/0.3); card = Image.new("RGBA", im.size, (0, 0, 0, int(150*k))); dd = ImageDraw.Draw(card)
        text(dd, (W/2, H*0.36), "W NOOB", 120*u*pop(t, END-2.4), (90, 255, 110), 10); text(dd, (W/2, H*0.47), "or", 60*u, (255, 255, 255), 6)
        text(dd, (W/2, H*0.57), "L PRO?", 120*u*pop(t, END-2.2), (255, 70, 70), 10); text(dd, (W/2, H*0.7), "COMMENT BELOW", 50*u, (255, 255, 255), 6); im = Image.alpha_composite(im, card)
    return im.convert("RGB")

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]; tmp = os.path.join(os.path.dirname(os.path.abspath(out)), "ov7"); os.makedirs(tmp, exist_ok=True)
    files = sorted(glob.glob(os.path.join(src, "[0-9][0-9][0-9][0-9].png")))
    for f in files:
        n = int(os.path.basename(f)[:4]); j = f[:-4]+".json"; A = json.load(open(j)) if os.path.exists(j) else {}
        overlay(Image.open(f), n/FPS, A).save(os.path.join(tmp, f"{n:04d}.jpg"), quality=95)
    subprocess.run([shutil.which("ffmpeg"), "-y", "-loglevel", "error", "-framerate", str(FPS), "-start_number", str(int(os.path.basename(files[0])[:4])), "-i", os.path.join(tmp, "%04d.jpg"), "-i", os.path.join(HERE, "soundtrack.m4a"),
                    "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    shutil.rmtree(tmp, ignore_errors=True); print("DONE", out)
