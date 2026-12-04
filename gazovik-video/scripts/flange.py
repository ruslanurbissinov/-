import sys, os, math, subprocess
os.environ.setdefault("FAST", "1")
_a = sys.argv; sys.argv = ["x", "lib"]
from voda import *
sys.argv = _a
from PIL import Image, ImageDraw

FLC, FLD2, FLL = (150, 156, 166), (105, 110, 120), (195, 200, 208)   # flange steel
PIPEC = (235, 200, 40); PIPED = (200, 165, 25)
GSK = (70, 120, 95)
NUTC = (90, 95, 105)
LVL = [(120, 125, 135), (240, 200, 70), (240, 140, 40), (60, 175, 80)]   # 0, 30, 60, 100 %
SEQ = [1, 5, 3, 7, 2, 6, 4, 8]
FC = (540, 410)

def bolt_xy(n, r=225):
    a = math.radians(-90 + (n - 1) * 45)
    return FC[0] + r * math.cos(a), FC[1] + r * math.sin(a)

# ---------- front view ----------
def front(img, t, lv, active=None, path=(), nums=True, spin=0.0, glow_all=False):
    r = big_region(); d = D2(r); cx, cy = FC
    d.ell((cx - 310, cy - 310, cx + 310, cy + 310), FLD2)
    d.ell((cx - 300, cy - 300, cx + 300, cy + 300), FLC)
    d.ell((cx - 170, cy - 170, cx + 170, cy + 170), FLL)          # raised face
    d.ell((cx - 120, cy - 120, cx + 120, cy + 120), (55, 58, 66))   # bore
    for i in range(len(path) - 1):
        x0, y0 = bolt_xy(path[i]); x1, y1 = bolt_xy(path[i + 1])
        d.line([(x0, y0), (x1, y1)], ORANGE + (170,), 6)
    for n in range(1, 9):
        x, y = bolt_xy(n); L = lv[n - 1]
        rot0 = math.radians(30 + (spin * 360 if n == active else 0))
        pts = [(x + 40 * math.cos(rot0 + k * math.pi / 3), y + 40 * math.sin(rot0 + k * math.pi / 3)) for k in range(6)]
        d.poly(pts, LVL[L])
        d.ell((x - 18, y - 18, x + 18, y + 18), (70, 72, 80))
        if n == active or glow_all:
            d.ell((x - 56, y - 56, x + 56, y + 56), None, outline=ORANGE, w=7)
    put_region(img, r)
    if nums:
        dd = ImageDraw.Draw(img)
        for n in range(1, 9):
            x, y = bolt_xy(n, 352)
            on = n == active
            dd.ellipse((x - 30, RY + y - 30, x + 30, RY + y + 30), fill=ORANGE if on else (20, 30, 50))
            dd.text((x, RY + y), str(n), font=F(36), fill=WHITE, anchor="mm")

def gauge(img, pct, a=1.0, label="момент"):
    if a <= 0: return
    cx, cy, R = 975, 575, 88
    d = ImageDraw.Draw(img); A = int(255 * a)
    d.ellipse((cx - R - 12, cy - R - 12, cx + R + 12, cy + R + 12), fill=(250, 250, 248, int(245 * a)), outline=(20, 30, 50, A), width=5)
    d.arc((cx - 72, cy - 72, cx + 72, cy + 72), 135, 405, fill=(210, 210, 215, A), width=18)
    col = LVL[1] if pct <= 30 else LVL[2] if pct <= 60 else LVL[3]
    if pct > 0: d.arc((cx - 72, cy - 72, cx + 72, cy + 72), 135, 135 + 270 * pct / 100, fill=col + (A,), width=18)
    d.text((cx, cy), f"{int(pct)} %", font=F(40), fill=DARK + (A,), anchor="mm")
    d.text((cx, cy + R + 30), label, font=F(24), fill=DARK + (A,), anchor="mm")

