import sys, os, math, subprocess, json
_a = sys.argv; sys.argv = ["x", "lib"]
from pumps import *
sys.argv = _a
from PIL import Image, ImageDraw, ImageFilter

GAS = (160, 205, 120)
def big_region():
    return Image.new("RGBA", (W * 2, RH * 2), (0, 0, 0, 0))

# ---------- art ----------
def flame(d, cx, cy, s, t):
    for k, (col, sc) in enumerate([((70, 130, 255), 1.0), ((140, 190, 255), 0.62)]):
        h = (130 + 12 * math.sin(t * 9 + k)) * s * sc; w = 46 * s * sc
        d.poly([(cx - w, cy), (cx - w * 0.6, cy - h * 0.55), (cx, cy - h), (cx + w * 0.6, cy - h * 0.55), (cx + w, cy)], col)

def hook_art(img, t, bg):
    img.alpha_composite(bg)
    r = big_region(); d = D2(r)
    d.rect((40, 520, 1040, 560), CAS, 10)                       # pipeline in
    d.rect((140, 330, 940, 560), (235, 235, 230), 20, outline=(170, 170, 165), w=6)   # stove
    d.rect((140, 300, 940, 340), (60, 60, 65), 10)
    for x in (340, 740):
        d.ell((x - 110, 250, x + 110, 330), (50, 50, 55))
        for i in range(10):
            a = i * math.pi / 5
            flame(d, x + 80 * math.cos(a), 290 + 22 * math.sin(a), 0.45, t + i)
    for i in range(10):
        x = 40 + ((t * 300 + i * 110) % 1000); dot(d, x, 540, 9, FL)
    put_region(img, r)
    paste(img, scaled(GZ_UP, 520), 860, 1290 + 3 * math.sin(t * 3))

COMP = [("CH₄ метан", 92, BLUE), ("C₂H₆ этан", 4, (90, 150, 220)), ("C₃H₈+ пропан, бутан", 2, ORANGE), ("N₂, CO₂", 2, (150, 150, 150))]
def comp_art(img, t, bg):
    img.alpha_composite(bg)
    d = ImageDraw.Draw(img)
    # molecule CH4
    p = pop((t - 0.3) / 0.5)
    if p > 0:
        cx, cy = 540, 560
        for i in range(4):
            a = t * 0.8 + i * math.pi / 2
            x, y = cx + 170 * p * math.cos(a), cy + 110 * p * math.sin(a)
            d.line([(cx, cy), (x, y)], fill=(120, 120, 130), width=14)
            d.ellipse((x - 50 * p, y - 50 * p, x + 50 * p, y + 50 * p), fill=WHITE, outline=(150, 150, 160), width=5)
            d.text((x, y), "H", font=F(int(46 * p) + 1), fill=DARK, anchor="mm")
        d.ellipse((cx - 80 * p, cy - 80 * p, cx + 80 * p, cy + 80 * p), fill=(60, 60, 70))
        d.text((cx, cy), "C", font=F(int(70 * p) + 1), fill=WHITE, anchor="mm")
    # bar
    q = ease((t - 1.5) / 1.5)
    x0, y0, bw, bh = 60, 860, 960, 90
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), 30, fill=(230, 230, 230))
    x = x0
    for i, (n, v, col) in enumerate(COMP):
        w = bw * v / 100 * q
        if w > 1: d.rectangle((x, y0, x + w, y0 + bh), fill=col)
        x += w
    d.text((x0 + 40, y0 + bh / 2), f"{int(92 * q)} %", font=F(56), fill=WHITE, anchor="lm")
    for i, (n, v, col) in enumerate(COMP):
        a = ease((t - 2.5 - i * 0.3) / 0.3)
        if a <= 0: continue
        yy = 1010 + i * 62
        d.rectangle((80, yy - 20, 120, yy + 20), fill=col + (int(255 * a),))
        d.text((140, yy), n, font=F(40), fill=DARK + (int(255 * a),), anchor="lm")
        d.text((1000, yy), ("85–98 %" if i == 0 else "доли %"), font=F(40), fill=DARK + (int(255 * a),), anchor="rm")

