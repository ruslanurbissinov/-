import sys, os, math, subprocess
os.environ.setdefault("FAST", "1")
_a = sys.argv; sys.argv = ["x", "lib"]
from gasstove import *
sys.argv = _a
from PIL import Image, ImageDraw

def along(path, ph):
    L = [math.dist(path[i], path[i + 1]) for i in range(len(path) - 1)]
    s = ph * sum(L)
    for i, l in enumerate(L):
        if s <= l:
            a = s / l if l else 0
            return (path[i][0] + (path[i + 1][0] - path[i][0]) * a, path[i][1] + (path[i + 1][1] - path[i][1]) * a), i
        s -= l
    return path[-1], len(L) - 1

COL = recolor(person(), [BLUE], (40, 120, 110))   # коллега — бирюзовая спецовка

def unit(d, t, armed=True, alarm=False):
    # horizontal vessel with PPK on top, inlet/outlet valves, vent (свеча)
    d.rect((60, 470, 1020, 520), CAS, 16)
    d.rect((330, 380, 750, 610), (170, 176, 188), 100, outline=(110, 115, 128), w=6)
    d.text((540, 500), "БПТГ", 46, DARK)
    valve(d, 180, 495, armed, 1.1); valve(d, 900, 495, armed, 1.1)
    # PPK
    d.rect((520, 300, 560, 380), CASD); d.rect((490, 210, 590, 300), ORANGE, 14)
    for k in range(4): d.line([(505, 225 + k * 18), (575, 233 + k * 18)], DARK, 5)
    d.text((660, 255), "ППК", 40, ORANGE)
    # vent line
    d.rect((690, 120, 720, 390), CAS); d.rect((680, 40, 730, 120), CAS)
    valve(d, 705, 200, not armed, 0.8, vert=True)
    d.text((820, 60), "свеча", 34, DARK)
    if alarm:
        for i in range(5):
            ph = (t * 0.7 + i / 5) % 1
            d.ell((540 - 30 + 40 * math.sin(i * 2 + t), 250 - ph * 180 - 30, 540 + 30 + 40 * math.sin(i * 2 + t), 250 - ph * 180 + 30), (160, 205, 120, int(170 * (1 - ph))))

