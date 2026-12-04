import sys, os, math, subprocess
os.environ.setdefault("FAST", "1")
_a = sys.argv; sys.argv = ["x", "lib"]
from voda import *
sys.argv = _a
from PIL import Image, ImageDraw

SIL, SILD, SILL = (178, 182, 188), (130, 134, 142), (210, 213, 218)
INT = (70, 74, 82)
SWB = (52, 44, 40)
GAS_Y = (235, 200, 40)
AX = (540, 430)
R_ANG = {"close": 205, "open": 335}           # roller directions (deg, screen coords)
RLOB = 92

def rot(cx, cy, pts, ang):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]

def lobe_ang(which, th, off=0):
    return (R_ANG["close"] - th + off) % 360 if which == "close" else (R_ANG["open"] + 90 - th) % 360

def press(which, th, off=0):
    la = lobe_ang("close" if which == "close" else "open", th, off if which == "close" else 0)
    diff = abs((la - R_ANG[which] + 180) % 360 - 180)
    return max(0.0, min(1.0, (18 - diff) / 8))

def cam(d, th, off, focus=None):
    cx, cy = AX
    for which, col in (("close", (190, 60, 50)), ("open", (60, 150, 80))):
        a = math.radians(lobe_ang(which, th, off if which == "close" else 0))
        pts = []
        for k in range(48):
            q = 2 * math.pi * k / 48
            dq = math.atan2(math.sin(q - a), math.cos(q - a))
            r = 56 + 30 * max(0, 1 - abs(dq) / 0.55)
            pts.append((cx + r * math.cos(q), cy + r * math.sin(q)))
        d.poly(pts, col if (focus in (None, which)) else (120, 120, 125))
    d.ell((cx - 30, cy - 30, cx + 30, cy + 30), SILL); d.ell((cx - 14, cy - 14, cx + 14, cy + 14), SILD)
    # position pointer on the axis
    a = math.radians(-90 - th)
    d.line([(cx, cy), (cx + 26 * math.cos(a), cy + 26 * math.sin(a))], DARK, 6)

def switch(d, which, p, glow=0):
    cx, cy = AX; ang = R_ANG[which]; a = math.radians(ang)
    rr = RLOB + 4 + 10 * p
    rx, ry = cx + rr * math.cos(a), cy + rr * math.sin(a)
    bx, by = cx + 215 * math.cos(a), cy + 215 * math.sin(a)          # body centre
    body = rot(bx, by, [(-80, -55), (80, -55), (80, 55), (-80, 55)], ang)
    d.poly(body, SWB)
    lab = rot(bx, by, [(-62, -32), (62, -32), (62, 32), (-62, 32)], ang)
    col = (180, 30, 40) if which == "close" else (30, 140, 70)
    d.poly(lab, col)
    # lever from body to roller
    lx, ly = cx + 140 * math.cos(a), cy + 140 * math.sin(a)
    d.line([(lx, ly), (rx, ry)], SILL, 7)
    d.ell((rx - 13, ry - 13, rx + 13, ry + 13), SILL, outline=SILD, w=3)
    # terminals with red lugs
    for k in (-35, 0, 35):
        tx, ty = rot(bx, by, [(-95, k)], ang)[0]
        d.ell((tx - 10, ty - 10, tx + 10, ty + 10), (200, 170, 80)); d.line([(tx, ty), rot(bx, by, [(-125, k * 1.2)], ang)[0]], (210, 40, 40), 9)
    if glow > 0:
        d.ell((rx - 32, ry - 32, rx + 32, ry + 32), None, outline=(255, 200, 60, int(255 * glow)), w=6)
    return bx, by

