import sys, os, math, subprocess
os.environ.setdefault("FAST", "1")
_a = sys.argv; sys.argv = ["x", "lib"]
from ukpg import *
sys.argv = _a
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

def recolor(sp, src_cols, dst):
    a = np.array(sp).astype(int)
    for c in src_cols:
        m = (np.abs(a[..., :3] - np.array(c)).sum(-1) < 40) & (a[..., 3] > 0)
        a[m, :3] = dst
    return Image.fromarray(a.astype(np.uint8), "RGBA")

BOSS = recolor(recolor(person(), [BLUE], (55, 58, 68)), [DBLUE], (35, 38, 45))
BOSS = recolor(BOSS, [ORANGE], (180, 40, 50))       # red "tie" stripes
ESK = VK
ESK_R = VK_ROPE

def night_bg():
    return grad((25, 32, 60), (45, 50, 80))

def head(sp, h):
    s = scaled(sp, h * 3); return s.crop((0, 0, s.width, int(s.height * 0.42)))

def s_board(img, t, bg):
    img.alpha_composite(bg); d = ImageDraw.Draw(img)
    d.rounded_rectangle((60, 470, 1020, 1280), 30, fill=(120, 90, 60), outline=(80, 60, 40), width=10)
    d.text((540, 520), "НАЧАЛЬНИКИ СТАНЦИИ", font=F(40), fill=WHITE, anchor="mm")
    hb = head(BOSS, 150)
    for i in range(5):
        p = pop((t - 0.2 - i * 0.25) / 0.3)
        if p <= 0: continue
        x = 140 + i * 180; y = 570
        d.rectangle((x - 70, y, x + 70, y + 170), fill=WHITE)
        h = hb.resize((max(1, int(130 * p)), max(1, int(hb.height * 130 / hb.width * p))))
        img.alpha_composite(h, (int(x - h.width / 2), y + 10))
        d.text((x, y + 200), f"{2016 + i * 2}", font=F(30), fill=WHITE, anchor="mm")
        if t > 1.8 + i * 0.15: d.line([(x - 70, y + 170), (x + 70, y)], fill=RED, width=8)
    q = pop((t - 2.6) / 0.4)
    if q > 0:
        x, y = 540, 860
        d.rectangle((x - 150 * q, y, x + 150 * q, y + 360 * q), fill=WHITE, outline=ORANGE, width=8)
        he = head(ESK, 330)
        he = he.resize((max(1, int(280 * q)), max(1, int(he.height * 280 / he.width * q))))
        img.alpha_composite(he, (int(x - he.width / 2), y + 20))
        d.text((x, y + 320 * q), "ЕСКЕНДИР АГА", font=F(int(34 * q) + 1), fill=DARK, anchor="mm")
    put_name(img, t, "5 НАЧАЛЬНИКОВ · 1 ЕСКЕНДИР АГА", "за десять лет", ORANGE)

def s_talk(img, t, bg):
    img.alpha_composite(bg); d = ImageDraw.Draw(img)
    paste(img, scaled(GZ, 620), 300, 1300 + 4 * math.sin(t * 3))
    paste(img, scaled(ESK, 660), 780, 1300 + 3 * math.sin(t * 3 + 1))
    q = pop((t - 0.8) / 0.4)
    if q > 0:
        d.rounded_rectangle((120, 330 + 0 * q, 760, 460), 40, fill=(255, 255, 255, int(240 * q)), outline=BLUE, width=6)
        d.text((440, 395), "Кто здесь главный?", font=F(52), fill=DARK + (int(255 * q),), anchor="mm")

def gpa(d, x, y, t, run=True, alarm=False):
    d.rounded_rectangle((x - 300, y - 200, x + 300, y + 120), 30, fill=(150, 156, 168), outline=(90, 95, 105), width=8)
    d.rectangle((x - 300, y + 120, x + 300, y + 160), fill=(90, 95, 105))
    cx, cy = x + 170, y - 40
    d.ellipse((cx - 80, cy - 80, cx + 80, cy + 80), fill=(220, 220, 225))
    a0 = t * 8 if run else 0.3
    for k in range(6):
        a = a0 + k * math.pi / 3
        d.line([(cx, cy), (cx + 70 * math.cos(a), cy + 70 * math.sin(a))], fill=(90, 95, 105), width=10)
    d.text((x - 130, y - 40), "ГПА", font=F(64), fill=WHITE, anchor="mm")
    if alarm and int(t * 3) % 2:
        d.ellipse((x - 290, y - 330, x - 210, y - 250), fill=RED)