def room(img, t, bg, sensor=False, gas_level=0.0):
    img.alpha_composite(bg)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((90, 330, 990, 1230), 20, fill=(245, 240, 230), outline=(150, 140, 125), width=10)
    layer = Image.new("RGBA", (W, H)); gd = ImageDraw.Draw(layer)
    for i in range(16):
        ph = (t * 0.3 + i / 16) % 1
        x = 200 + (i * 137) % 680 + 30 * math.sin(t + i)
        y = 1150 - ph * 760
        r = 40 + 30 * ph
        gd.ellipse((x - r, y - r, x + r, y + r), fill=GAS + (int(120 * math.sin(ph * math.pi)),))
    if gas_level > 0:
        gd.rectangle((100, 340, 980, 340 + 280 * gas_level), fill=GAS + (110,))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(14)))
    if sensor:
        q = pop((t - 2.5) / 0.4)
        if q > 0:
            d.rounded_rectangle((760, 345, 760 + 180 * q, 345 + 90 * q), 14, fill=YEL, outline=DARK, width=4)
            d.text((850, 390), "ДАТЧИК", font=F(int(30 * q) + 1), fill=DARK, anchor="mm")
            if int(t * 3) % 2: d.ellipse((925, 355, 945, 375), fill=RED)
    d.text((540, 1180), "↑ газ поднимается вверх", font=F(42), fill=DARK, anchor="mm")

def light_art(img, t, bg):
    room(img, t, bg, sensor=True)
    card(img, t, "0,7 < 1,29", "кг/м³: газ легче воздуха", 640, 0.4, BLUE, 96, 760)

def noodor_art(img, t, bg):
    img.alpha_composite(bg)
    card(img, t, "БЕЗ ЦВЕТА", "не видно утечку", 320, 0.3, (120, 120, 130), 96)
    card(img, t, "БЕЗ ЗАПАХА", "сам по себе не пахнет", 650, 1.2, (120, 120, 130), 96)
    card(img, t, "ВЫТЕСНЯЕТ O₂", "в закрытом помещении — удушье", 980, 3.2, RED, 90)

def heat_art(img, t, bg):
    img.alpha_composite(bg)
    r = big_region(); d = D2(r)
    flame(d, 540, 420, 2.2, t)
    put_region(img, r)
    card(img, t, "≈ 33–35 МДж/м³", "теплота сгорания (низшая)", 300, 0.4, ORANGE, 90)
    card(img, t, "≈ 540 °C", "самовоспламенение метана", 950, 3.0, RED, 100)

def lel_art(img, t, bg, spark=False):
    img.alpha_composite(bg)
    d = ImageDraw.Draw(img)
    x0, x1, y = 90, 990, 700
    sc = lambda v: x0 + (x1 - x0) * v / 20
    d.rounded_rectangle((x0, y - 60, x1, y + 60), 30, fill=(200, 200, 200))
    q = ease((t - 0.4) / 1.0)
    d.rounded_rectangle((x0, y - 60, sc(5) , y + 60), 30, fill=GREEN)
    if q > 0: d.rectangle((sc(5), y - 60, sc(5) + (sc(15) - sc(5)) * q, y + 60), fill=RED)
    for v in (0, 5, 15, 20):
        d.line([(sc(v), y + 60), (sc(v), y + 90)], fill=DARK, width=5)
        d.text((sc(v), y + 125), f"{v} %" if v < 20 else "20 %+", font=F(40), fill=DARK, anchor="mm")
    d.text((sc(10), y), "ВЗРЫВ", font=F(60), fill=WHITE, anchor="mm")
    a = ease((t - 1.6) / 0.4)
    d.text((sc(2.5), y - 120), "не горит", font=F(36), fill=GREEN + (int(255 * a),), anchor="mm")
    d.text((sc(17.5), y - 120), "не взрывается", font=F(36), fill=(110, 110, 110, int(255 * a)), anchor="mm")
    card(img, t, "5–15 %", "газа в воздухе — взрывоопасная смесь", 330, 0.2, RED, 120)
    if spark:
        pass

def spark_art(img, t, bg):
    img.alpha_composite(bg)
    d = ImageDraw.Draw(img)
    icons = [("выключатель", 0.3), ("телефон", 0.8), ("удар металла", 1.3)]
    for i, (s, t0) in enumerate(icons):
        p = pop((t - t0) / 0.35)
        if p <= 0: continue
        cx = 200 + i * 340; cy = 560
        d.ellipse((cx - 130 * p, cy - 130 * p, cx + 130 * p, cy + 130 * p), fill=WHITE, outline=RED, width=10)
        d.polygon([(cx + 10 * p, cy - 90 * p), (cx - 50 * p, cy + 10 * p), (cx, cy + 10 * p), (cx - 20 * p, cy + 90 * p), (cx + 55 * p, cy - 20 * p), (cx + 5 * p, cy - 20 * p)], fill=YEL, outline=ORANGE)
        d.text((cx, cy + 180), s, font=F(38), fill=DARK, anchor="mm")
    q = pop((t - 3.0) / 0.4)
    if q > 0:
        d.rounded_rectangle((90, 860, 990, 1230), 40, fill=(255, 255, 255, 240), outline=RED, width=8)
        for i, s in enumerate(["не включать и не выключать", "открыть окна, выйти", "звонить 104"]):
            a = ease((t - 3.2 - i * 0.4) / 0.3)
            d.text((140, 940 + i * 110), f"• {s}", font=F(44), fill=(RED if i == 2 else DARK) + (int(255 * a),), anchor="lm")

