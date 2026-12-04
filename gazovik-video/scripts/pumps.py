import sys, os, math, subprocess, json
_a = sys.argv; sys.argv = ["x", "lib"]
from make2 import *
sys.argv = _a
from PIL import Image, ImageDraw

CAS, CASD, FL, FLD = (150, 156, 168), (95, 100, 112), (90, 170, 230), (40, 110, 190)
RY = 470  # diagram region top
RH = 800

def region():
    return Image.new("RGBA", (W * 2, RH * 2), (0, 0, 0, 0))

def put_region(img, r):
    img.alpha_composite(r.resize((W, RH), Image.LANCZOS), (0, RY))

def arrow(d, x0, y0, x1, y1, col=ORANGE, w=14):
    d.line([(x0, y0), (x1, y1)], col, w)
    a = math.atan2(y1 - y0, x1 - x0); L = 34
    d.poly([(x1 + math.cos(a) * 10, y1 + math.sin(a) * 10),
            (x1 - L * math.cos(a - 0.5), y1 - L * math.sin(a - 0.5)),
            (x1 - L * math.cos(a + 0.5), y1 - L * math.sin(a + 0.5))], col)

def lbl(d, x, y, s, sz=34, col=DARK):
    d.text((x, y), s, sz, col)

def dot(d, x, y, r=11, col=FLD):
    d.ell((x - r, y - r, x + r, y + r), col)

# ---------- diagrams (coords inside region, 1080 x 800) ----------
def centrifugal(t):
    r = region(); d = D2(r); cx, cy = 520, 430
    d.rect((cx + 140, 60, cx + 290, 300), CAS, 10)                     # outlet
    d.ell((cx - 290, cy - 290, cx + 290, cy + 290), CAS)
    d.ell((cx - 245, cy - 245, cx + 245, cy + 245), (200, 228, 245))
    d.rect((cx + 165, 70, cx + 265, 330), (200, 228, 245))
    ang = t * 2.2
    for i in range(6):
        a0 = ang + i * math.pi / 3
        pts = [(cx + rr * math.cos(a0 - (rr - 70) / 260), cy + rr * math.sin(a0 - (rr - 70) / 260)) for rr in range(70, 225, 12)]
        d.line(pts, CASD, 16)
    d.ell((cx - 75, cy - 75, cx + 75, cy + 75), FL)
    d.ell((cx - 22, cy - 22, cx + 22, cy + 22), CASD)
    for i in range(14):
        ph = (t * 0.6 + i / 14) % 1
        rr = 80 + ph * 160; a = ang * 0.6 + i * 2.4 + ph * 2.2
        dot(d, cx + rr * math.cos(a), cy + rr * math.sin(a))
    for i in range(4):
        ph = (t * 0.9 + i / 4) % 1
        dot(d, cx + 215, 300 - ph * 230)
    arrow(d, cx + 215, 120, cx + 215, 20)
    lbl(d, cx + 380, 60, "выход", 38, ORANGE)
    lbl(d, cx, cy + 340, "вход — в центр колеса", 36)
    return r

def axial(t):
    r = region(); d = D2(r); cy = 400
    d.rect((40, cy - 170, 1040, cy + 170), CAS, 20); d.rect((40, cy - 140, 1040, cy + 140), (200, 228, 245))
    for row in range(5):
        for i in range(9):
            x = 60 + ((t * 260 + i * 120 + row * 47) % 980)
            if 470 < x < 610: continue
            dot(d, x, cy - 110 + row * 55, 10)
    d.rect((470, cy - 40, 640, cy + 40), CASD, 30)
    for i in range(4):
        a = t * 5 + i * math.pi / 2
        h = 120 * math.cos(a)
        if abs(h) > 4:
            d.ell((520, cy - max(h, 0) - 4 if h > 0 else cy - 4, 580, cy + (-h if h < 0 else 4)), ORANGE)
    d.rect((640, cy - 14, 1060, cy + 14), CASD)
    arrow(d, 120, cy + 230, 960, cy + 230)
    lbl(d, 540, cy + 300, "поток — вдоль вала", 38)
    return r