def s_night(img, t, bg):
    img.alpha_composite(night_bg()); d = ImageDraw.Draw(img)
    gpa(d, 600, 800, t, run=False, alarm=True)
    if int(t * 3) % 2:
        img.alpha_composite(Image.new("RGBA", (W, H), (200, 0, 0, 40)))
    d = ImageDraw.Draw(img)
    d.text((880, 380), "03:00", font=F(70), fill=(255, 120, 120), anchor="mm")
    paste(img, scaled(BOSS, 560), 230, 1300)
    d.rounded_rectangle((250, 960, 360, 1030), 8, fill=(240, 240, 230), outline=DARK, width=4)
    d.line([(305, 965), (305, 1025)], fill=DARK, width=3)
    d.text((230, 680), "?", font=F(int(80 + 10 * math.sin(t * 5))), fill=YEL, anchor="mm")
    put_name(img, t, "АВАРИЙНЫЙ ОСТАНОВ", "новый начальник читает инструкцию", RED)

def s_listen(img, t, bg):
    img.alpha_composite(night_bg()); d = ImageDraw.Draw(img)
    gpa(d, 600, 800, t, run=False)
    for i in range(3):
        ph = (t * 0.8 + i / 3) % 1; r = 40 + ph * 160
        d.arc((640 - r, 720 - r, 640 + r, 720 + r), 200, 340, fill=(120, 200, 255, int(255 * (1 - ph))), width=7)
    paste(img, scaled(ESK, 600), 230, 1300)
    put_name(img, t, "ПОДШИПНИК", "Ескендир ага слышит по звуку", ORANGE)
    chip(img, t, "запуск через 20 минут", 2.0)

def s_morning(img, t, bg):
    img.alpha_composite(bg); d = ImageDraw.Draw(img)
    gpa(d, 620, 760, t, run=True)
    d.ellipse((880, 300, 1000, 420), fill=(255, 220, 120))
    paste(img, scaled(GZ_UP, 560), 220, 1300 + 6 * abs(math.sin(t * 4)))
    put_name(img, t, "ГПА В РАБОТЕ", "утро после аварии", GREEN)
    q = pop((t - 1.0) / 0.4)
    if q > 0:
        d.rounded_rectangle((60, 470, 860, 600), 40, fill=(255, 255, 255, int(240 * q)), outline=BLUE, width=6)
        d.text((460, 535), "Значит, всё на экспертах?", font=F(44), fill=DARK + (int(255 * q),), anchor="mm")

def s_boss_role(img, t, bg):
    img.alpha_composite(bg)
    paste(img, scaled(ESK, 520), 200, 1300 + 3 * math.sin(t * 3))
    bullets(img, t, ["запчасти", "люди", "бюджет", "время на ремонт"], 520, 1.5, 0.5, x0=430)
    put_name(img, t, "А РОЛЬ НАЧАЛЬНИКА?", "без него — «чинить голыми руками»", BLUE)

def s_bad(img, t, bg):
    img.alpha_composite(bg)
    card(img, t, "НЕ СЛУШАЕТ", "начальник не слушает тех, кто знает станцию", 330, 0.5, RED, 100)
    card(img, t, "УНОСИТ ЗНАНИЯ", "эксперт уходит — опыт уходит с ним", 720, 3.0, RED, 100)

def s_pass(img, t, bg):
    img.alpha_composite(bg); d = ImageDraw.Draw(img)
    paste(img, scaled(ESK, 600), 760, 1300)
    paste(img, scaled(GZ, 560), 300, 1300)
    ph = ease((t - 0.8) / 2.0)
    x = 680 - 300 * ph; y = 980 - 60 * math.sin(ph * math.pi)
    d.rounded_rectangle((x - 70, y - 50, x + 70, y + 50), 10, fill=(200, 60, 50), outline=DARK, width=4)
    d.text((x, y), "ОПЫТ", font=F(30), fill=WHITE, anchor="mm")
    put_name(img, t, "ЦЕНИТЬ НАДО ОБОИХ", "но опыт приказом не назначишь", ORANGE)

