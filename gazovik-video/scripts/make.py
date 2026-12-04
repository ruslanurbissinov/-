import sys, os, math, subprocess, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

W, H, FPS, S = 1080, 1920, 30, 2
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def F(sz, b=True): return ImageFont.truetype(FB if b else FR, sz)

BLUE, DBLUE, ORANGE = (47, 95, 168), (30, 62, 120), (242, 140, 27)
SKIN, WHITE, DARK = (242, 196, 155), (250, 250, 248), (40, 40, 48)
GREEN, RED, YEL = (75, 185, 63), (214, 36, 3), (251, 214, 0)

# ---------- helpers ----------
def k(v): return [int(x * S) for x in v]
class D2:
    """draw in 1x coords on a 2x canvas"""
    def __init__(s, img): s.d = ImageDraw.Draw(img)
    def rect(s, b, fill, r=0, outline=None, w=0):
        s.d.rounded_rectangle(k(b), radius=int(r*S), fill=fill, outline=outline, width=int(w*S))
    def ell(s, b, fill, outline=None, w=0):
        s.d.ellipse(k(b), fill=fill, outline=outline, width=int(w*S))
    def poly(s, pts, fill, outline=None, w=0):
        s.d.polygon([(x*S, y*S) for x, y in pts], fill=fill, outline=outline, width=int(w*S) if w else 1)
    def line(s, pts, fill, w):
        s.d.line([(x*S, y*S) for x, y in pts], fill=fill, width=int(w*S), joint="curve")
    def arc(s, b, a0, a1, fill, w):
        s.d.arc(k(b), a0, a1, fill=fill, width=int(w*S))
    def pie(s, b, a0, a1, fill):
        s.d.pieslice(k(b), a0, a1, fill=fill)
    def text(s, xy, t, font_sz, fill, anchor="mm", bold=True):
        s.d.text((xy[0]*S, xy[1]*S), t, font=F(int(font_sz*S), bold), fill=fill, anchor=anchor)

