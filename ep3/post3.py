"""Ep3 overlay pass: Blox-Fruits-style HUD, dealer dialogue, gacha reel, chat, fury meter, hook, pops, captions, end card."""
import sys, os, json, math, glob, shutil, subprocess, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
FONT = os.path.join(HERE, "Anton-Regular.ttf")
COLD, ROLL1, REV1, DROP, ROLL2, REV2, CRACK, CHOMP, TRANS, FIRE = (EV[k] for k in ("cold_end", "roll1", "reveal1", "drop", "roll2", "reveal2", "crack", "chomp", "transform", "fire"))
TXT = {0: "He rolled for 47 days... I rolled once.", 1: "Day 47. Two hour cooldown. Let's go.", 2: "...Rocket.", 3: "Wait, how do I do this? Is it this button?", 4: "Is... is Dragon good?",
       5: "Bro. Trade me. I'll give you Spin... and a Rocket.", 6: "Nah, I'm kinda hungry.", 7: "You ATE a 15 million beli fruit?!", 8: "Uh oh... my stomach feels spicy... ACHOO!",
       9: "I'm actually crashing out.", 10: "Skill issue, lil bro."}
NOOB = {0, 3, 4, 6, 8, 10}
_fc = {}
def F(sz): sz = max(8, int(sz)); _fc.setdefault(sz, ImageFont.truetype(FONT, sz)); return _fc[sz]
def clamp(x, a=0, b=1): return max(a, min(b, x))
def pop(t, t0):
    k = clamp((t-t0)/0.2); c = 1.9; return 1+(c+1)*(k-1)**3+c*(k-1)**2 if k < 1 else 1
def text(d, xy, s, sz, fill=(255, 255, 255), stroke=6, anchor="mm"):
    d.text(xy, s, font=F(sz), fill=fill, stroke_width=max(2, int(stroke*sz/60)), stroke_fill=(0, 0, 0), anchor=anchor)
def bloom(im):
    im = ImageEnhance.Color(im.convert("RGB")).enhance(1.18); im = ImageEnhance.Contrast(im).enhance(1.08)
    br = im.point(lambda v: max(0, v-236)*3).filter(ImageFilter.GaussianBlur(im.size[0]/70)); return ImageChops.add(im, br)
def box(d, b, fill, r, u, outline=None, w=2): d.rounded_rectangle(b, int(r*u), fill=fill, outline=outline, width=int(w*u) if outline else 0)

def icon(d, kind, cx, cy, s):
    """Our simplified fruit icons (boxy, like the game's fruits)."""
    h = s/2
    if kind == "rocket":
        box(d, (cx-h, cy-h*0.8, cx+h, cy+h), (140, 145, 152, 255), 8, s/60, (30, 30, 30), 2); d.polygon([(cx-h, cy), (cx-h*1.35, cy+h*0.9), (cx-h, cy+h*0.9)], fill=(120, 125, 130))
        d.polygon([(cx+h, cy), (cx+h*1.35, cy+h*0.9), (cx+h, cy+h*0.9)], fill=(120, 125, 130)); d.ellipse((cx-h*0.35, cy-h*0.1, cx+h*0.35, cy+h*0.45), fill=(250, 250, 250))
        d.polygon([(cx, cy-h*0.8), (cx-h*0.3, cy-h*1.3), (cx+h*0.1, cy-h*1.1), (cx+h*0.35, cy-h*1.4)], fill=(70, 210, 60))
    elif kind == "spin":
        box(d, (cx-h, cy-h*0.9, cx+h, cy+h), (35, 80, 210, 255), 8, s/60, (20, 20, 40), 2); d.rectangle((cx-h, cy-h*0.1, cx+h, cy+h*0.25), fill=(40, 45, 70))
        for x in (-0.35, 0.35): d.ellipse((cx+x*h-h*0.15, cy-h*0.03, cx+x*h+h*0.15, cy+h*0.2), outline=(245, 245, 245), width=max(1, int(s/30)))
        d.polygon([(cx, cy-h*0.9), (cx-h*0.45, cy-h*1.3), (cx+h*0.45, cy-h*1.3)], fill=(60, 170, 90))
    elif kind == "dragon":
        box(d, (cx-h, cy-h*0.8, cx+h, cy+h), (25, 120, 45, 255), 8, s/60, (10, 40, 15), 2)
        for sx in (-1, 1):
            d.polygon([(cx+sx*h*0.15, cy-h*0.8), (cx+sx*h*0.55, cy-h*1.6), (cx+sx*h*0.45, cy-h*0.8)], fill=(245, 195, 80))
            d.polygon([(cx+sx*h*0.12, cy-h*0.2), (cx+sx*h*0.6, cy-h*0.4), (cx+sx*h*0.55, cy-h*0.05)], fill=(255, 235, 60))
        d.polygon([(cx-h*0.6, cy+h*0.25), (cx+h*0.6, cy+h*0.25), (cx+h*0.4, cy+h*0.6), (cx-h*0.4, cy+h*0.6)], fill=(255, 235, 60))
    else:
        cols = {"bomb": (40, 40, 45), "spike": (150, 110, 70), "chop": (230, 90, 70), "spring": (230, 200, 90), "smoke": (190, 190, 200)}
        box(d, (cx-h, cy-h*0.8, cx+h, cy+h), cols[kind]+(255,), 8, s/60, (20, 20, 20), 2); d.polygon([(cx, cy-h*0.8), (cx-h*0.3, cy-h*1.2), (cx+h*0.3, cy-h*1.2)], fill=(70, 180, 70))

