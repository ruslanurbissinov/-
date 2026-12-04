import sys, os, math, subprocess
_a = sys.argv; sys.argv = ["x", "lib"]
from grs import *
sys.argv = _a
from PIL import Image, ImageDraw

WATER, COND, SAND, H2S, GLY = (60, 140, 220), (230, 190, 70), (150, 110, 70), (180, 200, 40), (150, 90, 200)
def plain():
    return grad((242, 236, 224), (226, 214, 196))

def wellhead(d, x, y, t):
    d.rect((x - 22, y - 360, x + 22, y + 40), CASD)
    for k in range(4):
        yy = y - 320 + k * 85
        d.rect((x - 70, yy, x + 70, yy + 34), (120, 125, 138), 10)
        d.ell((x - 100, yy - 6, x - 60, yy + 40), RED); d.ell((x + 60, yy - 6, x + 100, yy + 40), RED)
    d.rect((x - 160, y + 40, x + 160, y + 70), (150, 120, 80), 8)

def s_hook(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    wellhead(d, 230, 560, t)
    pipe_h(d, 252, 1040, 250)
    mix = [WATER, COND, SAND, FLD, FLD, FLD]
    for i in range(12):
        x = 260 + ((t * 220 + i * 66) % 780); dot(d, x, 250 + 10 * math.sin(i * 2), 9, mix[i % 6])
    q = pop((t - 1.2) / 0.4)
    if q > 0:
        cx, cy = 590, 470; rr = 100 * q
        d.ell((cx - rr, cy - rr, cx + rr, cy + rr), WHITE, outline=RED, w=18)
        d.line([(cx - rr * 0.55, cy - rr * 0.55), (cx + rr * 0.55, cy + rr * 0.55)], RED, 20)
        d.line([(cx - rr * 0.55, cy + rr * 0.55), (cx + rr * 0.55, cy - rr * 0.55)], RED, 20)
    d.text((230, 680), "скважина", 34, DARK)
    put_region(img, r)
    put_name(img, t, "СРАЗУ В ТРУБУ — НЕЛЬЗЯ", "этап 2 · подготовка газа", RED)
    paste(img, scaled(GZ_UP, 470), 900, 1300 + 3 * math.sin(t * 3))

def s_mix(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    d.ell((240, 40, 840, 640), CAS); d.ell((275, 75, 805, 605), (215, 232, 245))
    items = [(FLD, 26), (WATER, 10), (COND, 8), (SAND, 6), (H2S, 4)]
    k = 0
    for col, n in items:
        for i in range(n):
            a = k * 2.399 + t * 0.4; rr = 40 + (k * 37 % 220)
            dot(d, 540 + rr * math.cos(a), 340 + rr * math.sin(a), 12 if col == FLD else 14, col); k += 1
    put_region(img, r)
    put_name(img, t, "ЧТО ИДЁТ ИЗ СКВАЖИНЫ", "пластовая смесь", BLUE)
    dd = ImageDraw.Draw(img)
    leg = [("газ", FLD), ("вода", WATER), ("конденсат", COND), ("песок", SAND), ("H₂S, CO₂", H2S)]
    for i, (n, col) in enumerate(leg):
        q = ease((t - 0.8 - i * 0.35) / 0.3)
        if q <= 0: continue
        x = 110 + (i % 3) * 320; y = 1170 + (i // 3) * 80
        dd.ellipse((x - 18, y - 18, x + 18, y + 18), fill=col + (int(255 * q),))
        dd.text((x + 34, y), n, font=F(40), fill=DARK + (int(255 * q),), anchor="lm")

def hexagon(d, cx, cy, r, col, w=6):
    pts = [(cx + r * math.cos(math.pi / 6 + k * math.pi / 3), cy + r * math.sin(math.pi / 6 + k * math.pi / 3)) for k in range(6)]
    d.poly(pts, (235, 245, 252), outline=col, w=w)

def s_hydrate(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    n = int(min(15, t / 0.25))
    k = 0
    for row in range(3):
        for c in range(5):
            if k >= n: break
            cx = 260 + c * 140 + (70 if row % 2 else 0); cy = 200 + row * 125
            hexagon(d, cx, cy, 72, (100, 160, 210)); dot(d, cx, cy, 16, FLD); k += 1
    q = pop((t - 3.6) / 0.4)
    if q > 0:
        d.text((540, 620), "газ заперт в «клетке» из воды", int(38 * q) + 1, DARK)
    put_region(img, r)
    put_name(img, t, "ГИДРАТЫ", "вода + газ + давление + холод", BLUE)

def s_plug(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    pipe_h(d, 40, 1040, 300, 140)
    g = ease((t - 0.5) / 2.5)
    if g < 1: flow_dots_h(d, 40, 1040, 300, t, speed=260 * (1 - g) + 1, n=9)
    w = 40 + 220 * g
    d.rect((540 - w / 2, 240, 540 + w / 2, 360), (240, 248, 255), 8, outline=(150, 190, 220), w=5)
    for i in range(int(6 * g)): hexagon(d, 540 - w / 2 + 30 + i * (w - 60) / 5 if g > 0.1 else 540, 300, 22, (140, 190, 225), 3)
    d.rect((760, 420, 800, 640), WHITE, 18, outline=DARK, w=5); d.ell((750, 600, 810, 660), RED); d.rect((772, 520, 788, 620), RED)
    d.text((900, 520), "+10 °C", 44, RED)
    put_region(img, r)
    put_name(img, t, "ГИДРАТНАЯ ПРОБКА", "может появиться и при плюсовой температуре", RED)

def s_methanol(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    pipe_h(d, 40, 1040, 520, 120)
    d.rect((200, 120, 360, 380), (200, 40, 90), 20); d.text((280, 250), "МЕТАНОЛ", 30, WHITE)
    pipe_v(d, 280, 380, 470, 26)
    for i in range(5):
        ph = (t * 1.3 + i / 5) % 1; dot(d, 280, 385 + ph * 80, 8, (220, 80, 140))
    melt = ease((t - 1.0) / 2.5)
    for i in range(4):
        x = 560 + i * 120; rr = 34 * (1 - melt)
        if rr > 2: hexagon(d, x, 520, rr, (140, 190, 225), 4)
    flow_dots_h(d, 40, 1040, 520, t, speed=80 + 200 * melt, n=9)
    put_region(img, r)
    put_name(img, t, "МЕТАНОЛ", "ингибитор гидратообразования", (200, 40, 90))

def s_sep(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    cx = 540
    d.rect((cx - 170, 60, cx + 170, 660), CAS, 80); d.rect((cx - 140, 90, cx + 140, 630), (215, 232, 245), 70)
    pipe_h(d, 40, cx - 170, 400); pipe_h(d, cx + 170, 1040, 150)
    d.rect((cx - 140, 560, cx + 140, 595), WATER, 0); d.rect((cx - 140, 520, cx + 140, 560), COND, 0); d.rect((cx - 140, 595, cx + 140, 630), SAND, 30)
    for i in range(14):
        ph = (t * 0.5 + i / 14) % 1; col = [FLD, WATER, COND, SAND][i % 4]
        if ph < 0.3: dot(d, 40 + ph / 0.3 * 400, 400, 8, col)
        elif col == FLD: dot(d, cx - 30 + 8 * math.sin(i), 400 - (ph - 0.3) / 0.7 * 250, 8, col)
        else: dot(d, cx - 60 + i * 9, 400 + (ph - 0.3) / 0.7 * 130, 9, col)
    flow_dots_h(d, cx + 170, 1040, 150, t, n=4)
    put_region(img, r)
    put_name(img, t, "СЕПАРАЦИЯ", "УКПГ · сепараторы", BLUE)
    chip(img, t, "вода · конденсат · песок → вниз", 1.0)

def s_absorb(img, t, bg, regen=False):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    cx = 360
    d.rect((cx - 110, 40, cx + 110, 700), CAS, 60); d.rect((cx - 85, 65, cx + 85, 675), (215, 232, 245), 50)
    for k in range(6): d.line([(cx - 85, 140 + k * 90), (cx + 85, 140 + k * 90)], (160, 165, 175), 5)
    for i in range(10):
        ph = (t * 0.4 + i / 10) % 1; dot(d, cx - 40 + (i % 3) * 30, 660 - ph * 600, 9, FLD if ph > 0.5 else WATER)
    for i in range(8):
        ph = (t * 0.5 + i / 8) % 1; dot(d, cx + 40 - (i % 2) * 20, 70 + ph * 600, 8, GLY)
    d.text((cx, 750), "абсорбер", 34, DARK)
    d.text((cx - 190, 640), "влажный ↑", 30, WATER); d.text((cx + 200, 60), "сухой ↑", 30, FLD)
    if regen:
        rx = 790
        d.rect((rx - 140, 300, rx + 140, 560), GLY, 30); d.rect((rx - 115, 325, rx + 115, 535), (230, 210, 245), 24)
        for k in range(4): flame(d, rx - 90 + k * 60, 640, 0.45, t + k)
        for i in range(5):
            ph = (t * 0.6 + i / 5) % 1
            d.ell((rx - 30 + 12 * math.sin(t * 3 + i) - 18, 280 - ph * 220 - 18, rx - 30 + 12 * math.sin(t * 3 + i) + 18, 280 - ph * 220 + 18), (200, 210, 220, int(200 * (1 - ph))))
        d.text((rx, 50), "пар воды ↑", 30, (110, 110, 110))
        d.line([(cx + 85, 600), (rx - 140, 500)], GLY, 10); d.line([(rx - 140, 360), (cx + 85, 120)], GLY, 10)
        d.text((rx, 700), "регенерация", 34, GLY)
    put_region(img, r)
    put_name(img, t, "ОСУШКА ГЛИКОЛЕМ", "регенерация: вода испаряется" if regen else "гликоль впитывает воду", GLY)

def s_nts(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    cx = 540
    d.rect((cx - 250, 80, cx + 250, 640), CAS, 60); d.rect((cx - 220, 110, cx + 220, 610), (220, 236, 250), 46)
    lvl = ease((t - 1.5) / 4.0)
    d.rect((cx - 220, 610 - 120 * lvl, cx + 220, 610), COND, 20)
    for i in range(10):
        ph = (t * 0.6 + i / 10) % 1
        dot(d, cx - 180 + i * 40, 140 + ph * (470 - 120 * lvl), 8, COND if i % 3 else WATER)
    for k, (x, y) in enumerate([(160, 160), (920, 220), (150, 480), (930, 520)]):
        a = t * 0.8 + k
        for j in range(3):
            aa = a + j * math.pi / 3
            d.line([(x - 40 * math.cos(aa), y - 40 * math.sin(aa)), (x + 40 * math.cos(aa), y + 40 * math.sin(aa))], (120, 180, 230), 7)
    if lvl > 0.5: d.text((cx, 560), "КОНДЕНСАТ", 40, DARK)
    put_region(img, r)
    put_name(img, t, "НИЗКОТЕМПЕРАТУРНАЯ СЕПАРАЦИЯ", "газ охлаждают — выпадают вода и конденсат", BLUE)

def s_h2s(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    for i in range(9):
        a = i * 0.7 + t * 0.6; x = 540 + 230 * math.cos(a) * (0.5 + 0.5 * math.sin(i)); y = 340 + 160 * math.sin(a * 1.3)
        d.ell((x - 70, y - 70, x + 70, y + 70), H2S + (150,))
    d.text((540, 340), "H₂S", 90, DARK)
    put_region(img, r)
    put_name(img, t, "СЕРОВОДОРОД", "ядовит · вызывает коррозию", (140, 150, 20))
    card(img, t, "АМИНОВАЯ ОЧИСТКА", "H₂S и CO₂ извлекают из газа", 1000, 2.2, (140, 150, 20), 72)

def s_sulfur(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    q = ease((t - 0.8) / 2.0)
    d.text((300, 200), "H₂S", 90, (140, 150, 20)); d.text((540, 200), "→", 90, DARK); d.text((780, 200), "S", 110, (200, 170, 0))
    d.poly([(140, 700), (540, 700 - 300 * q), (940, 700)], (235, 200, 30))
    put_region(img, r)
    put_name(img, t, "СЕРА", "товарный продукт", (200, 170, 0))

def s_ready(img, t, bg):
    img.alpha_composite(bg)
    for i, (n, col) in enumerate([("СУХОЙ ✓", BLUE), ("ЧИСТЫЙ ✓", GREEN), ("УЧТЁН ✓", ORANGE)]):
        card(img, t, n, ["точка росы в норме", "без воды, песка и H₂S", "замер расхода"][i], 300 + i * 320, 0.4 + i * 0.7, col, 90)

def s_end(img, t, bg):
    img.alpha_composite(bg)
    p = ease(t / 0.5)
    img.alpha_composite(Image.new("RGBA", (W, H), (20, 32, 60, int(230 * p))))
    d = ImageDraw.Draw(img)
    d.text((W / 2, 330), "ПУТЬ ГАЗА", font=F(84), fill=ORANGE + (int(255 * p),), anchor="mm")
    steps = [("1. Добыча", True), ("2. Подготовка — УКПГ", True), ("3. Магистраль и КС", False), ("4. ГРС", False), ("5. Сети и ГРП", False), ("6. Потребитель", False)]
    for i, (s, done) in enumerate(steps):
        q = ease((t - 0.3 - i * 0.15) / 0.3)
        d.text((150, 450 + i * 90), s + ("  ✓" if done else ""), font=F(50), fill=(ORANGE if done else WHITE) + (int(255 * q),), anchor="lm")
    q = ease((t - 1.6) / 0.4)
    d.rounded_rectangle((240, 1040, 840, 1150), 55, fill=RED + (int(255 * q),))
    d.text((W / 2, 1095), "ПОДПИШИСЬ", font=F(56), fill=(255, 255, 255, int(255 * q)), anchor="mm")
    d.text((W / 2, 1220), "@gazovik_engineer", font=F(50), fill=ORANGE + (int(255 * q),), anchor="mm")

US = [
 ("Газ из скважины нельзя сразу пускать в трубу. Почему? Разбираем второй этап пути газа — подготовку.", {"нельзя", "Почему?"}, 0, s_hook),
 ("Из пласта идёт смесь: газ, вода, газовый конденсат, песок, а иногда сероводород и углекислый газ.", {"смесь:"}, 0, s_mix),
 ("Главный враг — вода. Под давлением и на холоде она вместе с газом образует гидраты — кристаллы, похожие на снег.", {"вода.", "гидраты"}, 1, s_hydrate),
 ("Гидраты появляются даже при плюсовой температуре и могут наглухо закупорить трубу.", {"плюсовой", "закупорить"}, 1, s_plug),
 ("Поэтому в скважины и шлейфы подают метанол. Он не даёт гидратам образоваться.", {"метанол."}, 1, s_methanol),
 ("Дальше газ приходит на УКПГ — установку комплексной подготовки. Сначала сепараторы отделяют воду, песок и конденсат.", {"УКПГ", "сепараторы"}, 2, s_sep),
 ("Затем осушка. В абсорбере газ идёт снизу вверх, а навстречу стекает гликоль и впитывает воду.", {"осушка.", "гликоль"}, 2, s_absorb),
 ("Гликоль потом нагревают: вода испаряется, а сухой гликоль снова идёт в работу.", {"испаряется,"}, 2, lambda img, t, bg: s_absorb(img, t, bg, True)),
 ("Ещё способ — низкотемпературная сепарация. Газ охлаждают, и выпадают вода и тяжёлые углеводороды — газовый конденсат, ценное сырьё.", {"охлаждают,", "конденсат,"}, 2, s_nts),
 ("Если в газе есть сероводород, его удаляют: он ядовит и разъедает металл.", {"сероводород,", "ядовит"}, 3, s_h2s),
 ("Из сероводорода получают серу — это уже товарный продукт.", {"серу"}, 3, s_sulfur),
 ("На выходе газ сухой и чистый. Точку росы проверяют, расход учитывают — и только тогда газ уходит в магистраль.", {"сухой", "чистый.", "магистраль."}, 3, s_ready),
 ("Дальше — магистраль и компрессорные станции. Подпишись, чтобы пройти с газом весь путь.", {"Подпишись,"}, 3, s_end),
]
USTAGES = ["ЧТО В СКВАЖИНЕ", "ГИДРАТЫ", "УКПГ: СЕПАРАЦИЯ И ОСУШКА", "ОЧИСТКА И ВЫХОД"]
UDURS = [dur_of(s[0]) for s in US]
if os.environ.get("VDURS"):
    import json as _j; UDURS = _j.load(open(os.environ["VDURS"]))

def uheader(img, si, stage):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 60, W - 40, 250), 36, fill=(20, 30, 50, 215))
    d.text((76, 120), "ПУТЬ ГАЗА · ЭТАП 2", font=F(48), fill=WHITE, anchor="lm")
    d.text((76, 192), USTAGES[stage], font=F(38), fill=ORANGE, anchor="lm")
    frac = (si + 1) / len(US)
    d.rounded_rectangle((780, 110, 1000, 130), 10, fill=(70, 80, 100))
    d.rounded_rectangle((780, 110, 780 + 220 * frac, 130), 10, fill=ORANGE)
    d.text((W // 2, 1860), "ГАЗОВИК · @gazovik_engineer", font=F(34), fill=(255, 255, 255, 200), anchor="mm", stroke_width=2, stroke_fill=(20, 30, 50))

UBG = plain()
def uframe(si, t):
    text, acc, stage, fn = US[si]; dur = UDURS[si]
    img = Image.new("RGBA", (W, H)); fn(img, t, UBG)
    uheader(img, si, stage); caption2(img, text, acc, t, dur)
    fd = 0.15; a = min(1, t / fd, (dur - t) / fd)
    if si == 0: a = min(1, (dur - t) / fd)
    if si == len(US) - 1: a = min(1, t / fd)
    if a < 1: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - a)))))
    return img.convert("RGB")

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "info": print(len(US), round(sum(UDURS), 1))
    elif m == "still":
        for a in sys.argv[2:]:
            si, t = a.split(":"); uframe(int(si), float(t)).save(f"ust_{int(si):02d}_{t}.jpg", quality=85)
    elif m == "scene":
        si = int(sys.argv[2]); out = f"ukpg_sc{si:02d}"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for n in range(int(round(UDURS[si] * FPS))):
            p.stdin.write(uframe(si, n / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(out + ".tmp.mp4", out + ".mp4")
        else: sys.exit(1)