def odor_art(img, t, bg):
    img.alpha_composite(bg)
    r = big_region(); d = D2(r)
    d.rect((40, 560, 1040, 660), CAS, 20); d.rect((40, 580, 1040, 640), (200, 228, 245))
    d.rect((380, 220, 620, 520), (240, 200, 60), 30, outline=DARK, w=6)
    d.text((500, 340), "C₂H₅SH", 52, DARK); d.text((500, 420), "одорант", 34, DARK, bold=False)
    d.rect((485, 520, 515, 580), CASD)
    for i in range(6):
        ph = (t * 1.2 + i / 6) % 1
        if ph < 0.4: dot(d, 500, 525 + ph / 0.4 * 80, 8, ORANGE)
    for i in range(12):
        x = 40 + ((t * 250 + i * 85) % 1000)
        dot(d, x, 610, 9, ORANGE if x > 500 else FL)
    put_region(img, r)
    card(img, t, "16 г", "на 1000 м³ газа — обычная норма", 290, 2.6, ORANGE, 110)

def nose_art(img, t, bg):
    img.alpha_composite(bg)
    card(img, t, "1 %", "газа в воздухе — запах уже слышен", 330, 0.4, ORANGE, 130)
    card(img, t, "1/5 НКПР", "в 5 раз ниже нижнего предела взрываемости", 720, 2.8, RED, 110)

NODES = [("ПРОМЫСЕЛ", "добыча"), ("УКПГ", "очистка и осушка"), ("МГ + КС", "7,5–9,8 МПа"), ("ГРС", "≤ 1,2 МПа · одоризация"),
         ("СЕТИ · ГРП · ШРП", "1,2 / 0,3 / 0,005 МПа"), ("ПОТРЕБИТЕЛЬ", "≈ 2 кПа у плиты")]
def chain_art(hl0, hl1=None):
    hl1 = hl0 if hl1 is None else hl1
    def fn(img, t, bg):
        img.alpha_composite(bg)
        d = ImageDraw.Draw(img)
        span = hl1 - hl0
        cur = hl0 + (min(span, int(t / 1.6)) if span else 0)
        y0, hgt, gap = 300, 112, 42
        d.line([(160, y0 + hgt / 2), (160, y0 + 5 * (hgt + gap) + hgt / 2)], fill=(170, 170, 170), width=14)
        prog = y0 + hgt / 2 + (cur + 0.0) * (hgt + gap)
        d.line([(160, y0 + hgt / 2), (160, prog)], fill=BLUE, width=14)
        for i in range(8):
            ph = (t * 0.8 + i / 8) % 1
            yy = y0 + hgt / 2 + ph * (prog - y0 - hgt / 2)
            if prog > y0 + hgt / 2 + 5: d.ellipse((150, yy - 10, 170, yy + 10), fill=FL)
        for i, (n, s) in enumerate(NODES):
            y = y0 + i * (hgt + gap)
            state = "done" if i < cur else ("cur" if i == cur else "next")
            col = {"done": BLUE, "cur": ORANGE, "next": (170, 170, 170)}[state]
            ex = 14 if state == "cur" else 0
            d.rounded_rectangle((90 - ex, y - ex, 990 + ex, y + hgt + ex), 30, fill=(255, 255, 255, 240 if state != "next" else 170), outline=col, width=8 if state == "cur" else 5)
            d.ellipse((125, y + hgt / 2 - 35, 195, y + hgt / 2 + 35), fill=col)
            d.text((160, y + hgt / 2), str(i + 1), font=F(40), fill=WHITE, anchor="mm")
            d.text((230, y + hgt / 2), n, font=F(46), fill=(DARK if state != "next" else (150, 150, 150)), anchor="lm")
            d.text((960, y + hgt / 2), s, font=F(32, False), fill=(DARK if state != "next" else (160, 160, 160)), anchor="rm")
    return fn