def box_top(img, t, th, off=0, focus=None, flash=True):
    r = big_region(); d = D2(r)
    d.rect((250, 70, 830, 650), SIL, 70); d.rect((262, 82, 818, 638), SILL, 62)
    for x, y in ((300, 120), (780, 120), (300, 600), (780, 600)): d.ell((x - 18, y - 18, x + 18, y + 18), SILD)
    d.ell((285, 105, 795, 615), SILD); d.ell((297, 117, 783, 603), INT)
    # wires bundle
    for k in range(5):
        rr = 214 - k * 9
        d.arc((540 - rr, 360 - rr, 540 + rr, 360 + rr), 35, 145, (20, 20, 24), 6)
    d.rect((515, 560, 565, 630), (20, 20, 24), 10)
    d.rect((500, 625, 580, 700), (60, 62, 68), 12)
    pc, po = press("close", th, off), press("open", th)
    cam(d, th, off, focus)
    labels = []
    for which, p in (("close", pc), ("open", po)):
        g = p * (0.6 + 0.4 * math.sin(t * 10)) if (flash and p > 0.6) else 0
        bx, by = switch(d, which, p, g); labels.append((which, bx, by))
    put_region(img, r)
    dd = ImageDraw.Draw(img)
    for which, bx, by in labels:
        dd.text((bx, RY + by), "CLOSE" if which == "close" else "OPEN", font=F(34), fill=WHITE, anchor="mm")
    return pc, po

def scada(img, state, a=1.0, t=0):
    if a <= 0: return
    d = ImageDraw.Draw(img); x0, y0 = 50, 1075
    d.rounded_rectangle((x0, y0, x0 + 420, y0 + 200), 24, fill=(18, 24, 36, int(240 * a)), outline=(90, 110, 140, int(255 * a)), width=4)
    d.text((x0 + 210, y0 + 34), "ЩИТ ОПЕРАТОРА", font=F(28), fill=(170, 185, 210, int(255 * a)), anchor="mm")
    col = {"closed": (225, 60, 50), "open": (60, 190, 90), "move": (250, 200, 40)}[state]
    if state == "move" and int(t * 3) % 2: col = (90, 80, 30)
    cx, cy = x0 + 90, y0 + 125
    d.polygon([(cx - 45, cy - 30), (cx, cy), (cx - 45, cy + 30)], fill=col + (int(255 * a),))
    d.polygon([(cx + 45, cy - 30), (cx, cy), (cx + 45, cy + 30)], fill=col + (int(255 * a),))
    txt = {"closed": "ЗАКРЫТ", "open": "ОТКРЫТ", "move": "В ДВИЖЕНИИ"}[state]
    d.text((x0 + 270, cy), txt, font=F(38 if state != "move" else 30), fill=col + (int(255 * a),), anchor="mm")

def inset_valve(img, th, a=1.0):
    if a <= 0: return
    cx, cy, R = 900, 1165, 105
    d = ImageDraw.Draw(img)
    d.ellipse((cx - R - 12, cy - R - 12, cx + R + 12, cy + R + 12), fill=(250, 250, 248, int(245 * a)), outline=(20, 30, 50, int(255 * a)), width=5)
    d.rectangle((cx - R, cy - 22, cx + R, cy + 22), fill=GAS_Y + (int(255 * a),))
    d.ellipse((cx - 62, cy - 62, cx + 62, cy + 62), fill=(150, 155, 165, int(255 * a)))
    ang = math.radians(90 - th)                   # bore: horizontal = open
    dx, dy = 60 * math.cos(ang), 60 * math.sin(ang)
    nx, ny = -math.sin(ang) * 20, math.cos(ang) * 20
    d.polygon([(cx - dx + nx, cy - dy + ny), (cx + dx + nx, cy + dy + ny), (cx + dx - nx, cy + dy - ny), (cx - dx - nx, cy - dy - ny)], fill=GAS_Y + (int(255 * a),))
    d.text((cx, cy + R + 34), "закрыт" if th < 3 else ("открыт" if th > 87 else f"кран {int(th)}°"), font=F(28), fill=DARK + (int(255 * a),), anchor="mm")

def inset_contact(img, closed, a=1.0, title="COM — NO"):
    if a <= 0: return
    cx, cy, R = 900, 1165, 105
    d = ImageDraw.Draw(img)
    d.ellipse((cx - R - 12, cy - R - 12, cx + R + 12, cy + R + 12), fill=(250, 250, 248, int(245 * a)), outline=(20, 30, 50, int(255 * a)), width=5)
    A = int(255 * a)
    d.line([(cx - 85, cy + 20), (cx - 40, cy + 20)], fill=DARK + (A,), width=7)
    d.line([(cx + 40, cy + 20), (cx + 85, cy + 20)], fill=DARK + (A,), width=7)
    d.ellipse((cx - 48, cy + 12, cx - 32, cy + 28), fill=DARK + (A,)); d.ellipse((cx + 32, cy + 12, cx + 48, cy + 28), fill=DARK + (A,))
    end = (cx + 40, cy + 14) if closed else (cx + 30, cy - 35)
    d.line([(cx - 40, cy + 20), end], fill=(GREEN if closed else RED) + (A,), width=8)
    d.text((cx, cy - 62), title, font=F(28), fill=DARK + (A,), anchor="mm")
    d.text((cx, cy + R + 34), "замкнут" if closed else "разомкнут", font=F(30), fill=(GREEN if closed else RED) + (A,), anchor="mm", stroke_width=1, stroke_fill=(20, 30, 50, A))

