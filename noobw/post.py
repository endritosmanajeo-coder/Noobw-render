"""Overlay pass: Roblox-style billboards, pop words, captions, end card. Then encode the final Short.
python post.py <frames_dir> <out.mp4>   (frames NNNN.png + NNNN.json anchors from noobw.py)"""
import sys, os, json, math, glob, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
FONT = os.path.join(HERE, "Anton-Regular.ttf")
SNAP = EV["trap_snap"]; FREE = SNAP+7.0; CRACK = EV["egg_crack"]; BONK = EV["bat_bonk"]
TXT = {1: "Divine egg. Light work.", 2: "Bro has a divine egg... and I have a chicken.", 3: "Okay, okay. Lock in.", 4: "Bear trap, right there. Trust me.", 5: "Wait, what?!",
       6: "Grab it, grab it, grab it!", 7: "Nah. Come here!", 8: "Wait... I'm safe? Yo, I'm safe!", 9: "No way... it's a rainbow?!", 10: "That was my egg.", 11: "Skill issue, lil bro."}
_fc = {}
def F(sz): sz = max(8, int(sz)); _fc.setdefault(sz, ImageFont.truetype(FONT, sz)); return _fc[sz]
def clamp(x, a=0, b=1): return max(a, min(b, x))
def pop(t, t0):  # ease-out-back scale-in
    k = clamp((t-t0)/0.22); c = 1.9; return 1+(c+1)*(k-1)**3+c*(k-1)**2 if k < 1 else 1
RAIN = [(255, 70, 70), (255, 160, 40), (255, 235, 60), (70, 230, 90), (70, 170, 255), (180, 100, 255)]
def text(d, xy, s, sz, fill=(255, 255, 255), stroke=6, anchor="mm", rainbow=False, phase=0):
    f = F(sz)
    if not rainbow:
        d.text(xy, s, font=f, fill=fill, stroke_width=max(2, int(stroke*sz/60)), stroke_fill=(0, 0, 0), anchor=anchor); return
    w = d.textlength(s, font=f); x = xy[0]-w/2
    for i, ch in enumerate(s):
        c = RAIN[(i+int(phase)) % 6]; d.text((x, xy[1]), ch, font=f, fill=c, stroke_width=max(2, int(stroke*sz/60)), stroke_fill=(0, 0, 0), anchor="lm"); x += d.textlength(ch, font=f)
def billboard(d, a, lines, W, H, base=1.0):
    if not a or a[2] <= 0 or not (-0.1 < a[0] < 1.1 and -0.1 < a[1] < 1.1): return
    s = clamp(a[3]*6*base, 0.75, 1.5)*W/720; x, y = a[0]*W, a[1]*H
    hs = [int(sz*s) for (_, sz, _, _) in lines]; y = max(y-sum(hs)*1.05, H*0.05)
    for (txt, sz, col, rb), h in zip(lines, hs):
        text(d, (x, y), txt, h, col, 5, rainbow=rb, phase=0); y += h*1.08

def bloom(im):
    """Roblox-style neon bloom + a bit more punch."""
    im = ImageEnhance.Color(im.convert("RGB")).enhance(1.12)
    br = im.point(lambda v: max(0, v-236)*3).filter(ImageFilter.GaussianBlur(im.size[0]/70))
    return ImageChops.add(im, br)
def btn(d, box, fill, label, u, tcol=(255, 255, 255)):
    d.rounded_rectangle(box, int(10*u), fill=fill, outline=(0, 0, 0), width=int(3*u)); text(d, ((box[0]+box[2])/2, (box[1]+box[3])/2), label, (box[3]-box[1])*0.62, tcol, 4)
