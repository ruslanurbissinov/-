import sys, os, math, subprocess
os.environ.setdefault("FAST", "1")
_a = sys.argv; sys.argv = ["x", "lib"]
from experts import *
sys.argv = _a
from PIL import Image, ImageDraw

GZs = scaled(GZ, 560); GZu = scaled(GZ_UP, 560); ESs = scaled(ESK, 560)

def room():
    bg = grad((70, 78, 92), (52, 58, 70))
    im = big(W, H); d = D2(im)
    d.rect((0, 1290, W, H), (60, 62, 66))
    for x in range(0, W, 120): d.line([(x, 1290), (x - 60, H)], (70, 72, 78), 3)
    d.rect((80, 380, 300, 460), (230, 200, 40), 8); d.text((190, 420), "ЩИТОВАЯ", 30, DARK)
    for y in (560, 640): d.line([(0, y), (W, y)], (85, 92, 108), 4)
    bg.alpha_composite(im.resize((W, H), Image.LANCZOS))
    return bg
RBG = room()

def cabinet(img, t, door=0.0, smoke=0.0, sticker=0.0, web=False):
    r = big(W, H); d = D2(r)
    x0, y0, x1, y1 = 600, 520, 1010, 1290
    d.rect((x0, y0, x1, y1), (150, 155, 165), 10); d.rect((x0 + 20, y0 + 20, x1 - 20, y1 - 20), (40, 44, 52), 6)
    # contactor inside
    cx, cy = 805, 860
    d.rect((cx - 130, cy - 120, cx + 130, cy + 140), (25, 25, 28), 12)
    for k in (-80, 0, 80):
        d.rect((cx + k - 26, cy - 190, cx + k + 26, cy - 110), (35, 30, 28), 6)
        d.ell((cx + k - 14, cy - 170, cx + k + 14, cy - 142), (255, 110 + int(60 * math.sin(t * 9 + k)), 30))
    for k in (-60, 20, 90):
        d.ell((cx + k - 40, cy - 40, cx + k + 30, cy + 30), (15, 15, 15))
    for k in (-80, 0, 80): d.line([(cx + k, cy + 140), (cx + k, y1 - 30)], (120, 90, 60), 10)
    if web:
        for k in range(5): d.line([(x0 + 20, y0 + 20), (x0 + 20 + 160 * math.cos(k * 0.38), y0 + 20 + 160 * math.sin(k * 0.38))], (200, 200, 205), 2)
        for rr in (50, 95, 140): d.arc((x0 + 20 - rr, y0 + 20 - rr, x0 + 20 + rr, y0 + 20 + rr), 0, 90, (200, 200, 205), 2)
    # door (swings left, gets narrower)
    dw = (x1 - x0) * (1 - door * 0.85)
    d.rect((x0, y0, x0 + dw, y1), (170, 175, 185), 10, outline=(120, 125, 135), w=4)
    if dw > 120:
        d.poly([(x0 + dw / 2 - 50, 700), (x0 + dw / 2 + 50, 700), (x0 + dw / 2, 610)], (240, 200, 40))
        d.text((x0 + dw / 2, 675), "!", 50, DARK)
    if sticker > 0:
        sx, sy = x0 + max(dw, 140) / 2, 1000
        d.rect((sx - 150, sy - 55, sx + 150, sy + 55), (250, 250, 240, int(255 * sticker)), 6, outline=(200, 40, 30, int(255 * sticker)), w=4)
        d.text((sx, sy - 18), "ПОСЛЕДНЕЕ ТО:", 26, (40, 40, 48, int(255 * sticker)))
        d.text((sx, sy + 22), "2009 г.", 38, (200, 40, 30, int(255 * sticker)))
    img.alpha_composite(r.resize((W, H), Image.LANCZOS))
    if smoke > 0:
        dd = ImageDraw.Draw(img)
        for k in range(10):
            q = (t * 0.45 + k / 10) % 1
            x = 805 + 90 * math.sin(k * 2.1 + t) ; y = 700 - q * 420; rr = 40 + q * 90
            dd.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(95, 95, 100, int(150 * smoke * (1 - q))))