def tag(img, x, y, s, a=1.0, tx=None, ty=None):
    if a <= 0: return
    d = ImageDraw.Draw(img); f = F(30); w = d.textlength(s, font=f)
    tx = x if tx is None else tx; ty = y - 70 if ty is None else ty
    tx = max(w / 2 + 30, min(W - w / 2 - 30, tx))
    d.line([(x, y), (tx, ty)], fill=(20, 30, 50, int(230 * a)), width=3)
    d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=ORANGE + (int(255 * a),))
    d.rounded_rectangle((tx - w / 2 - 18, ty - 26, tx + w / 2 + 18, ty + 26), 22, fill=(20, 30, 50, int(225 * a)))
    d.text((tx, ty), s, font=f, fill=(255, 255, 255, int(255 * a)), anchor="mm")

# ---------- side view for the hook ----------
def side_view(img, t, glow):
    r = big_region(); d = D2(r)
    d.rect((0, 560, 1080, 650), GAS_Y); d.rect((0, 575, 1080, 585), (250, 225, 90))
    for x in (300, 780): d.rect((x - 18, 520, x + 18, 690), (215, 180, 30), 6)
    d.ell((340, 470, 740, 740), GAS_Y); d.ell((360, 490, 720, 720), (245, 210, 50))
    d.rect((515, 380, 565, 480), (150, 150, 158), 4)                  # stem
    d.rect((380, 230, 700, 390), (50, 100, 180), 20)                  # actuator
    d.rect((700, 270, 780, 350), (40, 85, 160), 10)
    for x in range(400, 690, 24): d.line([(x, 245), (x, 375)], (40, 85, 160), 4)
    d.rect((440, 120, 640, 232), SIL, 26); d.rect((452, 132, 628, 220), SILL, 20)   # switch box
    d.ell((505, 70, 575, 140), (240, 240, 240)); d.rect((535, 78, 545, 132), RED, 3)   # indicator dome
    d.rect((640, 160, 700, 190), (60, 62, 68), 8)
    if glow > 0:
        d.rect((420, 55, 660, 248), None, 30, outline=ORANGE + (int(255 * glow),), w=8)
    put_region(img, r)

# ---------- scenes ----------
def th_of(seq, t):
    """piecewise: list of (t_start, t_end, th0, th1)"""
    th = seq[0][2]
    for a, b, x0, x1 in seq:
        if t >= a: th = x0 + (x1 - x0) * ease(min(1, (t - a) / max(0.01, b - a)))
    return th

def k_hook(img, t, bg):
    img.alpha_composite(bg)
    side_view(img, t, ease((t - 1.0) / 0.4) * (0.6 + 0.4 * math.sin(t * 6)))
    put_name(img, t, "ЧТО ВНУТРИ?", "блок концевых выключателей привода крана", ORANGE)
    tag(img, 540, RY + 110, "блок концевиков", ease((t - 1.2) / 0.3), 830, RY + 60)

def k_open_box(img, t, bg):
    img.alpha_composite(bg)
    box_top(img, t, 0, flash=False)
    items = [(285, RY + 350, "микровыключатель CLOSE", 250, RY - 10 + 60),
             (795, RY + 350, "микровыключатель OPEN", 800, RY + 60 + 60),
             (AX[0], RY + AX[1] + 50, "кулачки на оси", 540, RY + AX[1] + 150),
             (540, RY + 640, "кабельный ввод", 820, RY + 700)]
    for i, (x, y, s, tx, ty) in enumerate(items):
        tag(img, x, y, s, ease((t - 0.6 - i * 0.5) / 0.3), tx, ty)

def k_axis(img, t, bg):
    img.alpha_composite(bg)
    th = 45 + 45 * math.sin(t * 1.6)
    box_top(img, t, th, flash=False)
    put_name(img, t, "КУЛАЧКИ НА ОСИ", "поворачиваются вместе со штоком крана", BLUE)
    inset_valve(img, th, ease((t - 0.4) / 0.4))

