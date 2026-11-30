"""Ep2 overlay pass: Ragdoll-Soccer-style HUD, hook graphics, pop words, captions, end card -> final Short.
python post2.py <frames_dir> <out.mp4>"""
import sys, os, json, math, glob, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
FONT = os.path.join(HERE, "Anton-Regular.ttf")
K, BONK, POST, HEAD, GOAL, R0, R1, PONY, COLD = (EV[k] for k in ("kick", "face_bonk", "post", "head", "goal", "replay0", "replay1", "pony", "cold_end"))
TXT = {0: "This man lost the whole game... to my forehead.", 1: "Last minute. Time to aura farm.", 2: "Bro is larping as Ronaldo.", 3: "Full power. Top bins.", 4: "Chat... he's cooked.",
       5: "Wait, wait, wait, no, no, no!", 6: "Six... seven?!", 7: "That was luck! Check the replay!", 8: "Oh, the replay ate.", 9: "I'm crashing out.", 10: "Skill issue, lil bro."}
NOOB = {0, 2, 4, 6, 8, 10}
_fc = {}
def F(sz): sz = max(8, int(sz)); _fc.setdefault(sz, ImageFont.truetype(FONT, sz)); return _fc[sz]
def clamp(x, a=0, b=1): return max(a, min(b, x))
def pop(t, t0):
    k = clamp((t-t0)/0.2); c = 1.9; return 1+(c+1)*(k-1)**3+c*(k-1)**2 if k < 1 else 1
def text(d, xy, s, sz, fill=(255, 255, 255), stroke=6, anchor="mm"):
    d.text(xy, s, font=F(sz), fill=fill, stroke_width=max(2, int(stroke*sz/60)), stroke_fill=(0, 0, 0), anchor=anchor)
def bloom(im):
    im = ImageEnhance.Color(im.convert("RGB")).enhance(1.15); im = ImageEnhance.Contrast(im).enhance(1.06)
    br = im.point(lambda v: max(0, v-236)*3).filter(ImageFilter.GaussianBlur(im.size[0]/70)); return ImageChops.add(im, br)
def box(d, b, fill, r, u, outline=None): d.rounded_rectangle(b, int(r*u), fill=fill, outline=outline, width=int(2*u) if outline else 0)

