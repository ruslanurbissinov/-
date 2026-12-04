import sys, os, math, subprocess, json
_a = sys.argv; sys.argv = ["x", "lib"]
from gas import *
sys.argv = _a
from PIL import Image, ImageDraw

RN = [("УЗЕЛ ПЕРЕКЛЮЧЕНИЯ", "краны, байпас"), ("ОЧИСТКА", "пылеуловители, фильтры"), ("ПОДОГРЕВ", "против гидратов"),
      ("РЕДУЦИРОВАНИЕ", "снижение давления"), ("ЗАЩИТА", "ПЗК · ПСК"), ("УЧЁТ", "счётчик + корректор"), ("ОДОРИЗАЦИЯ", "этилмеркаптан"), ("ВЫХОД В СЕТИ", "≤ 1,2 МПа")]

def flow_art(hl0, hl1=None, step=1.0):
    hl1 = hl0 if hl1 is None else hl1
    def fn(img, t, bg):
        img.alpha_composite(bg); d = ImageDraw.Draw(img)
        cur = hl0 + min(hl1 - hl0, int(t / step))
        y0, hgt, gap = 290, 92, 24
        d.line([(150, y0 + hgt / 2), (150, y0 + 7 * (hgt + gap) + hgt / 2)], fill=(170, 170, 170), width=12)
        prog = y0 + hgt / 2 + cur * (hgt + gap)
        d.line([(150, y0 + hgt / 2), (150, prog)], fill=BLUE, width=12)
        for i in range(10):
            ph = (t * 0.8 + i / 10) % 1; yy = y0 + hgt / 2 + ph * (prog - y0 - hgt / 2)
            if prog > y0 + hgt: d.ellipse((141, yy - 9, 159, yy + 9), fill=FL)
        for i, (n, s) in enumerate(RN):
            y = y0 + i * (hgt + gap)
            st = "done" if i < cur else ("cur" if i == cur else "next")
            col = {"done": BLUE, "cur": ORANGE, "next": (170, 170, 170)}[st]; ex = 10 if st == "cur" else 0
            d.rounded_rectangle((85 - ex, y - ex, 995 + ex, y + hgt + ex), 26, fill=(255, 255, 255, 240 if st != "next" else 170), outline=col, width=7 if st == "cur" else 4)
            d.ellipse((118, y + hgt / 2 - 30, 182, y + hgt / 2 + 30), fill=col)
            d.text((150, y + hgt / 2), str(i + 1), font=F(36), fill=WHITE, anchor="mm")
            d.text((210, y + hgt / 2), n, font=F(40), fill=DARK if st != "next" else (150, 150, 150), anchor="lm")
            d.text((970, y + hgt / 2), s, font=F(30, False), fill=DARK if st != "next" else (160, 160, 160), anchor="rm")
    return fn

def node_title(img, t, n, sub):
    put_name(img, t, n, sub, ORANGE)

def valve(d, x, y, closed, s=1.0, vert=False):
    col = RED if closed else GREEN
    if vert:
        d.poly([(x - 30 * s, y - 40 * s), (x + 30 * s, y - 40 * s), (x - 30 * s, y + 40 * s), (x + 30 * s, y + 40 * s)], col)
    else:
        d.poly([(x - 40 * s, y - 30 * s), (x - 40 * s, y + 30 * s), (x + 40 * s, y - 30 * s), (x + 40 * s, y + 30 * s)], col)
    d.line([(x, y), (x, y - 60 * s)], DARK, 8); d.rect((x - 30 * s, y - 72 * s, x + 30 * s, y - 56 * s), DARK, 4)

def pipe_h(d, x0, x1, y, th=44):
    d.rect((x0, y - th / 2, x1, y + th / 2), CAS); d.rect((x0, y - th / 2 + 8, x1, y + th / 2 - 8), (200, 228, 245))

def pipe_v(d, x, y0, y1, th=44):
    d.rect((x - th / 2, y0, x + th / 2, y1), CAS); d.rect((x - th / 2 + 8, y0, x + th / 2 - 8, y1), (200, 228, 245))