# ---------- side view ----------
def side(img, t, e=0.0, gasket="old", gk=0.0, bolts_out=0.0, clean=0.0, leak=0.0, misalign=0.0, nuts_on=1.0):
    """e: flange separation 0..1; gasket: old/new/none; gk: gasket animation 0..1"""
    r = big_region(); d = D2(r); cy = 420
    dx = 150 * e
    # left pipe + flange
    d.rect((0, cy - 75, 330, cy + 75), PIPEC); d.rect((0, cy - 75, 330, cy - 55), (250, 225, 90))
    d.poly([(300, cy - 75), (360, cy - 120), (360, cy + 120), (300, cy + 75)], FLD2)
    d.rect((360, cy - 255, 420, cy + 255), FLC, 6); d.rect((420, cy - 125, 432, cy + 125), FLL, 2)
    # right flange + pipe
    my = 40 * misalign
    x0 = 458 + dx
    d.rect((x0, cy - 125 + my, x0 + 12, cy + 125 + my), FLL, 2); d.rect((x0 + 12, cy - 255 + my, x0 + 72, cy + 255 + my), FLC, 6)
    d.poly([(x0 + 72, cy - 120 + my), (x0 + 132, cy - 75 + my), (x0 + 132, cy + 75 + my), (x0 + 72, cy + 120 + my)], FLD2)
    d.rect((x0 + 132, cy - 75 + my, 1080, cy + 75 + my), PIPEC); d.rect((x0 + 132, cy - 75 + my, 1080, cy - 55 + my), (250, 225, 90))
    # gasket
    if gasket == "old":
        gx = 432 + dx * 0.5; gy = cy + gk * 520
        d.rect((gx, gy - 130, gx + 14, gy + 130), (60, 70, 62), 3)
        if gk > 0:
            d.line([(gx - 40, gy - 60), (gx + 54, gy + 60)], RED, 10); d.line([(gx + 54, gy - 60), (gx - 40, gy + 60)], RED, 10)
    elif gasket == "new":
        gx = 432 + dx * 0.5; gy = cy - (1 - gk) * 420
        d.rect((gx, gy - 130, gx + 14, gy + 130), GSK, 3)
    # cleaning sparkle on faces
    if clean > 0:
        for k in range(6):
            q = (t * 1.5 + k / 6) % 1; y = cy - 120 + q * 240
            d.ell((424 - 6, y - 6, 424 + 6, y + 6), (255, 255, 255, int(255 * clean)))
            d.ell((x0 + 6 - 6, y + 20 - 6, x0 + 6 + 6, y + 20 + 6), (255, 255, 255, int(255 * clean)))
    # bolts (top and bottom)
    bo = 420 * bolts_out
    for by in (cy - 200, cy + 200):
        d.rect((320 - bo, by - 13, 565 + dx * 0.0 - bo, by + 13), (175, 180, 190), 4)
        for x in range(330, 560, 10): d.line([(x - bo, by - 13), (x - bo + 5, by + 13)], (140, 145, 155), 2)
        d.rect((300 - bo, by - 30, 342 - bo, by + 30), NUTC, 6)              # bolt head
        if nuts_on > 0:
            nx = 530 + dx + 120 * (1 - nuts_on)
            d.rect((nx, by - 30, nx + 40, by + 30), NUTC, 6)
    put_region(img, r)
    if leak > 0:
        gas(img, 445 + 0, RY + cy - 140, t, n=5, spread=60, rise=200)

def card_list(img, t, items, y0=520):
    d = ImageDraw.Draw(img)
    for i, s in enumerate(items):
        q = ease((t - 0.3 - i * 0.45) / 0.3)
        if q <= 0: continue
        y = y0 + i * 150
        d.rounded_rectangle((70, y - 55, W - 70, y + 55), 30, fill=(255, 255, 255, int(240 * q)), outline=BLUE + (int(255 * q),), width=5)
        d.ellipse((100, y - 30, 160, y + 30), fill=GREEN + (int(255 * q),))
        d.line([(115, y), (127, y + 14), (148, y - 14)], fill=WHITE, width=8)
        d.text((190, y), s, font=F(42), fill=DARK + (int(255 * q),), anchor="lm")

# ---------- scenes ----------
def steps(t, t0, dt, n=8):
    k = int((t - t0) / dt) if t >= t0 else -1
    return max(-1, min(n - 1, k))

def f_hook(img, t, bg):
    img.alpha_composite(bg)
    side(img, t, leak=1)
    put_name(img, t, "ФЛАНЕЦ ТРАВИТ?", "чаще всего виновата неправильная затяжка", RED)
    chip(img, t, "утечка по прокладке", 1.0)

def f_safety(img, t, bg):
    img.alpha_composite(bg)
    put_name(img, t, "ПЕРЕД РАЗБОРКОЙ", "газоопасная работа — только по наряду-допуску", RED)
    card_list(img, t, ["участок отключён", "давление сброшено", "газ вытеснен, замер", "наряд-допуск выдан"])

def f_loosen(img, t, bg):
    img.alpha_composite(bg)
    k = steps(t, 0.5, 0.38)
    lv = [3] * 8
    for i in range(k + 1): lv[SEQ[i] - 1] = 0
    act = SEQ[k] if 0 <= k < 8 else None
    front(img, t, lv, act, SEQ[:k + 1], spin=-(t * 2 % 1))
    put_name(img, t, "ОСЛАБЛЯЕМ КРЕСТ-НАКРЕСТ", "постепенно, а не по кругу", BLUE)

def f_open(img, t, bg):
    img.alpha_composite(bg)
    bo = ease(t / 1.0); e = ease((t - 1.0) / 0.8); gk = ease((t - 2.0) / 0.9)
    side(img, t, e=e, gasket="old", gk=gk, bolts_out=bo, nuts_on=1 - bo)
    put_name(img, t, "РАЗВОДИМ ФЛАНЦЫ", "старая прокладка — только в утиль", BLUE)

