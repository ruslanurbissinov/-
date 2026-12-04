import sys, os, math, subprocess
os.environ.setdefault("FAST", "1")
_a = sys.argv; sys.argv = ["x", "lib"]
from kollektor import *
sys.argv = _a
from PIL import Image, ImageDraw, ImageFilter

GRASS = (150, 190, 100)
W1 = recolor(person(), [BLUE], (110, 90, 60))          # рабочий 1 — коричневая спецовка
W2 = recolor(person(), [BLUE], (90, 110, 70))          # рабочий 2 — оливковая

def well(img, t, dark=0.0, gas=True):
    r = big_region(); d = D2(r)
    d.rect((0, 300, 1080, 800), (150, 115, 75))
    d.rect((0, 285, 1080, 310), GRASS)
    d.rect((420, 300, 660, 800), (60, 55, 50)); d.rect((400, 290, 440, 800), (120, 115, 108)); d.rect((640, 290, 680, 800), (120, 115, 108))
    for y in range(340, 780, 70): d.rect((470, y, 610, y + 10), (140, 140, 140))
    put_region(img, r)
    if gas:
        lay = Image.new("RGBA", (W, H)); gd = ImageDraw.Draw(lay)
        for i in range(8):
            y = 1040 + 180 * ((i * 0.37 + t * 0.05) % 1)
            gd.ellipse((440 + (i % 3) * 50, y, 560 + (i % 3) * 50, y + 120), fill=(150, 160, 120, 90))
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(16)))
    if dark > 0: img.alpha_composite(Image.new("RGBA", (W, H), (10, 12, 20, int(200 * dark))))

def lying(sp, h):
    return scaled(sp, h).rotate(80, expand=True, resample=Image.BICUBIC)

def c_hook(img, t, bg):
    img.alpha_composite(night_bg())
    well(img, t, dark=0.3)
    put_name(img, t, "КОЛОДЕЦ НЕ ПРОЩАЕТ", "двое погибших · один пошёл спасать", RED)

def c_arrive(img, t, bg):
    img.alpha_composite(bg); well(img, t, gas=False)
    paste(img, scaled(W1, 300), 220, 770); paste(img, scaled(W2, 300), 860, 770)
    d = ImageDraw.Draw(img); q = pop((t - 1.0) / 0.4)
    if q > 0:
        d.rounded_rectangle((320, 520, 760, 620), 40, fill=(255, 255, 255, int(240 * q)), outline=RED, width=6)
        d.text((540, 570), "«Там на пять минут…»", font=F(38), fill=DARK + (int(255 * q),), anchor="mm")
    put_name(img, t, "РАБОТА НА 5 МИНУТ", "замер решили не делать", ORANGE)

def c_down(img, t, bg):
    img.alpha_composite(bg); well(img, t)
    y = 770 + ease(t / 4.0) * 470
    sp = scaled(W1, 300)
    lay = Image.new("RGBA", (W, H)); paste(lay, sp, 540, y)
    mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).rectangle((420, 0, 660, 1270), fill=255); ImageDraw.Draw(mask).rectangle((0, 0, W, 770), fill=255)
    img.paste(lay, (0, 0), Image.composite(lay.getchannel("A"), Image.new("L", (W, H), 0), mask))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((760, 600, 1000, 690), 20, fill=YEL, outline=DARK, width=4); d.text((880, 645), "газоанализатор", font=F(24), fill=DARK, anchor="mm")
    d.line([(760, 600), (1000, 690)], fill=RED, width=8); d.line([(760, 690), (1000, 600)], fill=RED, width=8)
    put_name(img, t, "СПУСК БЕЗ ПРОТИВОГАЗА", "газоанализатор остался в машине", RED)

def c_collapse(img, t, bg):
    img.alpha_composite(bg); well(img, t, dark=min(0.6, t / 6))
    if t < 1.5: paste(img, scaled(W1, 330), 540, 1250)
    else: img.alpha_composite(lying(W1, 300), (440, 1150))
    card(img, t, "O₂ < 18 %", "воздух без кислорода — без запаха", 880 - 400, 2.0, RED, 110, 720) if False else None
    d = ImageDraw.Draw(img); q = pop((t - 2.2) / 0.4)
    if q > 0:
        d.rounded_rectangle((90, 500, 990, 700), 36, fill=(255, 255, 255, int(235 * q)), outline=RED, width=8)
        d.text((540, 570), "O₂ меньше 18 %", font=F(70), fill=RED + (int(255 * q),), anchor="mm")
        d.text((540, 650), "без запаха и без предупреждения", font=F(36), fill=DARK + (int(255 * q),), anchor="mm")
    put_name(img, t, "НЕСКОЛЬКО ВДОХОВ", "и человек теряет сознание", RED)