def overlay(im, t, A):
    W, H = im.size; u = W/720
    base = bloom(im)
    if R0 <= t < R1: base = ImageEnhance.Color(base).enhance(0.55)  # replay look
    im = base.convert("RGBA"); lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    hud = COLD <= t < END-2.2
    if hud:
        # scoreboard (BLUE | score | score | RED) + match minute, like the game
        blue = 6; red = 7 if t >= GOAL else 6; minute = "90'" if t >= GOAL else "89'"
        cx, y0 = W/2, 18*u
        box(d, (cx-215*u, y0, cx-75*u, y0+44*u), (95, 130, 245, 235), 4, u); text(d, (cx-145*u, y0+22*u), "BLUE", 28*u, (255, 255, 255), 3)
        box(d, (cx-70*u, y0, cx-4*u, y0+44*u), (245, 245, 245, 245), 4, u); text(d, (cx-37*u, y0+22*u), str(blue), 30*u, (20, 20, 20), 0)
        box(d, (cx+4*u, y0, cx+70*u, y0+44*u), (245, 245, 245, 245), 4, u); text(d, (cx+37*u, y0+22*u), str(red), 30*u*(pop(t, GOAL) if t >= GOAL else 1), (20, 20, 20), 0)
        box(d, (cx+75*u, y0, cx+215*u, y0+44*u), (235, 80, 80, 235), 4, u); text(d, (cx+145*u, y0+22*u), "RED", 28*u, (255, 255, 255), 3)
        box(d, (cx-34*u, y0+50*u, cx+34*u, y0+78*u), (245, 245, 245, 235), 4, u); text(d, (cx, y0+64*u), minute, 20*u, (20, 20, 20), 0)
        box(d, (W-178*u, 104*u, W-12*u, 134*u), (250, 250, 250, 235), 4, u); text(d, (W-95*u, 119*u), "RETURN TO LOBBY", 15*u, (20, 20, 20), 0)
        # control list (left) + KICK / LOB (bottom)
        rows = [("LMB", "Kick"), ("Q E", "Curve"), ("R", "Cancel kick"), ("X", "Slide tackle"), ("G", "Call for ball"), ("Z X C", "Skill moves"), ("SHIFT", "Sprint")]
        for i, (k_, lab) in enumerate(rows):
            y = H*0.36+i*30*u; box(d, (10*u, y, 62*u, y+24*u), (40, 40, 40, 200), 3, u); text(d, (36*u, y+12*u), k_, 14*u, (255, 255, 255), 0)
            text(d, (70*u, y+12*u), lab, 16*u, (255, 255, 255), 3, anchor="lm")
        if not (R0 <= t < R1):
            box(d, (W/2-150*u, H*0.9, W/2-10*u, H*0.9+44*u), (60, 220, 130, 240), 4, u); text(d, (W/2-80*u, H*0.9+22*u), "KICK", 26*u, (20, 60, 30), 0)
            box(d, (W/2+10*u, H*0.9, W/2+150*u, H*0.9+44*u), (250, 250, 250, 240), 4, u); text(d, (W/2+80*u, H*0.9+22*u), "LOB", 26*u, (30, 30, 30), 0)
    # POWER / HEIGHT meters while charging
    if L[3]-0.1 <= t < K+0.2:
        p = clamp((t-L[3])/(K-0.45-L[3])); x0, y0 = W/2+120*u, H*0.42
        for i, (lab, col) in enumerate((("POWER", (255, 90, 60)), ("HEIGHT", (80, 170, 255)))):
            x = x0+i*70*u; box(d, (x, y0, x+40*u, y0+220*u), (20, 20, 25, 200), 6, u)
            hgt = 212*u*min(1, p*(1.0 if i == 0 else 0.92)); box(d, (x+4*u, y0+216*u-hgt, x+36*u, y0+216*u), col+(255,), 4, u)
            text(d, (x+20*u, y0+240*u), lab, 18*u, (255, 255, 255), 3)
        if p >= 1: text(d, (x0+55*u, y0-28*u), "MAX!", 40*u*pop(t, K-0.45), (255, 220, 40), 5)
    # GOAL card (portrait + name), like the game
    if GOAL+0.15 <= t < L[6]:
        s = pop(t, GOAL+0.15); x0, y0 = W*0.12, H*0.23
        box(d, (x0, y0, x0+90*u*s, y0+120*u*s), (235, 80, 80, 245), 6, u); text(d, (x0+45*u*s, y0+60*u*s), "W", 70*u*s, (255, 255, 255), 6)
        box(d, (x0+96*u*s, y0+10*u*s, x0+380*u*s, y0+70*u*s), (15, 15, 18, 245), 4, u); text(d, (x0+110*u*s, y0+40*u*s), "GOAL", 48*u*s, (255, 255, 255), 4, anchor="lm")
        box(d, (x0+96*u*s, y0+74*u*s, x0+380*u*s, y0+108*u*s), (245, 245, 245, 245), 4, u); text(d, (x0+110*u*s, y0+91*u*s), "NOOB_W", 24*u*s, (20, 20, 20), 0, anchor="lm")
        text(d, (x0+392*u*s, y0+14*u*s), "90'", 22*u*s, (90, 255, 140), 3, anchor="lm")
    # replay UI
    if R0 <= t < R1:
        box(d, (W/2-210*u, H*0.13, W/2+210*u, H*0.13+36*u), (250, 250, 250, 235), 4, u); text(d, (W/2, H*0.13+18*u), "Goal replay in progress, please wait.", 19*u, (20, 20, 20), 0)
        text(d, (22*u, H*0.86), "REPLAY", 46*u, (255, 255, 255), 5, anchor="lm")
        box(d, (W-250*u, H*0.8, W-20*u, H*0.8+44*u), (60, 220, 130, 240), 4, u); text(d, (W-135*u, H*0.8+22*u), "SAVE REPLAY", 22*u, (20, 60, 30), 0)
        box(d, (W-250*u, H*0.8+52*u, W-20*u, H*0.8+82*u), (250, 250, 250, 235), 4, u); text(d, (W-135*u, H*0.8+67*u), "VOTES TO SKIP  0/4", 16*u, (20, 20, 20), 0)
        box(d, (W-250*u, H*0.8+90*u, W-20*u, H*0.8+134*u), (60, 220, 130, 240), 4, u); text(d, (W-135*u, H*0.8+112*u), "SKIP REPLAY", 22*u, (20, 60, 30), 0)
        if (t*2) % 1 < 0.5: d.ellipse((W-60*u, 40*u+70*u, W-36*u, 64*u+70*u), fill=(255, 40, 40, 255))
    # emote wheel ("Ride the Pony")
    if PONY-0.75 <= t < PONY+0.25:
        s = pop(t, PONY-0.75); cx, cy, r = W*0.68, H*0.62, 150*u*s
        d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=(30, 30, 35, 210), outline=(255, 255, 255, 120), width=int(2*u))
        for i in range(6):
            a = i*math.pi/3; d.line((cx, cy, cx+r*math.cos(a), cy+r*math.sin(a)), fill=(255, 255, 255, 60), width=int(2*u))
        d.pieslice((cx-r, cy-r, cx+r, cy+r), 60, 120, fill=(255, 220, 60, 200))
        d.ellipse((cx-56*u*s, cy-56*u*s, cx+56*u*s, cy+56*u*s), fill=(20, 20, 22, 255)); text(d, (cx, cy), "RIDE THE\nPONY", 20*u*s, (255, 255, 255), 0)
    # hook graphics: red circle + arrow on the ball, big question
    if t < COLD:
        if A.get("ball") and A["ball"][2] > 0:
            bx, by = A["ball"][0]*W, A["ball"][1]*H; rr = clamp(A["ball"][3]*900, 60, 230)*u*(1+0.06*math.sin(t*20))
            d.ellipse((bx-rr, by-rr, bx+rr, by+rr), outline=(255, 30, 30, 255), width=int(9*u))
            d.line((bx-rr-150*u, by+rr+150*u, bx-rr*0.7, by+rr*0.7), fill=(255, 30, 30, 255), width=int(14*u))
            d.polygon([(bx-rr*0.7, by+rr*0.7), (bx-rr*0.7-52*u, by+rr*0.7+12*u), (bx-rr*0.7-12*u, by+rr*0.7+52*u)], fill=(255, 30, 30, 255))
        text(d, (W/2, H*0.12), "HOW DID HE", 92*u*pop(t, 0.05), (255, 255, 255), 9); text(d, (W/2, H*0.2), "LOSE THIS? 💀".replace(" 💀", ""), 92*u*pop(t, 0.2), (255, 220, 40), 9)
    if COLD-0.1 <= t < COLD+0.9: text(d, (W/2, H*0.45), "1 MINUTE EARLIER...", 58*u*pop(t, COLD-0.1), (255, 255, 255), 7)
    # pop words
    POPS = [(L[1]+1.3, L[2]-0.1, "AURA FARMING", (180, 140, 255)), (L[4]+0.5, K-0.4, "COOKED", (255, 120, 40)), (BONK, BONK+0.7, "BONK!", (255, 220, 40)),
            (POST, POST+0.5, "CLANG!", (220, 220, 230)), (L[6]+0.05, L[7]-0.1, "6  7", (255, 220, 40)), (L[8]+0.4, R1, "REPLAY ATE", (90, 255, 140)),
            (L[9]+0.2, PONY-0.8, "CRASH OUT", (255, 70, 70)), (L[10]+0.4, END-2.2, "SKILL ISSUE", (255, 255, 255))]
    for t0, t1, s, col in POPS:
        if t0 <= t < t1:
            sc = pop(t, t0); jit = 6*math.sin(t*60)*u if t-t0 < 0.35 else 0
            text(d, (W/2+jit, H*0.28 if s != "6  7" else H*0.3), s, (120 if s == "6  7" else 92)*u*sc, col, 9)
    # captions
    for i in range(0, 11):
        if L[i] <= t < L[i]+D[i]+0.15: text(d, (W/2, H*0.76), TXT[i], 34*u, (255, 255, 255) if i in NOOB else (255, 215, 90), 5)
    im = Image.alpha_composite(im, lay)
    if t >= END-2.2:  # end card
        k = clamp((t-END+2.2)/0.3); card = Image.new("RGBA", im.size, (0, 0, 0, int(150*k))); dd = ImageDraw.Draw(card)
        text(dd, (W/2, H*0.36), "W NOOB", 120*u*pop(t, END-2.2), (90, 255, 110), 10); text(dd, (W/2, H*0.47), "or", 60*u, (255, 255, 255), 6)
        text(dd, (W/2, H*0.57), "L PRO?", 120*u*pop(t, END-2.0), (255, 70, 70), 10); text(dd, (W/2, H*0.7), "COMMENT BELOW", 50*u, (255, 255, 255), 6); im = Image.alpha_composite(im, card)
    return im.convert("RGB")

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]; tmp = os.path.join(os.path.dirname(os.path.abspath(out)), "ov2"); os.makedirs(tmp, exist_ok=True)
    files = sorted(glob.glob(os.path.join(src, "[0-9][0-9][0-9][0-9].png")))
    for i, f in enumerate(files):
        n = int(os.path.basename(f)[:4]); j = f[:-4]+".json"; A = json.load(open(j)) if os.path.exists(j) else {}
        overlay(Image.open(f), n/FPS, A).save(os.path.join(tmp, f"{n:04d}.jpg"), quality=95)
        if i % 150 == 0: print("overlay", i, "/", len(files), flush=True)
    ff = shutil.which("ffmpeg")
    subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", str(FPS), "-start_number", str(int(os.path.basename(files[0])[:4])), "-i", os.path.join(tmp, "%04d.jpg"), "-i", os.path.join(HERE, "soundtrack.m4a"),
                    "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("DONE", out)
