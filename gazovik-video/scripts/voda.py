import sys, os, math, subprocess
os.environ.setdefault("FAST", "1")
_a = sys.argv; sys.argv = ["x", "lib"]
from obratka import *
sys.argv = _a
from PIL import Image, ImageDraw

WAT = (70, 140, 220)

def wellsec(d, t, water=0.3, flow=1.0, foam=False, narrow=False, plunger=False, color_gas=FLD):
    # cross-section: ground y=120, pay zone 640-760, tubing x 510-570
    d.rect((0, 120, 1080, 800), (175, 140, 95)); d.rect((0, 100, 1080, 130), (150, 190, 100))
    d.rect((0, 620, 1080, 780), (225, 190, 120))
    for i in range(30):
        x = (i * 73) % 1080; y = 640 + (i * 37) % 120; d.ell((x - 8, y - 8, x + 8, y + 8), (250, 240, 215))
    tw = 24 if narrow else 40
    d.rect((470, 60, 610, 760), (120, 120, 128)); d.rect((490, 60, 590, 760), (60, 55, 50))
    d.rect((540 - tw, 40, 540 + tw, 740), (150, 150, 160)); d.rect((540 - tw + 8, 40, 540 + tw - 8, 740), (215, 230, 245))
    # water column at bottom of tubing
    wh = 600 * water
    if wh > 2: d.rect((540 - tw + 8, 740 - wh, 540 + tw - 8, 740), WAT)
    # gas bubbles rising
    n = int(10 * flow)
    for i in range(n):
        ph = (t * (0.4 + 0.6 * flow) + i / max(1, n)) % 1
        y = 730 - ph * 690
        dot(d, 540 + (tw - 14) * math.sin(i * 1.7), y, 7 if narrow else 9, color_gas if y < 740 - wh else (200, 225, 250))
    if foam:
        for i in range(14):
            ph = (t * 0.7 + i / 14) % 1; y = 740 - ph * 700
            d.ell((540 - 20 + 10 * math.sin(i), y - 14, 540 + 20 + 10 * math.sin(i), y + 14), (235, 245, 255), outline=WAT, w=3)
    if plunger:
        ph = (t * 0.25) % 1; y = 720 - ph * 640
        d.rect((540 - tw + 8, y - 30, 540 + tw - 8, y), (230, 160, 40), 6)
        d.rect((540 - tw + 8, y - 90, 540 + tw - 8, y - 30), WAT)
    # perforations
    for k in range(4): d.line([(470, 660 + k * 25), (420, 660 + k * 25)], (60, 55, 50), 6); d.line([(610, 660 + k * 25), (660, 660 + k * 25)], (60, 55, 50), 6)

def debit_box(img, val, col=None, y=800):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((640, y - 80, 1050, y + 80), 30, fill=(20, 30, 28))
    c = col or ((150, 230, 150) if val > 32000 else (255, 180, 90) if val > 22000 else (255, 110, 110))
    d.text((845, y - 18), f"{int(val):,} м³/сут".replace(",", " "), font=F(44), fill=c, anchor="mm")
    d.text((845, y + 50), "дебит скважины", font=F(30), fill=(180, 200, 190), anchor="mm")