def vortex(t):
    r = region(); d = D2(r); cx, cy = 540, 420
    d.rect((cx - 210, 40, cx - 80, 200), CAS, 8); d.rect((cx + 80, 40, cx + 210, 200), CAS, 8)
    d.ell((cx - 300, cy - 300, cx + 300, cy + 300), CAS)
    d.ell((cx - 265, cy - 265, cx + 265, cy + 265), (200, 228, 245))
    d.rect((cx - 180, 50, cx - 110, 160), (200, 228, 245)); d.rect((cx + 110, 50, cx + 180, 160), (200, 228, 245))
    d.rect((cx - 18, 110, cx + 18, cy - 200), CAS)  # partition
    d.ell((cx - 200, cy - 200, cx + 200, cy + 200), (175, 180, 190))
    ang = t * 2.5
    for i in range(24):
        a = ang + i * math.pi / 12
        d.line([(cx + 140 * math.cos(a), cy + 140 * math.sin(a)), (cx + 200 * math.cos(a), cy + 200 * math.sin(a))], CASD, 10)
    d.ell((cx - 40, cy - 40, cx + 40, cy + 40), CASD)
    for i in range(18):
        ph = (t * 0.35 + i / 18) % 1
        a = -math.pi / 2 - 0.35 - ph * (2 * math.pi - 0.7)
        rr = 232 + 14 * math.sin(ph * 40)
        dot(d, cx + rr * math.cos(a), cy + rr * math.sin(a), 9)
    arrow(d, cx - 145, 0 + 10, cx - 145, 120)
    arrow(d, cx + 145, 120, cx + 145, 10)
    lbl(d, cx - 300, 30, "вход", 36, ORANGE); lbl(d, cx + 300, 30, "выход", 36, ORANGE)
    lbl(d, cx, cy + 350, "жидкость закручивается вихрями", 36)
    return r

def jet(t):
    r = region(); d = D2(r); cy = 330
    d.poly([(40, cy - 120), (420, cy - 120), (520, cy - 60), (700, cy - 60), (1040, cy - 150), (1040, cy + 150), (700, cy + 60), (520, cy + 60), (420, cy + 120), (40, cy + 120)], CAS)
    d.poly([(40, cy - 95), (420, cy - 95), (520, cy - 38), (700, cy - 38), (1040, cy - 125), (1040, cy + 125), (700, cy + 38), (520, cy + 38), (420, cy + 95), (40, cy + 95)], (200, 228, 245))
    d.rect((300, cy + 95, 400, 690), CAS); d.rect((322, cy + 80, 378, 690), (200, 228, 245))
    d.poly([(40, cy - 40), (330, cy - 40), (420, cy - 12), (420, cy + 12), (330, cy + 40), (40, cy + 40)], CASD)
    for i in range(12):  # working jet (fast)
        ph = (t * 1.4 + i / 12) % 1
        x = 60 + ph * 960
        y = cy + (math.sin(i * 3) * 12 if x < 420 else math.sin(i * 3) * min(90, 12 + (x - 420) * 0.12))
        dot(d, x, y, 10, ORANGE)
    for i in range(10):  # suction
        ph = (t * 0.6 + i / 10) % 1
        if ph < 0.55:
            dot(d, 350 + math.sin(i) * 12, 680 - ph / 0.55 * 300, 10)
        else:
            q = (ph - 0.55) / 0.45
            dot(d, 400 + q * 620, cy + 60 * math.sin(i * 2) * (1 - q * 0.5), 10)
    lbl(d, 180, cy - 170, "рабочий поток", 34, ORANGE)
    lbl(d, 600, 640, "подсос ↑", 36, FLD)
    lbl(d, 860, cy + 230, "смесь →", 36)
    return r