def s_q(img, t, bg):
    img.alpha_composite(bg)
    p = ease(t / 0.4)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((60, 340, 1020, 760), 40, fill=YEL + (int(255 * p),))
    for i, s in enumerate(["А у вас кого", "ценят больше?"]):
        d.text((W / 2, 460 + i * 120), s, font=F(84), fill=DARK + (int(255 * p),), anchor="mm")
    for i, (s, col) in enumerate([("👷 ЭКСПЕРТОВ".replace("👷 ", ""), BLUE), ("РУКОВОДИТЕЛЕЙ", (55, 58, 68))]):
        q = pop((t - 0.8 - i * 0.3) / 0.35)
        if q > 0: card(img, t, s, "пишите в комментариях", 820 + i * 0, 0.8 + i * 0.3, col, 80, 440) if False else None
    q = ease((t - 0.8) / 0.4)
    d.rounded_rectangle((90, 830, 520, 960), 40, fill=BLUE + (int(255 * q),)); d.text((305, 895), "ЭКСПЕРТОВ", font=F(48), fill=(255, 255, 255, int(255 * q)), anchor="mm")
    d.rounded_rectangle((560, 830, 990, 960), 40, fill=(55, 58, 68, int(255 * q))); d.text((775, 895), "РУКОВОДИТЕЛЕЙ", font=F(36), fill=(255, 255, 255, int(255 * q)), anchor="mm")
    d.text((W / 2, 1050), "Пишите честно 👇".replace(" 👇", ""), font=F(52), fill=DARK + (int(255 * q),), anchor="mm")
    d.text((W / 2, 1140), "@gazovik_engineer", font=F(48), fill=ORANGE + (int(255 * q),), anchor="mm")

XS = [
 ("За десять лет на станции сменилось пять начальников. А Ескендир ага — один.", {"пять", "начальников.", "один."}, 0, s_board),
 ("Ескендир ага, вы столько начальников пережили. Кто здесь главный на самом деле?", {"главный"}, 0, s_talk),
 ("Три часа ночи. Аварийный останов. Новый начальник ищет ответ в инструкции…", {"Аварийный", "останов."}, 1, s_night),
 ("Подшипник. По звуку слышно. Через двадцать минут запустим.", {"Подшипник.", "звуку"}, 1, s_listen),
 ("Получается, станция держится на экспертах?", {"экспертах?"}, 1, s_morning),
 ("Не спеши. Я знаю, как починить. А начальник выбивает запчасти, людей и бюджет. Без него я бы чинил голыми руками.", {"запчасти,", "людей", "бюджет."}, 2, s_boss_role),
 ("Беда, когда начальник не слушает тех, кто знает станцию. И когда эксперт уходит и уносит знания с собой.", {"не", "слушает", "уносит", "знания"}, 2, s_bad),
 ("Ценить надо обоих. Но опыт приказом не назначишь — его можно только вырастить и сохранить.", {"обоих.", "вырастить", "сохранить."}, 3, s_pass),
 ("А у вас на производстве кого ценят больше? Пишите честно.", {"больше?", "честно."}, 3, s_q),
]
XSTG = ["КТО ДЕРЖИТ СТАНЦИЮ", "НОЧНАЯ АВАРИЯ", "РАЗГОВОР", "ВЫВОД"]
XDUR = [dur_of(s[0]) for s in XS]
if os.environ.get("VTIMING"):
    import json as _j; XDUR = _j.load(open(os.environ["VTIMING"]))["durs"]

def xhead(img, si, stage):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 60, W - 40, 250), 36, fill=(20, 30, 50, 215))
    d.text((76, 120), "ГАЗОВИК · ИСТОРИИ", font=F(48), fill=WHITE, anchor="lm")
    d.text((76, 192), XSTG[stage], font=F(38), fill=ORANGE, anchor="lm")
    frac = (si + 1) / len(XS)
    d.rounded_rectangle((780, 110, 1000, 130), 10, fill=(70, 80, 100))
    d.rounded_rectangle((780, 110, 780 + 220 * frac, 130), 10, fill=ORANGE)
    d.text((W // 2, 1860), "ГАЗОВИК · @gazovik_engineer", font=F(34), fill=(255, 255, 255, 200), anchor="mm", stroke_width=2, stroke_fill=(20, 30, 50))

XBG = UBG
def xfr(si, t):
    text, acc, stage, fn = XS[si]; dur = XDUR[si]
    img = Image.new("RGBA", (W, H)); fn(img, t, XBG)
    xhead(img, si, stage); caption2(img, text, acc, t, dur)
    fd = 0.15; a = min(1, t / fd, (dur - t) / fd)
    if si == 0: a = min(1, (dur - t) / fd)
    if si == len(XS) - 1: a = min(1, t / fd)
    if a < 1: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - a)))))
    return img.convert("RGB")

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "info": print(len(XS), round(sum(XDUR), 1))
    elif m == "still":
        for a in sys.argv[2:]:
            si, t = a.split(":"); xfr(int(si), float(t)).save(f"xs_{int(si):02d}_{t}.jpg", quality=85)
    elif m == "scene":
        si = int(sys.argv[2]); out = f"exp_sc{si:02d}"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for n in range(int(round(XDUR[si] * FPS))):
            p.stdin.write(xfr(si, n / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(out + ".tmp.mp4", out + ".mp4")
        else: sys.exit(1)