def k_close(img, t, bg):
    img.alpha_composite(bg)
    th = th_of([(0.3, 2.3, 60, 0)], t)
    box_top(img, t, th, focus="close")
    put_name(img, t, "КРАН ЗАКРЫТ", "кулачок CLS нажал ролик выключателя CLOSE", RED)
    inset_valve(img, th, 1.0)

def k_signal_closed(img, t, bg):
    img.alpha_composite(bg)
    box_top(img, t, 0, focus="close")
    put_name(img, t, "СИГНАЛ «ЗАКРЫТ»", "контакт замкнулся, сигнал ушёл на щит", RED)
    inset_contact(img, t > 0.6, 1.0)
    scada(img, "closed" if t > 0.6 else "move", ease((t - 0.3) / 0.3), t)

def k_open(img, t, bg):
    img.alpha_composite(bg)
    th = th_of([(0.2, 2.6, 0, 90)], t)
    pc, po = box_top(img, t, th, focus="open")
    put_name(img, t, "КРАН ОТКРЫТ", "кулачок OLS нажал выключатель OPEN", GREEN)
    inset_valve(img, th, 1.0)
    scada(img, "closed" if pc > 0.6 else ("open" if po > 0.6 else "move"), 1.0, t)

def k_move(img, t, bg):
    img.alpha_composite(bg)
    th = 45 + 30 * math.sin(t * 1.2)
    box_top(img, t, th, flash=False)
    put_name(img, t, "КРАН В ДВИЖЕНИИ", "оба выключателя отпущены", (200, 150, 0))
    inset_contact(img, False, 1.0, "OPEN и CLOSE")
    scada(img, "move", 1.0, t)

def k_motor(img, t, bg):
    img.alpha_composite(bg)
    th = th_of([(0.0, 1.6, 30, 0)], t)
    pc, _ = box_top(img, t, th, focus="close")
    put_name(img, t, "ЭЛЕКТРОПРИВОД", "концевик отключает двигатель в конце хода", BLUE)
    cx, cy, R = 900, 1165, 105
    d = ImageDraw.Draw(img); stop = pc > 0.6
    d.ellipse((cx - R - 12, cy - R - 12, cx + R + 12, cy + R + 12), fill=(250, 250, 248), outline=(20, 30, 50), width=5)
    d.ellipse((cx - 55, cy - 45, cx + 55, cy + 45), fill=(50, 100, 180)); d.text((cx, cy), "M", font=F(56), fill=WHITE, anchor="mm")
    if not stop:
        for k in range(3):
            a = t * 6 + k * 2.1; d.arc((cx - 80, cy - 70, cx + 80, cy + 70), math.degrees(a), math.degrees(a) + 40, fill=ORANGE, width=6)
    d.text((cx, cy + R + 34), "СТОП" if stop else "работает", font=F(34), fill=RED if stop else GREEN, anchor="mm", stroke_width=1, stroke_fill=(20, 30, 50))

def k_adjust(img, t, bg):
    img.alpha_composite(bg)
    off = -28 if t < 2.2 else -28 + 28 * ease((t - 2.2) / 1.2)
    pc, _ = box_top(img, t, 0, off=off, focus="close")
    bad = pc < 0.6
    put_name(img, t, "СБИЛСЯ КУЛАЧОК" if bad else "НАСТРОЕНО", "кран закрыт, а сигнала нет" if bad else "ослабить винт, довернуть до щелчка, затянуть", RED if bad else GREEN)
    scada(img, "move" if bad else "closed", 1.0, t)
    if 1.9 < t < 3.6:   # screwdriver
        d = ImageDraw.Draw(img); x, y = AX[0] + 10, RY + AX[1] - 10
        d.line([(x, y), (x + 160, y - 220)], fill=(220, 50, 40), width=26); d.line([(x, y), (x + 60, y - 80)], fill=(180, 185, 195), width=12)