def f_clean(img, t, bg):
    img.alpha_composite(bg)
    side(img, t, e=1, gasket="none", clean=ease((t - 0.3) / 0.3), bolts_out=1, nuts_on=0)
    put_name(img, t, "ЗЕРКАЛА ФЛАНЦЕВ", "чистые, без рисок, вмятин и остатков прокладки", BLUE)
    chip(img, t, "осмотр уплотнительных поверхностей", 1.2)

def f_gasket(img, t, bg):
    img.alpha_composite(bg)
    gk = ease(t / 1.2); e = 1 - ease((t - 1.6) / 0.9)
    mis = 1 - ease((t - 1.4) / 0.8)
    side(img, t, e=e, gasket="new", gk=gk, bolts_out=1, nuts_on=0, misalign=mis * 0.5)
    put_name(img, t, "НОВАЯ ПРОКЛАДКА", "строго по центру, фланцы соосно", GREEN)

def f_bolts(img, t, bg):
    img.alpha_composite(bg)
    bo = 1 - ease(t / 1.2); nu = ease((t - 1.3) / 0.9)
    side(img, t, e=0, gasket="new", gk=1, bolts_out=bo, nuts_on=nu)
    put_name(img, t, "СМАЗКА И НАЖИВЛЕНИЕ", "резьбу смазать, гайки завернуть рукой", BLUE)

def f_scheme(img, t, bg):
    img.alpha_composite(bg)
    k = steps(t, 0.5, 0.5)
    act = SEQ[k] if k >= 0 else None
    front(img, t, [0] * 8, act, SEQ[:k + 1])
    put_name(img, t, "СХЕМА КРЕСТ-НАКРЕСТ", "1 → 5 → 3 → 7 → 2 → 6 → 4 → 8", ORANGE)

def f_pass(p, pct):
    def s(img, t, bg):
        img.alpha_composite(bg)
        k = steps(t, 0.5, 0.36)
        lv = [p - 1] * 8
        for i in range(k + 1): lv[SEQ[i] - 1] = p
        act = SEQ[k] if 0 <= k < 8 and t < 0.5 + 8 * 0.36 else None
        front(img, t, lv, act, SEQ[:k + 1], spin=(t * 3 % 1) * 0.15)
        put_name(img, t, f"{p}-Й ПРОХОД — {pct} %", "по той же схеме крест-накрест" if p > 1 else "лёгкое прижатие, без перекоса", LVL[p] if p < 3 else GREEN)
        gauge(img, pct * ease((t - 0.2) / 0.6), 1.0, "динамометр. ключ" if p == 3 else "от нормы момента")
    return s

def f_circle(img, t, bg):
    img.alpha_composite(bg)
    k = steps(t, 0.4, 0.36)
    order = list(range(1, 9))
    act = order[k] if 0 <= k < 8 and t < 0.4 + 8 * 0.36 else None
    front(img, t, [3] * 8, act, order[:k + 1], glow_all=t > 0.4 + 8 * 0.36)
    put_name(img, t, "КОНТРОЛЬНЫЙ КРУГ", "100 %, пока гайки не перестанут доворачиваться", GREEN)
    gauge(img, 100, 1.0, "по кругу")

def f_check(img, t, bg):
    img.alpha_composite(bg)
    side(img, t)
    put_name(img, t, "ПРОВЕРКА ГЕРМЕТИЧНОСТИ", "мыльная эмульсия или газоанализатор", GREEN)
    d = ImageDraw.Draw(img)
    for k in range(7):                                   # soap film on the joint
        y = RY + 420 - 120 + k * 40; x = 445 + 6 * math.sin(t * 4 + k)
        d.ellipse((x - 16, y - 16, x + 16, y + 16), outline=(120, 190, 240), width=4)
    q = ease((t - 1.0) / 0.4)
    if q > 0:
        d.rounded_rectangle((140, 1180, 940, 1280), 30, fill=GREEN + (int(235 * q),))
        d.text((540, 1230), "пузырей нет — герметично", font=F(36), fill=(255, 255, 255, int(255 * q)), anchor="mm")

def f_end(img, t, bg):
    img.alpha_composite(bg)
    p = ease(t / 0.4); d = ImageDraw.Draw(img)
    d.rounded_rectangle((60, 340, 1020, 760), 40, fill=YEL + (int(255 * p),))
    for i, s in enumerate(["А как у вас", "тянут фланцы?"]):
        d.text((W / 2, 470 + i * 120), s, font=F(74), fill=DARK + (int(255 * p),), anchor="mm")
    q = ease((t - 0.8) / 0.4)
    d.text((W / 2, 860), "Пишите в комментариях", font=F(48), fill=DARK + (int(255 * q),), anchor="mm")
    d.text((W / 2, 950), "@gazovik_engineer", font=F(52), fill=ORANGE + (int(255 * q),), anchor="mm")