def c_second(img, t, bg):
    img.alpha_composite(bg); well(img, t, dark=0.5)
    img.alpha_composite(lying(W1, 300), (440, 1150))
    y = 770 + ease((t - 0.8) / 2.5) * 440
    sp = scaled(W2, 300)
    lay = Image.new("RGBA", (W, H))
    if t < 3.6: paste(lay, sp, 540, y)
    else: lay.alpha_composite(lying(W2, 280), (480, 1110))
    mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).rectangle((420, 0, 660, 1270), fill=255); ImageDraw.Draw(mask).rectangle((0, 0, W, 770), fill=255)
    img.paste(lay, (0, 0), Image.composite(lay.getchannel("A"), Image.new("L", (W, H), 0), mask))
    put_name(img, t, "НАПАРНИК СПЕШИТ НА ПОМОЩЬ", "тоже без противогаза", RED)

def c_loss(img, t, bg):
    img.alpha_composite(Image.new("RGBA", (W, H), (12, 14, 22, 255)))
    d = ImageDraw.Draw(img); q = ease(t / 1.0)
    for x in (380, 700):
        a = int(200 * q)
        d.pieslice((x - 120, 560, x + 120, 800), 180, 360, fill=(235, 235, 230, a))
        d.rounded_rectangle((x - 140, 670, x + 140, 700), 12, fill=(235, 235, 230, a))
    d.text((W / 2, 900), "ДВЕ ЖИЗНИ", font=F(90), fill=(255, 255, 255, int(255 * q)), anchor="mm")
    d.text((W / 2, 1010), "спасатель стал второй жертвой", font=F(44), fill=(200, 200, 210, int(255 * q)), anchor="mm")

def c_right(img, t, bg):
    img.alpha_composite(bg)
    paste(img, scaled(GZ, 520), 260, 1300 + 3 * math.sin(t * 3)); paste(img, scaled(COL, 520), 540, 1300 + 3 * math.sin(t * 3 + 1)); paste(img, scaled(ESK, 540), 820, 1300 + 3 * math.sin(t * 3 + 2))
    put_name(img, t, "КАК ДОЛЖНО БЫТЬ", "бригада Газовика", GREEN)
    chip(img, t, "наряд-допуск · бригада от 3 человек", 1.0)