def k_hook(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    unit(d, t, alarm=t > 1.5)
    if t > 1.5: detector(d, 220, 160, "CH₄", t, alarm=True, s=1.1)
    put_region(img, r)
    put_name(img, t, "НЕВИДИМАЯ ОПАСНОСТЬ", "краны закрыты — а газ есть", RED)

def k_cell(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    d.rect((140, 60, 940, 420), (150, 156, 168), 20); d.poly([(120, 60), (540, -40), (960, 60)], (120, 125, 138))
    d.text((540, 240), "КЦ №1", 80, WHITE)
    put_region(img, r)
    paste(img, scaled(GZ, 470), 330, 1300 + 3 * math.sin(t * 3))
    paste(img, scaled(COL, 470), 560, 1300 + 3 * math.sin(t * 3 + 1))
    paste(img, scaled(ESK, 490), 800, 1300 + 3 * math.sin(t * 3 + 2))
    put_name(img, t, "ПОДГОТОВКА К РАБОТЕ", "освидетельствование пружин ППК", BLUE)

def k_prep(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    unit(d, t)
    put_region(img, r)
    bullets(img, t, ["вход и выход закрыты", "свечной кран открыт", "меры безопасности"], 1050, 0.5, 0.6, sz=40, gap=86)
    put_name(img, t, "ВСЁ ПРЕДУСМОТРЕНО?", "казалось — да", ORANGE)

def k_alarm(img, t, bg):
    img.alpha_composite(night_bg()); d = ImageDraw.Draw(img)
    on = int(t * 3) % 2
    d.rounded_rectangle((120, 480, 960, 1000), 30, fill=(25, 30, 40), outline=(90, 95, 110), width=10)
    d.rounded_rectangle((170, 540, 910, 760), 20, fill=(200, 20, 20) if on else (90, 15, 15))
    d.text((540, 610), "ГАЗОВАЯ ТРЕВОГА", font=F(64), fill=WHITE, anchor="mm")
    d.text((540, 700), "обнаружен метан CH₄", font=F(44), fill=WHITE, anchor="mm")
    for k in range(4):
        d.ellipse((220 + k * 180, 820, 300 + k * 180, 900), fill=RED if (on and k < 2) else (60, 60, 70))
    if on: img.alpha_composite(Image.new("RGBA", (W, H), (200, 0, 0, 35)))
    paste(img, scaled(COL, 380), 880, 1320)
    put_name(img, t, "СРАБОТАЛИ ДАТЧИКИ", "во время демонтажа ППК", RED)

def k_stop(img, t, bg):
    img.alpha_composite(bg)
    paste(img, scaled(GZ_UP, 600), 280, 1300 + 3 * math.sin(t * 5))
    card(img, t, "СТОП РАБОТАМ", "действуем по ПЛА и инструкциям", 560, 0.4, RED, 90, 600) if False else None
    d = ImageDraw.Draw(img)
    p = pop((t - 0.4) / 0.35)
    if p > 0:
        r = 190 * p; cx, cy = 760, 760
        pts = [(cx + r * math.cos(math.pi / 8 + k * math.pi / 4), cy + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
        d.polygon(pts, fill=RED); d.text((cx, cy), "СТОП", font=F(int(80 * p) + 1), fill=WHITE, anchor="mm")
    chip(img, t, "действуем по плану ликвидации аварий", 1.2)
    put_name(img, t, "РАБОТЫ ПРЕКРАЩЕНЫ", "люди выведены из опасной зоны", RED)

CX = [200, 540, 880]
def scheme3(d, t, flow=False, hl=False):
    for i, x in enumerate(CX):
        col = (200, 60, 50) if (hl and i == 0) else (150, 156, 168)
        d.rect((x - 130, 40, x + 130, 200), col, 18)
        d.text((x, 120), f"КЦ №{i + 1}", 46, WHITE)
        d.rect((x - 14, 200, x + 14, 560), CAS)
    d.rect((60, 545, 1020, 600), (110, 115, 128), 20)
    d.text((540, 650), "ОБЩИЙ КОЛЛЕКТОР", 42, DARK)
    if flow:
        for i in range(14):
            ph = (t * 0.35 + i / 14) % 1
            path = [(540, 200), (540, 572), (200, 572), (200, 260)]
            (x, y), _ = along(path, ph)
            dot(d, x, y, 12, RED)
        d.text((790, 330), "высокое давление", 30, RED)
        arrow(d, 470, 620, 270, 620, RED, 10)
    if hl:
        d.rect((60, 230, 340, 330), (255, 240, 240), 14, outline=RED, w=6)
        d.text((200, 280), "ППК — работы", 32, RED)

def k_scheme(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    scheme3(d, t)
    put_region(img, r)
    put_name(img, t, "ПОИСК ПРИЧИНЫ", "свечные линии трёх цехов связаны", BLUE)

def k_flow(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    scheme3(d, t, flow=True, hl=True)
    put_region(img, r)
    put_name(img, t, "ОТКУДА ПРИШЁЛ ГАЗ", "из КЦ №2 — по общему коллектору", RED)

def k_miss(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    scheme3(d, t, hl=True)
    q = 6 + 3 * math.sin(t * 4)
    d.rect((40, 20, 360, 240), None, 20, outline=GREEN, w=6)
    d.text((200, 270 + 0), "", 10, GREEN)
    d.ell((400, 470, 680, 680), None, outline=RED, w=int(q))
    d.text((540, 740), "не учли связь с соседними цехами", 34, RED)
    put_region(img, r)
    put_name(img, t, "ГДЕ ОШИБКА", "изолировали только своё оборудование", ORANGE)

def k_lesson(img, t, bg):
    img.alpha_composite(bg)
    bullets(img, t, ["вся технологическая схема", "все связи с соседями", "все источники газа", "общие коллекторы", "свечные линии", "межцеховые коммуникации"], 540, 0.4, 0.45, sz=42, gap=100)
    put_name(img, t, "ГЛАВНЫЙ УРОК", "перед работами", GREEN)

def k_gasstop(img, t, bg):
    img.alpha_composite(bg)
    card(img, t, "ГАЗОАНАЛИЗАТОР СРАБОТАЛ", "работы сразу прекратить", 330, 0.3, RED, 70)
    card(img, t, "ПО ИНСТРУКЦИИ", "действовать по ПЛА — без импровизации", 720, 1.8, BLUE, 90)

def k_rule(img, t, bg):
    img.alpha_composite(bg)
    paste(img, scaled(GZ_UP, 560), 830, 1300 + 3 * math.sin(t * 3))
    d = ImageDraw.Draw(img); q = ease((t - 0.3) / 0.4)
    d.rounded_rectangle((60, 480, 700, 1000), 40, fill=(255, 255, 255, int(240 * q)), outline=ORANGE + (int(255 * q),), width=8)
    for i, s in enumerate(["Безопасность", "начинается", "не с наряда-допуска,", "а с понимания", "всей схемы"]):
        d.text((380, 560 + i * 95), s, font=F(48), fill=(ORANGE if i == 4 else DARK) + (int(255 * q),), anchor="mm")
    put_name(img, t, "ПРАВИЛО ГАЗОВИКА", "проверяй связи, а не только оборудование", ORANGE)

def k_end(img, t, bg):
    img.alpha_composite(bg)
    p = ease(t / 0.4); d = ImageDraw.Draw(img)
    d.rounded_rectangle((60, 340, 1020, 800), 40, fill=YEL + (int(255 * p),))
    for i, s in enumerate(["ЗНАЙ СХЕМУ —", "ПРЕДУПРЕЖДАЙ", "ОПАСНОСТЬ!"]):
        d.text((W / 2, 440 + i * 120), s, font=F(78), fill=DARK + (int(255 * p),), anchor="mm")
    q = ease((t - 0.8) / 0.4)
    d.text((W / 2, 900), "Сохрани и перешли коллегам", font=F(48), fill=DARK + (int(255 * q),), anchor="mm")
    d.text((W / 2, 990), "@gazovik_engineer", font=F(52), fill=ORANGE + (int(255 * q),), anchor="mm")
    paste(img, scaled(GZ, 300), 540, 1320)

KS = [
 ("Все краны закрыты, свеча открыта. А датчики всё равно показали газ. Откуда?", {"Откуда?"}, 0, k_hook),
 ("Компрессорный цех номер один. Бригада готовит к освидетельствованию пружины предохранительных клапанов на блоке подготовки топливного газа.", {"освидетельствованию", "пружины"}, 0, k_cell),
 ("Закрыли входную и выходную арматуру, открыли свечной кран, выполнили меры безопасности. Казалось, предусмотрено всё.", {"Казалось,"}, 0, k_prep),
 ("Во время демонтажа ППК срабатывают датчики загазованности. На панели — метан!", {"метан!", "датчики"}, 1, k_alarm),
 ("— Немедленно прекращаем работу! Действуем по плану ликвидации аварий.", {"прекращаем", "работу!"}, 1, k_stop),
 ("Причина нашлась на схеме. Свечные линии и линии топливного газа трёх цехов сходятся в общий коллектор.", {"общий", "коллектор."}, 2, k_scheme),
 ("В это время в цехе номер два шли свои работы. Газ высокого давления по общему коллектору пошёл в цех номер один — туда, где снимали клапан.", {"высокого", "давления", "коллектору"}, 2, k_flow),
 ("Мы закрыли арматуру на своём оборудовании, но не учли связь с соседними цехами.", {"не", "учли"}, 2, k_miss),
 ("Урок: перед работами изучите всю технологическую схему. Особое внимание — общим коллекторам, свечным линиям и межцеховым коммуникациям.", {"всю", "схему."}, 3, k_lesson),
 ("Сработал газоанализатор — работы сразу прекратить и действовать по инструкции.", {"прекратить"}, 3, k_gasstop),
 ("Безопасность начинается не с наряда-допуска, а с понимания всей схемы. Проверяй не только оборудование — проверяй его связи!", {"связи!", "схемы."}, 3, k_rule),
 ("Газовик: знай схему — предупреждай опасность! Сохрани и перешли коллегам.", {"знай", "схему", "опасность!"}, 3, k_end),
]
KSTG = ["ПОДГОТОВКА", "ТРЕВОГА", "ПОИСК ПРИЧИНЫ", "УРОК"]
KDUR = [dur_of(s[0]) for s in KS]
if os.environ.get("VTIMING"):
    import json as _j; KDUR = _j.load(open(os.environ["VTIMING"]))["durs"]

def khead(img, si, stage):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 60, W - 40, 250), 36, fill=(20, 30, 50, 215))
    d.text((76, 120), "НЕВИДИМАЯ ОПАСНОСТЬ", font=F(46), fill=WHITE, anchor="lm")
    d.text((76, 192), KSTG[stage], font=F(38), fill=ORANGE, anchor="lm")
    frac = (si + 1) / len(KS)
    d.rounded_rectangle((800, 110, 1000, 130), 10, fill=(70, 80, 100))
    d.rounded_rectangle((800, 110, 800 + 200 * frac, 130), 10, fill=ORANGE)
    d.text((W // 2, 1860), "ГАЗОВИК · @gazovik_engineer", font=F(34), fill=(255, 255, 255, 200), anchor="mm", stroke_width=2, stroke_fill=(20, 30, 50))

def kfr(si, t):
    text, acc, stage, fn = KS[si]; dur = KDUR[si]
    img = Image.new("RGBA", (W, H)); fn(img, t, UBG)
    khead(img, si, stage); caption2(img, text, acc, t, dur)
    fd = 0.15; a = min(1, t / fd, (dur - t) / fd)
    if si == 0: a = min(1, (dur - t) / fd)
    if si == len(KS) - 1: a = min(1, t / fd)
    if a < 1: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - a)))))
    return img.convert("RGB")

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "info": print(len(KS), round(sum(KDUR), 1))
    elif m == "still":
        for a in sys.argv[2:]:
            si, t = a.split(":"); kfr(int(si), float(t)).save(f"ks_{int(si):02d}_{t}.jpg", quality=85)
    elif m == "scene":
        si = int(sys.argv[2]); out = f"kol_sc{si:02d}"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for n in range(int(round(KDUR[si] * FPS))):
            p.stdin.write(kfr(si, n / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(out + ".tmp.mp4", out + ".mp4")
        else: sys.exit(1)
