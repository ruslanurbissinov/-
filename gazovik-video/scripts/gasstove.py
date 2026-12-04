import sys, os, math, subprocess
os.environ.setdefault("FAST", "1")
_a = sys.argv; sys.argv = ["x", "lib"]
from experts import *
sys.argv = _a
from PIL import Image, ImageDraw, ImageFilter

BRICK, BRICKD, SOOT, COC = (190, 95, 60), (150, 70, 45), (50, 45, 45), (120, 120, 130)

def stove(d, x, y, t, fire=True, blocked=False):
    # body x-150..x+150, top y-420, chimney up to y-760
    d.rect((x - 40, y - 760, x + 40, y - 420), BRICK); d.rect((x - 26, y - 760, x + 26, y - 420), (70, 60, 60) if blocked else (40, 35, 35))
    if blocked: d.rect((x - 26, y - 640, x + 26, y - 560), SOOT)
    d.rect((x - 160, y - 430, x + 160, y), BRICK, 14)
    for r in range(8):
        yy = y - 430 + r * 54
        d.line([(x - 160, yy), (x + 160, yy)], BRICKD, 4)
        off = 0 if r % 2 else 40
        for k in range(-160 + off, 160, 80): d.line([(k + x, yy), (k + x, yy + 54)], BRICKD, 4)
    d.rect((x - 90, y - 190, x + 90, y - 50), (40, 35, 35), 10)
    if fire:
        for k in range(4): flame(d, x - 60 + k * 40, y - 60, 0.5, t + k)
    d.rect((x - 100, y - 30, x + 100, y), (120, 125, 138))

def detector(d, x, y, lab, t, alarm=False, s=1.0):
    d.rect((x - 70 * s, y - 50 * s, x + 70 * s, y + 50 * s), WHITE, 20 * s, outline=(150, 150, 160), w=5)
    on = alarm and int(t * 4) % 2
    d.ell((x + 34 * s, y - 34 * s, x + 56 * s, y - 12 * s), RED if on else GREEN)
    d.text((x - 10 * s, y + 8 * s), lab, int(30 * s), DARK)
    if alarm:
        for i in range(3):
            ph = (t * 1.2 + i / 3) % 1; r = 80 * s + ph * 120 * s
            d.arc((x - r, y - r, x + r, y + r), 200, 340, RED + (int(255 * (1 - ph)),), 6)

def cloud(img, x, y, col, t, n=6, spread=120, alpha=120):
    lay = Image.new("RGBA", (W, H)); gd = ImageDraw.Draw(lay)
    for i in range(n):
        xx = x + spread * math.sin(i * 2.3 + t * 0.7); yy = y + 40 * math.cos(i * 1.7 + t)
        r = 60 + 15 * math.sin(i + t)
        gd.ellipse((xx - r, yy - r, xx + r, yy + r), fill=col + (alpha,))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(18)))

def room(img):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((60, 300, 1020, 1280), 20, fill=(248, 243, 233), outline=(150, 140, 125), width=10)