def flow_dots_h(d, x0, x1, y, t, speed=260, n=8, col=FLD):
    for i in range(n):
        x = x0 + ((t * speed + i * (x1 - x0) / n) % (x1 - x0)); dot(d, x, y, 8, col)

def switch_art(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    by = (t > 3.0)
    y, yb = 520, 220
    pipe_h(d, 40, 1040, y); pipe_v(d, 180, yb, y); pipe_v(d, 900, yb, y); pipe_h(d, 180, 900, yb)
    if not by: flow_dots_h(d, 40, 1040, y, t)
    else:
        flow_dots_h(d, 40, 180, y, t, n=2); flow_dots_h(d, 180, 900, yb, t, n=6); flow_dots_h(d, 900, 1040, y, t, n=2)
    valve(d, 330, y, by); valve(d, 750, y, by); valve(d, 540, yb, not by)
    d.text((540, y + 110), "ГРС" if not by else "ГРС отключена", 40, DARK if not by else RED)
    d.text((540, yb - 110), "байпас — ручное регулирование", 34, ORANGE if by else (150, 150, 150))
    d.text((90, y + 90), "вход", 32, DARK); d.text((990, y + 90), "выход", 32, DARK)
    put_region(img, r); node_title(img, t, "УЗЕЛ ПЕРЕКЛЮЧЕНИЯ", "1 · вход, выход, байпас")

def clean_art(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    cx = 540
    d.rect((cx - 150, 80, cx + 150, 640), CAS, 70); d.rect((cx - 125, 105, cx + 125, 615), (200, 228, 245), 60)
    pipe_h(d, 60, cx - 150, 450); pipe_h(d, cx + 150, 1020, 180)
    d.rect((cx - 110, 230, cx + 110, 260), (120, 125, 138), 6)
    for i in range(12):
        ph = (t * 0.5 + i / 12) % 1
        if ph < 0.3: dot(d, 60 + ph / 0.3 * 400, 450 + 8 * math.sin(i), 8, (130, 100, 60) if i % 3 == 0 else FLD)
        elif i % 3 == 0: dot(d, cx - 60 + i * 8, 450 + (ph - 0.3) / 0.7 * 140, 9, (130, 100, 60))
        else: dot(d, cx - 40 + 10 * math.sin(i), 450 - (ph - 0.3) / 0.7 * 270, 8, FLD)
    for i in range(6):
        ph = (t * 0.9 + i / 6) % 1; dot(d, cx + 150 + ph * 870, 180, 8, FLD)
    d.rect((cx - 125, 560, cx + 125, 615), (130, 100, 60), 30)
    pipe_v(d, cx, 640, 760, 30)
    d.text((cx, 790), "шлам и жидкость → в дренаж", 32, DARK)
    d.text((820, 110), "чистый газ", 34, FLD)
    put_region(img, r); node_title(img, t, "ОЧИСТКА", "2 · пылеуловители, фильтры-сепараторы")

def heat_art2(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    d.rect((240, 160, 840, 560), (180, 70, 50), 30)
    d.rect((270, 190, 810, 530), (250, 230, 210), 24)
    for i in range(6):
        d.arc((300 + i * 80, 240, 380 + i * 80, 320), 0, 180, CASD, 14) if i % 2 == 0 else d.arc((300 + i * 80, 240, 380 + i * 80, 320), 180, 360, CASD, 14)
    pipe_h(d, 40, 300, 280); pipe_h(d, 780, 1040, 280)
    for k in range(5): flame(d, 360 + k * 90, 500, 0.5, t + k)
    flow_dots_h(d, 40, 300, 280, t, n=3, col=FLD); flow_dots_h(d, 780, 1040, 280, t, n=3, col=ORANGE)
    d.text((540, 120), "подогреватель газа", 38, DARK)
    put_region(img, r)
    node_title(img, t, "ПОДОГРЕВ", "3 · против гидратов и льда")
    card(img, t, "−3…5 °C", "на каждый 1 МПа снижения давления", 1040, 1.5, BLUE, 90)

def reg_symbol(d, x, y, col):
    d.poly([(x - 50, y - 36), (x - 50, y + 36), (x + 50, y - 36), (x + 50, y + 36)], col)
    d.line([(x, y), (x, y - 70)], DARK, 8); d.pie((x - 50, y - 120, x + 50, y - 20), 180, 360, col)

def reduce_art(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    y1, y2 = 300, 560
    pipe_v(d, 140, y1, y2); pipe_v(d, 940, y1, y2)
    pipe_h(d, 140, 940, y1); pipe_h(d, 140, 940, y2)
    pipe_h(d, 20, 140, 430); pipe_h(d, 940, 1060, 430)
    flow_dots_h(d, 140, 480, y1, t, speed=320, n=4, col=FLD); flow_dots_h(d, 600, 940, y1, t, speed=160, n=4, col=FLD)
    reg_symbol(d, 540, y1, BLUE); reg_symbol(d, 540, y2, (170, 170, 170))
    d.text((540, y1 + 80), "рабочая нитка", 34, BLUE); d.text((540, y2 + 80), "резервная", 34, (130, 130, 130))
    for (x, v) in ((200, "5,5"), (880, "1,2")):
        d.ell((x - 70, 40, x + 70, 180), WHITE, outline=DARK, w=6)
        a = math.radians(200 + (float(v.replace(",", ".")) / 6.0) * 140)
        d.line([(x, 110), (x + 50 * math.cos(a), 110 + 50 * math.sin(a))], RED, 7)
        d.text((x, 215), f"{v} МПа", 36, DARK)
    put_region(img, r); node_title(img, t, "РЕДУЦИРОВАНИЕ", "4 · регуляторы давления")
    chip(img, t, "пример: 5,5 → 1,2 МПа", 1.0)

def protect_art(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    y = 520; trip = t > 2.5
    pipe_h(d, 40, 1040, y)
    if not trip: flow_dots_h(d, 40, 1040, y, t)
    else: flow_dots_h(d, 40, 330, y, t, n=3)
    valve(d, 380, y, trip, 1.2)
    d.text((380, y + 110), "ПЗК", 44, RED if trip else DARK)
    pipe_v(d, 760, 160, y); d.rect((720, 330, 800, 400), ORANGE, 12)
    d.text((880, 365), "ПСК", 44, ORANGE)
    pipe_v(d, 760, 40, 160, 30)
    if trip:
        for i in range(5):
            ph = (t * 1.2 + i / 5) % 1
            rr = 20 + ph * 40
            d.ell((760 - rr + 30 * ph, 40 - ph * 120 - rr, 760 + rr + 30 * ph, 40 - ph * 120 + rr), (200, 220, 170, int(180 * (1 - ph))))
    d.text((540, 700), "давление выше уставки → отсечка и сброс на свечу" if trip else "давление в норме", 34, RED if trip else GREEN)
    put_region(img, r); node_title(img, t, "ЗАЩИТА", "5 · ПЗК отсекает, ПСК сбрасывает")

def meter_art(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    pipe_h(d, 40, 1040, 520); flow_dots_h(d, 40, 1040, 520, t)
    d.rect((380, 440, 700, 600), CASD, 20)
    d.rect((330, 140, 750, 380), (30, 40, 35), 24)
    v = 1284500 + int(t * 7.3)
    d.text((540, 210), f"{v:,} м³".replace(",", " "), 52, (150, 230, 150))
    d.text((540, 300), "P 5,48 МПа · T +6 °C", 34, (150, 230, 150))
    d.rect((535, 380, 545, 440), DARK)
    d.text((540, 690), "объём приводится к стандартным условиям", 34, DARK)
    put_region(img, r); node_title(img, t, "УЧЁТ", "6 · счётчик + корректор")

def odor_art2(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    d.rect((40, 560, 1040, 660), CAS, 20); d.rect((40, 580, 1040, 640), (200, 228, 245))
    d.rect((380, 220, 620, 520), (240, 200, 60), 30, outline=DARK, w=6)
    d.text((500, 340), "C₂H₅SH", 52, DARK); d.text((500, 420), "дозатор", 34, DARK, bold=False)
    d.rect((485, 520, 515, 580), CASD)
    for i in range(6):
        ph = (t * 1.2 + i / 6) % 1
        if ph < 0.4: dot(d, 500, 525 + ph / 0.4 * 80, 8, ORANGE)
    for i in range(12):
        x = 40 + ((t * 250 + i * 85) % 1000); dot(d, x, 610, 9, ORANGE if x > 500 else FL)
    put_region(img, r); node_title(img, t, "ОДОРИЗАЦИЯ", "7 · пропорционально расходу")
    chip(img, t, "обычно 16 г на 1000 м³", 1.5)

def scada_art(img, t, bg):
    img.alpha_composite(bg); d = ImageDraw.Draw(img)
    d.rounded_rectangle((90, 320, 990, 960), 30, fill=(25, 32, 45), outline=(80, 90, 110), width=10)
    d.text((130, 370), "АГРС · ТЕЛЕМЕХАНИКА", font=F(40), fill=(150, 230, 150), anchor="lm")
    vals = [("P вых", f"{1.20 + 0.01 * math.sin(t * 2):.2f} МПа"), ("T вых", f"+{6 + math.sin(t):.0f} °C"), ("Q", f"{25000 + int(300 * math.sin(t * 1.3)):,} м³/ч".replace(",", " ")), ("Одорант", "16 г/1000 м³")]
    for i, (k, v) in enumerate(vals):
        y = 460 + i * 80
        d.text((140, y), k, font=F(40), fill=(180, 190, 210), anchor="lm"); d.text((940, y), v, font=F(40), fill=WHITE, anchor="rm")
    pts = [(140 + i * 8, 900 - 40 - 30 * math.sin(i * 0.15 + t * 2) - 10 * math.sin(i * 0.5)) for i in range(100)]
    d.line(pts, fill=ORANGE, width=5)
    on = int(t * 2) % 2
    d.ellipse((900, 350, 940, 390), fill=GREEN if on else (40, 90, 40))
    paste(img, scaled(VK, 460), 870, 1300)

def task_art(img, t, bg):
    img.alpha_composite(bg)
    bullets(img, t, ["снизить давление", "очистить газ", "подогреть", "учесть расход", "одорировать", "подать стабильно"], 380, 1.0, 0.5)

def rend(img, t, bg):
    img.alpha_composite(bg)
    p = ease(t / 0.5)
    img.alpha_composite(Image.new("RGBA", (W, H), (20, 32, 60, int(230 * p))))
    d = ImageDraw.Draw(img)
    d.text((W / 2, 330), "ГРС ПО ПОРЯДКУ", font=F(76), fill=ORANGE + (int(255 * p),), anchor="mm")
    for i, (n, s) in enumerate(RN):
        q = ease((t - 0.3 - i * 0.12) / 0.3)
        d.text((120, 450 + i * 76), f"{i+1}. {n.capitalize()}", font=F(44), fill=(255, 255, 255, int(255 * q)), anchor="lm")
    q = ease((t - 1.6) / 0.4)
    d.text((W / 2, 1140), "@gazovik_engineer", font=F(58), fill=ORANGE + (int(255 * q),), anchor="mm")

RS = [
 ("ГРС — последняя станция магистрали перед городом. Что у неё внутри и как она работает?", {"ГРС", "внутри"}, 0, chain_art(3), indoor),
 ("Задача ГРС: снизить давление, очистить и подогреть газ, учесть расход, добавить запах — и стабильно подать потребителю.", {"Задача", "ГРС:"}, 0, task_art, indoor),
 ("Газ проходит через ГРС по узлам. Разберём по порядку.", {"узлам."}, 0, flow_art(0, 7, 0.45), indoor),
 ("Узел переключения: входной и выходной краны и байпас. Если ГРС нужно остановить, газ идёт по байпасу с ручным регулированием.", {"байпасу"}, 1, switch_art, indoor),
 ("Очистка: пылеуловители и фильтры-сепараторы задерживают пыль, окалину и жидкость. Грязь быстро выводит из строя регуляторы и счётчики.", {"пыль,", "окалину", "жидкость."}, 1, clean_art, indoor),
 ("Подогрев. Когда давление падает, газ охлаждается — примерно на 3–5 градусов на каждый мегапаскаль. Без подогрева в трубах образуются гидраты и лёд.", {"охлаждается", "гидраты", "лёд."}, 1, heat_art2, indoor),
 ("Редуцирование: регулятор снижает давление до заданного — обычно до 1,2 МПа и ниже. Ниток две: рабочая и резервная.", {"регулятор", "рабочая", "резервная."}, 2, reduce_art, indoor),
 ("Защита: если давление выше уставки, ПЗК перекрывает газ, а ПСК сбрасывает излишек на свечу. Сети за ГРС лишнего не получат.", {"ПЗК", "ПСК"}, 2, protect_art, indoor),
 ("Узел учёта: счётчик и корректор считают расход с поправкой на давление и температуру. По этим данным идут расчёты за газ.", {"счётчик", "корректор"}, 3, meter_art, indoor),
 ("Одоризация: дозатор добавляет этилмеркаптан пропорционально расходу — обычно 16 граммов на тысячу кубометров.", {"этилмеркаптан", "пропорционально"}, 3, odor_art2, outdoor),
 ("Всё это контролирует автоматика: датчики, сигнализация, телемеханика. Современные АГРС работают без постоянного персонала.", {"автоматика:", "АГРС"}, 3, scada_art, indoor),
 ("Сохрани схему ГРС. Какой узел, по-твоему, самый важный? Пиши в комментариях.", {"Сохрани", "самый", "важный?"}, 3, rend, indoor),
]
RSTAGES = ["ЗАДАЧИ ГРС", "ВХОД И ПОДГОТОВКА", "ДАВЛЕНИЕ", "УЧЁТ, ЗАПАХ, АВТОМАТИКА"]
RDURS = [dur_of(s[0]) for s in RS]

def rheader(img, si, stage):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 60, W - 40, 250), 36, fill=(20, 30, 50, 215))
    d.text((76, 120), "КАК РАБОТАЕТ ГРС", font=F(48), fill=WHITE, anchor="lm")
    d.text((76, 192), RSTAGES[stage], font=F(38), fill=ORANGE, anchor="lm")
    frac = (si + 1) / len(RS)
    d.rounded_rectangle((780, 110, 1000, 130), 10, fill=(70, 80, 100))
    d.rounded_rectangle((780, 110, 780 + 220 * frac, 130), 10, fill=ORANGE)
    d.text((W // 2, 1860), "ГАЗОВИК · @gazovik_engineer", font=F(34), fill=(255, 255, 255, 200), anchor="mm", stroke_width=2, stroke_fill=(20, 30, 50))

RBG = {}
def rframe(si, t):
    text, acc, stage, fn, bgf = RS[si]; dur = RDURS[si]
    if si not in RBG: RBG[si] = bgf()
    img = Image.new("RGBA", (W, H)); fn(img, t, RBG[si])
    rheader(img, si, stage); caption2(img, text, acc, t, dur)
    fd = 0.15; a = min(1, t / fd, (dur - t) / fd)
    if si == 0: a = min(1, (dur - t) / fd)
    if si == len(RS) - 1: a = min(1, t / fd)
    if a < 1: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - a)))))
    return img.convert("RGB")

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "info": print(len(RS), round(sum(RDURS), 1))
    elif m == "still":
        for a in sys.argv[2:]:
            si, t = a.split(":"); rframe(int(si), float(t)).save(f"rst_{int(si):02d}_{t}.jpg", quality=85)
    elif m == "scene":
        si = int(sys.argv[2]); out = f"grs_sc{si:02d}"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for n in range(int(round(RDURS[si] * FPS))):
            p.stdin.write(rframe(si, n / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(out + ".tmp.mp4", out + ".mp4")
        else: sys.exit(1)