def v_hook(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    w = 0.15 + 0.35 * ease(t / 5); wellsec(d, t, water=w, flow=1.2 - w)
    put_region(img, r)
    debit_box(img, 40000 - 22000 * ease(t / 5))
    put_name(img, t, "СКВАЖИНА ЗАДЫХАЕТСЯ", "дебит падает каждый день", RED)

def v_cause(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    wellsec(d, t, water=0.45, flow=0.5)
    put_region(img, r)
    put_name(img, t, "ПРИЧИНА — ВОДА НА ЗАБОЕ", "газ уже не выносит жидкость", BLUE)
    chip(img, t, "скорость газа ниже критической", 1.0)

def v_shut(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    wellsec(d, t, water=0.45, flow=0.0)
    valve(d, 540, 70, True, 1.0)
    put_region(img, r)
    dd = ImageDraw.Draw(img)
    gauge2(dd, 860, 1120, 120, 0.3 + 0.3 * ease(t / 4), "давление на устье", thr=None)
    put_name(img, t, "ШАГ 1 · НАБОР", "закрыть скважину на 1–2 часа", ORANGE)

def v_flare(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    w = max(0.0, 0.45 - 0.45 * ease((t - 0.5) / 3.5))
    wellsec(d, t, water=w, flow=2.0)
    d.rect((560, 40, 860, 75), CAS); d.rect((850, 30, 880, 85), (90, 95, 105))
    for k, (col, sc) in enumerate([((240, 120, 30), 1.0), ((255, 200, 60), 0.6)]):
        L = (200 + 25 * math.sin(t * 11 + k)) * sc; hh = 60 * sc
        d.poly([(880, 57 - hh), (880 + L * 0.5, 57 - hh * 1.3), (880 + L, 57 + 6 * math.sin(t * 9)), (880 + L * 0.5, 57 + hh * 1.3), (880, 57 + hh)], col)
    d.text((960, 150), "факел", 30, DARK)
    for i in range(10):
        ph = (t * 1.6 + i / 10) % 1
        dot(d, 600 + ph * 280, 55 - 6 * math.sin(i), 8, WAT)
    put_region(img, r)
    put_name(img, t, "ШАГ 2 · ПРОДУВКА", "на факел — не в шлейф", RED)

def v_back(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    wellsec(d, t, water=0.03, flow=1.4)
    put_region(img, r)
    debit_box(img, 18000 + 22000 * ease(t / 3))
    put_name(img, t, "ВОДА ВЫШЛА", "дебит восстанавливается", GREEN)

def v_return(img, t, bg):
    img.alpha_composite(bg)
    bullets(img, t, ["снова набор 1–2 часа", "плавно открыть на шлейф", "следить за пределами 8 и 75", "записать в журнал"], 520, 0.5, 0.5)
    put_name(img, t, "ШАГ 3 · В МАНИФОЛЬД", "подключение без рывков", BLUE)

def v_minus(img, t, bg):
    img.alpha_composite(bg)
    card(img, t, "ПОТЕРИ ГАЗА", "сожжённый газ и выбросы — по регламенту", 330, 0.3, RED, 110)
    card(img, t, "БЕЗОПАСНОСТЬ", "факел, охранная зона, ветер, H₂S", 720, 1.8, ORANGE, 110)

def v_alts_title(img, t, bg):
    img.alpha_composite(bg)
    bullets(img, t, ["ПАВ — пенообразователь", "лифт меньшего диаметра", "плунжерный лифт", "снизить давление через ДКС", "продувка через сепаратор"], 580, 0.4, 0.45, sz=42, gap=104)
    put_name(img, t, "ЧЕМ ЕЩЁ ЛЕЧАТ", "если продувать приходится всё чаще", GREEN)

def v_foam(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    wellsec(d, t, water=0.1, flow=1.0, foam=True)
    put_region(img, r)
    put_name(img, t, "ПАВ · ПЕНА", "вода вспенивается и выносится газом", BLUE)

def v_narrow(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    wellsec(d, t * 1.6, water=0.05, flow=1.6, narrow=True)
    put_region(img, r)
    put_name(img, t, "МАЛЫЙ ЛИФТ", "уже труба — выше скорость газа", BLUE)

def v_plunger(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    wellsec(d, t, water=0.08, flow=0.8, plunger=True)
    put_region(img, r)
    put_name(img, t, "ПЛУНЖЕРНЫЙ ЛИФТ", "поршень поднимает воду порциями", ORANGE)

def v_dks(img, t, bg):
    img.alpha_composite(bg)
    card(img, t, "ДКС", "ниже давление на устье — газу легче выносить воду", 330, 0.3, BLUE, 120)
    card(img, t, "СЕПАРАТОР НА КУСТЕ", "воду отбивают, газ не сжигают", 720, 1.8, GREEN, 80)

def v_end(img, t, bg):
    img.alpha_composite(bg)
    p = ease(t / 0.4); d = ImageDraw.Draw(img)
    d.rounded_rectangle((60, 340, 1020, 760), 40, fill=YEL + (int(255 * p),))
    for i, s in enumerate(["А как у вас", "лечат скважины?"]):
        d.text((W / 2, 470 + i * 120), s, font=F(74), fill=DARK + (int(255 * p),), anchor="mm")
    q = ease((t - 0.8) / 0.4)
    d.text((W / 2, 860), "Пишите в комментариях", font=F(48), fill=DARK + (int(255 * q),), anchor="mm")
    d.text((W / 2, 950), "@gazovik_engineer", font=F(52), fill=ORANGE + (int(255 * q),), anchor="mm")
    paste(img, scaled(ESK, 300), 540, 1320)

VS = [
 ("Скважина давала сорок тысяч кубометров в сутки, а теперь дебит падает каждый день. Почему?", {"падает", "Почему?"}, 0, v_hook),
 ("Давление пласта снижается, газ идёт медленнее и уже не выносит воду. Она копится на забое и давит на пласт.", {"воду.", "забое"}, 0, v_cause),
 ("Шаг первый — набор. Скважину закрывают на час-два, давление на устье растёт.", {"набор."}, 1, v_shut),
 ("Шаг второй — продувка. Скважину открывают не в шлейф, а на факел: газ с силой выносит всю воду, её сжигают вместе с газом.", {"факел:", "воду,"}, 1, v_flare),
 ("Вода вышла — дебит снова растёт.", {"дебит", "растёт."}, 1, v_back),
 ("Шаг третий — снова набор на час-два и плавное подключение к манифольду, без рывков давления.", {"плавное", "подключение"}, 1, v_return),
 ("Минусы: сожжённый газ и выбросы, поэтому продувки — только по регламенту. И безопасность: факел, охранная зона, ветер, сероводород.", {"Минусы:", "регламенту."}, 2, v_minus),
 ("Если продувать приходится всё чаще, есть другие способы.", {"другие", "способы."}, 3, v_alts_title),
 ("ПАВ — пенообразователь. Вода вспенивается, становится лёгкой, и газ выносит её сам.", {"ПАВ"}, 3, v_foam),
 ("Лифтовые трубы меньшего диаметра: в узкой трубе газ идёт быстрее и снова поднимает воду.", {"меньшего", "диаметра:"}, 3, v_narrow),
 ("Плунжерный лифт: поршень ходит по трубе и поднимает воду порциями.", {"Плунжерный", "лифт:"}, 3, v_plunger),
 ("ДКС снижает давление на устье, а сепаратор на кусте отбивает воду без сжигания газа.", {"ДКС", "сепаратор"}, 3, v_dks),
 ("А как у вас лечат обводнённые скважины? Пишите в комментариях.", {"лечат"}, 3, v_end),
]
VSTG = ["ПОЧЕМУ ПАДАЕТ ДЕБИТ", "ПРОДУВКА СКВАЖИНЫ", "ПЛЮСЫ И МИНУСЫ", "ДРУГИЕ ВАРИАНТЫ"]
VDUR = [dur_of(s[0]) for s in VS]

def vhead(img, si, stage):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 60, W - 40, 250), 36, fill=(20, 30, 50, 215))
    d.text((76, 120), "ВОДА В СКВАЖИНЕ", font=F(48), fill=WHITE, anchor="lm")
    d.text((76, 192), VSTG[stage], font=F(36), fill=ORANGE, anchor="lm")
    frac = (si + 1) / len(VS)
    d.rounded_rectangle((780, 110, 1000, 130), 10, fill=(70, 80, 100))
    d.rounded_rectangle((780, 110, 780 + 220 * frac, 130), 10, fill=ORANGE)
    d.text((W // 2, 1860), "ГАЗОВИК · @gazovik_engineer", font=F(34), fill=(255, 255, 255, 200), anchor="mm", stroke_width=2, stroke_fill=(20, 30, 50))

def vfr(si, t):
    text, acc, stage, fn = VS[si]; dur = VDUR[si]
    img = Image.new("RGBA", (W, H)); fn(img, t, UBG)
    vhead(img, si, stage); caption2(img, text, acc, t, dur)
    fd = 0.15; a = min(1, t / fd, (dur - t) / fd)
    if si == 0: a = min(1, (dur - t) / fd)
    if si == len(VS) - 1: a = min(1, t / fd)
    if a < 1: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - a)))))
    return img.convert("RGB")

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "info": print(len(VS), round(sum(VDUR), 1))
    elif m == "still":
        for a in sys.argv[2:]:
            si, t = a.split(":"); vfr(int(si), float(t)).save(f"vs_{int(si):02d}_{t}.jpg", quality=85)
    elif m == "scene":
        si = int(sys.argv[2]); out = f"voda_sc{si:02d}"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for n in range(int(round(VDUR[si] * FPS))):
            p.stdin.write(vfr(si, n / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(out + ".tmp.mp4", out + ".mp4")
        else: sys.exit(1)