def big(w, h, col=(0, 0, 0, 0)): return Image.new("RGBA", (w*S, h*S), col)
def down(img): return img.resize((img.width // S, img.height // S), Image.LANCZOS)

# ---------- characters ----------
def person(mustache=False, arm=None, harness=False, mask=False, pen=False, rope_hand=False):
    im = big(400, 800); d = D2(im)
    helm = (232, 228, 218) if mustache else WHITE
    # legs + boots
    d.rect((148, 560, 192, 760), DBLUE, 10); d.rect((208, 560, 252, 760), DBLUE, 10)
    d.rect((148, 650, 192, 666), ORANGE); d.rect((208, 650, 252, 666), ORANGE)
    d.rect((136, 735, 196, 782), (59, 42, 31), 16); d.rect((204, 735, 264, 782), (59, 42, 31), 16)
    # arms (behind body)
    if arm == "up":
        d.rect((276, 150, 318, 380), BLUE, 20); d.ell((272, 118, 322, 168), SKIN)
    elif rope_hand:
        d.poly([(276, 350), (316, 360), (360, 470), (330, 490)], BLUE); d.ell((332, 462, 378, 508), SKIN)
    else:
        d.rect((276, 345, 318, 565), BLUE, 20); d.ell((274, 545, 320, 591), SKIN)
    if pen:
        d.poly([(82, 350), (122, 345), (150, 470), (112, 488)], BLUE); d.ell((122, 458, 168, 504), SKIN)
        d.line([(150, 470), (190, 420)], DARK, 8)
    else:
        d.rect((82, 345, 124, 565), BLUE, 20); d.ell((80, 545, 126, 591), SKIN)
    # body
    d.rect((118, 325, 282, 595), BLUE, 40)
    d.rect((118, 468, 282, 490), ORANGE); d.rect((168, 340, 232, 420), DBLUE, 8)
    d.rect((190, 330, 210, 595), DBLUE)
    if harness:
        d.line([(135, 340), (265, 520)], ORANGE, 16); d.line([(265, 340), (135, 520)], ORANGE, 16)
        d.rect((118, 520, 282, 548), (200, 110, 20), 6); d.ell((185, 515, 215, 553), (120, 120, 125))
    # head
    d.rect((178, 300, 222, 340), SKIN, 10)
    d.ell((105, 145, 295, 335), SKIN)
    d.ell((96, 225, 120, 265), SKIN); d.ell((280, 225, 304, 265), SKIN)
    # eyes / glasses
    if mustache:
        d.line([(140, 222), (182, 216)], (150, 150, 150), 9); d.line([(218, 216), (260, 222)], (150, 150, 150), 9)
    d.ell((152, 236, 172, 258), DARK); d.ell((228, 236, 248, 258), DARK)
    if not mustache:
        d.rect((132, 225, 192, 272), (170, 220, 245, 110), 14, outline=(90, 140, 190), w=4)
        d.rect((208, 225, 268, 272), (170, 220, 245, 110), 14, outline=(90, 140, 190), w=4)
        d.line([(192, 244), (208, 244)], (90, 140, 190), 4)
    d.ell((188, 262, 212, 288), (225, 160, 120))  # nose
    if mustache:
        d.poly([(150, 300), (200, 286), (250, 300), (238, 312), (200, 302), (162, 312)], (165, 165, 165))
        d.arc((170, 300, 230, 330), 20, 160, (150, 60, 50), 5)
    else:
        d.arc((165, 280, 235, 320), 20, 160, (150, 60, 50), 6)
    for cx in (140, 260): d.ell((cx-14, 280, cx+14, 300), (245, 160, 140, 120))
    # helmet
    d.pie((100, 108, 300, 318), 180, 360, helm)
    d.rect((84, 200, 316, 226), helm, 12, outline=(205, 205, 200), w=3)
    d.rect((190, 112, 210, 205), (225, 225, 220), 6)
    if mask:
        d.ell((128, 220, 272, 340), (90, 95, 105))
        d.rect((146, 232, 254, 278), (160, 210, 235), 18, outline=(60, 60, 70), w=5)
        d.ell((180, 290, 220, 330), (60, 62, 70))
        d.line([(205, 320), (260, 380), (330, 330), (380, 220), (390, 0)], (70, 72, 80), 16)
    return down(im)

def scaled(sp, h):
    return sp.resize((int(sp.width * h / sp.height), h), Image.LANCZOS)

# ---------- backgrounds ----------
def grad(top, bot):
    a = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array(top)[None, None] * (1 - a) + np.array(bot)[None, None] * a)
    arr = np.repeat(arr, W, axis=1).astype(np.uint8)
    return Image.fromarray(arr, "RGB").convert("RGBA")

def outdoor():
    bg = grad((250, 226, 190), (243, 196, 140))
    im = big(W, H); d = D2(im)
    d.ell((720, 300, 900, 480), (255, 236, 170))
    d.poly([(0, 1020), (200, 960), (420, 1000), (700, 940), (1080, 990), (1080, 1300), (0, 1300)], (214, 178, 120))
    # station silhouette
    for x, h in [(80, 160), (230, 230), (600, 190)]:
        d.rect((x, 1000 - h, x + 120, 1010), (196, 160, 110), 6)
    d.rect((380, 760, 410, 1010), (190, 150, 100)); d.rect((440, 820, 466, 1010), (190, 150, 100))
    d.rect((0, 1005, W, 1300), (205, 165, 105))
    d.rect((0, 1150, W, 1300), (190, 150, 92))
    bg.alpha_composite(down(im)); return bg

def indoor():
    bg = grad((236, 228, 214), (220, 208, 190))
    im = big(W, H); d = D2(im)
    d.rect((0, 1120, W, 1300), (180, 168, 150))
    d.rect((60, 330, 420, 620), (205, 225, 235), 10, outline=(150, 140, 125), w=8)
    d.line([(240, 330), (240, 620)], (150, 140, 125), 6)
    bg.alpha_composite(down(im)); return bg

def wisp(r, col=(170, 200, 90)):
    im = Image.new("RGBA", (r*4, r*4), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((r, r, r*3, r*3), fill=col + (150,))
    return im.filter(ImageFilter.GaussianBlur(r * 0.45))
WISP = [wisp(60), wisp(80), wisp(45)]

def gas(img, cx, cy, t, n=6, spread=120, rise=260):
    for i in range(n):
        ph = (t * 0.35 + i / n) % 1.0
        w = WISP[i % 3]
        a = math.sin(ph * math.pi)
        x = cx + math.sin(i * 2.1 + t * 1.3) * spread * ph - w.width // 2
        y = cy - ph * rise - w.height // 2
        ww = w.copy(); ww.putalpha(ww.getchannel("A").point(lambda v: int(v * a)))
        img.alpha_composite(ww, (int(x), int(y)))

def paste(img, sp, cx, by):  # feet at (cx, by)
    img.alpha_composite(sp, (int(cx - sp.width / 2), int(by - sp.height)))

def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def pop(x):
    x = max(0, min(1, x))
    return 0 if x <= 0 else (1 + 0.25 * math.sin(x * math.pi)) if x < 1 else 1

# ---------- scene art ----------
GZ = person()
GZ_UP = person(arm="up")
GZ_PEN = person(pen=True)
GZ_HM = person(harness=True, mask=True)
GZ_H = person(harness=True)
VK = person(mustache=True)
VK_ROPE = person(mustache=True, rope_hand=True, harness=True)

def manhole_bg():
    bg = outdoor(); im = big(W, H); d = D2(im)
    d.ell((470, 1060, 930, 1170), (60, 55, 50)); d.ell((490, 1072, 910, 1158), (25, 25, 28))
    d.ell((880, 1095, 1060, 1150), (110, 105, 100))  # lid aside
    # warning sign
    d.rect((150, 760, 166, 1100), (120, 120, 120))
    d.poly([(158, 600), (270, 790), (46, 790)], YEL, outline=DARK, w=10)
    d.text((158, 735), "ГАЗ", 46, DARK)
    bg.alpha_composite(down(im)); return bg

def s1(img, t, bg):
    img.alpha_composite(bg)
    gas(img, 700, 1100, t, n=7)
    paste(img, scaled(GZ_UP, 640), 330 + 0 * t, 1230 + 4 * math.sin(t * 3))

def pipe_bg():
    bg = outdoor(); im = big(W, H); d = D2(im)
    d.rect((-20, 860, 1100, 960), (150, 155, 160)); d.rect((-20, 870, 1100, 890), (190, 195, 200))
    d.rect((520, 830, 580, 990), (120, 125, 130), 8)
    for x in (532, 568): d.ell((x - 9, 840, x + 9, 858), (80, 80, 85)); d.ell((x - 9, 962, x + 9, 980), (80, 80, 85))
    bg.alpha_composite(down(im)); return bg

def icon_card(label, kind):
    im = big(300, 300); d = D2(im)
    d.rect((10, 10, 290, 290), (255, 255, 255, 235), 36, outline=ORANGE, w=8)
    if kind == "well":
        d.ell((70, 90, 230, 140), (60, 60, 60)); d.rect((70, 115, 230, 190), (110, 110, 110)); d.ell((70, 165, 230, 215), (90, 90, 90))
    elif kind == "tank":
        d.rect((60, 80, 240, 200), (150, 160, 170), 50); d.rect((135, 60, 165, 85), (110, 110, 110))
    else:
        d.rect((40, 120, 260, 165), (150, 155, 160)); d.rect((130, 70, 170, 125), (150, 155, 160))
        d.poly([(150, 160), (175, 200), (125, 200)], ORANGE)
    d.text((150, 250), label, 34, DARK)
    return down(im)
CARDS = [icon_card("КОЛОДЕЦ", "well"), icon_card("ЁМКОСТЬ", "tank"), icon_card("ВРЕЗКА", "tie")]

def s2(img, t, bg):
    img.alpha_composite(bg)
    gas(img, 550, 860, t, n=6, spread=90, rise=300)
    for i, c in enumerate(CARDS):
        p = pop((t - 0.8 - i * 0.45) / 0.4)
        if p <= 0: continue
        cc = c.resize((max(1, int(c.width * p)), max(1, int(c.height * p))))
        x = 60 + i * 340 + 150
        img.alpha_composite(cc, (int(x - cc.width / 2), int(1150 - cc.height / 2)))

def permit_bg():
    bg = indoor(); im = big(W, H); d = D2(im)
    d.rect((470, 360, 1010, 1080), WHITE, 18, outline=(180, 175, 165), w=4)
    d.text((740, 440), "НАРЯД-ДОПУСК", 44, DARK)
    d.text((740, 495), "на газоопасные работы", 28, (110, 110, 110), bold=False)
    for i in range(7):
        y = 580 + i * 62
        d.line([(520, y), (960, y)], (200, 196, 188), 5)
        d.text((520, y - 22), ["Место:", "Состав работ:", "Бригада:", "Анализ воздуха:", "СИЗ:", "Ответственный:", "Подпись:"][i], 24, (90, 90, 90), anchor="lm", bold=False)
    d.rect((0, 1080, W, 1300), (150, 120, 90))
    bg.alpha_composite(down(im)); return bg

def stamp():
    im = big(260, 260); d = D2(im)
    d.ell((10, 10, 250, 250), None, outline=(40, 80, 200, 230), w=12)
    d.ell((40, 40, 220, 220), None, outline=(40, 80, 200, 200), w=5)
    d.text((130, 115), "ДОПУЩЕН", 34, (40, 80, 200, 230)); d.text((130, 160), "✓", 50, (40, 80, 200, 230))
    return down(im).rotate(-14, resample=Image.BICUBIC, expand=True)
STAMP = stamp()

def s3(img, t, bg):
    img.alpha_composite(bg)
    d = ImageDraw.Draw(img)
    sig = ease((t - 1.0) / 1.2)
    if sig > 0:
        pts = [(700 + i * 4, 958 + 14 * math.sin(i * 0.5)) for i in range(int(60 * sig))]
        if len(pts) > 1: d.line(pts, fill=(30, 40, 120), width=5)
    p = pop((t - 2.6) / 0.35)
    if p > 0:
        st = STAMP.resize((int(STAMP.width * (2.2 - 1.2 * min(1, p))), int(STAMP.height * (2.2 - 1.2 * min(1, p)))))
        img.alpha_composite(st, (int(880 - st.width / 2), int(820 - st.height / 2)))
    paste(img, scaled(GZ_PEN, 640), 250, 1250 + 3 * math.sin(t * 3))

def crew_bg():
    return outdoor()

def badge(txt, col):
    im = big(330, 140); d = D2(im)
    d.rect((5, 5, 325, 135), col, 40); d.text((165, 72), txt, 46, WHITE)
    return down(im)
B3 = badge("МИН. 3", ORANGE)

def s4(img, t, bg):
    img.alpha_composite(bg)
    paste(img, scaled(GZ, 560), 330, 1240 + 3 * math.sin(t * 3))
    paste(img, scaled(VK, 580), 620, 1240 + 3 * math.sin(t * 3 + 1))
    q = ease((t - 2.8) / 0.6)
    if q > 0:
        sp = scaled(GZ_H, 540); sp.putalpha(sp.getchannel("A").point(lambda v: int(v * q)))
        paste(img, sp, 880 + 200 * (1 - q), 1250)
        p3 = pop((t - 3.3) / 0.4)
        if p3 > 0: img.alpha_composite(B3.resize((int(330 * p3), int(140 * p3))), (int(W/2 - 165 * p3), int(470 - 70 * p3)))

def analyzer(t):
    im = big(560, 900); d = D2(im)
    d.rect((20, 20, 540, 880), (245, 200, 20), 70, outline=(60, 60, 60), w=8)
    d.rect((70, 120, 490, 520), (30, 40, 35), 24)
    d.text((280, 70), "ГАЗОАНАЛИЗАТОР", 30, DARK)
    v = 0 if t < 2.0 else 0
    d.text((100, 190), "CH₄", 40, (150, 230, 150), anchor="lm")
    d.text((460, 190), f"{v} %НКПР", 44, (150, 230, 150), anchor="rm")
    d.text((100, 300), "O₂", 40, (150, 230, 150), anchor="lm")
    d.text((460, 300), "20,9 %", 44, (150, 230, 150), anchor="rm")
    d.text((100, 410), "H₂S", 40, (150, 230, 150), anchor="lm")
    d.text((460, 410), "0 мг/м³", 44, (150, 230, 150), anchor="rm")
    on = (int(t * 2) % 2 == 0)
    d.ell((240, 600, 320, 680), GREEN if on else (40, 90, 40))
    d.rect((120, 740, 440, 800), (60, 60, 60), 30)
    d.text((280, 770), "НОРМА", 34, (150, 230, 150))
    return down(im)

def s5(img, t, bg):
    img.alpha_composite(bg)
    a = analyzer(t)
    y = 380 + 12 * math.sin(t * 2)
    img.alpha_composite(a, (W // 2 - a.width // 2, int(y)))
    # scan rings
    d = ImageDraw.Draw(img)
    for i in range(3):
        ph = (t * 0.8 + i / 3) % 1
        r = 60 + ph * 260
        d.ellipse((W // 2 - r, 300 - r * 0.25, W // 2 + r, 300 + r * 0.25), outline=(75, 185, 63, int(200 * (1 - ph))), width=6)

def s6(img, t, bg):
    img.alpha_composite(bg)
    paste(img, scaled(GZ_HM, 760), 470, 1260 + 3 * math.sin(t * 3))
    d = ImageDraw.Draw(img)
    # rope from belt to top-left
    d.line([(472, 1260 - 760 * 0.33), (300, 900), (160, 600), (120, 250)], fill=(230, 210, 150), width=12, joint="curve")
    labels = [("шланговый противогаз", 760, 470, 1.2), ("пояс с лямками", 760, 760, 3.0), ("сигнальная верёвка", 140, 380, 4.0)]
    for txt, x, y, t0 in labels:
        p = ease((t - t0) / 0.4)
        if p <= 0: continue
        f = F(40); w = d.textlength(txt, font=f)
        x0 = x - w / 2 - 24 if x > 500 else x - 40
        x0 = min(x0, W - w - 70)
        d.rounded_rectangle((x0, y - 38, x0 + w + 48, y + 38), 30, fill=(255, 255, 255, int(235 * p)), outline=ORANGE + (int(255 * p),), width=5)
        d.text((x0 + 24, y), txt, font=f, fill=DARK + (int(255 * p),), anchor="lm")

def tools_bg():
    return indoor()

def wrench():
    im = big(420, 420); d = D2(im)
    br = (200, 140, 70)
    d.line([(90, 330), (300, 120)], br, 50)
    d.ell((240, 50, 380, 190), br); d.poly([(330, 60), (370, 100), (300, 170), (260, 130)], (236, 228, 214))
    d.ell((50, 290, 130, 370), br)
    d.text((210, 395), "Cu-Be", 30, (120, 80, 40))
    return down(im)
WR = wrench()

def noflame():
    im = big(380, 380); d = D2(im)
    d.ell((10, 10, 370, 370), WHITE)
    d.poly([(215, 55), (120, 205), (185, 205), (150, 325), (265, 160), (200, 160), (240, 55)], YEL, outline=ORANGE, w=8)
    d.ell((10, 10, 370, 370), None, outline=RED, w=34)
    d.line([(70, 310), (310, 70)], RED, 34)
    return down(im)
NF = noflame()

def s7(img, t, bg):
    img.alpha_composite(bg)
    d = ImageDraw.Draw(img)
    p = pop((t - 0.4) / 0.4)
    if p > 0:
        w = WR.resize((int(WR.width * p), int(WR.height * p)))
        img.alpha_composite(w, (int(300 - w.width / 2), int(700 - w.height / 2)))
        if t > 1.2:
            d.ellipse((380, 820, 470, 910), fill=GREEN); d.line([(400, 865), (420, 888), (452, 842)], fill=WHITE, width=12)
    q = pop((t - 2.6) / 0.4)
    if q > 0:
        n = NF.resize((int(NF.width * q), int(NF.height * q)))
        img.alpha_composite(n, (int(780 - n.width / 2), int(700 - n.height / 2)))
    # sparks flicker under no-flame
    if 2.6 < t:
        for i in range(6):
            a = (t * 7 + i) % 1
            x = 780 + math.cos(i) * 230; y = 1000 + math.sin(i * 3) * 40
            d.line([(x, y), (x + 20 * math.cos(i), y - 30 * a)], fill=(255, 190, 40, int(255 * (1 - a))), width=6)

def shaft_bg():
    bg = outdoor(); im = big(W, H); d = D2(im)
    d.rect((0, 1005, W, 1300), (185, 145, 90))
    d.rect((520, 1000, 860, 1300), (70, 62, 55))
    d.rect((520, 1000, 545, 1300), (120, 110, 100)); d.rect((835, 1000, 860, 1300), (120, 110, 100))
    for y in range(1040, 1300, 60): d.rect((600, y, 780, y + 10), (140, 140, 140))
    bg.alpha_composite(down(im)); return bg

def shaft_front():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 1300, W, H), fill=(0, 0, 0, 0))
    return im

def s8(img, t, bg):
    img.alpha_composite(bg)
    d = ImageDraw.Draw(img)
    # worker inside the shaft, clipped at shaft walls
    sp = scaled(GZ_HM, 520)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    by = 1300 + 200 + 6 * math.sin(t * 2)
    paste(layer, sp, 690, by)
    mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).rectangle((545, 0, 835, 1300), fill=255)
    ImageDraw.Draw(mask).rectangle((0, 0, W, 1005), fill=255)
    img.paste(layer, (0, 0), Image.composite(layer.getchannel("A"), Image.new("L", (W, H), 0), mask))
    vk = scaled(VK_ROPE, 600)
    paste(img, vk, 320, 1010 + 3 * math.sin(t * 3))
    hx, hy = 320 - vk.width / 2 + 355 * vk.width / 400, 1010 - vk.height + 485 * vk.height / 800
    d.line([(hx, hy), (560, 960), (690, by - 520 * 0.33)], fill=(230, 210, 150), width=12, joint="curve")
    # radio wave
    for i in range(3):
        ph = (t * 1.2 + i / 3) % 1
        r = 30 + ph * 90
        d.arc((hx - 120 - r, hy - 320 - r, hx - 120 + r, hy - 320 + r), 200, 340, fill=(47, 95, 168, int(220 * (1 - ph))), width=6)

def endcard(img, t):
    p = ease(t / 0.5)
    ov = Image.new("RGBA", (W, H), (20, 32, 60, int(225 * p)))
    img.alpha_composite(ov)
    d = ImageDraw.Draw(img)
    a = int(255 * p)
    d.text((W // 2, 620), "6 ШАГОВ", font=F(110), fill=ORANGE + (a,), anchor="mm")
    items = ["наряд-допуск и инструктаж", "бригада от 3 человек", "анализ воздуха", "противогаз, пояс, верёвка", "инструмент без искр", "наблюдающий у люка"]
    for i, s in enumerate(items):
        q = ease((t - 0.4 - i * 0.18) / 0.3)
        d.text((110, 780 + i * 92), f"{i+1}. {s}", font=F(48), fill=(255, 255, 255, int(255 * q)), anchor="lm")
    q = ease((t - 1.8) / 0.4)
    d.text((W // 2, 1440), "Сохрани и перешли напарнику", font=F(54), fill=(255, 255, 255, int(255 * q)), anchor="mm")
    d.text((W // 2, 1640), "по Правилам эксплуатации МГ, приказ МЭ РК № 33", font=F(30, False), fill=(200, 205, 220, int(255 * q)), anchor="mm")
    d.text((W // 2, 1540), "@gazovik_engineer", font=F(58), fill=ORANGE + (int(255 * q),), anchor="mm")

# ---------- script ----------
SCENES = [
    (4.0, s1, manhole_bg, "Газоопасные работы: здесь не бывает «я быстро».", {"«я", "быстро»."}, 0),
    (5.5, s2, pipe_bg, "Это работа в загазованной среде или там, где возможен выход газа.", {"газа."}, 0),
    (5.0, s3, permit_bg, "Только по наряду-допуску. Инструктаж — прямо перед работой.", {"наряду-допуску."}, 1),
    (6.0, s4, crew_bg, "Бригада — не меньше трёх. В ёмкости: один работает, двое наблюдают.", {"трёх."}, 2),
    (5.5, s5, indoor, "Анализ воздуха: кислород не меньше 18\u00a0%, газ — ниже 20\u00a0%\u00a0НКПР.", {"Анализ", "воздуха:"}, 3),
    (6.5, s6, outdoor, "Шланговый или изолирующий противогаз. Фильтрующий — нельзя. Пояс с лямками и верёвка.", {"Фильтрующий", "нельзя."}, 4),
    (5.5, s7, tools_bg, "Инструмент — не дающий искр. Искрящий электроинструмент — нельзя.", {"искр.", "нельзя."}, 5),
    (9.0, s8, shaft_bg, "Наблюдающий у люка: в том же снаряжении, держит верёвку и следит за сигналами.", {"верёвку"}, 6),
]
END_AT = 4.8  # end card starts in last scene at this second

CAP_F = F(58)
def layout(words, d, maxw=980):
    lines, cur = [], []
    for w in words:
        test = " ".join(cur + [w])
        if cur and d.textlength(test, font=CAP_F) > maxw: lines.append(cur); cur = [w]
        else: cur.append(w)
    if cur: lines.append(cur)
    return lines

def caption(img, text, acc, t, dur):
    d = ImageDraw.Draw(img)
    words = text.split(" ")
    span = min(dur * 0.7, 0.32 * len(words) + 0.3)
    shown = int((t - 0.15) / span * len(words)) + 1 if t > 0.15 else 0
    lines = layout(words, d)
    y0 = 1420
    d.rounded_rectangle((30, y0 - 60, W - 30, y0 + (len(lines) - 1) * 84 + 60), 40, fill=(20, 30, 50, 170))
    i = 0
    for li, ln in enumerate(lines):
        total = d.textlength(" ".join(ln), font=CAP_F)
        x = W / 2 - total / 2; y = y0 + li * 84
        for w in ln:
            if i < shown:
                col = ORANGE if w in acc else WHITE
                d.text((x, y), w, font=CAP_F, fill=col, anchor="lm", stroke_width=3, stroke_fill=(10, 15, 30))
            x += d.textlength(w + " ", font=CAP_F); i += 1

def header(img, step):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 70, W - 40, 200), 36, fill=(20, 30, 50, 215))
    d.text((76, 135), "ГАЗООПАСНЫЕ РАБОТЫ", font=F(48), fill=WHITE, anchor="lm")
    for i in range(6):
        x = 840 + i * 34
        d.ellipse((x - 11, 124, x + 11, 146), fill=ORANGE if i < step else (90, 100, 120))
    d.text((W // 2, 1860), "ГАЗОВИК · @gazovik_engineer", font=F(34), fill=(255, 255, 255, 200), anchor="mm", stroke_width=2, stroke_fill=(20, 30, 50))

def frame(si, t):
    dur, fn, bgf, text, acc, step = SCENES[si]
    if not hasattr(frame, "bgs"): frame.bgs = {}
    if si not in frame.bgs: frame.bgs[si] = bgf()
    img = Image.new("RGBA", (W, H))
    fn(img, t, frame.bgs[si])
    header(img, step)
    if si == len(SCENES) - 1 and t >= END_AT:
        endcard(img, t - END_AT)
    else:
        caption(img, text, acc, t, dur)
    # fade through black at cuts
    fd = 0.2
    a = min(1, t / fd, (dur - t) / fd) if si > 0 else min(1, (dur - t) / fd)
    if si == len(SCENES) - 1: a = min(1, t / fd)
    if a < 1:
        img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - a)))))
    return img.convert("RGB")

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "still":
        for arg in sys.argv[2:]:
            si, t = arg.split(":"); si, t = int(si), float(t)
            frame(si, t).save(f"/home/claude/gazvid/still_{si}_{t}.jpg", quality=88)
    elif mode == "scene":
        si = int(sys.argv[2]); dur = SCENES[si][0]
        out = f"/home/claude/gazvid/scene{si}"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for n in range(int(round(dur * FPS))):
            p.stdin.write(frame(si, n / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(out + ".tmp.mp4", out + ".mp4")
        else: sys.exit(1)
