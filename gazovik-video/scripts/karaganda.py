import sys, os, math, subprocess
os.environ.setdefault("FAST", "1")
_a = sys.argv; sys.argv = ["x", "lib"]
from hart import *
sys.argv = _a
from PIL import Image, ImageDraw

def winter_bg():
    bg = grad((40, 70, 140), (120, 150, 200))
    d = ImageDraw.Draw(bg)
    d.rectangle((0, 1150, W, 1350), fill=(235, 240, 248))
    for x in range(40, W, 160):
        d.rectangle((x, 1020, x + 110, 1150), fill=(210, 200, 185)); d.polygon([(x - 10, 1020), (x + 55, 960), (x + 120, 1020)], fill=(170, 60, 50))
        d.rectangle((x + 40, 1060, x + 70, 1090), fill=(255, 220, 120))
    return bg

def snow(img, t):
    d = ImageDraw.Draw(img)
    for i in range(60):
        x = (i * 97 + 30 * math.sin(t + i)) % W; y = (i * 151 + t * 120) % 1350
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(255, 255, 255, 200))

def k_hook2(img, t, bg):
    img.alpha_composite(winter_bg()); snow(img, t)
    put_name(img, t, "≈ 5 000 ДОМОВ", "Караганда получила доступ к газу", BLUE)
    d = ImageDraw.Draw(img); q = pop((t - 0.8) / 0.4)
    if q > 0:
        d.rounded_rectangle((140, 560, 940, 860), 40, fill=(255, 255, 255, int(235 * q)), outline=ORANGE, width=8)
        d.text((540, 650), "Как газ дошёл", font=F(64), fill=DARK + (int(255 * q),), anchor="mm")
        d.text((540, 750), "до их плиты?", font=F(64), fill=ORANGE + (int(255 * q),), anchor="mm")

def k_nums(img, t, bg):
    img.alpha_composite(winter_bg()); snow(img, t)
    card(img, t, "201,1 км", "газопроводов построено", 300, 0.3, BLUE, 110)
    card(img, t, "48", "пунктов редуцирования — ГРП и ГРПШ", 630, 1.2, ORANGE, 120)
    card(img, t, "4 940", "частных домов — доступ к газу", 960, 2.1, GREEN, 120)