def ladder_art(img, t, bg):
    img.alpha_composite(bg)
    d = ImageDraw.Draw(img)
    rows = [("высокое I", "0,6–1,2 МПа", 1.0, RED), ("высокое II", "0,3–0,6 МПа", 0.6, ORANGE), ("среднее", "до 0,3 МПа", 0.35, YEL), ("низкое", "до 0,005 МПа", 0.12, GREEN)]
    for i, (n, v, w, col) in enumerate(rows):
        q = ease((t - 0.3 - i * 0.5) / 0.5)
        if q <= 0: continue
        y = 360 + i * 200
        d.rounded_rectangle((90, y, 90 + 900 * w * q + 1, y + 120), 30, fill=col)
        d.text((110, y - 30), n, font=F(40), fill=DARK, anchor="lm")
        d.text((90 + max(900 * w * q, 300) - 20 if w > 0.3 else 90 + 900 * w * q + 20, y + 60), v, font=F(44), fill=(WHITE if (w > 0.3 and col != YEL) else DARK), anchor=("rm" if w > 0.3 else "lm"))

def consumer_art(img, t, bg):
    img.alpha_composite(bg)
    d = ImageDraw.Draw(img)
    items = [("ЗАВОДЫ, ТЭЦ", "высокое и среднее", BLUE, 0.3), ("КОТЕЛЬНЫЕ", "среднее", ORANGE, 1.0), ("ЖИЛЫЕ ДОМА", "низкое", GREEN, 1.7)]
    for i, (n, s, col, t0) in enumerate(items):
        card(img, t, n, s, 300 + i * 320, t0, col, 80, 880)

def ugs_art(img, t, bg):
    img.alpha_composite(bg)
    r = big_region(); d = D2(r)
    d.rect((0, 200, 1080, 800), (190, 150, 92))
    d.ell((220, 420, 860, 720), (150, 115, 70)); d.ell((250, 440, 830, 700), (120, 160, 200))
    d.rect((520, 60, 560, 470), CASD)
    up = math.sin(t * 1.2) > 0
    for i in range(6):
        ph = (t * 0.9 + i / 6) % 1
        y = 80 + ph * 390 if not up else 470 - ph * 390
        dot(d, 540, y, 10, FL)
    put_region(img, r)
    card(img, t, "ПХГ", "летом закачка — зимой отбор", 300, 0.4, BLUE, 120)

GS = [
 ("Газ, который мы качаем на компрессорной, — какой он? И как он доходит до вашей плиты?", {"какой", "он?", "плиты?"}, 0, hook_art, indoor),
 ("Природный газ — это в основном метан: от 85 до 98 процентов. Остальное — этан, пропан, бутан, азот и углекислый газ.", {"метан:"}, 0, comp_art, indoor),
 ("У газа нет ни цвета, ни запаха. Сам по себе он не ядовит, но вытесняет кислород — в закрытом помещении можно задохнуться.", {"цвета,", "запаха.", "кислород"}, 1, noodor_art, indoor),
 ("Он легче воздуха: около 0,7 килограмма на кубометр против 1,29 у воздуха. При утечке газ поднимается вверх, поэтому датчики ставят под потолком.", {"легче", "воздуха:", "потолком."}, 1, light_art, indoor),
 ("Кубометр газа при сгорании даёт около 33–35 мегаджоулей тепла. Метан самовоспламеняется примерно при 540 градусах.", {"33–35", "мегаджоулей", "540"}, 1, heat_art, indoor),
 ("Взрывоопасная смесь — от 5 до 15 процентов газа в воздухе. Меньше — не загорится, больше — не взорвётся, пока не разбавится воздухом.", {"5", "15", "процентов"}, 2, lel_art, indoor),
 ("Для взрыва хватит одной искры. Почувствовали запах газа — ничего не включайте и не выключайте, откройте окна, выйдите и звоните 104.", {"искры.", "104."}, 2, spark_art, indoor),
 ("Чтобы утечку можно было почувствовать, газ одорируют: добавляют этилмеркаптан. Обычно — 16 граммов на тысячу кубометров.", {"одорируют:", "этилмеркаптан."}, 3, odor_art, outdoor),
 ("Запах должен ощущаться уже при 1 проценте газа в воздухе — в пять раз ниже нижнего предела взрываемости.", {"1", "проценте", "пять"}, 3, nose_art, indoor),
 ("Теперь путь газа. С промысла он идёт на подготовку, затем по магистральному газопроводу. Давление в трубе держат компрессорные станции.", {"путь", "газа."}, 4, chain_art(0, 2), indoor),
 ("В магистрали — до 7,5–9,8 мегапаскаля. Для плиты это слишком много, поэтому давление снижают по ступеням.", {"ступеням."}, 4, chain_art(2), indoor),
 ("Первая ступень — газораспределительная станция, ГРС. Здесь газ очищают, подогревают, редуцируют до 1,2 мегапаскаля и ниже, учитывают и одорируют.", {"ГРС.", "одорируют."}, 4, chain_art(3), indoor),
 ("Дальше — распределительные сети. Давление бывает высокое, среднее и низкое — до 0,005 мегапаскаля.", {"высокое,", "среднее", "низкое"}, 4, ladder_art, indoor),
 ("На газорегуляторных пунктах — ГРП и шкафных ШРП — давление снижают ещё раз, под нужды потребителя.", {"ГРП", "ШРП"}, 4, chain_art(4), indoor),
 ("Высокое и среднее давление получают заводы, ТЭЦ и котельные, низкое — жилые дома. У плиты остаётся около 2 килопаскалей — в тысячи раз меньше, чем в магистрали.", {"2", "килопаскалей", "тысячи"}, 4, consumer_art, indoor),
 ("А чтобы газа хватало зимой, летом его закачивают в подземные хранилища — ПХГ.", {"ПХГ."}, 4, ugs_art, outdoor),
 ("Сохрани и перешли тому, кто пользуется газом дома. Запах газа — звони 104.", {"Сохрани", "104."}, 4, None, indoor),
]
GSTAGES = ["СОСТАВ", "СВОЙСТВА", "ВЗРЫВООПАСНОСТЬ", "ОДОРАНТ", "ПУТЬ ГАЗА"]
GDURS = [dur_of(s[0]) for s in GS]