FS = [
 ("Фланец травит после ремонта? Чаще всего виновата неправильная затяжка.", {"травит", "неправильная", "затяжка."}, 0, f_hook),
 ("Перед разборкой: участок отключён, давление сброшено, газ вытеснен, наряд-допуск выдан.", {"отключён,", "сброшено,", "наряд-допуск"}, 1, f_safety),
 ("Болты ослабляем постепенно и крест-накрест, а не по кругу.", {"крест-накрест,"}, 1, f_loosen),
 ("Разводим фланцы. Старую прокладку — в утиль: она одноразовая.", {"Старую", "прокладку", "одноразовая."}, 1, f_open),
 ("Зеркала фланцев чистим и осматриваем: без рисок, вмятин и остатков прокладки.", {"Зеркала", "рисок,", "вмятин"}, 2, f_clean),
 ("Новую прокладку ставим строго по центру, фланцы сводим соосно, без перекоса.", {"Новую", "по", "центру,", "соосно,"}, 2, f_gasket),
 ("Резьбу смазываем, болты вставляем, гайки наживляем рукой.", {"смазываем,", "рукой."}, 2, f_bolts),
 ("Затяжка крест-накрест: один, пять, три, семь, два, шесть, четыре, восемь.", {"крест-накрест:"}, 3, f_scheme),
 ("Первый проход — тридцать процентов момента.", {"тридцать", "процентов"}, 3, f_pass(1, 30)),
 ("Второй проход — шестьдесят процентов, по той же схеме.", {"шестьдесят", "процентов,"}, 3, f_pass(2, 60)),
 ("Третий проход — полный момент динамометрическим ключом.", {"полный", "момент"}, 3, f_pass(3, 100)),
 ("И контрольный круг по часовой, пока гайки не перестанут доворачиваться.", {"контрольный", "круг"}, 3, f_circle),
 ("После пуска газа — проверка мыльной эмульсией или газоанализатором.", {"мыльной", "эмульсией", "газоанализатором."}, 4, f_check),
 ("А как у вас тянут фланцы? Пишите в комментариях.", {"тянут", "фланцы?"}, 4, f_end),
]
FSTG = ["ПОЧЕМУ ТЕЧЁТ", "РАЗБОРКА", "ПОДГОТОВКА К СБОРКЕ", "ПРАВИЛЬНАЯ ЗАТЯЖКА", "ПРОВЕРКА"]
FMIN = [3.6, 4.0, 4.0, 3.6, 3.6, 3.6, 3.4, 5.0, 3.9, 3.9, 3.9, 3.9, 3.6, 3.2]
FDUR = [max(dur_of(s[0]), m) for s, m in zip(FS, FMIN)]

def fhead(img, si, stage):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 60, W - 40, 250), 36, fill=(20, 30, 50, 215))
    d.text((76, 120), "ФЛАНЕЦ: РАЗБОРКА И ЗАТЯЖКА", font=F(44), fill=WHITE, anchor="lm")
    d.text((76, 192), FSTG[stage], font=F(36), fill=ORANGE, anchor="lm")
    frac = (si + 1) / len(FS)
    d.rounded_rectangle((780, 180, 1000, 200), 10, fill=(70, 80, 100))
    d.rounded_rectangle((780, 180, 780 + 220 * frac, 200), 10, fill=ORANGE)
    d.text((W // 2, 1860), "ГАЗОВИК · @gazovik_engineer", font=F(34), fill=(255, 255, 255, 200), anchor="mm", stroke_width=2, stroke_fill=(20, 30, 50))

def ffr(si, t):
    text, acc, stage, fn = FS[si]; dur = FDUR[si]
    img = Image.new("RGBA", (W, H)); fn(img, t, UBG)
    fhead(img, si, stage); caption2(img, text, acc, t, dur)
    fd = 0.12
    a = min(1 if si == 0 else min(1, t / fd), 1 if si == len(FS) - 1 else min(1, (dur - t) / fd))
    if a < 1: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - a)))))
    return img.convert("RGB")

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "info": print(len(FS), round(sum(FDUR), 1), FDUR)
    elif m == "still":
        for a in sys.argv[2:]:
            si, t = a.split(":"); ffr(int(si), float(t)).save(f"fs_{int(si):02d}_{t}.jpg", quality=85)
    elif m == "scene":
        si = int(sys.argv[2]); out = f"fl_sc{si:02d}"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for n in range(int(round(FDUR[si] * FPS))):
            p.stdin.write(ffr(si, n / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(out + ".tmp.mp4", out + ".mp4")
        else: sys.exit(1)
