import sys, os, math, subprocess
_a = sys.argv; sys.argv = ["x", "lib"]
from dobycha import *
sys.argv = _a
from PIL import Image, ImageDraw

PY, PYD = (245, 200, 30), (200, 150, 10)
GRASS = (150, 190, 100)

def ypipe(d, pts, w=34):
    d.line(pts, PYD, w + 10); d.line(pts, PY, w)

def support(d, x, y, fixed=False):
    if fixed:
        d.rect((x - 30, y, x + 30, y + 110), (110, 110, 120)); d.rect((x - 50, y - 30, x + 50, y + 10), (60, 60, 70), 6)
    else:
        d.rect((x - 16, y + 20, x + 16, y + 110), (150, 150, 160)); d.ell((x - 22, y - 2, x + 22, y + 34), (90, 90, 100))
    d.rect((x - 60, y + 110, x + 60, y + 130), (130, 120, 110))

def uloop(d, x0, x1, y, cx, top, flex):
    a = cx - 110 + flex; b = cx + 110 - flex
    ypipe(d, [(x0, y), (a, y), (a, top), (b, top), (b, y), (x1, y)])

def s_hook2(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    d.rect((0, 560, 1080, 800), GRASS)
    uloop(d, 0, 1080, 560, 540, 160, 6 * math.sin(t * 1.5))
    for x in (120, 300, 780, 960): support(d, x, 575)
    put_region(img, r)
    put_name(img, t, "ЗАЧЕМ ГАЗОПРОВОДУ «ГОРБЫ»?", "это не ошибка сварщика", ORANGE)
    paste(img, scaled(GZ_UP, 380), 930, 1300)

def s_yellow(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    ypipe(d, [(0, 400), (1080, 400)], 60)
    for x in (200, 540, 880): support(d, x, 430)
    put_region(img, r)
    put_name(img, t, "ЖЁЛТЫЙ = ГАЗ", "опознавательная окраска газопровода", PYD)

def s_expand(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    ph = 0.5 - 0.5 * math.cos(t * 1.4)
    L = 700 + 90 * ph
    d.rect((150, 300, 180, 520), (60, 60, 70))
    ypipe(d, [(180, 410), (180 + L, 410)], 56)
    d.line([(180 + 700, 470), (180 + 700, 520)], DARK, 4); d.line([(180 + L, 470), (180 + L, 520)], RED, 6)
    d.text((180 + 700 + 45 * ph, 560), f"+{int(84 * ph)} мм", 40, RED)
    T = -30 + 70 * ph
    d.rect((500, 60, 550, 280), WHITE, 22, outline=DARK, w=5); d.ell((490, 250, 560, 320), RED)
    d.rect((515, 280 - 200 * ph, 535, 280), RED)
    d.text((680, 190), f"{T:+.0f} °C", 48, RED if T > 0 else BLUE)
    put_region(img, r)
    put_name(img, t, "СТАЛЬ РАСТЁТ ОТ ТЕПЛА", "≈ 1,2 мм на метр на каждые 100 °C", RED)
    chip(img, t, "100 м трубы: −30 → +40 °C ≈ 8 см", 1.0)

def s_buckle(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    b = ease((t - 0.8) / 2.0)
    d.rect((80, 260, 120, 560), (60, 60, 70)); d.rect((960, 260, 1000, 560), (60, 60, 70))
    pts = [(120 + i * 8.4, 410 - 170 * b * math.sin(math.pi * i / 100)) for i in range(101)]
    ypipe(d, pts, 46)
    if b > 0.8:
        for k in range(5):
            a = t * 6 + k * 1.3; cx, cy = 540, 240
            d.line([(cx, cy), (cx + 60 * math.cos(a), cy + 60 * math.sin(a))], RED, 7)
    d.text((540, 620), "труба зажата с двух сторон", 38, DARK)
    put_region(img, r)
    put_name(img, t, "ЕСЛИ НЕ КОМПЕНСИРОВАТЬ", "выгиб · срыв с опор · трещины швов", RED)

def s_uflex(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    flex = 40 * math.sin(t * 1.4)
    d.rect((0, 580, 1080, 800), GRASS)
    uloop(d, 0, 1080, 560, 540, 160, flex)
    support(d, 90, 575, True); support(d, 990, 575, True)
    arrow(d, 250, 470, 380 + flex * 0.5, 470, RED, 10); arrow(d, 830, 470, 700 - flex * 0.5, 470, RED, 10)
    d.text((540, 90), "летом плечи сходятся, зимой расходятся" if True else "", 34, DARK)
    put_region(img, r)
    put_name(img, t, "П-ОБРАЗНЫЙ КОМПЕНСАТОР", "забирает удлинение трубы", ORANGE)

def s_supports(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    ph = 18 * math.sin(t * 1.4)
    ypipe(d, [(0, 400), (1080, 400)], 50)
    support(d, 100, 425, True)
    for k, x in enumerate((340, 580, 820)):
        support(d, x + ph * (k + 1) / 3, 425)
    arrow(d, 600, 300, 720, 300, ORANGE, 10); arrow(d, 600, 300, 480, 300, ORANGE, 10)
    d.text((170, 620), "неподвижная", 34, DARK); d.text((580, 620), "скользящие опоры", 34, DARK)
    put_region(img, r)
    put_name(img, t, "ОПОРЫ", "неподвижные держат, скользящие пускают", BLUE)

def s_bellows(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    s = 1 + 0.12 * math.sin(t * 1.6)
    w = 360 * s; x0 = 540 - w / 2
    ypipe(d, [(0, 400), (x0, 400)], 60); ypipe(d, [(x0 + w, 400), (1080, 400)], 60)
    n = 9
    for k in range(n):
        x = x0 + k * w / (n - 1)
        d.ell((x - 18, 260, x + 18, 540), (200, 205, 215), outline=(120, 125, 135), w=4)
    d.rect((x0 - 30, 300, x0, 500), (150, 150, 160), 6); d.rect((x0 + w, 300, x0 + w + 30, 500), (150, 150, 160), 6)
    put_region(img, r)
    put_name(img, t, "СИЛЬФОННЫЙ КОМПЕНСАТОР", "металлическая «гармошка»", BLUE)
    chip(img, t, "компактно · но нужен осмотр и замена", 1.2)

def s_compare(img, t, bg):
    img.alpha_composite(bg)
    card(img, t, "П-ОБРАЗНЫЙ", "дёшево · надёжно · без обслуживания", 330, 0.3, GREEN, 90)
    card(img, t, "МИНУС", "занимает место, больше сопротивление", 700, 2.5, RED, 90)

def s_arch(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    d.rect((0, 600, 1080, 800), (110, 110, 115)); d.rect((0, 560, 1080, 600), GRASS)
    for x in range(40, 1080, 140): d.rect((x, 690, x + 70, 702), WHITE)
    ypipe(d, [(0, 520), (300, 520), (300, 80), (780, 80), (780, 520), (1080, 520)], 40)
    x = -300 + ((t * 260) % 1700)
    d.rect((x, 420, x + 300, 640), (60, 110, 190), 14); d.rect((x + 300, 480, x + 400, 640), (60, 110, 190), 14)
    d.rect((x + 320, 500, x + 380, 560), (200, 230, 250), 6)
    for wx in (x + 60, x + 250, x + 350): d.ell((wx - 34, 610, wx + 34, 678), DARK)
    put_region(img, r)
    put_name(img, t, "АРКА НАД ПРОЕЗДОМ", "это уже не компенсатор — это проезд", BLUE)

def s_end2(img, t, bg):
    img.alpha_composite(bg)
    p = ease(t / 0.4)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((60, 330, 1020, 620), 40, fill=PY + (int(255 * p),))
    d.text((W / 2, 420), "Где видели", font=F(80), fill=DARK + (int(255 * p),), anchor="mm")
    d.text((W / 2, 530), "такие «горбы»?", font=F(80), fill=DARK + (int(255 * p),), anchor="mm")
    q = ease((t - 0.8) / 0.4)
    d.text((W / 2, 700), "Пишите в комментариях 👇".replace(" 👇", ""), font=F(54), fill=DARK + (int(255 * q),), anchor="mm")
    d.text((W / 2, 790), "@gazovik_engineer", font=F(54), fill=ORANGE + (int(255 * q),), anchor="mm")
    paste(img, scaled(VK, 440), 540, 1300 + 3 * math.sin(t * 3))

GSC = [
 ("Видели у газопроводов такие «горбы»? Это не ошибка сварщика. Объясняем.", {"«горбы»?", "не", "ошибка"}, 0, s_hook2),
 ("Сначала — почему труба жёлтая: так окрашивают газопроводы, чтобы их сразу было видно.", {"жёлтая:"}, 0, s_yellow),
 ("Сталь от тепла удлиняется. Сто метров трубы от зимних минус тридцати до летних плюс сорока вырастают примерно на восемь сантиметров.", {"удлиняется.", "восемь", "сантиметров."}, 1, s_expand),
 ("Если трубу зажать с двух сторон, её выгнет, сорвёт с опор или порвёт сварной шов.", {"выгнет,", "порвёт"}, 1, s_buckle),
 ("Поэтому делают П-образный компенсатор. Его плечи немного сходятся летом и расходятся зимой — и забирают удлинение.", {"П-образный", "компенсатор."}, 2, s_uflex),
 ("Между компенсаторами — неподвижные опоры. На остальных опорах труба свободно скользит.", {"неподвижные", "скользит."}, 2, s_supports),
 ("Есть и сильфонные компенсаторы — металлическая «гармошка». Они компактные, но их нужно осматривать и со временем менять.", {"сильфонные", "«гармошка»."}, 2, s_bellows),
 ("А П-образный — это просто изогнутая труба: дёшево, надёжно и без обслуживания. Минус один — занимает место.", {"дёшево,", "надёжно", "место."}, 2, s_compare),
 ("А высокие арки над въездами — другая история: под газопроводом должна пройти машина.", {"арки", "машина."}, 3, s_arch),
 ("А где вы видели такие «горбы»? Пишите в комментариях.", {"«горбы»?", "Пишите"}, 3, s_end2),
]
GSTG = ["ГАЗОПРОВОД", "ПОЧЕМУ", "КАК РЕШАЮТ", "БОНУС"]
GDR = [dur_of(s[0]) for s in GSC]
if os.environ.get("VTIMING"):
    import json as _j; GDR = _j.load(open(os.environ["VTIMING"]))["durs"]

def ghead(img, si, stage):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 60, W - 40, 250), 36, fill=(20, 30, 50, 215))
    d.text((76, 120), "ГАЗОВИК ОБЪЯСНЯЕТ", font=F(48), fill=WHITE, anchor="lm")
    d.text((76, 192), GSTG[stage], font=F(38), fill=ORANGE, anchor="lm")
    frac = (si + 1) / len(GSC)
    d.rounded_rectangle((780, 110, 1000, 130), 10, fill=(70, 80, 100))
    d.rounded_rectangle((780, 110, 780 + 220 * frac, 130), 10, fill=ORANGE)
    d.text((W // 2, 1860), "ГАЗОВИК · @gazovik_engineer", font=F(34), fill=(255, 255, 255, 200), anchor="mm", stroke_width=2, stroke_fill=(20, 30, 50))

def gfr(si, t):
    text, acc, stage, fn = GSC[si]; dur = GDR[si]
    img = Image.new("RGBA", (W, H)); fn(img, t, UBG)
    ghead(img, si, stage); caption2(img, text, acc, t, dur)
    fd = 0.15; a = min(1, t / fd, (dur - t) / fd)
    if si == 0: a = min(1, (dur - t) / fd)
    if si == len(GSC) - 1: a = min(1, t / fd)
    if a < 1: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - a)))))
    return img.convert("RGB")

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "info": print(len(GSC), round(sum(GDR), 1))
    elif m == "still":
        for a in sys.argv[2:]:
            si, t = a.split(":"); gfr(int(si), float(t)).save(f"gb_{int(si):02d}_{t}.jpg", quality=85)
    elif m == "scene":
        si = int(sys.argv[2]); out = f"gorb_sc{si:02d}"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for n in range(int(round(GDR[si] * FPS))):
            p.stdin.write(gfr(si, n / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(out + ".tmp.mp4", out + ".mp4")
        else: sys.exit(1)