def c_measure(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    d.rect((340, 40, 740, 700), (245, 200, 20), 60, outline=DARK, w=8)
    d.rect((380, 120, 700, 420), (30, 40, 35), 20)
    ph = ease((t - 0.8) / 2.0)
    o2 = 20.9 - (20.9 - 15.2) * ph
    col = (150, 230, 150) if o2 >= 18 else (255, 110, 110)
    d.text((540, 200), "O₂", 50, col); d.text((540, 320), f"{o2:.1f} %", 80, col)
    d.text((540, 560), "газоанализатор", 34, DARK)
    put_region(img, r)
    put_name(img, t, "СНАЧАЛА ЗАМЕР", "кислород не меньше 18 %", BLUE)
    if o2 < 18: chip(img, t, "меньше 18 % — только в противогазе", 2.5)

def c_mask(img, t, bg):
    img.alpha_composite(bg)
    paste(img, scaled(GZ_HM, 760), 470, 1260 + 3 * math.sin(t * 3))
    d = ImageDraw.Draw(img)
    for txt, (x, y), t0 in [("шланговый или изолирующий противогаз", (90, 520), 0.8), ("спасательный пояс", (640, 820), 1.8), ("сигнальная верёвка", (640, 980), 2.6)]:
        q = ease((t - t0) / 0.4)
        if q <= 0: continue
        f = F(36); w = d.textlength(txt, font=f)
        d.rounded_rectangle((x - 20, y - 34, x + w + 20, y + 34), 30, fill=(255, 255, 255, int(235 * q)), outline=ORANGE + (int(255 * q),), width=5)
        d.text((x, y), txt, font=f, fill=DARK + (int(255 * q),), anchor="lm")
    put_name(img, t, "СНАРЯЖЕНИЕ", "без противогаза в колодце — нельзя", ORANGE)

def c_observer(img, t, bg):
    s8(img, t, shaft_bg_c)
    put_name(img, t, "ОДИН ВНИЗУ · НАБЛЮДАЮЩИЙ НАВЕРХУ", "держит верёвку, следит за сигналами", BLUE)

def c_timer(img, t, bg):
    img.alpha_composite(bg)
    card(img, t, "≤ 15 мин", "работа в противогазе", 330, 0.4, ORANGE, 120)
    card(img, t, "≥ 15 мин", "отдых на свежем воздухе", 720, 2.0, GREEN, 120)

def c_rescue(img, t, bg):
    img.alpha_composite(bg)
    card(img, t, "НЕ ПРЫГАЙ СЛЕДОМ", "поднимай за сигнальную верёвку", 330, 0.4, RED, 90)
    card(img, t, "СПАСАТЬ — В ПРОТИВОГАЗЕ", "спуск на помощь — только в изолирующем", 720, 2.4, BLUE, 74)

def c_end(img, t, bg):
    img.alpha_composite(bg)
    p = ease(t / 0.4); d = ImageDraw.Draw(img)
    d.rounded_rectangle((60, 340, 1020, 800), 40, fill=YEL + (int(255 * p),))
    for i, s in enumerate(["ЗАМЕРЬ —", "ПРЕЖДЕ ЧЕМ", "СПУСТИТЬСЯ"]):
        d.text((W / 2, 440 + i * 120), s, font=F(80), fill=DARK + (int(255 * p),), anchor="mm")
    q = ease((t - 0.8) / 0.4)
    d.text((W / 2, 900), "Сохрани и перешли бригаде", font=F(48), fill=DARK + (int(255 * q),), anchor="mm")
    d.text((W / 2, 990), "@gazovik_engineer", font=F(52), fill=ORANGE + (int(255 * q),), anchor="mm")
    paste(img, scaled(ESK, 300), 540, 1320)

shaft_bg_c = None
CS = [
 ("Двое погибли в колодце глубиной всего три метра. Второй спустился, чтобы спасти первого.", {"Двое", "погибли"}, 0, c_hook),
 ("Бригада приехала к колодцу. Работа на пять минут — замер решили не делать.", {"замер", "не", "делать."}, 0, c_arrive),
 ("Первый рабочий спускается без противогаза. Газоанализатор остался в машине.", {"без", "противогаза."}, 0, c_down),
 ("На дне кислорода меньше восемнадцати процентов. Пара вдохов — и человек теряет сознание. Ни запаха, ни предупреждения.", {"кислорода", "сознание."}, 0, c_collapse),
 ("Напарник видит это и спускается следом, тоже без противогаза. Через минуту в колодце уже двое.", {"спускается", "следом,", "двое."}, 0, c_second),
 ("Оба погибли. Спасатель стал второй жертвой — так в колодцах бывает очень часто.", {"второй", "жертвой"}, 0, c_loss),
 ("Как должно быть. Работа в колодце — газоопасная: только по наряду-допуску и бригадой не меньше трёх человек.", {"газоопасная:", "трёх"}, 1, c_right),
 ("Перед спуском — замер газоанализатором. Кислорода меньше восемнадцати процентов — без противогаза спускаться нельзя.", {"замер", "восемнадцати", "нельзя."}, 1, c_measure),
 ("В колодце работают только в шланговом или изолирующем противогазе, со спасательным поясом и сигнальной верёвкой.", {"противогазе,", "верёвкой."}, 1, c_mask),
 ("Внизу — один человек. Наблюдающий наверху держит сигнальную верёвку и следит за сигналами.", {"один", "Наблюдающий"}, 1, c_observer),
 ("В противогазе — не больше пятнадцати минут, потом не меньше пятнадцати минут отдыха на свежем воздухе.", {"пятнадцати", "минут,"}, 1, c_timer),
 ("Если человеку внизу плохо — не прыгай за ним! Поднимай за верёвку. Спускаться на помощь — только в изолирующем противогазе.", {"не", "прыгай", "верёвку."}, 2, c_rescue),
 ("Замерь, прежде чем спуститься. Сохрани и перешли бригаде.", {"Замерь,", "Сохрани"}, 2, c_end),
]
CSTG = ["КАК ПРОИЗОШЛА ТРАГЕДИЯ", "КАК ДОЛЖНО БЫТЬ", "ГЛАВНОЕ ПРАВИЛО"]
CDUR = [dur_of(s[0]) for s in CS]
if os.environ.get("VTIMING"):
    import json as _j; CDUR = _j.load(open(os.environ["VTIMING"]))["durs"]

def chead(img, si, stage):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 60, W - 40, 250), 36, fill=(20, 30, 50, 215))
    d.text((76, 120), "РАБОТЫ В КОЛОДЦЕ", font=F(48), fill=WHITE, anchor="lm")
    d.text((76, 192), CSTG[stage], font=F(38), fill=RED if stage == 0 else ORANGE, anchor="lm")
    frac = (si + 1) / len(CS)
    d.rounded_rectangle((780, 110, 1000, 130), 10, fill=(70, 80, 100))
    d.rounded_rectangle((780, 110, 780 + 220 * frac, 130), 10, fill=ORANGE)
    d.text((W // 2, 1860), "ГАЗОВИК · @gazovik_engineer", font=F(34), fill=(255, 255, 255, 200), anchor="mm", stroke_width=2, stroke_fill=(20, 30, 50))

def cfr(si, t):
    global shaft_bg_c
    if shaft_bg_c is None: shaft_bg_c = shaft_bg()
    text, acc, stage, fn = CS[si]; dur = CDUR[si]
    img = Image.new("RGBA", (W, H)); fn(img, t, UBG)
    chead(img, si, stage); caption2(img, text, acc, t, dur)
    fd = 0.15; a = min(1, t / fd, (dur - t) / fd)
    if si == 0: a = min(1, (dur - t) / fd)
    if si == len(CS) - 1: a = min(1, t / fd)
    if a < 1: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - a)))))
    return img.convert("RGB")

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "info": print(len(CS), round(sum(CDUR), 1))
    elif m == "still":
        for a in sys.argv[2:]:
            si, t = a.split(":"); cfr(int(si), float(t)).save(f"cs_{int(si):02d}_{t}.jpg", quality=85)
    elif m == "scene":
        si = int(sys.argv[2]); out = f"kol2_sc{si:02d}"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for n in range(int(round(CDUR[si] * FPS))):
            p.stdin.write(cfr(si, n / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(out + ".tmp.mp4", out + ".mp4")
        else: sys.exit(1)