def say(img, t, text, px, py, t0=0.2, side="up", w=520, col=WHITE):
    q = ease((t - t0) / 0.3)
    if q <= 0: return
    d = ImageDraw.Draw(img); f = F(36)
    words = text.split(); lines = []; cur = ""
    for wd in words:
        if d.textlength((cur + " " + wd).strip(), font=f) > w - 50: lines.append(cur); cur = wd
        else: cur = (cur + " " + wd).strip()
    lines.append(cur)
    h = 50 * len(lines) + 40
    bx = max(30, min(W - w - 30, px - w / 2)); by = py - h - 40
    A_ = int(255 * q)
    d.polygon([(px - 20, by + h - 4), (px + 20, by + h - 4), (px, py)], fill=col + (A_,))
    d.rounded_rectangle((bx, by, bx + w, by + h), 30, fill=col + (A_,), outline=(20, 30, 50, A_), width=4)
    d.polygon([(px - 17, by + h - 6), (px + 17, by + h - 6), (px, py - 6)], fill=col + (A_,))
    for i, ln in enumerate(lines):
        d.text((bx + w / 2, by + 40 + i * 50), ln, font=f, fill=DARK + (A_,), anchor="mm")

def stamp_txt(img, t, s, x, y, t0, col=RED, ang=-12, sz=72):
    q = pop((t - t0) / 0.35) if t > t0 else 0
    if q <= 0: return
    f = F(int(sz)); tmp = Image.new("RGBA", (900, 220)); dd = ImageDraw.Draw(tmp)
    w = dd.textlength(s, font=f)
    dd.rounded_rectangle((450 - w / 2 - 30, 40, 450 + w / 2 + 30, 180), 20, outline=col, width=10)
    dd.text((450, 110), s, font=f, fill=col, anchor="mm")
    tmp = tmp.rotate(ang, expand=False, resample=Image.BICUBIC)
    sc = max(0.01, q); tmp = tmp.resize((int(900 * sc), int(220 * sc)))
    img.alpha_composite(tmp, (int(x - tmp.width / 2), int(y - tmp.height / 2)))

def egg(img, t, x, y, a):
    if a <= 0: return
    d = ImageDraw.Draw(img); A_ = int(255 * a)
    pts = [(x + 70 * math.cos(k / 12 * 2 * math.pi) * (1 + 0.15 * math.sin(k * 1.7)), y + 40 * math.sin(k / 12 * 2 * math.pi) * (1 + 0.15 * math.cos(k * 2.3))) for k in range(12)]
    d.polygon(pts, fill=(250, 250, 245, A_)); d.ellipse((x - 24, y - 22, x + 20, y + 18), fill=(250, 190, 30, A_))
    for k in range(3):
        q = (t * 1.2 + k / 3) % 1; xx = x - 40 + k * 40; yy = y - 40 - q * 60
        d.arc((xx - 8, yy - 12, xx + 8, yy + 12), 270, 90, fill=(230, 230, 235, int(A_ * (1 - q))), width=4)

# ---------- scenes ----------
def z_hook(img, t, bg):
    img.alpha_composite(bg); cabinet(img, t)
    paste(img, ESs, 250, 1300); paste(img, GZs, 470, 1300)
    say(img, t, "Глянь контактор, там ЧУТЬ-ЧУТЬ подгорело", 230, 760, 0.3)
    put_name(img, t, "«ЧУТЬ-ЧУТЬ»", "будни КС · немного сатиры", ORANGE)

def z_open(img, t, bg):
    img.alpha_composite(bg)
    door = ease((t - 0.4) / 0.8)
    cabinet(img, t, door, smoke=ease((t - 0.9) / 0.5))
    jump = -40 * max(0, math.sin(min(1, max(0, (t - 1.1) / 0.4)) * math.pi))
    paste(img, GZu if t > 1.1 else GZs, 430, 1300 + jump)
    if t > 1.2:
        d = ImageDraw.Draw(img); d.ellipse((470, 790, 500, 830), fill=(120, 190, 240)); d.polygon([(472, 800), (498, 800), (485, 770)], fill=(120, 190, 240))
    stamp_txt(img, t, "КХЕ-КХЕ", 300, 560, 1.4, (90, 90, 100), 8, 60)

