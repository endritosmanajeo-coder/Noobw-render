"""Ep6 overlay pass (99 Nights): Steal-an-Egg HUD (RUN!!, Drop, Shop/Index), trap timers, 7-SECONDS-LATER cards, labels, hook, pops, captions, end card."""
import sys, os, json, math, glob, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
FONT = os.path.join(HERE, "Anton-Regular.ttf")
COLD, LEAVE, DEER, TURN, DIVE, FOUT, ENTER, FLASH = (EV[k] for k in ("cold_end", "leave", "deer", "turn", "dive", "fireout", "enter", "flash"))
TXT = {0: "He said the deer was scared of him.", 1: "Night one. The deer can't even attack on night one. Light work.", 2: "Bro... it's night two.", 3: "Solo wood farm, chat. Fire is for noobs.",
       4: "Uh... bro? Turn around.", 5: "NOPE! NOPE! NOPE! NOPE!", 6: "Ha! It can't come in the fire circle!", 7: "The fire's out. You took the last log.", 8: "...it was a really nice log.", 9: "You had a flashlight this whole time?!", 10: "Skill issue, lil bro."}
NOOB = {0, 2, 4, 7, 10}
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
    im = bloom(im).convert("RGBA")
    if DEER <= t < DIVE+0.4 or ENTER <= t < FLASH:  # danger vignette pulse
        k = 0.5+0.5*math.sin(t*9); v = Image.new("L", im.size, 0); dv = ImageDraw.Draw(v); dv.ellipse((-W*0.25, -H*0.15, W*1.25, H*1.15), fill=255); v = v.filter(ImageFilter.GaussianBlur(W/8))
        red = Image.new("RGBA", im.size, (200, 0, 0, int(90+60*k))); red.putalpha(ImageChops.multiply(ImageChops.invert(v), Image.new("L", im.size, int(110+70*k)))); im = Image.alpha_composite(im, red)
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if COLD <= t < END-2.2:
        # night counter (game style, top center)
        d.rounded_rectangle((W/2-110*u, 18*u, W/2+110*u, 74*u), int(14*u), fill=(15, 18, 40, 220), outline=(255, 255, 255), width=int(2*u))
        d.ellipse((W/2-95*u, 28*u, W/2-59*u, 64*u), fill=(235, 235, 210)); d.ellipse((W/2-85*u, 24*u, W/2-51*u, 58*u), fill=(15, 18, 40))
        text(d, (W/2+18*u, 46*u), "NIGHT 2", 34*u, (255, 255, 255), 3)
        # campfire fuel bar
        fuel = clamp(1-(t-COLD)/(FOUT-COLD))*0.55+0.0 if t < FOUT else 0
        x0, y0 = W/2-120*u, 84*u; d.rounded_rectangle((x0, y0, x0+240*u, y0+22*u), int(8*u), fill=(20, 20, 20, 200), outline=(0, 0, 0), width=int(2*u))
        if fuel > 0: d.rounded_rectangle((x0+3*u, y0+3*u, x0+3*u+234*u*fuel, y0+19*u), int(6*u), fill=(255, 140, 30))
        text(d, (W/2, y0+11*u), "CAMPFIRE" if t < FOUT else "CAMPFIRE: OUT", 16*u, (255, 255, 255) if t < FOUT else (255, 90, 80), 2)
        # health + hunger
        for i, (lab, col, v) in enumerate((("HP", (90, 220, 90), 1.0 if t < TURN else 0.35), ("FOOD", (240, 170, 60), 0.62))):
            y = H*0.88+i*30*u; d.rounded_rectangle((18*u, y, 198*u, y+22*u), int(7*u), fill=(20, 20, 20, 200)); d.rounded_rectangle((21*u, y+3*u, 21*u+174*u*v, y+19*u), int(5*u), fill=col)
            text(d, (108*u, y+11*u), lab, 15*u, (255, 255, 255), 2)
        # hotbar
        for i, it in enumerate(("AXE", "LOG" if t >= L[7] else "", "TORCH" if t >= FLASH-0.2 else "")):
            x = W-3*74*u-14*u+i*74*u; y = H*0.885; sel = (i == 2 and t >= FLASH-0.2) or (i == 0 and t < FLASH-0.2)
            d.rounded_rectangle((x, y, x+66*u, y+66*u), int(10*u), fill=(30, 30, 30, 210), outline=(255, 230, 80) if sel else (200, 200, 200), width=int((4 if sel else 2)*u))
            if it: text(d, (x+33*u, y+33*u), it, 15*u, (255, 255, 255), 2)
            text(d, (x+8*u, y+12*u), str(i+1), 13*u, (200, 200, 200), 2)
    if DEER-0.3 <= t < TURN and A.get("deer"): label(d, A["deer"], [("THE DEER", 30, (255, 70, 60))], W, H, u, 1.2)
    if t < COLD:
        text(d, (W/2, H*0.5), "HE SAID THE DEER", 72*u*pop(t, 0.05), (255, 255, 255), 9); text(d, (W/2, H*0.57), "WAS SCARED OF HIM", 72*u*pop(t, 0.2), (255, 220, 40), 9)
        if A.get("deer") and A["deer"][2] > 0 and 0 < A["deer"][0] < 1:
            x, y = A["deer"][0]*W, A["deer"][1]*H+95*u; rr = 115*u
            d.ellipse((x-rr, y-rr, x+rr, y+rr), outline=(255, 30, 30, 255), width=int(9*u)); d.line((x+rr+60*u, y+rr+150*u, x+rr*0.72, y+rr*0.72), fill=(255, 30, 30, 255), width=int(14*u))
    if COLD-0.1 <= t < COLD+1.0: text(d, (W/2, H*0.3), "5 MINUTES EARLIER...", 56*u*pop(t, COLD-0.1), (255, 255, 255), 7)
    POPS = [(L[2]+0.2, L[3]-0.1, "IT'S NIGHT 2", (150, 170, 255)), (L[3]+1.6, LEAVE+2.2, "FIRE IS FOR NOOBS", (255, 160, 60)), (L[4]+0.1, TURN, "TURN AROUND", (255, 70, 60)),
            (TURN, TURN+0.7, "NOPE", (255, 255, 255)), (TURN+0.7, TURN+1.3, "NOPE NOPE", (255, 255, 255)), (DIVE, DIVE+0.8, "SAFE ZONE", (110, 255, 120)), (FOUT, FOUT+1.0, "FIRE OUT", (255, 70, 60)),
            (L[8]+0.3, FLASH-0.2, "A REALLY NICE LOG", (255, 200, 120)), (FLASH, FLASH+1.0, "FLASHBANG", (255, 255, 160)), (L[10]+0.4, END-2.2, "SKILL ISSUE", (255, 255, 255))]
    for t0, t1, s, col in POPS:
        if t0 <= t < t1: jit = 6*math.sin(t*60)*u if t-t0 < 0.35 else 0; text(d, (W/2+jit, H*0.235), s, (66 if len(s) > 12 else 88)*u*pop(t, t0), col, 9)
    for i in range(0, 11):
        if L[i] <= t < L[i]+D[i]+0.15:
            sz = 31*u; tw = d.textlength(TXT[i], font=F(sz))
            if tw > W*0.92: sz = sz*W*0.92/tw
            text(d, (W/2, H*0.78), TXT[i], sz, (255, 255, 255) if i in NOOB else (255, 215, 90), 5)
    im = Image.alpha_composite(im, lay)
    if FLASH <= t < FLASH+0.3: im = Image.alpha_composite(im, Image.new("RGBA", im.size, (255, 255, 235, int(235*(1-(t-FLASH)/0.3)))))
    if FOUT <= t < FOUT+0.2: im = Image.alpha_composite(im, Image.new("RGBA", im.size, (0, 0, 0, int(200*(1-(t-FOUT)/0.2)))))
    if t >= END-2.2:
        k = clamp((t-END+2.2)/0.3); card = Image.new("RGBA", im.size, (0, 0, 0, int(150*k))); dd = ImageDraw.Draw(card)
        text(dd, (W/2, H*0.36), "W NOOB", 120*u*pop(t, END-2.2), (90, 255, 110), 10); text(dd, (W/2, H*0.47), "or", 60*u, (255, 255, 255), 6)
        text(dd, (W/2, H*0.57), "L PRO?", 120*u*pop(t, END-2.0), (255, 70, 70), 10); text(dd, (W/2, H*0.7), "COMMENT BELOW", 50*u, (255, 255, 255), 6); im = Image.alpha_composite(im, card)
    return im.convert("RGB")

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]; tmp = os.path.join(os.path.dirname(os.path.abspath(out)), "ov6"); os.makedirs(tmp, exist_ok=True)
    files = sorted(glob.glob(os.path.join(src, "[0-9][0-9][0-9][0-9].png")))
    for f in files:
        n = int(os.path.basename(f)[:4]); j = f[:-4]+".json"; A = json.load(open(j)) if os.path.exists(j) else {}
        overlay(Image.open(f), n/FPS, A).save(os.path.join(tmp, f"{n:04d}.jpg"), quality=95)
    subprocess.run([shutil.which("ffmpeg"), "-y", "-loglevel", "error", "-framerate", str(FPS), "-start_number", str(int(os.path.basename(files[0])[:4])), "-i", os.path.join(tmp, "%04d.jpg"), "-i", os.path.join(HERE, "soundtrack.m4a"),
                    "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    shutil.rmtree(tmp, ignore_errors=True); print("DONE", out)