def k_end(img, t, bg):
    img.alpha_composite(bg)
    p = ease(t / 0.4); d = ImageDraw.Draw(img)
    d.rounded_rectangle((60, 340, 1020, 760), 40, fill=YEL + (int(255 * p),))
    for i, s in enumerate(["Часто сбиваются", "концевики у вас?"]):
        d.text((W / 2, 470 + i * 120), s, font=F(72), fill=DARK + (int(255 * p),), anchor="mm")
    q = ease((t - 0.8) / 0.4)
    d.text((W / 2, 860), "Пишите в комментариях", font=F(48), fill=DARK + (int(255 * q),), anchor="mm")
    d.text((W / 2, 950), "@gazovik_engineer", font=F(52), fill=ORANGE + (int(255 * q),), anchor="mm")

KS = [
 ("Кран открыт или закрыт? Это знает маленькая коробка на приводе.", {"открыт", "закрыт?", "коробка"}, 0, k_hook),
 ("Снимаем крышку: внутри два микровыключателя, кулачки на оси и провода.", {"микровыключателя,", "кулачки"}, 1, k_open_box),
 ("Кулачки сидят на оси и поворачиваются вместе со штоком крана.", {"Кулачки", "штоком"}, 1, k_axis),
 ("Кран дошёл до упора «закрыто»: кулачок нажимает ролик выключателя CLOSE.", {"«закрыто»:", "CLOSE."}, 2, k_close),
 ("Контакт замыкается, и на щит оператора уходит сигнал «Закрыт».", {"замыкается,", "«Закрыт»."}, 2, k_signal_closed),
 ("Открываем кран: второй кулачок нажимает OPEN, и на щите — «Открыт».", {"OPEN,", "«Открыт»."}, 2, k_open),
 ("В пути оба выключателя отпущены: система видит, что кран в движении.", {"отпущены:", "движении."}, 2, k_move),
 ("В электроприводе эти же контакты останавливают двигатель в конце хода.", {"останавливают", "двигатель"}, 3, k_motor),
 ("Сбился кулачок — сигнал врёт. Ослабить винт, довернуть до щелчка, затянуть.", {"Сбился", "врёт.", "щелчка,"}, 3, k_adjust),
 ("А у вас часто сбиваются концевики? Пишите в комментариях.", {"концевики?"}, 3, k_end),
]
KSTG = ["ДЛЯ ЧЕГО НУЖЕН", "УСТРОЙСТВО", "ПРИНЦИП РАБОТЫ", "НА ПРАКТИКЕ"]
KDUR = [max(dur_of(s[0]), m) for s, m in zip(KS, [3.6, 4.6, 3.6, 3.8, 3.4, 3.8, 3.6, 3.4, 4.6, 3.2])]

def khead(img, si, stage):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 60, W - 40, 250), 36, fill=(20, 30, 50, 215))
    d.text((76, 120), "ЧТО ВНУТРИ? КОНЦЕВИКИ КРАНА", font=F(44), fill=WHITE, anchor="lm")
    d.text((76, 192), KSTG[stage], font=F(36), fill=ORANGE, anchor="lm")
    frac = (si + 1) / len(KS)
    d.rounded_rectangle((780, 180, 1000, 200), 10, fill=(70, 80, 100))
    d.rounded_rectangle((780, 180, 780 + 220 * frac, 200), 10, fill=ORANGE)
    d.text((W // 2, 1860), "ГАЗОВИК · @gazovik_engineer", font=F(34), fill=(255, 255, 255, 200), anchor="mm", stroke_width=2, stroke_fill=(20, 30, 50))

def kfr(si, t):
    text, acc, stage, fn = KS[si]; dur = KDUR[si]
    img = Image.new("RGBA", (W, H)); fn(img, t, UBG)
    khead(img, si, stage); caption2(img, text, acc, t, dur)
    fd = 0.12
    a = min(1 if si == 0 else min(1, t / fd), 1 if si == len(KS) - 1 else min(1, (dur - t) / fd))
    if a < 1: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - a)))))
    return img.convert("RGB")

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "info": print(len(KS), round(sum(KDUR), 1), KDUR)
    elif m == "still":
        for a in sys.argv[2:]:
            si, t = a.split(":"); kfr(int(si), float(t)).save(f"ks_{int(si):02d}_{t}.jpg", quality=85)
    elif m == "scene":
        si = int(sys.argv[2]); out = f"kv_sc{si:02d}"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for n in range(int(round(KDUR[si] * FPS))):
            p.stdin.write(kfr(si, n / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(out + ".tmp.mp4", out + ".mp4")
        else: sys.exit(1)
