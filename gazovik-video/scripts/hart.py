import sys, os, math, subprocess
os.environ.setdefault("FAST", "1")
_a = sys.argv; sys.argv = ["x", "lib"]
from kolodec import *
sys.argv = _a
from PIL import Image, ImageDraw

WIRE, TBLUE = (60, 60, 70), (40, 110, 200)

def loop(d, t, res=True, comm=False, hl_res=False, cur=None, short=False, ammeter=False):
    # PSU
    d.rect((60, 200, 300, 460), (70, 75, 90), 20); d.text((180, 290), "24 В", 56, WHITE); d.text((180, 380), "питание", 30, (200, 200, 210))
    # wires
    d.line([(300, 250), (420, 250)], WIRE, 10); d.line([(660, 250), (780, 250)], WIRE, 10)
    d.line([(300, 410), (780, 410)], WIRE, 10)
    if res:
        d.rect((420, 215, 660, 285), (230, 210, 130) if not hl_res else (250, 200, 60), 30, outline=ORANGE if hl_res else DARK, w=6)
        for k in range(4): d.rect((470 + k * 45, 215, 485 + k * 45, 285), [(180, 120, 40), (40, 40, 40), (200, 60, 50), (200, 170, 60)][k])
        d.text((540, 170), "250 Ω", 44, ORANGE if hl_res else DARK)
    else:
        d.line([(420, 250), (660, 250)], WIRE, 10)
    # transmitter
    d.ell((780, 160, 1040, 500), TBLUE); d.ell((820, 210, 1000, 450), (230, 235, 240))
    d.text((910, 300), "4–20", 40, DARK); d.text((910, 360), "мА", 34, DARK)
    d.rect((870, 500, 950, 640), (190, 195, 205), 10)
    # current dots
    sp = 160 if cur is None else 60 + 10 * cur
    path = [(780, 250), (300, 250), (300, 410), (780, 410)]
    for i in range(10):
        ph = (t * sp / 1000 + i / 10) % 1
        (x, y), _ = along([(780, 250), (300, 250)], ph) if i % 2 == 0 else along([(300, 410), (780, 410)], ph)
        dot(d, x, y, 9, ORANGE)
    if comm:
        d.rect((420, 540, 660, 760), (245, 200, 20), 26, outline=DARK, w=6)
        d.rect((450, 570, 630, 650), (30, 40, 35), 10); d.text((540, 610), "HART", 36, (150, 230, 150))
        d.line([(470, 540), (440, 300)], RED, 6); d.line([(610, 540), (640, 300)], DARK, 6)
    if short:
        d.line([(300, 260), (300, 400)], RED, 10)
    if ammeter:
        d.ell((560, 470, 720, 630), WHITE, outline=DARK, w=6); d.text((640, 550), "мА", 40, DARK)

def scope(img, t, amp=1.0, level=0.5, label=""):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 90, 1060, 990, 1290
    d.rounded_rectangle((x0, y0, x1, y1), 24, fill=(20, 30, 28), outline=(80, 90, 100), width=6)
    for k in range(1, 4): d.line([(x0, y0 + k * (y1 - y0) / 4), (x1, y0 + k * (y1 - y0) / 4)], fill=(40, 60, 55), width=2)
    base = y1 - 30 - level * (y1 - y0 - 60)
    pts = []
    for i in range(400):
        x = x0 + 10 + i * (x1 - x0 - 20) / 400
        ph = i / 400 * 2 * math.pi * (3 if (int((i + t * 80) / 100) % 2) else 5.5) + t * 6
        pts.append((x, base - amp * 34 * math.sin(ph)))
    d.line(pts, fill=(120, 240, 140), width=5)
    if label: d.text((x0 + 30, y0 + 30), label, font=F(32), fill=(150, 230, 150), anchor="lm")