def piston(t):
    r = region(); d = D2(r); cy = 380
    ph = t * 2.2; s = math.sin(ph)
    px = 470 + 150 * s
    d.rect((150, cy - 140, 720, cy + 140), CAS, 14)
    d.rect((175, cy - 115, 720, cy + 115), (230, 235, 240))
    d.rect((175, cy - 115, px - 30, cy + 115), (200, 228, 245))
    d.rect((px - 30, cy - 112, px + 30, cy + 112), CASD, 8)
    wx, wy, wr = 900, cy, 110
    pin = (wx + wr * 0.8 * math.cos(ph + math.pi), wy + wr * 0.8 * math.sin(ph + math.pi))
    d.line([(px, cy), (720, cy)], CASD, 22)
    d.ell((wx - wr, wy - wr, wx + wr, wy + wr), CAS); d.line([(720, cy), pin], CASD, 18); d.ell((pin[0] - 16, pin[1] - 16, pin[0] + 16, pin[1] + 16), ORANGE)
    suction = math.cos(ph) > 0  # piston moving right
    d.rect((60, cy - 230, 175, cy - 160), CAS); d.rect((60, cy + 160, 175, cy + 230), CAS)
    d.rect((150, cy - 230, 200, cy - 115), CAS); d.rect((150, cy + 115, 200, cy + 230), CAS)
    d.rect((160, cy + 120, 190, cy + 220), FL if suction else (200, 228, 245))
    d.rect((160, cy - 220, 190, cy - 120), (200, 228, 245) if suction else FL)
    lbl(d, 330, cy - 185, "нагнетание", 32, ORANGE if not suction else (150, 150, 150))
    lbl(d, 330, cy + 185, "всасывание", 32, FLD if suction else (150, 150, 150))
    lbl(d, 540, cy + 330, "клапаны открываются по очереди", 36)
    return r

def gear_pts(cx, cy, R, n, a0):
    pts = []
    for i in range(n * 4):
        a = a0 + i * 2 * math.pi / (n * 4)
        rr = R + 22 if (i % 4) in (1, 2) else R - 10
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts

def gear(t):
    r = region(); d = D2(r); cy = 400; c1, c2, R = 430, 650, 98
    d.rect((260, cy - 170, 820, cy + 170), CAS, 160)
    d.rect((300, cy - 135, 780, cy + 135), (200, 228, 245), 130)
    d.rect((480, cy + 120, 600, 760), CAS); d.rect((500, cy + 100, 580, 760), (200, 228, 245))
    d.rect((480, 0, 600, cy - 120), CAS); d.rect((500, 0, 580, cy - 100), (200, 228, 245))
    a = t * 2
    d.poly(gear_pts(c1, cy, R, 10, a), CASD); d.poly(gear_pts(c2, cy, R, 10, -a + math.pi / 20), (120, 125, 138))
    d.ell((c1 - 22, cy - 22, c1 + 22, cy + 22), ORANGE); d.ell((c2 - 22, cy - 22, c2 + 22, cy + 22), ORANGE)
    for i in range(8):
        ph = (t * 0.32 + i / 8) % 1
        aa = math.pi / 2 + ph * math.pi
        dot(d, c1 + (R + 20) * math.cos(aa), cy + (R + 20) * math.sin(aa) * 1.0, 9)
        aa2 = math.pi / 2 - ph * math.pi
        dot(d, c2 + (R + 20) * math.cos(aa2), cy + (R + 20) * math.sin(aa2), 9)
    arrow(d, 540, 760, 540, 640, FL); arrow(d, 540, 160, 540, 30)
    lbl(d, 700, 720, "вход", 36, FLD); lbl(d, 700, 60, "выход", 36, ORANGE)
    lbl(d, 240, 700, "масло — во впадинах", 32)
    return r

def screw(t):
    r = region(); d = D2(r); cy = 380
    d.rect((60, cy - 150, 1020, cy + 150), CAS, 20); d.rect((60, cy - 120, 1020, cy + 120), (200, 228, 245))
    d.rect((60, cy - 22, 1060, cy + 22), CASD)
    pitch = 150; off = (t * 120) % pitch
    for k in range(-1, 8):
        x = 80 + k * pitch + off
        if x < 40 or x > 1010: continue
        d.poly([(x, cy - 110), (x + 34, cy - 110), (x + 34 + 60, cy + 110), (x + 60, cy + 110)], (120, 125, 138))
        dot(d, x + 105, cy - 60, 12); dot(d, x + 120, cy + 10, 12); dot(d, x + 135, cy + 75, 12)
    arrow(d, 150, cy + 230, 930, cy + 230)
    lbl(d, 540, cy + 300, "порции жидкости едут вдоль винта", 36)
    return r

