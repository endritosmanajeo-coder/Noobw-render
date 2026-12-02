"""Ep9 overlay pass (99 Nights: The Owl): Steal-an-Egg HUD (RUN!!, Drop, Shop/Index), trap timers, 7-SECONDS-LATER cards, labels, hook, pops, captions, end card."""
import sys, os, json, math, glob, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
FONT = os.path.join(HERE, "Anton-Regular.ttf")
COLD, LAND, TWITCH, RED, GRAB = (EV[k] for k in ("cold_end", "land", "twitch", "red", "grab"))
TXT = {0: "He can't stay still for three seconds.", 1: "Fifty flashlights, chat. The deer is cooked.", 2: "Bro. That's not the deer.", 3: "It's the owl. Don't. Move.",
       4: "I'm a statue, bro.", 5: "Why are my legs hitting the griddy?!", 6: "CHAAAAAT!", 7: "Skill issue, lil bro."}
NOOB = {0, 2, 3, 7}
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
def owl_icon(d, x, y, sc, red):
    for s in (-1, 1):
        cx = x+s*48*sc; d.ellipse((cx-40*sc, y-52*sc, cx+40*sc, y+52*sc), fill=(255, 255, 255), outline=(0, 0, 0), width=int(8*sc))
        d.ellipse((cx-16*sc, y-10*sc, cx+16*sc, y+30*sc), fill=(220, 20, 20) if red else (0, 0, 0))
        for k in range(3): d.line((cx-26*sc+k*22*sc, y-52*sc, cx-34*sc+k*26*sc, y-76*sc), fill=(0, 0, 0), width=int(7*sc))
    d.rounded_rectangle((x+102*sc, y-50*sc, x+128*sc, y+22*sc), int(10*sc), fill=(255, 40, 40) if red else (255, 255, 255), outline=(0, 0, 0), width=int(6*sc)); d.ellipse((x+102*sc, y+32*sc, x+128*sc, y+58*sc), fill=(255, 40, 40) if red else (255, 255, 255), outline=(0, 0, 0), width=int(6*sc))