def overlay(im, t, A):
    W, H = im.size; im = bloom(im).convert("RGBA"); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); u = W/720
    # ---- billboards (like the in-game labels)
    if t < L[2]: billboard(d, A.get("guard"), [("Zzz", 38+8*math.sin(t*3), (230, 240, 255), False)], W, H)
    if t < L[2]-0.1 or L[4]+0.5 < t < SNAP+0.3 or (t > 23.0 and t < CRACK): billboard(d, A.get("egg"), [("Royal Skywhale Egg", 30, (255, 255, 255), False), ("DIVINE", 34, None, True)] + ([]), W, H)
    if L[2] <= t < L[3]: billboard(d, A.get("hen"), [("Chicken", 30, (255, 255, 255), False), ("Common", 26, (190, 190, 190), False), ("$1/s", 32, (90, 255, 110), False)], W, H, 1.3)
    if SNAP <= t < FREE: billboard(d, A.get("pro"), [(f"TRAPPED  {FREE-t:0.1f}s", 30, (255, 80, 70), False)], W, H, 1.2)
    if t >= CRACK+0.2: billboard(d, A.get("pet"), [("Royal Skywhale", 30, (255, 255, 255), False), ("DIVINE", 32, None, True), ("RAINBOW", 28, None, True), ("$28B/s", 34, (90, 255, 110), False)], W, H, 1.1 if t < L[11]-0.3 else 1.6)
    # ---- Roblox-style [E] prompt
    if L[6]-0.2 <= t < EV["grab_pop"]+0.15 and A.get("egg"):
        x, y = A["egg"][0]*W, A["egg"][1]*H+60*u; s = pop(t, L[6]-0.2)
        bw = 230*u*s; d.rounded_rectangle([x-bw/2, y-40*u*s, x+bw/2, y+40*u*s], 14*u, fill=(20, 20, 24, 200)); d.rounded_rectangle([x-bw/2+10*u, y-28*u*s, x-bw/2+66*u*s, y+28*u*s], 10*u, fill=(255, 255, 255, 255))
        text(d, (x-bw/2+38*u*s, y), "E", 40*u*s, (20, 20, 24), 0); text(d, (x+30*u*s, y), "Grab Egg", 34*u*s, (255, 255, 255), 3)
        k = clamp((t-L[6]+0.2)/0.45); d.arc([x-bw/2+4*u, y-46*u*s, x-bw/2+72*u*s, y+46*u*s], -90, -90+360*k, fill=(90, 255, 110, 255), width=int(5*u))
    if EV["trap_place"]-0.6 <= t < SNAP: text(d, (W/2, H*0.9), "(you can only place a trap while holding an egg)", 24*u, (255, 255, 255), 3)
    # ---- big pop words
    POPS = [(L[1]+1.5, L[2]-0.1, "LIGHT WORK", (255, 255, 255), False), (EV["chicken_bloop"], L[3]-0.05, "$1/s...", (90, 255, 110), False),
            (L[3]+0.9, L[4]-0.2, "LOCK IN", (255, 60, 60), False), (SNAP, SNAP+0.9, "SNAP!", (255, 220, 40), False),
            (EV["safe_ding"], L[8]+1.2, "SAFE ZONE", (90, 255, 110), False), (BONK, BONK+0.9, "BONK!", (255, 220, 40), False),
            (L[11]+0.6, END-2.2, "SKILL ISSUE", (255, 255, 255), False)]
    for t0, t1, s, col, rb in POPS:
        if t0 <= t < t1:
            sc = pop(t, t0); jit = (6*math.sin(t*60)*u if s in ("LOCK IN", "SNAP!", "BONK!") and t-t0 < 0.4 else 0)
            text(d, (W/2+jit, H*0.2), s, 96*u*sc, col, 9, rainbow=rb, phase=t*8)
    # ---- game HUD (Shop / Index, speed + cash, RUN!! banner, Drop button)
    if t < END-2.2 and not (22.3 <= t < 23.0):
        btn(d, (10*u, H*0.42, 130*u, H*0.42+44*u), (60, 200, 90, 235), "Shop", u); btn(d, (10*u, H*0.42+54*u, 130*u, H*0.42+98*u), (60, 150, 255, 235), "Index", u)
        text(d, (16*u, H*0.955), "1.2K speed", 30*u, (120, 220, 255), 4, anchor="lm"); text(d, (16*u, H*0.985), "$37", 32*u, (110, 255, 120), 4, anchor="lm")
    carrying = t < L[2]-0.1 or EV["grab_pop"] <= t < L[8]-0.3
    if carrying:
        bw = 230*u; d.rounded_rectangle((W/2-bw/2, H*0.035, W/2+bw/2, H*0.035+64*u), int(16*u), fill=(220, 30, 40, 240), outline=(120, 0, 0), width=int(3*u)); text(d, (W/2, H*0.035+32*u), "RUN!!", 50*u, (255, 255, 255), 4)
        btn(d, (W/2-90*u, H*0.88, W/2+90*u, H*0.88+50*u), (225, 35, 45, 240), "Drop", u)
    if t < L[1]+1.4:  # server-wide spawn alert, like the game
        k = clamp(t/0.25); y0 = H*0.11
        line = [("A ", (255, 255, 255)), ("Divine ", (255, 220, 60)), ("Royal Skywhale Egg", (90, 220, 255)), (" spawned in ", (255, 255, 255)), ("Enchanted Forest!!", (120, 255, 140))]
        f = F(25*u); total = sum(d.textlength(a, font=f) for a, _ in line); x = W/2-total/2
        for a, c in line: d.text((x, y0), a, font=f, fill=c+(int(255*k),), stroke_width=int(3*u), stroke_fill=(0, 0, 0), anchor="lm"); x += d.textlength(a, font=f)
        text(d, (W/2, y0+34*u), "ALL EGG RESET!", 30*u, (255, 255, 255), 4)
    if 23.0 <= t < CRACK+0.8:  # Growing Eggs panel
        x0, y0 = W-290*u, H*0.3; d.rounded_rectangle((x0, y0, W-14*u, y0+120*u), int(12*u), fill=(25, 30, 40, 225), outline=(0, 0, 0), width=int(3*u))
        text(d, (x0+14*u, y0+22*u), "Growing Eggs", 28*u, (255, 255, 255), 3, anchor="lm")
        d.rounded_rectangle((x0+14*u, y0+50*u, x0+64*u, y0+100*u), int(8*u), fill=(90, 200, 255))
        if t < CRACK:
            p = clamp((t-23.0)/(CRACK-23.0)); d.rounded_rectangle((x0+76*u, y0+62*u, W-28*u, y0+90*u), int(8*u), fill=(60, 60, 70)); d.rounded_rectangle((x0+76*u, y0+62*u, x0+76*u+(W-104*u-x0)*p, y0+90*u), int(8*u), fill=(80, 220, 100))
            text(d, ((x0+W-28*u+76*u)/2, y0+76*u), f"0h 0m {max(0, int(CRACK-t)+1)}s", 24*u, (255, 255, 255), 3)
        else: btn(d, (x0+90*u, y0+58*u, W-40*u, y0+96*u), (80, 220, 100, 255), "Open", u)
    if t >= CRACK+0.5 and t < END-2.2 and A.get("pet"):  # income popping off the pet
        for i in range(3):
            ph = ((t-CRACK)*0.9+i/3) % 1; px = A["pet"][0]*W+(i-1)*130*u; py = A["pet"][1]*H+260*u-ph*150*u
            text(d, (px, py), "+$28B", 30*u, (110, 255, 120), 4)
    # ---- captions (lower third)
    for i in range(1, 12):
        if L[i] <= t < L[i]+D[i]+0.15: text(d, (W/2, H*0.76), TXT[i], 34*u, (255, 255, 255) if i in (2, 3, 4, 6, 8, 9, 11) else (255, 215, 90), 5)
    im = Image.alpha_composite(im, lay)
    # ---- "18 HOURS LATER..." card (divine eggs take hours to hatch)
    if 22.3 <= t < 23.0:
        card = Image.new("RGBA", im.size, (10, 10, 20, int(235*min(1, (23.0-t)/0.15)))); dd = ImageDraw.Draw(card); text(dd, (W/2, H/2), "3 HOURS LATER...", 80*u*pop(t, 22.3), (255, 255, 255), 8); im = Image.alpha_composite(im, card)
    # ---- end card
    if t >= END-2.2:
        k = clamp((t-END+2.2)/0.3); card = Image.new("RGBA", im.size, (0, 0, 0, int(150*k))); dd = ImageDraw.Draw(card)
        text(dd, (W/2, H*0.36), "W NOOB", 120*u*pop(t, END-2.2), (90, 255, 110), 10); text(dd, (W/2, H*0.47), "or", 60*u, (255, 255, 255), 6)
        text(dd, (W/2, H*0.57), "L PRO?", 120*u*pop(t, END-2.0), (255, 70, 70), 10); text(dd, (W/2, H*0.7), "COMMENT BELOW", 50*u, (255, 255, 255), 6); im = Image.alpha_composite(im, card)
    return im.convert("RGB")

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]; tmp = os.path.join(os.path.dirname(os.path.abspath(out)) or ".", "ov"); os.makedirs(tmp, exist_ok=True)
    files = sorted(glob.glob(os.path.join(src, "[0-9][0-9][0-9][0-9].png")))
    for i, f in enumerate(files):
        n = int(os.path.basename(f)[:4]); j = f[:-4]+".json"; A = json.load(open(j)) if os.path.exists(j) else {}
        overlay(Image.open(f), n/FPS, A).save(os.path.join(tmp, f"{n:04d}.jpg"), quality=95)
        if i % 100 == 0: print("overlay", i, "/", len(files), flush=True)
    ff = shutil.which("ffmpeg")
    if not ff:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "imageio-ffmpeg"]); import imageio_ffmpeg; ff = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", str(FPS), "-start_number", str(int(os.path.basename(files[0])[:4])), "-i", os.path.join(tmp, "%04d.jpg"), "-i", os.path.join(HERE, "soundtrack.m4a"),
                    "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("DONE", out)