def diaphragm(t):
    r = region(); d = D2(r); cx, cy = 540, 360
    flex = math.sin(t * 2.4)
    d.rect((140, cy - 60, 940, cy + 30), CAS, 20)
    d.pie((cx - 260, cy - 230, cx + 260, cy + 230), 180, 360, CAS)
    d.pie((cx - 225, cy - 195, cx + 225, cy + 195), 180, 360, (200, 228, 245))
    d.rect((160, cy - 38, 920, cy + 8), (200, 228, 245))
    pts = [(cx - 225 + i * 15, cy + 10 - 70 * flex * math.sin(math.pi * i / 30)) for i in range(31)]
    d.line(pts, (60, 60, 70), 14)
    ymid = cy + 10 - 70 * flex
    d.rect((cx - 14, ymid, cx + 14, cy + 260), CASD)
    d.rect((cx - 140, cy + 260, cx + 140, cy + 340), (120, 125, 138), 16)
    lbl(d, cx, cy + 300, "привод", 32, WHITE)
    inn = flex < 0
    d.rect((150, cy - 32, 175, cy + 2), FL if inn else CAS); d.rect((905, cy - 32, 930, cy + 2), CAS if inn else FL)
    arrow(d, 20, cy - 15, 130, cy - 15, FL if inn else (190, 190, 190)); arrow(d, 950, cy - 15, 1060, cy - 15, ORANGE if not inn else (190, 190, 190))
    lbl(d, cx, cy - 290, "мембрана отделяет жидкость от привода", 34)
    return r

def put_name(img, t, name, fam, col):
    p = ease(t / 0.35)
    d = ImageDraw.Draw(img)
    a = int(255 * p)
    d.rounded_rectangle((40, 280, W - 40, 450), 40, fill=(255, 255, 255, int(235 * p)), outline=col + (a,), width=7)
    fs = 72
    while d.textlength(name, font=F(fs)) > W - 140: fs -= 4
    d.text((W / 2, 345), name, font=F(fs), fill=col + (a,), anchor="mm")
    d.text((W / 2, 415), fam, font=F(34, False), fill=DARK + (a,), anchor="mm")

def chip(img, t, s, t0=1.2):
    q = ease((t - t0) / 0.4)
    if q <= 0: return
    d = ImageDraw.Draw(img); f = F(40); w = d.textlength(s, font=f)
    x0 = W / 2 - w / 2 - 30; y = 1300
    d.rounded_rectangle((x0, y - 38, x0 + w + 60, y + 38), 38, fill=(20, 30, 50, int(220 * q)))
    d.text((W / 2, y), s, font=f, fill=ORANGE + (int(255 * q),), anchor="mm")

def pump_scene(fn, name, fam, col, where):
    def s(img, t, bg):
        img.alpha_composite(bg)
        put_region(img, fn(t))
        put_name(img, t, name, fam, col)
        chip(img, t, where)
    return s

def families(img, t, bg):
    img.alpha_composite(bg)
    card(img, t, "ДИНАМИЧЕСКИЕ", "разгоняют поток лопастями", 330, 1.0, BLUE, 84)
    card(img, t, "ОБЪЁМНЫЕ", "вытесняют жидкость порциями", 730, 3.2, ORANGE, 84)

