# photos.py: the two baby pictures (our own drawings): baby Tall Man in the bathtub, baby Noob W with his headphones
from PIL import Image, ImageDraw, ImageFont, ImageFilter; import math, random
S = 2; W, H = 900 * S, 1080 * S; F = '/root/.fonts/LuckiestGuy-Regular.ttf'; INK = '#17151d'
def frame(bg):
    im = Image.new('RGB', (W, H), '#fbf8f0'); d = ImageDraw.Draw(im); d.rectangle((50 * S, 50 * S, 850 * S, 880 * S), fill=bg); return im, d
def E(d, x, y, rx, ry, f, w=7, o=INK): d.ellipse(((x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S), fill=f, outline=o, width=w * S)
def P(d, pts, f, w=7, o=INK): q = [(x * S, y * S) for x, y in pts]; d.polygon(q, fill=f); d.line(q + [q[0], q[1]], fill=o, width=w * S, joint='curve') if w else None
def heart(d, x, y, k, f): P(d, [(x + k * 16 * math.sin(t) ** 3, y - k * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in [i * 2 * math.pi / 60 for i in range(60)]], f, 6)
def text(d, t, y, size, f): d.text((450 * S, y * S), t, font=ImageFont.truetype(F, size * S), fill=f, anchor='mm')
def monster():
    im, d = frame('#8fdcd6'); r = random.Random(2)
    for x in range(50, 850, 100):
        for y in range(50, 620, 100): d.rectangle((x * S, y * S, (x + 100) * S, (y + 100) * S), outline='#74c6c0', width=5 * S)
    d.rectangle((50 * S, 620 * S, 850 * S, 880 * S), fill='#e8c79a')
    for x, y, k in ((160, 170, 3.2), (740, 230, 4.2), (690, 120, 2.2)): heart(d, x, y, k, '#ff7fa8')
    P(d, [(452, 560), (478, 560), (486, 640), (444, 640)], '#e9e3d2')                                                       # thin neck, big baby head
    hd = [(465 + 118 * math.cos(a) * (1 + .10 * math.sin(a)), 400 + 178 * math.sin(a)) for a in [i * 2 * math.pi / 70 for i in range(70)]]; P(d, hd, '#efeadb', 9)
    for sx in (-1, 1): E(d, 465 + sx * 52, 372, 50, 54, '#15131b', 6); E(d, 465 + sx * 52 + 12, 352, 17, 19, '#ffffff', 0, None); E(d, 465 + sx * 52 - 14, 392, 8, 9, '#ffffff', 0, None); E(d, 465 + sx * 88, 436, 24, 14, '#ffb3c4', 0, None)
    d.arc((395 * S, 400 * S, 535 * S, 520 * S), 18, 162, fill=INK, width=8 * S)
    for i in range(5): x = 418 + i * 23; P(d, [(x - 9, 505 + (4 - abs(i - 2) * 6)), (x + 9, 505 + (4 - abs(i - 2) * 6)), (x, 527 + (2 - abs(i - 2) * 7))], '#ffffff', 4)
    d.line([(465 * S, 222 * S), (462 * S, 190 * S), (478 * S, 172 * S), (496 * S, 184 * S), (488 * S, 202 * S)], fill=INK, width=9 * S, joint='curve')                      # one proud hair
    for sx in (-1, 1): d.line([((465 + sx * 60) * S, 640 * S), ((465 + sx * 170) * S, 560 * S), ((465 + sx * 215) * S, 470 * S)], fill=INK, width=26 * S, joint='curve'); [d.line([((465 + sx * 215) * S, 470 * S), ((465 + sx * (215 + q)) * S, (425 + abs(q) * .3) * S)], fill=INK, width=9 * S) for q in (-34, -12, 12, 34)]
    P(d, [(120, 620), (800, 620), (760, 790), (700, 830), (220, 830), (160, 790)], '#ffffff', 10); d.rounded_rectangle((95 * S, 596 * S, 825 * S, 640 * S), 22 * S, fill='#ffffff', outline=INK, width=9 * S)
    for x in (240, 680): E(d, x, 846, 34, 24, '#f2b632', 7)
    for i in range(26): x = r.uniform(130, 790); E(d, x, r.uniform(560, 612), r.uniform(22, 44), r.uniform(22, 40), '#f6fdff', 4, '#a9d6e8')
    E(d, 690, 560, 62, 40, '#ffd23c', 7); E(d, 735, 510, 34, 32, '#ffd23c', 7); P(d, [(764, 504), (800, 514), (764, 526)], '#ff8a2a', 5); E(d, 742, 503, 6, 7, INK, 0, None)
    text(d, 'BATH TIME! 6 MONTHS', 975, 74, '#7b4bb3'); return im
def noob():
    im, d = frame('#ffcf6b'); r = random.Random(4)
    for i in range(18): a = i * math.pi / 9; P(d, [(450, 430), (450 + 900 * math.cos(a), 430 + 900 * math.sin(a)), (450 + 900 * math.cos(a + .17), 430 + 900 * math.sin(a + .17))], '#ffdb8a', 0)
    d.rectangle((0, 881 * S, W, H), fill='#fbf8f0'); d.rectangle((0, 0, 49 * S, H), fill='#fbf8f0'); d.rectangle((851 * S, 0, W, H), fill='#fbf8f0'); d.rectangle((0, 0, W, 49 * S), fill='#fbf8f0'); d.rectangle((50 * S, 700 * S, 850 * S, 880 * S), fill='#4aa3e0')
    for x, y, k in ((150, 160, 3.4), (760, 180, 3.0)): heart(d, x, y, k, '#ff6f91')
    for sx in (-1, 1): d.rounded_rectangle(((450 + sx * 185 - 52) * S, 600 * S, (450 + sx * 185 + 52) * S, 740 * S), 34 * S, fill='#f5cd30', outline=INK, width=8 * S); d.rounded_rectangle(((450 + sx * 100 - 62) * S, 760 * S, (450 + sx * 100 + 62) * S, 850 * S), 38 * S, fill='#f5cd30', outline=INK, width=8 * S)
    d.rounded_rectangle((320 * S, 570 * S, 580 * S, 770 * S), 46 * S, fill='#f5cd30', outline=INK, width=8 * S); P(d, [(310, 690), (590, 690), (560, 800), (490, 838), (410, 838), (340, 800)], '#ffffff', 8); E(d, 340, 716, 13, 13, '#5aa7e8', 4); E(d, 560, 716, 13, 13, '#5aa7e8', 4)          # diaper
    d.rounded_rectangle((250 * S, 210 * S, 650 * S, 590 * S), 96 * S, fill='#f5cd30', outline=INK, width=9 * S); d.arc((205 * S, 110 * S, 695 * S, 560 * S), 180, 360, fill=INK, width=52 * S); d.arc((213 * S, 118 * S, 687 * S, 552 * S), 180, 360, fill='#f08a34', width=36 * S)
    for sx in (-1, 1): d.rounded_rectangle(((450 + sx * 232 - 42) * S, 310 * S, (450 + sx * 232 + 42) * S, 470 * S), 34 * S, fill='#f08a34', outline=INK, width=8 * S)
    for sx in (-1, 1): E(d, 450 + sx * 78, 372, 66, 72, '#ffffff', 7); E(d, 450 + sx * 78 - sx * 12, 384, 24, 27, INK, 0, None); E(d, 450 + sx * 78 - sx * 20, 372, 9, 10, '#ffffff', 0, None); E(d, 450 + sx * 78, 462, 20, 26, '#7fd0ff', 5, '#3c93cf')
    E(d, 450, 510, 58, 38, '#ff6fa5', 7); E(d, 450, 510, 26, 26, '#ffd1e2', 6); text(d, 'NOOB, 1 YEAR OLD', 975, 80, '#e2457d'); return im
if __name__ == '__main__':
    import os; os.makedirs('/home/claude/p34/tech', exist_ok=True)
    for n, f in (('monster', monster), ('noob', noob)): f().resize((900, 1080), Image.LANCZOS).save(f'/home/claude/p34/tech/baby_{n}.png')
    a, b = (Image.open(f'/home/claude/p34/tech/baby_{n}.png') for n in ('monster', 'noob')); z = Image.new('RGB', (1840, 1080), '#333'); z.paste(a, (0, 0)); z.paste(b, (940, 0)); z.resize((920, 540)).save('/tmp/baby.jpg')