def overlay(im, t, A):
    W, H = im.size; u = W/720
    im = bloom(im).convert("RGBA")
    if RED <= t < GRAB+0.8 or t < COLD:
        k = 0.5+0.5*math.sin(t*12); v = Image.new("L", im.size, 0); dv = ImageDraw.Draw(v); dv.ellipse((-W*0.25, -H*0.15, W*1.25, H*1.15), fill=255); v = v.filter(ImageFilter.GaussianBlur(W/8))
        red = Image.new("RGBA", im.size, (200, 0, 0, 0)); red.putalpha(ImageChops.multiply(ImageChops.invert(v), Image.new("L", im.size, int(110+70*k)))); im = Image.alpha_composite(im, red)
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if COLD <= t < END-2.4:
        d.rounded_rectangle((W/2-110*u, 18*u, W/2+110*u, 74*u), int(14*u), fill=(15, 18, 40, 220), outline=(255, 255, 255), width=int(2*u))
        d.ellipse((W/2-95*u, 28*u, W/2-59*u, 64*u), fill=(235, 235, 210)); d.ellipse((W/2-85*u, 24*u, W/2-51*u, 58*u), fill=(15, 18, 40)); text(d, (W/2+18*u, 46*u), "NIGHT 3", 34*u, (255, 255, 255), 3)
        for i, (lab, col, v) in enumerate((("HP", (90, 220, 90), 1.0), ("FOOD", (240, 170, 60), 0.55))):
            y = H*0.88+i*30*u; d.rounded_rectangle((18*u, y, 198*u, y+22*u), int(7*u), fill=(20, 20, 20, 200)); d.rounded_rectangle((21*u, y+3*u, 21*u+174*u*v, y+19*u), int(5*u), fill=col); text(d, (108*u, y+11*u), lab, 15*u, (255, 255, 255), 2)
        x0 = W-210*u; text(d, (x0, H*0.9), "FLASHLIGHT x50", 24*u, (255, 220, 60), 3, anchor="lm")
    if LAND+0.2 <= t < GRAB+0.3:
        red = t >= RED or t < COLD; owl_icon(d, W/2-20*u, H*0.17 if t >= COLD else H*0.3, u*(1.0+0.08*math.sin(t*10)), red)
        if not red and LAND+0.6 <= t and int(t*3) % 2 == 0: text(d, (W/2, H*0.255), "DON'T MOVE", 40*u, (255, 255, 255), 5)
    if t < COLD:
        text(d, (W/2, H*0.07), "HE CAN'T STAY STILL", 66*u*pop(t, 0.05), (255, 255, 255), 9); text(d, (W/2, H*0.135), "FOR 3 SECONDS", 80*u*pop(t, 0.2), (255, 220, 40), 9)
    if COLD-0.1 <= t < COLD+1.0: text(d, (W/2, H*0.3), "1 MINUTE EARLIER...", 56*u*pop(t, COLD-0.1), (255, 255, 255), 7)
    POPS = [(L[1]+0.9, LAND-0.1, "50 FLASHLIGHTS", (255, 220, 60)), (L[3]+0.2, L[4]-0.1, "THE OWL", (210, 170, 255)), (L[4]+0.1, TWITCH, "STATUE MODE", (200, 200, 200)),
            (TWITCH+0.1, RED, "HITTING THE GRIDDY", (120, 255, 140)), (RED, GRAB, "SPOTTED", (255, 50, 50)), (GRAB, L[7]-0.1, "YOINK", (255, 255, 255)), (L[7]+0.3, END-2.4, "SKILL ISSUE", (255, 255, 255))]
    for t0, t1, s, col in POPS:
        if t0 <= t < t1: jit = 6*math.sin(t*60)*u if t-t0 < 0.35 else 0; text(d, (W/2+jit, H*0.64), s, (62 if len(s) > 12 else 88)*u*pop(t, t0), col, 9)
    for i in range(0, 8):
        if L[i] <= t < L[i]+D[i]+0.15:
            sz = 31*u; tw = d.textlength(TXT[i], font=F(sz))
            if tw > W*0.92: sz = sz*W*0.92/tw
            text(d, (W/2, H*0.78), TXT[i], sz, (255, 255, 255) if i in NOOB else (255, 215, 90), 5)
    im = Image.alpha_composite(im, lay)
    if RED <= t < RED+0.15: im = Image.alpha_composite(im, Image.new("RGBA", im.size, (255, 0, 0, 120)))
    if t >= END-2.4:
        k = clamp((t-END+2.4)/0.3); card = Image.new("RGBA", im.size, (0, 0, 0, int(150*k))); dd = ImageDraw.Draw(card)
        text(dd, (W/2, H*0.36), "W NOOB", 120*u*pop(t, END-2.4), (90, 255, 110), 10); text(dd, (W/2, H*0.47), "or", 60*u, (255, 255, 255), 6)
        text(dd, (W/2, H*0.57), "L PRO?", 120*u*pop(t, END-2.2), (255, 70, 70), 10); text(dd, (W/2, H*0.7), "COMMENT BELOW", 50*u, (255, 255, 255), 6); im = Image.alpha_composite(im, card)
    return im.convert("RGB")

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]; tmp = os.path.join(os.path.dirname(os.path.abspath(out)), "ov9"); os.makedirs(tmp, exist_ok=True)
    files = sorted(glob.glob(os.path.join(src, "[0-9][0-9][0-9][0-9].png")))
    for f in files:
        n = int(os.path.basename(f)[:4]); j = f[:-4]+".json"; A = json.load(open(j)) if os.path.exists(j) else {}
        overlay(Image.open(f), n/FPS, A).save(os.path.join(tmp, f"{n:04d}.jpg"), quality=95)
    subprocess.run([shutil.which("ffmpeg"), "-y", "-loglevel", "error", "-framerate", str(FPS), "-start_number", str(int(os.path.basename(files[0])[:4])), "-i", os.path.join(tmp, "%04d.jpg"), "-i", os.path.join(HERE, "soundtrack.m4a"),
                    "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    shutil.rmtree(tmp, ignore_errors=True); print("DONE", out)