def k_social(img, t, bg):
    img.alpha_composite(bg); d = ImageDraw.Draw(img)
    items = [("🏫", "школа"), ("🧸", "5 детсадов"), ("✚", "медучреждения"), ("🕌", "мечеть"), ("🏋", "спортсекции")]
    labels = ["школа", "5 детсадов", "медучреждения", "мечеть", "спортсекции"]
    for i, s in enumerate(labels):
        p = pop((t - 0.4 - i * 0.35) / 0.35)
        if p <= 0: continue
        x = 300 + (i % 2) * 480; y = 560 + (i // 2) * 260
        if i == 4: x = 540
        d.rounded_rectangle((x - 200 * p, y - 90 * p, x + 200 * p, y + 90 * p), 40, fill=WHITE, outline=BLUE, width=6)
        d.text((x, y), s, font=F(int(38 * p) + 1), fill=DARK, anchor="mm")
    put_name(img, t, "СОЦИАЛЬНЫЕ ОБЪЕКТЫ", "тоже на газе", GREEN)

def k_path(img, t, bg):
    chain_art(2, 4)(img, t, bg)

def k_grpsh(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    d.rect((330, 60, 750, 640), (245, 200, 30), 20, outline=DARK, w=8)
    d.rect((360, 100, 720, 600), (250, 235, 170), 10)
    pipe_h(d, 20, 360, 500); pipe_h(d, 720, 1060, 300)
    pipe_v(d, 450, 300, 500); pipe_h(d, 450, 720, 300)
    reg_symbol(d, 540, 300, BLUE)
    for (x, v, lab) in ((150, 0.85, "до 1,2 МПа"), (930, 0.2, "низкое")):
        d.ell((x - 70, 40, x + 70, 180), WHITE, outline=DARK, w=6)
        a = math.radians(140 + v * 260); d.line([(x, 110), (x + 50 * math.cos(a), 110 + 50 * math.sin(a))], RED, 7)
        d.text((x, 220), lab, 32, DARK)
    flow_dots_h(d, 20, 360, 500, t, speed=320, n=4); flow_dots_h(d, 720, 1060, 300, t, speed=140, n=4)
    d.text((540, 700), "ГРПШ", 56, DARK)
    put_region(img, r)
    put_name(img, t, "ЧТО ТАКОЕ ГРПШ", "шкафной пункт редуцирования газа", ORANGE)

def k_connect(img, t, bg):
    img.alpha_composite(bg)
    bullets(img, t, ["сети введены в эксплуатацию", "договор с газовой службой", "проект и монтаж в доме", "пуск газа и инструктаж"], 520, 0.6, 0.5)
    put_name(img, t, "КАК ПОДКЛЮЧИТЬСЯ", "только через газовую службу", BLUE)

def k_heat(img, t, bg):
    img.alpha_composite(bg)
    card(img, t, "НЕ СПЕШИТЕ", "не отключайте старое отопление,", 330, 0.3, RED, 110)
    card(img, t, "ПОКА ДОМ", "официально не подключён к газу", 720, 1.8, ORANGE, 110)

def k_safety(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    detector(d, 300, 200, "CH₄", t, alarm=False, s=1.4)
    detector(d, 780, 200, "CO", t, alarm=False, s=1.4)
    put_region(img, r)
    bullets(img, t, ["датчики газа и CO", "тяга и чистый дымоход", "запах газа — 104"], 900, 0.8, 0.5)
    put_name(img, t, "ГАЗ В ДОМЕ — ЭТО ОТВЕТСТВЕННОСТЬ", "", GREEN)

def k_end2(img, t, bg):
    img.alpha_composite(bg)
    p = ease(t / 0.4); d = ImageDraw.Draw(img)
    d.rounded_rectangle((60, 340, 1020, 760), 40, fill=YEL + (int(255 * p),))
    for i, s in enumerate(["Ваш район", "уже на газе?"]):
        d.text((W / 2, 470 + i * 120), s, font=F(80), fill=DARK + (int(255 * p),), anchor="mm")
    q = ease((t - 0.8) / 0.4)
    d.text((W / 2, 860), "Пишите в комментариях", font=F(48), fill=DARK + (int(255 * q),), anchor="mm")
    d.text((W / 2, 950), "@gazovik_engineer", font=F(52), fill=ORANGE + (int(255 * q),), anchor="mm")
    d.text((W / 2, 1030), "по данным QazaqGaz", font=F(30, False), fill=(110, 110, 110, int(255 * q)), anchor="mm")
    paste(img, scaled(GZ_UP, 300), 540, 1320)

QS = [
 ("Около пяти тысяч домов в Караганде получили доступ к природному газу. Как газ дошёл до их плиты?", {"пяти", "тысяч", "плиты?"}, 0, k_hook2),
 ("Газифицированы микрорайоны Таугуль и Кунгей: построено 201 километр газопроводов, 48 пунктов редуцирования, газ подведён к 4940 домам.", {"Таугуль", "Кунгей:", "4940"}, 0, k_nums),
 ("Газ провели и в социальные объекты: школу, пять детских садов, медучреждения, мечеть и спортсекции.", {"социальные", "объекты:"}, 0, k_social),
 ("Путь газа: магистраль, газораспределительная станция, сети — и пункты редуцирования у домов.", {"Путь", "газа:"}, 1, k_path),
 ("ГРПШ — шкафной газорегуляторный пункт. Он снижает давление в сети до низкого, безопасного для дома.", {"ГРПШ", "низкого,"}, 1, k_grpsh),
 ("Чтобы газ пришёл в дом, нужны договор, проект и монтаж — только через газовую службу.", {"только", "газовую", "службу."}, 2, k_connect),
 ("И главный совет: не отключайте старое отопление, пока дом официально не подключён к газу.", {"не", "отключайте"}, 2, k_heat),
 ("Газ в доме — это тепло и ответственность: датчики газа и угарного газа, чистый дымоход, а при запахе газа — 104.", {"ответственность:", "104."}, 2, k_safety),
 ("А ваш район уже на газе? Пишите в комментариях.", {"на", "газе?"}, 2, k_end2),
]
QSTG = ["НОВОСТИ · КАРАГАНДА", "КАК ГАЗ ДОХОДИТ ДО ДОМА", "СОВЕТ ГАЗОВИКА"]
QDUR = [dur_of(s[0]) for s in QS]

def qhead(img, si, stage):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 60, W - 40, 250), 36, fill=(20, 30, 50, 215))
    d.text((76, 120), "ГАЗОВИК · НОВОСТИ", font=F(48), fill=WHITE, anchor="lm")
    d.text((76, 192), QSTG[stage], font=F(36), fill=ORANGE, anchor="lm")
    frac = (si + 1) / len(QS)
    d.rounded_rectangle((780, 110, 1000, 130), 10, fill=(70, 80, 100))
    d.rounded_rectangle((780, 110, 780 + 220 * frac, 130), 10, fill=ORANGE)
    d.text((W // 2, 1860), "ГАЗОВИК · @gazovik_engineer", font=F(34), fill=(255, 255, 255, 200), anchor="mm", stroke_width=2, stroke_fill=(20, 30, 50))

def qfr(si, t):
    text, acc, stage, fn = QS[si]; dur = QDUR[si]
    img = Image.new("RGBA", (W, H)); fn(img, t, UBG)
    qhead(img, si, stage); caption2(img, text, acc, t, dur)
    fd = 0.15; a = min(1, t / fd, (dur - t) / fd)
    if si == 0: a = min(1, (dur - t) / fd)
    if si == len(QS) - 1: a = min(1, t / fd)
    if a < 1: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - a)))))
    return img.convert("RGB")

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "info": print(len(QS), round(sum(QDUR), 1))
    elif m == "still":
        for a in sys.argv[2:]:
            si, t = a.split(":"); qfr(int(si), float(t)).save(f"qs_{int(si):02d}_{t}.jpg", quality=85)
    elif m == "scene":
        si = int(sys.argv[2]); out = f"krg_sc{si:02d}"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for n in range(int(round(QDUR[si] * FPS))):
            p.stdin.write(qfr(si, n / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(out + ".tmp.mp4", out + ".mp4")
        else: sys.exit(1)
