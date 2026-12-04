import sys, os, math, subprocess
_a = sys.argv; sys.argv = ["x", "lib"]
from ukpg import *
sys.argv = _a
from PIL import Image, ImageDraw

ROCK, CAP, SOIL = (225, 190, 120), (150, 150, 160), (160, 120, 80)

def pumpjack(d, x, y, t):
    a = math.sin(t * 2.0) * 0.35
    d.rect((x - 20, y - 160, x + 20, y), (90, 90, 100))
    L = 190
    d.line([(x - L * math.cos(a), y - 170 + L * math.sin(a)), (x + L * math.cos(a), y - 170 - L * math.sin(a))], (230, 160, 40), 22)
    hx, hy = x + L * math.cos(a), y - 170 - L * math.sin(a)
    d.ell((hx - 30, hy - 30, hx + 30, hy + 30), (230, 160, 40))
    d.line([(hx + 20, hy), (hx + 20, y + 40)], DARK, 5)
    d.rect((x - 120, y - 10, x + 240, y + 10), (90, 90, 100))

def s_intro(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    d.rect((0, 520, 1080, 800), SOIL)
    pumpjack(d, 240, 520, t)
    d.text((260, 650), "нефть — насосом", 36, WHITE)
    wellhead(d, 800, 480, t)
    for i in range(8):
        ph = (t * 0.6 + i / 8) % 1
        d.ell((800 - 40 + 25 * math.sin(i + t), 100 - ph * 140 - 40, 800 + 40 + 25 * math.sin(i + t), 100 - ph * 140 + 40), FL + (int(220 * (1 - ph)),))
    d.text((800, 650), "газ — сам", 36, WHITE)
    put_region(img, r)
    put_name(img, t, "ДОБЫЧА ГАЗА", "путь газа · этап 1", BLUE)

def pores(d, x0, y0, x1, y1, t, gas=True, seed=1):
    import random
    rnd = random.Random(seed)
    for i in range(int((x1 - x0) * (y1 - y0) / 2600)):
        x = rnd.uniform(x0 + 15, x1 - 15); y = rnd.uniform(y0 + 15, y1 - 15); rr = rnd.uniform(10, 20)
        d.ell((x - rr, y - rr, x + rr, y + rr), (250, 240, 215))
        if gas and rr > 12: dot(d, x + 3 * math.sin(t * 2 + i), y, 6, FLD)

def s_sponge(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    q = ease((t - 2.5) / 0.5)
    if q < 1:
        d.ell((300, 150, 780, 450), (40, 40, 50, int(255 * (1 - q))))
        d.line([(380, 200), (700, 400)], RED + (int(255 * (1 - q)),), 22); d.line([(380, 400), (700, 200)], RED + (int(255 * (1 - q)),), 22)
        d.text((540, 520), "не пещера", 44, RED)
    if q > 0:
        d.rect((90, 80, 990, 620), ROCK + (int(255 * q),), 30)
        if q > 0.5: pores(d, 90, 80, 990, 620, t)
        if q > 0.9: d.text((540, 680), "газ — в порах породы, как вода в губке", 36, DARK)
    put_region(img, r)
    put_name(img, t, "ГДЕ ЖИВЁТ ГАЗ", "пласт-коллектор", BLUE)

def layers(d, t, cap_hl=False):
    d.rect((0, 40, 1080, 200), SOIL); d.rect((0, 200, 1080, 300), (190, 160, 110))
    d.rect((0, 300, 1080, 400), CAP if not cap_hl else (130, 130, 150)); d.rect((0, 400, 1080, 640), ROCK)
    pores(d, 0, 400, 1080, 640, t, seed=3); d.rect((0, 640, 1080, 760), (120, 110, 100))

def s_cap(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    layers(d, t, True)
    d.text((540, 350), "ПОКРЫШКА — глина, соль", 40, WHITE)
    d.text((540, 600), "газ под давлением", 36, DARK)
    for k in range(5):
        x = 140 + k * 200; off = 8 * math.sin(t * 4 + k)
        arrow(d, x, 460 + off, x, 405 + off, RED, 10)
    put_region(img, r)
    put_name(img, t, "ГАЗ ЗАПЕРТ", "покрышка не выпускает", (110, 110, 130))

def s_drill(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    layers(d, t)
    dep = ease(t / 3.5)
    y1 = 40 + 560 * dep
    d.rect((510, 0, 570, y1), (150, 150, 160)); d.rect((525, 0, 555, y1), (80, 80, 90))
    d.poly([(510, y1), (570, y1), (540, y1 + 40)], (230, 160, 40))
    for k, s in enumerate(["0", "1 км", "2 км", "3 км", "4 км", "5 км"]):
        y = 40 + k * 112; d.line([(900, y), (940, y)], DARK, 4); d.text((990, y), s, 30, DARK)
    put_region(img, r)
    put_name(img, t, "СКВАЖИНА", "обсадные трубы + цемент", BLUE)
    chip(img, t, "глубина — до 5 км и больше", 1.5)

def s_rise(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    layers(d, t)
    d.rect((500, 0, 580, 600), (150, 150, 160)); d.rect((520, 0, 560, 600), (210, 230, 245))
    for i in range(14):
        ph = (t * 0.7 + i / 14) % 1
        dot(d, 540 + 8 * math.sin(i * 2), 600 - ph * 600, 9, FLD)
    for k in range(6):
        ph = (t * 0.5 + k / 6) % 1
        dot(d, 540 + (1 - ph) * (300 if k % 2 else -300), 520, 8, FLD)
    put_region(img, r)
    put_name(img, t, "ГАЗ ИДЁТ САМ", "его выталкивает пластовое давление", BLUE)

def s_tree(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    x, y = 540, 640
    d.rect((x - 30, y - 600, x + 30, y + 60), CASD)
    for k in range(4):
        yy = y - 540 + k * 130
        d.rect((x - 110, yy, x + 110, yy + 50), (120, 125, 138), 12)
        for sx in (-1, 1):
            d.ell((x + sx * 150 - 32, yy - 8, x + sx * 150 + 32, yy + 58), RED)
    d.rect((x + 110, y - 280, x + 330, y - 240), CAS)
    d.rect((x + 300, y - 300, x + 360, y - 220), (230, 160, 40), 10)
    d.ell((x - 300, y - 560, x - 200, y - 460), WHITE, outline=DARK, w=5)
    d.line([(x - 250, y - 510), (x - 250 + 35 * math.cos(-2.2 + 0.1 * math.sin(t)), y - 510 + 35 * math.sin(-2.2))], RED, 5)
    d.line([(x - 200, y - 510), (x - 30, y - 510)], DARK, 4)
    put_region(img, r)
    dd = ImageDraw.Draw(img)
    for txt, (lx, ly), t0 in [("задвижки", (120, 1180), 1.0), ("штуцер", (840, 760), 2.2), ("манометр", (140, 860), 3.2)]:
        q = ease((t - t0) / 0.4)
        if q <= 0: continue
        f = F(38); w = dd.textlength(txt, font=f)
        dd.rounded_rectangle((lx - 20, ly - 34, lx + w + 20, ly + 34), 30, fill=(255, 255, 255, int(235 * q)), outline=ORANGE + (int(255 * q),), width=5)
        dd.text((lx, ly), txt, font=f, fill=DARK + (int(255 * q),), anchor="lm")
    put_name(img, t, "ФОНТАННАЯ АРМАТУРА", "«ёлка» на устье скважины", RED)

def s_gather(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    box = (420, 520, 660, 700)
    wells = [(120, 120), (420, 90), (760, 110), (980, 250), (110, 380)]
    for (x, y) in wells:
        d.line([(x, y), (540, 610)], CAS, 18)
        d.rect((x - 14, y - 60, x + 14, y), CASD); d.rect((x - 34, y - 40, x + 34, y - 26), RED, 6)
        for i in range(3):
            ph = (t * 0.5 + i / 3) % 1; dot(d, x + (540 - x) * ph, y + (610 - y) * ph, 8, FLD)
    d.rect(box, BLUE, 20); d.text((540, 610), "УКПГ", 46, WHITE)
    put_region(img, r)
    put_name(img, t, "ШЛЕЙФЫ", "от скважин — на промысел", BLUE)

def s_kig(img, t, bg):
    img.alpha_composite(bg); d = ImageDraw.Draw(img)
    for i, (n, v, col, lab) in enumerate([("ГАЗ", 0.9, FL, "до 80–90 %"), ("НЕФТЬ", 0.45, (190, 120, 40), "обычно < 50 %")]):
        x = 290 + i * 500; q = ease((t - 0.5 - i * 1.2) / 1.0)
        d.rounded_rectangle((x - 130, 380, x + 130, 1180), 30, outline=(120, 120, 130), width=8)
        hh = 780 * v * q
        if hh > 2: d.rounded_rectangle((x - 118, 1170 - hh, x + 118, 1170), 24, fill=col)
        d.text((x, 1230), n, font=F(48), fill=DARK, anchor="mm")
        if q > 0.9: d.text((x, 1170 - hh + 50), lab, font=F(36), fill=WHITE, anchor="mm")
    put_name(img, t, "СКОЛЬКО МОЖНО ИЗВЛЕЧЬ", "коэффициент извлечения", BLUE)

def gauge(d, cx, cy, r, val):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WHITE, outline=DARK, width=10)
    for k in range(11):
        a = math.radians(140 + k * 26)
        d.line([(cx + (r - 30) * math.cos(a), cy + (r - 30) * math.sin(a)), (cx + (r - 10) * math.cos(a), cy + (r - 10) * math.sin(a))], fill=DARK, width=5)
    a = math.radians(140 + val * 260)
    d.line([(cx, cy), (cx + (r - 45) * math.cos(a), cy + (r - 45) * math.sin(a))], fill=RED, width=10)
    d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=DARK)

def s_drop(img, t, bg):
    img.alpha_composite(bg); d = ImageDraw.Draw(img)
    v = 0.85 - 0.7 * ease((t - 0.5) / 3.5)
    gauge(d, 540, 760, 300, v)
    d.text((540, 1120), "пластовое давление", font=F(44), fill=DARK, anchor="mm")
    put_name(img, t, "ДАВЛЕНИЕ ПАДАЕТ", "запасы расходуются", RED)

def s_dks(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    pipe_h(d, 20, 1060, 520)
    flow_dots_h(d, 20, 400, 520, t, speed=80, n=4)
    flow_dots_h(d, 680, 1060, 520, t, speed=320, n=5)
    d.rect((400, 300, 680, 560), (120, 125, 138), 20); d.poly([(380, 300), (540, 200), (700, 300)], (100, 105, 118))
    cx, cy = 540, 420
    for k in range(8):
        a = t * 3 + k * math.pi / 4
        d.rect((cx + 60 * math.cos(a) - 18, cy + 60 * math.sin(a) - 18, cx + 60 * math.cos(a) + 18, cy + 60 * math.sin(a) + 18), (230, 160, 40), 6)
    d.ell((cx - 55, cy - 55, cx + 55, cy + 55), (230, 160, 40)); d.ell((cx - 22, cy - 22, cx + 22, cy + 22), (120, 125, 138))
    d.text((200, 620), "медленно", 34, (120, 120, 120)); d.text((880, 620), "давление ↑", 34, ORANGE)
    put_region(img, r)
    put_name(img, t, "ДКС", "дожимная компрессорная станция", ORANGE)

def s_end1(img, t, bg):
    img.alpha_composite(bg)
    p = ease(t / 0.5)
    img.alpha_composite(Image.new("RGBA", (W, H), (20, 32, 60, int(230 * p))))
    d = ImageDraw.Draw(img)
    d.text((W / 2, 330), "ПУТЬ ГАЗА", font=F(84), fill=ORANGE + (int(255 * p),), anchor="mm")
    steps = ["1. Добыча  ✓", "2. Подготовка — УКПГ", "3. Магистраль и КС", "4. ГРС", "5. Сети и ГРП", "6. Потребитель"]
    for i, s in enumerate(steps):
        q = ease((t - 0.3 - i * 0.15) / 0.3)
        col = ORANGE if i == 0 else ((255, 255, 255) if i == 1 else (170, 180, 200))
        d.text((150, 460 + i * 90), s + ("  ← далее" if i == 1 else ""), font=F(48), fill=col + (int(255 * q),), anchor="lm")
    q = ease((t - 1.6) / 0.4)
    d.rounded_rectangle((240, 1040, 840, 1150), 55, fill=RED + (int(255 * q),))
    d.text((W / 2, 1095), "ПОДПИШИСЬ", font=F(56), fill=(255, 255, 255, int(255 * q)), anchor="mm")
    d.text((W / 2, 1220), "@gazovik_engineer", font=F(50), fill=ORANGE + (int(255 * q),), anchor="mm")

DS = [
 ("Нефть качают насосами, а газ выходит из-под земли сам. Как это работает? Путь газа, этап первый — добыча.", {"насосами,", "сам.", "добыча."}, 0, s_intro),
 ("Многие думают, что газ лежит под землёй в пещерах. Нет — он в порах горной породы, как вода в губке.", {"пещерах.", "порах", "губке."}, 0, s_sponge),
 ("Сверху пласт закрыт плотной покрышкой — глиной или солью. Газ заперт и находится под большим давлением.", {"покрышкой", "давлением."}, 0, s_cap),
 ("К пласту бурят скважину — от сотен метров до пяти километров и глубже. Её крепят обсадными трубами и цементом.", {"скважину", "пяти", "километров"}, 1, s_drill),
 ("Дальше газ поднимается сам по лифтовым трубам: его выталкивает пластовое давление.", {"сам", "пластовое", "давление."}, 1, s_rise),
 ("На устье стоит фонтанная арматура — «ёлка». Задвижки перекрывают скважину, штуцер регулирует поток, манометры показывают давление.", {"«ёлка».", "Задвижки", "штуцер"}, 1, s_tree),
 ("От скважин газ по шлейфам собирается на промысел — на установку подготовки.", {"шлейфам"}, 1, s_gather),
 ("Газ пласт отдаёт щедро: можно извлечь до 80–90 процентов запасов. У нефти обычно меньше половины.", {"80–90", "процентов"}, 2, s_kig),
 ("Но со временем пластовое давление падает, и газу уже не хватает сил идти дальше.", {"падает,"}, 2, s_drop),
 ("Тогда строят дожимную компрессорную станцию — ДКС. Она поднимает давление, и газ снова идёт по трубам.", {"ДКС."}, 2, s_dks),
 ("Следующий этап — подготовка: зачем газ сушат и чистят. Подпишись, чтобы не пропустить.", {"подготовка:", "Подпишись,"}, 2, s_end1),
]
DSTAGES = ["ГДЕ ГАЗ", "СКВАЖИНА", "ЖИЗНЬ МЕСТОРОЖДЕНИЯ"]
DDURS = [dur_of(s[0]) for s in DS]
if os.environ.get("VTIMING"):
    import json as _j; DDURS = _j.load(open(os.environ["VTIMING"]))["durs"]

def dheader(img, si, stage):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 60, W - 40, 250), 36, fill=(20, 30, 50, 215))
    d.text((76, 120), "ПУТЬ ГАЗА · ЭТАП 1", font=F(48), fill=WHITE, anchor="lm")
    d.text((76, 192), DSTAGES[stage], font=F(38), fill=ORANGE, anchor="lm")
    frac = (si + 1) / len(DS)
    d.rounded_rectangle((780, 110, 1000, 130), 10, fill=(70, 80, 100))
    d.rounded_rectangle((780, 110, 780 + 220 * frac, 130), 10, fill=ORANGE)
    d.text((W // 2, 1860), "ГАЗОВИК · @gazovik_engineer", font=F(34), fill=(255, 255, 255, 200), anchor="mm", stroke_width=2, stroke_fill=(20, 30, 50))

def dframe(si, t):
    text, acc, stage, fn = DS[si]; dur = DDURS[si]
    img = Image.new("RGBA", (W, H)); fn(img, t, UBG)
    dheader(img, si, stage); caption2(img, text, acc, t, dur)
    fd = 0.15; a = min(1, t / fd, (dur - t) / fd)
    if si == 0: a = min(1, (dur - t) / fd)
    if si == len(DS) - 1: a = min(1, t / fd)
    if a < 1: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - a)))))
    return img.convert("RGB")

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "info": print(len(DS), round(sum(DDURS), 1))
    elif m == "still":
        for a in sys.argv[2:]:
            si, t = a.split(":"); dframe(int(si), float(t)).save(f"dst_{int(si):02d}_{t}.jpg", quality=85)
    elif m == "scene":
        si = int(sys.argv[2]); out = f"dob_sc{si:02d}"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for n in range(int(round(DDURS[si] * FPS))):
            p.stdin.write(dframe(si, n / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(out + ".tmp.mp4", out + ".mp4")
        else: sys.exit(1)