def h_hook(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    loop(d, t, hl_res=True)
    put_region(img, r)
    put_name(img, t, "ЗАЧЕМ ЗДЕСЬ РЕЗИСТОР?", "петля 4–20 мА / HART", ORANGE)
    scope(img, t, amp=1, label="HART")

def h_analog(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    cur = 12 + 8 * math.sin(t * 1.2)
    loop(d, t, res=False, cur=cur)
    put_region(img, r)
    d2 = ImageDraw.Draw(img)
    d2.rounded_rectangle((300, 1080, 780, 1260), 30, fill=(20, 30, 28))
    d2.text((540, 1170), f"{cur:4.1f} мА", font=F(80), fill=(150, 230, 150), anchor="mm")
    put_name(img, t, "АНАЛОГОВЫЙ СИГНАЛ", "работает и без резистора", BLUE)

def h_fsk(img, t, bg):
    img.alpha_composite(bg)
    scope(img, t, amp=1.2, label="")
    card(img, t, "± 0,5 мА", "HART поверх тока 4–20 мА", 330, 0.3, BLUE, 110)
    card(img, t, "1200 Гц · 2200 Гц", "«1» и «0» цифрового сигнала", 690, 2.0, ORANGE, 80)

def h_short(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    loop(d, t, res=False, comm=True, short=True)
    put_region(img, r)
    put_name(img, t, "БЕЗ РЕЗИСТОРА", "питание «закорачивает» HART", RED)
    scope(img, t, amp=0.05, label="тишина")

def h_res(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    loop(d, t, res=True, comm=True, hl_res=True)
    put_region(img, r)
    put_name(img, t, "С РЕЗИСТОРОМ", "ток → напряжение → коммуникатор «слышит»", GREEN)
    scope(img, t, amp=1.2, label="связь есть")

def h_250(img, t, bg):
    img.alpha_composite(bg)
    card(img, t, "≥ 230 Ω", "минимум для HART — на практике ставят 250", 330, 0.3, ORANGE, 110)
    card(img, t, "4–20 мА × 250 Ω", "= 1–5 В — стандартный вход", 720, 2.4, BLUE, 80)

def h_dcs(img, t, bg):
    img.alpha_composite(bg); d = ImageDraw.Draw(img)
    d.rounded_rectangle((140, 480, 940, 1200), 30, fill=(60, 65, 80), outline=(40, 40, 50), width=8)
    d.text((540, 550), "КАРТА ВВОДА AI", font=F(48), fill=WHITE, anchor="mm")
    for k in range(6):
        y = 640 + k * 85
        d.rounded_rectangle((200, y, 880, y + 60), 14, fill=(80, 86, 100))
        d.text((240, y + 30), f"канал {k + 1}", font=F(32), fill=(220, 220, 230), anchor="lm")
        d.rounded_rectangle((650, y + 10, 850, y + 50), 12, fill=(230, 210, 130)); d.text((750, y + 30), "250 Ω", font=F(28), fill=DARK, anchor="mm")
    put_name(img, t, "УЖЕ ЕСТЬ В КОНТРОЛЛЕРЕ?", "тогда второй резистор не нужен", BLUE)

def h_load(img, t, bg):
    img.alpha_composite(bg)
    card(img, t, "НЕ ПЕРЕБОРЩИ", "на резисторе падает напряжение", 330, 0.3, RED, 100)
    card(img, t, "ПО ПАСПОРТУ", "проверь допустимую нагрузку петли", 720, 2.2, BLUE, 100)

def h_test(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    d.ell((240, 40, 840, 640), TBLUE); d.ell((300, 100, 780, 580), (30, 32, 38))
    labels = [("PWR +", 180), ("PWR −", 280), ("TEST +", 400), ("TEST −", 500)]
    for s, y in labels:
        d.ell((360, y - 30, 420, y + 30), (200, 200, 205)); d.text((560, y), s, 36, WHITE if "TEST" not in s else YEL)
    d.line([(390, 400), (760, 690)], RED, 7); d.line([(390, 500), (760, 750)], DARK, 7)
    d.ell((700, 600, 960, 840), WHITE, outline=DARK, w=6)
    v = 12.0 + 0.3 * math.sin(t)
    d.text((830, 720), f"{v:4.1f} мА", 40, DARK)
    put_region(img, r)
    put_name(img, t, "TEST-КЛЕММЫ", "ток без разрыва петли", ORANGE)

def h_ex(img, t, bg):
    img.alpha_composite(bg)
    card(img, t, "Ex-ЗОНА", "крышку открывать только по допуску", 330, 0.3, RED, 120)
    card(img, t, "КОММУНИКАТОР", "во взрывозащищённом исполнении", 720, 2.2, BLUE, 100)

def h_end(img, t, bg):
    img.alpha_composite(bg)
    p = ease(t / 0.4); d = ImageDraw.Draw(img)
    d.rounded_rectangle((60, 340, 1020, 760), 40, fill=YEL + (int(255 * p),))
    for i, s in enumerate(["Ставили резистор", "на пусконаладке?"]):
        d.text((W / 2, 470 + i * 120), s, font=F(72), fill=DARK + (int(255 * p),), anchor="mm")
    q = ease((t - 0.8) / 0.4)
    d.text((W / 2, 860), "Пишите в комментариях", font=F(48), fill=DARK + (int(255 * q),), anchor="mm")
    d.text((W / 2, 950), "@gazovik_engineer", font=F(52), fill=ORANGE + (int(255 * q),), anchor="mm")
    paste(img, scaled(GZ_UP, 320), 540, 1320)

HS = [
 ("Зачем в токовой петле этот резистор на 250 Ом? Без него датчик работает, а HART — нет. Разбираемся.", {"250", "Ом?", "HART"}, 0, h_hook),
 ("Датчик передаёт измерение током от 4 до 20 миллиампер. Для аналогового сигнала резистор не обязателен.", {"4", "20", "не", "обязателен."}, 0, h_analog),
 ("HART — это цифровой сигнал поверх тока: маленькие колебания плюс-минус полмиллиампера, частоты 1200 и 2200 герц.", {"цифровой", "сигнал"}, 1, h_fsk),
 ("Но блок питания почти не имеет сопротивления и «закорачивает» эти колебания. Коммуникатор их просто не видит.", {"«закорачивает»"}, 1, h_short),
 ("Резистор превращает колебания тока в напряжение — и коммуникатор начинает «слышать» датчик.", {"напряжение", "«слышать»"}, 1, h_res),
 ("Почему 250? Для HART в петле нужно не меньше 230 Ом, на практике ставят 250. А 4–20 мА на 250 Омах дают ровно 1–5 вольт.", {"230", "250.", "1–5"}, 2, h_250),
 ("Если в карте ввода контроллера уже стоит 250 Ом — второй резистор не нужен.", {"второй", "не", "нужен."}, 2, h_dcs),
 ("Но и перебарщивать нельзя: на резисторе падает напряжение. Допустимую нагрузку петли смотрите в паспорте датчика.", {"нагрузку", "паспорте"}, 2, h_load),
 ("А TEST-клеммы — чтобы измерить выходной ток, не разрывая петлю. Подключили миллиамперметр — видите ток датчика.", {"TEST-клеммы", "не", "разрывая"}, 3, h_test),
 ("И помните: во взрывоопасной зоне крышку датчика открывают только по допуску, а коммуникатор — во взрывозащищённом исполнении.", {"допуску,", "взрывозащищённом"}, 3, h_ex),
 ("А вы ставили резистор при пусконаладке? Пишите в комментариях.", {"пусконаладке?"}, 3, h_end),
]
HSTG = ["ТОКОВАЯ ПЕТЛЯ", "КАК РАБОТАЕТ HART", "ПОЧЕМУ 250 ОМ", "TEST-КЛЕММЫ И БЕЗОПАСНОСТЬ"]
HDUR = [dur_of(s[0]) for s in HS]
if os.environ.get("VTIMING"):
    import json as _j; HDUR = _j.load(open(os.environ["VTIMING"]))["durs"]

def hhead(img, si, stage):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 60, W - 40, 250), 36, fill=(20, 30, 50, 215))
    d.text((76, 120), "ГАЗОВИК · КИПиА", font=F(48), fill=WHITE, anchor="lm")
    d.text((76, 192), HSTG[stage], font=F(36), fill=ORANGE, anchor="lm")
    frac = (si + 1) / len(HS)
    d.rounded_rectangle((780, 110, 1000, 130), 10, fill=(70, 80, 100))
    d.rounded_rectangle((780, 110, 780 + 220 * frac, 130), 10, fill=ORANGE)
    d.text((W // 2, 1860), "ГАЗОВИК · @gazovik_engineer", font=F(34), fill=(255, 255, 255, 200), anchor="mm", stroke_width=2, stroke_fill=(20, 30, 50))

def hfr(si, t):
    text, acc, stage, fn = HS[si]; dur = HDUR[si]
    img = Image.new("RGBA", (W, H)); fn(img, t, UBG)
    hhead(img, si, stage); caption2(img, text, acc, t, dur)
    fd = 0.15; a = min(1, t / fd, (dur - t) / fd)
    if si == 0: a = min(1, (dur - t) / fd)
    if si == len(HS) - 1: a = min(1, t / fd)
    if a < 1: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - a)))))
    return img.convert("RGB")

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "info": print(len(HS), round(sum(HDUR), 1))
    elif m == "still":
        for a in sys.argv[2:]:
            si, t = a.split(":"); hfr(int(si), float(t)).save(f"hs_{int(si):02d}_{t}.jpg", quality=85)
    elif m == "scene":
        si = int(sys.argv[2]); out = f"hart_sc{si:02d}"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for n in range(int(round(HDUR[si] * FPS))):
            p.stdin.write(hfr(si, n / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(out + ".tmp.mp4", out + ".mp4")
        else: sys.exit(1)