REEL = ["rocket", "spin", "bomb", "dragon", "spike", "chop", "rocket", "spring", "spin", "smoke"]
def reel(d, t, t0, dur, result, W, H, u):
    k = clamp((t-t0)/dur); speed = (1-k)**2.2; pos = (t-t0)*14*speed+((1-(1-k)**3.2)*9)
    x0, y0, w, h = W/2-300*u, H*0.42, 600*u, 150*u
    box(d, (x0, y0, x0+w, y0+h), (20, 22, 30, 225), 14, u, (255, 255, 255), 3)
    seq = REEL[:]; idx = int(pos)
    for j in range(-3, 4):
        kind = result if (k >= 1 and j == 0) else seq[(idx+j) % len(seq)]
        cx = W/2+(j-(pos % 1))*130*u;
        if x0+30*u < cx < x0+w-30*u: icon(d, kind, cx, y0+h/2+10*u, 80*u)
    d.polygon([(W/2-14*u, y0-4*u), (W/2+14*u, y0-4*u), (W/2, y0+18*u)], fill=(255, 220, 60))

CHAT = ["W NOOB", "HOW", "FIRST ROLL???", "bro is HIM", "47 days lmao", "pro is cooked", "DRAGON?!", "sell it to me", "no way"]
def overlay(im, t, A):
    W, H = im.size; u = W/720
    im = bloom(im).convert("RGBA"); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    hud = COLD <= t < END-2.2
    if hud:  # Blox Fruits HUD (left): Menu, money, level, Health / Energy, Safe Zone
        noobv = t >= ROLL2-0.3
        box(d, (14*u, H*0.55, 84*u, H*0.55+26*u), (255, 210, 60, 240), 4, u); text(d, (49*u, H*0.55+13*u), "Menu", 17*u, (30, 30, 30), 0)
        money = "$5,117" if noobv else "$1,084,650"; lvl = "Lv. 155" if noobv else "Lv. 2550 (MAX)"
        text(d, (14*u, H*0.55+44*u), money, 26*u, (110, 255, 120), 3, anchor="lm"); text(d, (14*u, H*0.55+72*u), lvl, 20*u, (255, 255, 255), 3, anchor="lm")
        for i, (lab, col, val) in enumerate((("Health", (60, 220, 90), "225/225"), ("Energy", (60, 170, 255), "100/100"))):
            y = H*0.55+92*u+i*30*u; box(d, (14*u, y, 210*u, y+24*u), col+(235,), 3, u); text(d, (20*u, y+12*u), lab, 15*u, (255, 255, 255), 2, anchor="lm"); text(d, (204*u, y+12*u), val, 15*u, (255, 255, 255), 2, anchor="rm")
        text(d, (W/2, H*0.955), "Safe Zone - PvP disabled", 20*u, (180, 230, 255), 3)
        if L[7]-0.1 <= t < FIRE+1.5:  # Dragon fury meter
            k = clamp((t-(L[7]+0.2))/(D[7]+0.4)); y = H*0.55+152*u
            box(d, (14*u, y, 210*u, y+24*u), (40, 15, 15, 235), 3, u); box(d, (14*u, y, 14*u+196*u*k, y+24*u), (235, 40, 40, 255), 3, u); text(d, (20*u, y+12*u), "FURY" if k < 1 else "FURY  MAX!", 15*u, (255, 255, 255), 2, anchor="lm")
    # dealer billboard: SHOP + subtitle (like the game)
    if hud and A.get("vend") and A["vend"][2] > 0 and 0 < A["vend"][0] < 1:
        x, y = A["vend"][0]*W, A["vend"][1]*H; s = clamp(A["vend"][3]*7, 0.7, 1.4)*u
        text(d, (x, y-30*s), "$", 30*s, (90, 255, 110), 3); text(d, (x, y), "SHOP", 30*s, (90, 255, 110), 3); text(d, (x, y+22*s), "Blox Fruit Gacha", 15*s, (235, 235, 235), 2)
    # dealer dialogue box with options
    for t0 in (ROLL1-1.3, ROLL2-1.1):
        if t0 <= t < t0+1.2:
            y0 = H*0.62; box(d, (40*u, y0, W-40*u, y0+70*u), (15, 15, 20, 220), 10, u); text(d, (W/2, y0-12*u), "Zioles", 22*u, (255, 220, 90), 3)
            text(d, (W/2, y0+35*u), "Hello. I sell random fruits... feeling lucky?", 20*u, (255, 255, 255), 2)
            for i, opt in enumerate(("Random Fruit", "Nevermind")):
                bx = W-280*u; by = y0-110*u+i*48*u; hl = i == 0 and t > t0+0.6
                box(d, (bx, by, bx+230*u, by+40*u), (30, 30, 34, 235) if not hl else (60, 200, 90, 245), 6, u, (255, 255, 255) if hl else None); text(d, (bx+115*u, by+20*u), opt, 20*u, (255, 255, 255), 2)
    # gacha reels
    if ROLL1 <= t < REV1+0.9: reel(d, t, ROLL1, REV1-ROLL1, "rocket", W, H, u)
    if ROLL2 <= t < REV2+1.2: reel(d, t, ROLL2, REV2-ROLL2, "dragon", W, H, u)
    if REV1 <= t < REV1+1.0: text(d, (W/2, H*0.38), "Rocket  (Common)", 40*u*pop(t, REV1), (200, 200, 205), 5)
    if REV2 <= t < REV2+1.6:
        rays = Image.new("RGBA", im.size, (0, 0, 0, 0)); rd = ImageDraw.Draw(rays); cx, cy = W/2, H*0.47
        for i in range(16):
            a = i*math.pi/8+t*1.5; rd.polygon([(cx, cy), (cx+W*math.cos(a), cy+W*math.sin(a)), (cx+W*math.cos(a+0.12), cy+W*math.sin(a+0.12))], fill=(255, 220, 80, 70))
        lay = Image.alpha_composite(rays, lay); d = ImageDraw.Draw(lay)
        text(d, (W/2, H*0.36), "DRAGON  (Mythical)", 46*u*pop(t, REV2), (255, 210, 60), 6)
    # chat spam after the Dragon roll
    if REV2+0.3 <= t < L[6]:
        n = min(len(CHAT), int((t-REV2-0.3)*6)+1); random.seed(1)
        for i in range(n):
            y = H*0.13+i*26*u; name = random.choice(["xX_Pro_Xx", "bacon_hair", "DragonHunter", "kai_2013", "lilBlox", "Robloxian22"])
            text(d, (16*u, y), f"[{name}]: {CHAT[i]}", 19*u, (255, 255, 255), 2, anchor="lm")
    # shades crack (pro)
    if CRACK <= t < CHOMP and A.get("proface") and A["proface"][2] > 0:
        x, y = A["proface"][0]*W, A["proface"][1]*H; s = clamp(A["proface"][3]*10, 0.5, 2.2)*u
        for dx, dy in ((-30, -10), (-10, 20), (15, -18), (35, 8)): d.line((x-20*s, y-4*s, x+dx*s, y+dy*s), fill=(240, 240, 255, 255), width=max(1, int(2*s)))
    # hook
    if t < COLD:
        text(d, (W/2, H*0.12), "HE ROLLED FOR", 80*u*pop(t, 0.05), (255, 255, 255), 9); text(d, (W/2, H*0.2), "47 DAYS FOR THIS", 80*u*pop(t, 0.2), (255, 220, 40), 9)
        if A.get("pro") and A["pro"][2] > 0:
            x, y = A["pro"][0]*W, A["pro"][1]*H+70*u; rr = 90*u
            d.ellipse((x-rr, y-rr, x+rr, y+rr), outline=(255, 30, 30, 255), width=int(9*u)); d.line((x+rr+150*u, y+rr+170*u, x+rr*0.7, y+rr*0.7), fill=(255, 30, 30, 255), width=int(14*u))
    if COLD-0.1 <= t < COLD+0.9: text(d, (W/2, H*0.3), "47 DAYS EARLIER...", 58*u*pop(t, COLD-0.1), (255, 255, 255), 7)
    POPS = [(L[2]+0.1, DROP+0.4, "WOMP WOMP", (200, 200, 205)), (DROP+0.3, L[3]-0.1, "BONK x6", (255, 220, 40)), (CHOMP, CHOMP+0.8, "*CHOMP*", (255, 255, 255)),
            (L[7]+0.2, L[8]-0.1, "15,000,000 BELI", (110, 255, 120)), (TRANS, FIRE, "UH OH", (255, 90, 40)), (FIRE+0.1, FIRE+1.4, "WELL DONE 🔥".replace(" 🔥", ""), (255, 140, 40)),
            (L[9]+0.2, L[10]-0.1, "CRASH OUT", (255, 70, 70)), (L[10]+0.4, END-2.2, "SKILL ISSUE", (255, 255, 255))]
    for t0, t1, s, col in POPS:
        if t0 <= t < t1:
            sc = pop(t, t0); jit = 6*math.sin(t*60)*u if t-t0 < 0.35 else 0; text(d, (W/2+jit, H*0.22), s, 86*u*sc, col, 9)
    for i in range(0, 11):
        if L[i] <= t < L[i]+D[i]+0.15: text(d, (W/2, H*0.78), TXT[i], 32*u, (255, 255, 255) if i in NOOB else (255, 215, 90), 5)
    im = Image.alpha_composite(im, lay)
    if TRANS-0.05 <= t < TRANS+0.25:  # transformation flash
        k = 1-abs((t-TRANS-0.1)/0.15); im = Image.alpha_composite(im, Image.new("RGBA", im.size, (255, 240, 200, int(255*clamp(k)))))
    if t >= END-2.2:
        k = clamp((t-END+2.2)/0.3); card = Image.new("RGBA", im.size, (0, 0, 0, int(150*k))); dd = ImageDraw.Draw(card)
        text(dd, (W/2, H*0.36), "W NOOB", 120*u*pop(t, END-2.2), (90, 255, 110), 10); text(dd, (W/2, H*0.47), "or", 60*u, (255, 255, 255), 6)
        text(dd, (W/2, H*0.57), "L PRO?", 120*u*pop(t, END-2.0), (255, 70, 70), 10); text(dd, (W/2, H*0.7), "COMMENT BELOW", 50*u, (255, 255, 255), 6); im = Image.alpha_composite(im, card)
    return im.convert("RGB")

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]; tmp = os.path.join(os.path.dirname(os.path.abspath(out)), "ov3"); os.makedirs(tmp, exist_ok=True)
    files = sorted(glob.glob(os.path.join(src, "[0-9][0-9][0-9][0-9].png")))
    for i, f in enumerate(files):
        n = int(os.path.basename(f)[:4]); j = f[:-4]+".json"; A = json.load(open(j)) if os.path.exists(j) else {}
        overlay(Image.open(f), n/FPS, A).save(os.path.join(tmp, f"{n:04d}.jpg"), quality=95)
    subprocess.run([shutil.which("ffmpeg"), "-y", "-loglevel", "error", "-framerate", str(FPS), "-start_number", str(int(os.path.basename(files[0])[:4])), "-i", os.path.join(tmp, "%04d.jpg"), "-i", os.path.join(HERE, "soundtrack.m4a"),
                    "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    shutil.rmtree(tmp, ignore_errors=True); print("DONE", out)