def g_hook(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    stove(d, 330, 760, t)
    put_region(img, r)
    paste(img, scaled(GZ_UP, 520), 820, 1290 + 3 * math.sin(t * 3))
    put_name(img, t, "ГАЗОВАЯ ПЕЧЬ В ДОМЕ", "тепло — или опасность?", ORANGE)

def g_install(img, t, bg):
    img.alpha_composite(bg)
    paste(img, scaled(ESK, 560), 880, 1300 + 3 * math.sin(t * 3))
    bullets(img, t, ["проект", "монтаж — газовая служба", "пуск газа", "инструктаж хозяев"], 520, 0.6, 0.4)
    put_name(img, t, "КТО СТАВИТ ПЕЧЬ", "только газовая служба", BLUE)

def g_auto(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    out = t > 2.2
    d.rect((150, 360, 930, 420), CAS, 20)
    valve(d, 300, 390, out, 1.1)
    d.rect((620, 300, 900, 480), (90, 95, 105), 20)
    if not out:
        for k in range(5): flame(d, 650 + k * 55, 300, 0.45, t + k)
    else:
        d.text((760, 230), "пламя погасло", 34, RED)
    d.text((300, 520), "газ перекрыт" if out else "газ открыт", 36, RED if out else GREEN)
    put_region(img, r)
    put_name(img, t, "АВТОМАТИКА БЕЗОПАСНОСТИ", "заводская горелка", GREEN)

def g_chimney(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    stove(d, 540, 780, t, blocked=True)
    put_region(img, r)
    cloud(img, 540, 900, COC, t, n=7, spread=200, alpha=110)
    put_name(img, t, "ДЫМОХОД И ТРЕЩИНЫ", "главная причина отравлений", RED)
    chip(img, t, "перед сезоном — проверка и чистка", 1.0)

def g_light(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    flame(d, 540, 760, 2.0, t)
    put_region(img, r)
    put_name(img, t, "РОЗЖИГ", "проветрить · шибер · тяга", ORANGE)
    card(img, t, "ОГОНЬ → ГАЗ", "сначала огонь, потом газ — никогда наоборот", 1000, 1.8, ORANGE, 100)

def g_no(img, t, bg):
    img.alpha_composite(bg); d = ImageDraw.Draw(img)
    items = ["без присмотра", "шибер наглухо", "сушить вещи", "греть плитой"]
    for i, s in enumerate(items):
        p = pop((t - 0.4 - i * 0.45) / 0.35)
        if p <= 0: continue
        cx = 300 + (i % 2) * 480; cy = 600 + (i // 2) * 380
        rr = 140 * p
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=WHITE, outline=RED, width=14)
        d.line([(cx - rr * 0.7, cy + rr * 0.7), (cx + rr * 0.7, cy - rr * 0.7)], fill=RED, width=14)
        d.text((cx, cy + 190), s, font=F(40), fill=DARK, anchor="mm")
    put_name(img, t, "НЕЛЬЗЯ", "четыре частые ошибки", RED)

def g_sensors(img, t, bg):
    img.alpha_composite(bg); room(img); r = big_region(); d = D2(r)
    detector(d, 540, 70, "CH₄", t, s=1.2)
    stove(d, 260, 780, t)
    detector(d, 820, 420, "CO", t, s=1.2)
    for i in range(3):
        ph = (t * 0.8 + i / 3) % 1; rr = 60 + ph * 160
        d.arc((540 - rr, 70 - rr, 540 + rr, 70 + rr), 20, 160, (75, 185, 63, int(255 * (1 - ph))), 6)
    put_region(img, r)
    put_name(img, t, "ДАТЧИКИ ЗАГАЗОВАННОСТИ", "контроль воздуха 24/7", BLUE)

def g_where(img, t, bg):
    img.alpha_composite(bg); room(img); d = ImageDraw.Draw(img)
    d.line([(540, 310), (540, 1270)], fill=(150, 140, 125), width=6)
    cloud(img, 300, 640, (150, 200, 120), t, n=5, spread=120)
    cloud(img, 780, 1150, (230, 170, 90), t, n=5, spread=120)
    r = big_region(); dd = D2(r)
    detector(dd, 300, 70, "CH₄", t, alarm=t > 2.0)
    detector(dd, 780, 720, "C₃H₈", t, alarm=t > 3.5)
    put_region(img, r)
    d = ImageDraw.Draw(img)
    d.text((300, 820), "природный газ ↑", font=F(38), fill=DARK, anchor="mm")
    d.text((780, 980), "пропан ↓", font=F(38), fill=DARK, anchor="mm")
    put_name(img, t, "ГДЕ СТАВИТЬ", "метан — под потолком · пропан — у пола", BLUE)

def g_co(img, t, bg):
    img.alpha_composite(bg); room(img); r = big_region(); d = D2(r)
    stove(d, 280, 780, t, blocked=True)
    detector(d, 780, 200, "CO", t, alarm=t > 2.0, s=1.3)
    put_region(img, r)
    cloud(img, 450, 900, COC, t, n=7, spread=220, alpha=100)
    put_name(img, t, "УГАРНЫЙ ГАЗ CO", "без цвета и запаха", (110, 110, 130))
    chip(img, t, "датчик CO — у печи и в спальне", 1.5)

def g_valve(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    trip = t > 2.0
    d.rect((60, 460, 1020, 520), CAS, 20)
    if not trip: flow_dots_h(d, 60, 1020, 490, t, n=8)
    else: flow_dots_h(d, 60, 380, 490, t, n=3)
    valve(d, 450, 490, trip, 1.3)
    detector(d, 800, 160, "CH₄", t, alarm=trip, s=1.2)
    d.line([(800, 210), (800, 300), (450, 300), (450, 400)], (60, 60, 70), 5)
    put_region(img, r)
    put_name(img, t, "КЛАПАН-ОТСЕКАТЕЛЬ", "датчик сам перекрывает газ", GREEN)

def g_test(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    press = 1.0 < (t % 3.0) < 1.6
    detector(d, 540, 300, "ТЕСТ", t, alarm=press, s=2.2)
    put_region(img, r)
    put_name(img, t, "ПРОВЕРКА", "кнопка «Тест» — раз в месяц", ORANGE)
    chip(img, t, "срок службы — по паспорту датчика", 1.0)

def g_alarm(img, t, bg):
    img.alpha_composite(bg)
    card(img, t, "ЗАПАХ ГАЗА · 104", "ничего не включать · кран · окна · выйти", 330, 0.4, RED, 90)
    card(img, t, "БОЛИТ ГОЛОВА · 103", "у печи — сразу на свежий воздух", 720, 3.2, (110, 110, 130), 90)

def g_end(img, t, bg):
    img.alpha_composite(bg)
    p = ease(t / 0.4); d = ImageDraw.Draw(img)
    d.rounded_rectangle((60, 340, 1020, 760), 40, fill=YEL + (int(255 * p),))
    for i, s in enumerate(["Сохрани и перешли", "родителям"]):
        d.text((W / 2, 460 + i * 120), s, font=F(80), fill=DARK + (int(255 * p),), anchor="mm")
    q = ease((t - 0.8) / 0.4)
    d.text((W / 2, 860), "у кого дома газовая печь", font=F(48), fill=DARK + (int(255 * q),), anchor="mm")
    d.text((W / 2, 960), "@gazovik_engineer", font=F(52), fill=ORANGE + (int(255 * q),), anchor="mm")
    paste(img, scaled(ESK, 300), 540, 1320)

ZS = [
 ("Газовая печь греет дом. Но может и отравить. Разбираем, как не ошибиться.", {"отравить."}, 0, g_hook),
 ("Ставит печь и подключает газ только газовая служба — по проекту и с инструктажем хозяев.", {"газовая", "служба"}, 0, g_install),
 ("Горелка — только заводская, с автоматикой безопасности: погасло пламя или пропала тяга — газ перекроется сам.", {"автоматикой", "безопасности:"}, 0, g_auto),
 ("Перед сезоном дымоход проверяют и чистят. Трещины в печи и забитый дымоход — главная причина отравлений.", {"дымоход", "отравлений."}, 1, g_chimney),
 ("Розжиг: проветрить, открыть шибер, проверить тягу. Сначала огонь — потом газ. Пламя должно быть ровным и голубым.", {"огонь", "газ."}, 1, g_light),
 ("Нельзя оставлять печь без присмотра, закрывать шибер наглухо, сушить на ней вещи и греть дом газовой плитой.", {"Нельзя"}, 1, g_no),
 ("Датчики загазованности круглосуточно следят за воздухом и поднимают тревогу раньше, чем вы почувствуете запах.", {"Датчики", "загазованности"}, 2, g_sensors),
 ("Природный газ легче воздуха — его датчик ставят под потолком. Пропан из баллона тяжелее — датчик у пола.", {"потолком.", "пола."}, 2, g_where),
 ("Угарный газ без цвета и запаха. Его ловит отдельный датчик CO — ставьте его у печи и в спальне.", {"Угарный", "CO"}, 2, g_co),
 ("Лучше всего — датчик с клапаном-отсекателем: при утечке он сам перекроет газ.", {"клапаном-отсекателем:"}, 2, g_valve),
 ("Раз в месяц нажимайте кнопку «Тест». Срок службы датчика смотрите в паспорте.", {"«Тест».", "паспорте."}, 2, g_test),
 ("Пахнет газом — ничего не включайте, перекройте кран, откройте окна, выйдите и звоните 104. Болит голова у печи — на воздух и 103.", {"104.", "103."}, 3, g_alarm),
 ("Сохрани и перешли родителям, у кого дома газовая печь.", {"Сохрани", "родителям,"}, 3, g_end),
]
ZSTG = ["УСТАНОВКА", "РАБОТА ПЕЧИ", "ДАТЧИКИ ЗАГАЗОВАННОСТИ", "ЕСЛИ ТРЕВОГА"]
ZDUR = [dur_of(s[0]) for s in ZS]
if os.environ.get("VTIMING"):
    import json as _j; ZDUR = _j.load(open(os.environ["VTIMING"]))["durs"]

def zhead(img, si, stage):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 60, W - 40, 250), 36, fill=(20, 30, 50, 215))
    d.text((76, 120), "ГАЗ В ДОМЕ", font=F(48), fill=WHITE, anchor="lm")
    d.text((76, 192), ZSTG[stage], font=F(38), fill=ORANGE, anchor="lm")
    frac = (si + 1) / len(ZS)
    d.rounded_rectangle((780, 110, 1000, 130), 10, fill=(70, 80, 100))
    d.rounded_rectangle((780, 110, 780 + 220 * frac, 130), 10, fill=ORANGE)
    d.text((W // 2, 1860), "ГАЗОВИК · @gazovik_engineer", font=F(34), fill=(255, 255, 255, 200), anchor="mm", stroke_width=2, stroke_fill=(20, 30, 50))

def zfr(si, t):
    text, acc, stage, fn = ZS[si]; dur = ZDUR[si]
    img = Image.new("RGBA", (W, H)); fn(img, t, UBG)
    zhead(img, si, stage); caption2(img, text, acc, t, dur)
    fd = 0.15; a = min(1, t / fd, (dur - t) / fd)
    if si == 0: a = min(1, (dur - t) / fd)
    if si == len(ZS) - 1: a = min(1, t / fd)
    if a < 1: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - a)))))
    return img.convert("RGB")

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "info": print(len(ZS), round(sum(ZDUR), 1))
    elif m == "still":
        for a in sys.argv[2:]:
            si, t = a.split(":"); zfr(int(si), float(t)).save(f"zs_{int(si):02d}_{t}.jpg", quality=85)
    elif m == "scene":
        si = int(sys.argv[2]); out = f"zst_sc{si:02d}"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for n in range(int(round(ZDUR[si] * FPS))):
            p.stdin.write(zfr(si, n / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(out + ".tmp.mp4", out + ".mp4")
        else: sys.exit(1)