def hook(img, t, bg):
    img.alpha_composite(bg)
    sm = [(centrifugal, 290, 560), (gear, 790, 560), (piston, 290, 990), (screw, 790, 990)]
    for i, (fn, x, y) in enumerate(sm):
        p = pop((t - 0.3 - i * 0.25) / 0.35)
        if p <= 0: continue
        tile = Image.new("RGBA", (460, 400), (255, 255, 255, 235))
        ImageDraw.Draw(tile).rounded_rectangle((0, 0, 459, 399), 36, outline=ORANGE, width=8)
        rr = fn(t).resize((460, int(460 * RH / W)), Image.BILINEAR)
        tile.alpha_composite(rr, (0, 400 // 2 - rr.height // 2))
        tile = tile.resize((max(1, int(460 * p)), max(1, int(400 * p))))
        img.alpha_composite(tile, (int(x - tile.width / 2), int(y - tile.height / 2)))
    d = ImageDraw.Draw(img)
    q = pop((t - 1.6) / 0.4)
    if q > 0:
        d.ellipse((W / 2 - 90 * q, 775 - 90 * q, W / 2 + 90 * q, 775 + 90 * q), fill=ORANGE)
        d.text((W / 2, 775), "?", font=F(int(120 * q) + 1), fill=WHITE, anchor="mm")

def rule(img, t, bg):
    img.alpha_composite(bg)
    card(img, t, "ЦЕНТРОБЕЖНЫЙ", "пуск — на закрытую напорную задвижку", 300, 0.5, GREEN, 84)
    card(img, t, "ОБЪЁМНЫЙ", "на закрытую задвижку — нельзя!", 640, 3.4, RED, 84)
    q = pop((t - 7.0) / 0.4)
    if q > 0:
        card(img, t, "ПРЕДОХР. КЛАПАН", "обязателен у объёмного насоса", 980, 7.0, ORANGE, 70)

def endc(img, t, bg):
    img.alpha_composite(bg)
    p = ease(t / 0.5)
    img.alpha_composite(Image.new("RGBA", (W, H), (20, 32, 60, int(230 * p))))
    d = ImageDraw.Draw(img)
    d.text((W / 2, 340), "ВИДЫ НАСОСОВ", font=F(80), fill=ORANGE + (int(255 * p),), anchor="mm")
    cols = [("ДИНАМИЧЕСКИЕ", BLUE, ["центробежный", "осевой", "вихревой", "струйный"]),
            ("ОБЪЁМНЫЕ", ORANGE, ["поршневой", "шестерённый", "винтовой", "мембранный"])]
    for c, (h, col, items) in enumerate(cols):
        x = 290 + c * 500
        q = ease((t - 0.3 - c * 0.4) / 0.4)
        d.text((x, 470), h, font=F(46), fill=col + (int(255 * q),), anchor="mm")
        for i, s in enumerate(items):
            q2 = ease((t - 0.5 - c * 0.4 - i * 0.12) / 0.3)
            d.text((x, 560 + i * 85), s, font=F(46), fill=(255, 255, 255, int(255 * q2)), anchor="mm")
    q = ease((t - 1.8) / 0.4)
    d.text((W / 2, 1000), "@gazovik_engineer", font=F(58), fill=ORANGE + (int(255 * q),), anchor="mm")

PS = [
 ("На компрессорной насосов десятки. Разберём главные виды за полторы минуты.", {"главные", "виды"}, 0, hook, indoor),
 ("Все насосы делятся на две семьи. Динамические разгоняют жидкость, объёмные — вытесняют её порциями.", {"Динамические", "объёмные"}, 0, families, indoor),
 ("Центробежный. Колесо отбрасывает жидкость к стенкам корпуса. Самый массовый: вода, масло, конденсат.", {"Центробежный."}, 1, pump_scene(centrifugal, "ЦЕНТРОБЕЖНЫЙ", "динамический · лопастной", BLUE, "вода · масло · конденсат"), indoor),
 ("Осевой. Поток идёт вдоль вала, как через винт. Огромный расход, но небольшой напор.", {"Осевой.", "расход,"}, 1, pump_scene(axial, "ОСЕВОЙ", "динамический · лопастной", BLUE, "большой расход · малый напор"), indoor),
 ("Вихревой. Малый расход, но высокий напор при скромных размерах.", {"Вихревой.", "высокий", "напор"}, 1, pump_scene(vortex, "ВИХРЕВОЙ", "динамический", BLUE, "малый расход · высокий напор"), indoor),
 ("Струйный, или эжектор. Ни одной движущейся детали — его гонит другой поток.", {"Струйный,", "эжектор."}, 1, pump_scene(jet, "СТРУЙНЫЙ (ЭЖЕКТОР)", "динамический · без движущихся частей", BLUE, "откачка · вакуум · дренаж"), indoor),
 ("Поршневой и плунжерный. Высокое давление и точная дозировка — например, подача метанола.", {"Поршневой", "плунжерный.", "метанола."}, 2, pump_scene(piston, "ПОРШНЕВОЙ / ПЛУНЖЕРНЫЙ", "объёмный", ORANGE, "высокое давление · дозирование"), indoor),
 ("Шестерённый. Две шестерни переносят масло во впадинах зубьев. Классика для систем смазки.", {"Шестерённый.", "смазки."}, 2, pump_scene(gear, "ШЕСТЕРЁННЫЙ", "объёмный", ORANGE, "масло · системы смазки"), indoor),
 ("Винтовой. Подаёт ровно, без пульсаций, и хорошо качает вязкие жидкости.", {"Винтовой.", "без", "пульсаций,"}, 2, pump_scene(screw, "ВИНТОВОЙ", "объёмный", ORANGE, "ровная подача · вязкие среды"), indoor),
 ("Мембранный. Жидкость не касается привода, поэтому он дозирует химию без утечек.", {"Мембранный.", "без", "утечек."}, 2, pump_scene(diaphragm, "МЕМБРАННЫЙ", "объёмный", ORANGE, "дозирование химии"), indoor),
 ("Главное правило. Центробежный пускают на закрытую напорную задвижку. Объёмный — никогда: давление растёт, пока что-то не лопнет. Поэтому у него стоит предохранительный клапан.", {"никогда:", "предохранительный", "клапан."}, 3, rule, indoor),
 ("Сохрани и проверь себя: какой насос стоит у вас на маслосистеме? Пиши в комментариях.", {"Сохрани", "маслосистеме?"}, 3, endc, indoor),
]
PSTAGES = ["ДВЕ СЕМЬИ", "ДИНАМИЧЕСКИЕ", "ОБЪЁМНЫЕ", "ГЛАВНОЕ ПРАВИЛО"]
PDURS = [dur_of(s[0]) for s in PS]
if os.path.exists("/home/claude/gazvid/pdurs.json"): PDURS = json.load(open("/home/claude/gazvid/pdurs.json"))

def pheader(img, si, stage):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 60, W - 40, 250), 36, fill=(20, 30, 50, 215))
    d.text((76, 120), "ВИДЫ НАСОСОВ", font=F(48), fill=WHITE, anchor="lm")
    d.text((76, 192), PSTAGES[stage], font=F(38), fill=ORANGE, anchor="lm")
    frac = (si + 1) / len(PS)
    d.rounded_rectangle((780, 110, 1000, 130), 10, fill=(70, 80, 100))
    d.rounded_rectangle((780, 110, 780 + 220 * frac, 130), 10, fill=ORANGE)
    d.text((W // 2, 1860), "ГАЗОВИК · @gazovik_engineer", font=F(34), fill=(255, 255, 255, 200), anchor="mm", stroke_width=2, stroke_fill=(20, 30, 50))

PBG = {}
def pframe(si, t):
    text, acc, stage, fn, bgf = PS[si]; dur = PDURS[si]
    if si not in PBG: PBG[si] = bgf()
    img = Image.new("RGBA", (W, H)); fn(img, t, PBG[si])
    pheader(img, si, stage); caption2(img, text, acc, t, dur)
    fd = 0.15; a = min(1, t / fd, (dur - t) / fd)
    if si == 0: a = min(1, (dur - t) / fd)
    if si == len(PS) - 1: a = min(1, t / fd)
    if a < 1: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - a)))))
    return img.convert("RGB")

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "info": print(len(PS), sum(PDURS), PDURS)
    elif m == "still":
        for a in sys.argv[2:]:
            si, t = a.split(":"); pframe(int(si), float(t)).save(f"pst_{int(si):02d}_{t}.jpg", quality=85)
    elif m == "scene":
        si = int(sys.argv[2]); out = f"pump_sc{si:02d}"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for n in range(int(round(PDURS[si] * FPS))):
            p.stdin.write(pframe(si, n / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(out + ".tmp.mp4", out + ".mp4")
        else: sys.exit(1)