def z_close(img, t, bg):
    img.alpha_composite(bg)
    cabinet(img, t, 1.0, smoke=0.5)
    egg(img, t, 805, 680, ease((t - 1.3) / 0.4))
    stamp_txt(img, t, "ЧУТЬ-ЧУТЬ?!", 540, 470, 0.4, RED, -10, 80)
    paste(img, GZs, 300, 1300)

def z_sticker(img, t, bg):
    img.alpha_composite(bg)
    cabinet(img, t, 0.0, sticker=ease((t - 0.4) / 0.4), web=True)
    paste(img, GZs, 330, 1300)
    say(img, t, "Ну хоть паутина свежая…", 330, 720, 1.4)

def z_call(img, t, bg):
    img.alpha_composite(bg)
    cabinet(img, t, 1.0, smoke=0.3)
    paste(img, GZu, 300, 1300)
    say(img, t, "Ага, тут не чуть-чуть, тут шашлык!", 300, 720, 0.2, w=460)
    d = ImageDraw.Draw(img)
    q = ease((t - 1.6) / 0.3)
    if q > 0:
        d.rounded_rectangle((560, 330, 1040, 560), 30, fill=(230, 245, 230, int(250 * q)), outline=(40, 120, 60, int(255 * q)), width=4)
        d.text((800, 370), "Ескендир-ага 📞".replace(" 📞", ""), font=F(32), fill=(40, 120, 60, int(255 * q)), anchor="mm")
        for i, s in enumerate(["Нормально. Наждачкой", "пройдись — и в работу!"]):
            d.text((800, 440 + i * 50), s, font=F(34), fill=DARK + (int(255 * q),), anchor="mm")

def z_no(img, t, bg):
    img.alpha_composite(bg)
    cabinet(img, t, 1.0, smoke=0.2)
    paste(img, GZs, 300, 1300)
    stamp_txt(img, t, "НЕТ!", 540, 760, 0.3, RED, -8, 140)

def z_serious(img, t, bg):
    img.alpha_composite(bg)
    put_name(img, t, "А ЕСЛИ СЕРЬЁЗНО", "подгоревший контактор — сигнал, а не мелочь", RED)
    d = ImageDraw.Draw(img)
    items = ["обесточить и вывесить плакат", "проверить отсутствие напряжения", "контакты — менять, не шкурить", "искать причину нагрева"]
    for i, s in enumerate(items):
        q = ease((t - 0.4 - i * 0.45) / 0.3)
        if q <= 0: continue
        y = 560 + i * 150
        d.rounded_rectangle((70, y - 55, W - 70, y + 55), 30, fill=(255, 255, 255, int(240 * q)), outline=BLUE + (int(255 * q),), width=5)
        d.ellipse((100, y - 30, 160, y + 30), fill=GREEN + (int(255 * q),))
        d.line([(115, y), (127, y + 14), (148, y - 14)], fill=WHITE, width=8)
        d.text((190, y), s, font=F(40), fill=DARK + (int(255 * q),), anchor="lm")

def z_cause(img, t, bg):
    img.alpha_composite(bg)
    put_name(img, t, "ПОЧЕМУ ГОРЯТ КОНТАКТЫ", "три частые причины", BLUE)
    d = ImageDraw.Draw(img)
    for i, (s, sub) in enumerate([("слабая затяжка", "контакт греется"), ("перегрузка", "ток выше номинала"), ("износ", "контактор отслужил своё")]):
        q = ease((t - 0.4 - i * 0.5) / 0.3)
        if q <= 0: continue
        y = 580 + i * 190
        d.rounded_rectangle((70, y - 70, W - 70, y + 70), 30, fill=(255, 255, 255, int(240 * q)), outline=ORANGE + (int(255 * q),), width=5)
        d.text((540, y - 22), s, font=F(48), fill=DARK + (int(255 * q),), anchor="mm")
        d.text((540, y + 32), sub, font=F(32, False), fill=(90, 95, 110, int(255 * q)), anchor="mm")