def gend(img, t, bg):
    img.alpha_composite(bg)
    p = ease(t / 0.5)
    img.alpha_composite(Image.new("RGBA", (W, H), (20, 32, 60, int(230 * p))))
    d = ImageDraw.Draw(img)
    d.text((W / 2, 340), "ГАЗ: КОРОТКО", font=F(76), fill=ORANGE + (int(255 * p),), anchor="mm")
    items = ["метан 85–98 %", "без цвета и запаха, легче воздуха", "взрывается при 5–15 %", "одорант — этилмеркаптан", "МГ → ГРС → сети → ГРП → дом", "запах газа — 104"]
    for i, s in enumerate(items):
        q = ease((t - 0.3 - i * 0.15) / 0.3)
        d.text((110, 470 + i * 90), f"• {s}", font=F(46), fill=(255, 255, 255, int(255 * q)), anchor="lm")
    q = ease((t - 1.6) / 0.4)
    d.text((W / 2, 1100), "@gazovik_engineer", font=F(58), fill=ORANGE + (int(255 * q),), anchor="mm")

def gheader(img, si, stage):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 60, W - 40, 250), 36, fill=(20, 30, 50, 215))
    d.text((76, 120), "ПРИРОДНЫЙ ГАЗ", font=F(48), fill=WHITE, anchor="lm")
    d.text((76, 192), f"{stage + 1}/5 · {GSTAGES[stage]}", font=F(38), fill=ORANGE, anchor="lm")
    frac = (si + 1) / len(GS)
    d.rounded_rectangle((780, 110, 1000, 130), 10, fill=(70, 80, 100))
    d.rounded_rectangle((780, 110, 780 + 220 * frac, 130), 10, fill=ORANGE)
    d.text((W // 2, 1860), "ГАЗОВИК · @gazovik_engineer", font=F(34), fill=(255, 255, 255, 200), anchor="mm", stroke_width=2, stroke_fill=(20, 30, 50))

GBG = {}
def gframe(si, t):
    text, acc, stage, fn, bgf = GS[si]; dur = GDURS[si]
    if si not in GBG: GBG[si] = bgf()
    img = Image.new("RGBA", (W, H)); (fn or gend)(img, t, GBG[si])
    gheader(img, si, stage); caption2(img, text, acc, t, dur)
    fd = 0.15; a = min(1, t / fd, (dur - t) / fd)
    if si == 0: a = min(1, (dur - t) / fd)
    if si == len(GS) - 1: a = min(1, t / fd)
    if a < 1: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - a)))))
    return img.convert("RGB")

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "info": print(len(GS), round(sum(GDURS), 1))
    elif m == "still":
        for a in sys.argv[2:]:
            si, t = a.split(":"); gframe(int(si), float(t)).save(f"gst_{int(si):02d}_{t}.jpg", quality=85)
    elif m == "scene":
        si = int(sys.argv[2]); out = f"gas_sc{si:02d}"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for n in range(int(round(GDURS[si] * FPS))):
            p.stdin.write(gframe(si, n / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(out + ".tmp.mp4", out + ".mp4")
        else: sys.exit(1)