def z_end(img, t, bg):
    img.alpha_composite(bg)
    p = ease(t / 0.4); d = ImageDraw.Draw(img)
    d.rounded_rectangle((60, 340, 1020, 760), 40, fill=YEL + (int(255 * p),))
    for i, s in enumerate(["А что самое «чуть-чуть»", "находили вы?"]):
        d.text((W / 2, 470 + i * 120), s, font=F(62), fill=DARK + (int(255 * p),), anchor="mm")
    q = ease((t - 0.8) / 0.4)
    d.text((W / 2, 860), "Пишите в комментариях", font=F(48), fill=WHITE + (int(255 * q),), anchor="mm")
    d.text((W / 2, 950), "@gazovik_engineer", font=F(52), fill=ORANGE + (int(255 * q),), anchor="mm")

SS = [
 ("Ескендир-ага: «Глянь контактор, там чуть-чуть подгорело».", {"чуть-чуть"}, z_hook, 3.6),
 ("Открываю шкаф…", {"шкаф…"}, z_open, 3.0),
 ("Чуть-чуть. На нём уже можно жарить яичницу.", {"Чуть-чуть.", "яичницу."}, z_close, 3.6),
 ("А на дверце бирка: последнее ТО — 2009 год.", {"2009"}, z_sticker, 3.6),
 ("Звоню Ескендир-ага. Ответ гениальный: «Наждачкой пройдись — и в работу».", {"гениальный:", "Наждачкой"}, z_call, 4.4),
 ("Нет. Нет. И ещё раз нет.", {"Нет."}, z_no, 2.4),
 ("А если серьёзно: обесточить, проверить отсутствие напряжения, контакты менять, а не шкурить.", {"обесточить,", "менять,"}, z_serious, 4.6),
 ("И главное — найти причину: слабая затяжка, перегрузка или износ.", {"причину:"}, z_cause, 4.0),
 ("А что самое «чуть-чуть» находили вы? Пишите в комментариях.", {"«чуть-чуть»"}, z_end, 3.4),
]
SDUR = [max(dur_of(s[0]), s[3]) for s in SS]
SS2 = [(s[0], s[1], 0, s[2]) for s in SS]

def zhead(img):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 60, W - 40, 250), 36, fill=(20, 30, 50, 215))
    d.text((76, 120), "БУДНИ КС", font=F(48), fill=WHITE, anchor="lm")
    d.text((76, 192), "САТИРА · НЕ ПОВТОРЯТЬ", font=F(36), fill=ORANGE, anchor="lm")
    d.text((W // 2, 1860), "ГАЗОВИК · @gazovik_engineer", font=F(34), fill=(255, 255, 255, 200), anchor="mm", stroke_width=2, stroke_fill=(20, 30, 50))

def zfr(si, t):
    text, acc, fn, _ = SS[si]; dur = SDUR[si]
    img = Image.new("RGBA", (W, H)); fn(img, t, RBG)
    zhead(img); caption2(img, text, acc, t, dur)
    fd = 0.12
    a = min(1 if si == 0 else min(1, t / fd), 1 if si == len(SS) - 1 else min(1, (dur - t) / fd))
    if a < 1: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - a)))))
    return img.convert("RGB")

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "info": print(len(SS), round(sum(SDUR), 1))
    elif m == "still":
        for a in sys.argv[2:]:
            si, t = a.split(":"); zfr(int(si), float(t)).save(f"zs_{int(si):02d}_{t}.jpg", quality=85)
    elif m == "scene":
        si = int(sys.argv[2]); out = f"sat_sc{si:02d}"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for n in range(int(round(SDUR[si] * FPS))):
            p.stdin.write(zfr(si, n / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(out + ".tmp.mp4", out + ".mp4")
        else: sys.exit(1)
