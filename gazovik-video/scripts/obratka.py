import sys, os, math, subprocess
os.environ.setdefault("FAST", "1")
_a = sys.argv; sys.argv = ["x", "lib"]
from karaganda import *
sys.argv = _a
from PIL import Image, ImageDraw

def gauge2(d, cx, cy, r, val, lab, thr=None):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WHITE, outline=DARK, width=8)
    for k in range(11):
        a = math.radians(140 + k * 26)
        d.line([(cx + (r - 24) * math.cos(a), cy + (r - 24) * math.sin(a)), (cx + (r - 8) * math.cos(a), cy + (r - 8) * math.sin(a))], fill=DARK, width=4)
    for tv in (thr or []):
        a = math.radians(140 + tv * 260)
        d.line([(cx + (r - 44) * math.cos(a), cy + (r - 44) * math.sin(a)), (cx + (r - 4) * math.cos(a), cy + (r - 4) * math.sin(a))], fill=RED, width=10)
    a = math.radians(140 + val * 260)
    d.line([(cx, cy), (cx + (r - 34) * math.cos(a), cy + (r - 34) * math.sin(a))], fill=BLUE, width=9)
    d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=DARK)
    d.text((cx, cy + r * 0.55), f"{val * 100:.0f}", font=F(int(r * 0.28)), fill=DARK, anchor="mm")
    d.text((cx, cy + r + 40), lab, font=F(34), fill=DARK, anchor="mm")

LIM = [0.08, 0.75]

def manifold(d, x0, y0, t, rev_block=False):
    d.rect((x0, y0 - 220, x0 + 120, y0 + 220), (110, 115, 128), 20)
    d.text((x0 + 60, y0 + 270), "манифольд", 30, DARK)
    for k, yy in enumerate((y0 - 150, y0 + 150)):
        d.rect((x0 + 120, yy - 18, 1060, yy + 18), CAS)
        flow_dots_h(d, 1060 - 100, x0 + 120, yy, -t, n=0)

def field(d, t, rupture=False, closed=False, show_check=False, reverse=False):
    wellhead(d, 140, 640, t)
    d.rect((140, 260, 860, 300), CAS, 10)
    # shutoff valve near well
    valve(d, 300, 280, closed, 1.0)
    d.text((300, 150), "обратный клапан", 28, DARK); d.text((300, 190), "с автоматикой", 24, DARK)
    # manifold
    d.rect((860, 60, 980, 520), (110, 115, 128), 20); d.text((920, 560), "входной", 28, DARK); d.text((920, 600), "манифольд", 28, DARK)
    for yy in (120, 420): d.rect((980, yy - 16, 1080, yy + 16), CAS)
    if show_check:
        d.poly([(800, 255), (800, 305), (840, 280)], ORANGE); d.rect((838, 255, 846, 305), ORANGE)
        d.text((800, 340), "обратный клапан", 26, ORANGE)
    # flows
    if not closed and not rupture:
        flow_dots_h(d, 150, 860, 280, t, n=10)
    elif rupture and not closed:
        flow_dots_h(d, 150, 560, 280, t, n=6)
    elif closed:
        flow_dots_h(d, 150, 290, 280, t, speed=60, n=2)
    for yy in (120, 420):
        flow_dots_h(d, 980, 1080, yy, t * 0.6, speed=120, n=2)
    if reverse:
        for i in range(4):
            ph = (t * 0.5 + i / 4) % 1
            x = 860 - ph * 60
            dot(d, x, 280, 9, RED)
    if rupture:
        d.poly([(560, 250), (590, 230), (580, 270), (620, 260), (595, 300), (560, 310)], RED)

def gascloud(img, t, x=560 + 0, y=470 + 280):
    cloud(img, x, y - 80, (170, 200, 130), t, n=6, spread=120, alpha=120)

def o_hook(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    field(d, t, rupture=t > 1.0)
    put_region(img, r)
    if t > 1.0: gascloud(img, t)
    put_name(img, t, "РАЗРЫВ ШЛЕЙФА", "кто остановит газ?", RED)

def o_what(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    field(d, t)
    put_region(img, r)
    put_name(img, t, "ШЛЕЙФ", "скважина → входной манифольд", BLUE)

def o_drop(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    field(d, t, rupture=True)
    put_region(img, r)
    gascloud(img, t)
    d2 = ImageDraw.Draw(img)
    v = 0.55 - 0.48 * ease((t - 0.5) / 2.5)
    gauge2(d2, 300, 1120, 130, v, "давление, кгс/см²", thr=LIM)
    put_name(img, t, "ДАВЛЕНИЕ ПАДАЕТ", "утечка · разрыв · взрыв", RED)

def o_auto(img, t, bg):
    img.alpha_composite(bg); d = ImageDraw.Draw(img)
    v = 0.55 - 0.48 * ease((t - 0.3) / 2.5)
    gauge2(d, 300, 720, 170, 0.58, "до клапана", thr=LIM)
    gauge2(d, 780, 720, 170, v, "после клапана", thr=LIM)
    if v <= 0.085:
        d.rounded_rectangle((140, 1020, 940, 1140), 40, fill=RED); d.text((540, 1080), "НИЖНИЙ ПРЕДЕЛ — 8 кгс/см²", font=F(46), fill=WHITE, anchor="mm")
    put_name(img, t, "АВТОМАТИКА СЛЕДИТ", "давление до и после клапана", BLUE)

def o_close(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    field(d, t, rupture=True, closed=t > 0.8)
    put_region(img, r)
    if t < 2.5: gascloud(img, t)
    put_name(img, t, "КЛАПАН ЗАКРЫЛСЯ САМ", "газ из скважины дальше не идёт", GREEN)

def o_check(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    field(d, t, rupture=True, closed=True, show_check=True, reverse=t < 1.6)
    if t >= 1.6:
        d.text((700, 200), "✕", 70, RED)
    put_region(img, r)
    put_name(img, t, "ОБРАТНЫЙ КЛАПАН", "газ из манифольда назад не пойдёт", ORANGE)


def o_rise(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    field(d, t, closed=False)
    valve(d, 860 - 40, 280, True, 1.0)
    d.text((700, 220), "перекрыто", 28, RED)
    put_region(img, r)
    d2 = ImageDraw.Draw(img)
    v = 0.55 + 0.19 * ease((t - 0.5) / 2.8)
    gauge2(d2, 300, 1120, 130, v, "давление, кгс/см²", thr=LIM)
    put_name(img, t, "А ЕСЛИ ДАВЛЕНИЕ РАСТЁТ?", "задвижка закрыта · гидратная пробка", ORANGE)

def o_upper(img, t, bg):
    img.alpha_composite(bg); r = big_region(); d = D2(r)
    field(d, t, closed=t > 1.6)
    put_region(img, r)
    d2 = ImageDraw.Draw(img)
    v = min(0.76, 0.66 + 0.1 * ease(t / 1.4))
    gauge2(d2, 300, 1120, 130, v, "давление, кгс/см²", thr=LIM)
    if t > 1.4:
        d2.rounded_rectangle((520, 1040, 1000, 1200), 30, fill=RED); d2.text((760, 1090), "ВЕРХНИЙ ПРЕДЕЛ", font=F(38), fill=WHITE, anchor="mm"); d2.text((760, 1150), "75 кгс/см²", font=F(46), fill=WHITE, anchor="mm")
    put_name(img, t, "КЛАПАН ТОЖЕ ЗАКРЫЛСЯ", "шлейф защищён от превышения", GREEN)

def o_limits(img, t, bg):
    img.alpha_composite(bg)
    card(img, t, "8 кгс/см²", "нижний предел: утечка · разрыв · взрыв", 330, 0.3, BLUE, 110)
    card(img, t, "75 кгс/см²", "верхний предел: перекрытие · пробка", 720, 1.8, RED, 110)

def o_result(img, t, bg):
    img.alpha_composite(bg)
    card(img, t, "ОДИН ШЛЕЙФ", "авария не уходит на весь промысел", 330, 0.3, GREEN, 110)
    card(img, t, "БЕЗ ЛЮДЕЙ", "защита срабатывает автоматически", 720, 1.8, BLUE, 110)

def o_test(img, t, bg):
    img.alpha_composite(bg)
    bullets(img, t, ["уставки по проекту", "проверка срабатывания по графику", "герметичность клапанов", "запись в журнале"], 520, 0.5, 0.5)
    put_name(img, t, "ПРОВЕРКА ЗАЩИТЫ", "должна сработать с первого раза", ORANGE)

def o_end(img, t, bg):
    img.alpha_composite(bg)
    p = ease(t / 0.4); d = ImageDraw.Draw(img)
    d.rounded_rectangle((60, 340, 1020, 760), 40, fill=YEL + (int(255 * p),))
    for i, s in enumerate(["Как у вас защищены", "шлейфы?"]):
        d.text((W / 2, 470 + i * 120), s, font=F(70), fill=DARK + (int(255 * p),), anchor="mm")
    q = ease((t - 0.8) / 0.4)
    d.text((W / 2, 860), "Пишите в комментариях", font=F(48), fill=DARK + (int(255 * q),), anchor="mm")
    d.text((W / 2, 950), "@gazovik_engineer", font=F(52), fill=ORANGE + (int(255 * q),), anchor="mm")
    paste(img, scaled(ESK, 300), 540, 1320)

OS = [
 ("Шлейф от скважины порвался. Рядом никого нет. Кто остановит газ?", {"порвался.", "остановит"}, 0, o_hook),
 ("Шлейф — это газопровод от скважины до входного манифольда. На нём стоит обратный клапан с автоматикой.", {"Шлейф", "обратный", "клапан"}, 0, o_what),
 ("Если на шлейфе утечка, разрыв или взрыв — давление в нём резко падает.", {"падает."}, 1, o_drop),
 ("Автоматика следит за давлением до и после клапана. Упало до нижнего предела — восемь килограммов на квадратный сантиметр…", {"нижнего", "предела"}, 1, o_auto),
 ("…и клапан закрывается сам. Газ из скважины дальше не идёт.", {"закрывается", "сам."}, 1, o_close),
 ("А если давление, наоборот, растёт? Например, на манифольде закрыта задвижка или в шлейфе гидратная пробка.", {"растёт?"}, 2, o_rise),
 ("Верхний предел — семьдесят пять килограммов. Дошло до него — клапан тоже закрывается автоматически.", {"Верхний", "предел", "тоже"}, 2, o_upper),
 ("Два предела: восемь — защита от разрыва, семьдесят пять — защита от превышения давления.", {"восемь", "семьдесят", "пять"}, 2, o_limits),
 ("Итог: авария остаётся на одном шлейфе, а не на всём промысле. И всё это — автоматически.", {"одном", "шлейфе,"}, 3, o_result),
 ("Уставки и срабатывание клапанов проверяют по графику: защита должна сработать с первого раза.", {"по", "графику:"}, 3, o_test),
 ("Как у вас на промысле защищены шлейфы? Пишите в комментариях.", {"шлейфы?"}, 3, o_end),
]
OSTG = ["ШЛЕЙФ СКВАЖИНЫ", "НИЖНИЙ ПРЕДЕЛ · 8", "ВЕРХНИЙ ПРЕДЕЛ · 75", "ИТОГ"]
ODUR = [dur_of(s[0]) for s in OS]
if os.environ.get("VTIMING"):
    import json as _j; ODUR = _j.load(open(os.environ["VTIMING"]))["durs"]

def ohead(img, si, stage):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 60, W - 40, 250), 36, fill=(20, 30, 50, 215))
    d.text((76, 120), "ЗАЩИТА ШЛЕЙФА", font=F(48), fill=WHITE, anchor="lm")
    d.text((76, 192), OSTG[stage], font=F(36), fill=ORANGE, anchor="lm")
    frac = (si + 1) / len(OS)
    d.rounded_rectangle((780, 110, 1000, 130), 10, fill=(70, 80, 100))
    d.rounded_rectangle((780, 110, 780 + 220 * frac, 130), 10, fill=ORANGE)
    d.text((W // 2, 1860), "ГАЗОВИК · @gazovik_engineer", font=F(34), fill=(255, 255, 255, 200), anchor="mm", stroke_width=2, stroke_fill=(20, 30, 50))

def ofr(si, t):
    text, acc, stage, fn = OS[si]; dur = ODUR[si]
    img = Image.new("RGBA", (W, H)); fn(img, t, UBG)
    ohead(img, si, stage); caption2(img, text, acc, t, dur)
    fd = 0.15; a = min(1, t / fd, (dur - t) / fd)
    if si == 0: a = min(1, (dur - t) / fd)
    if si == len(OS) - 1: a = min(1, t / fd)
    if a < 1: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - a)))))
    return img.convert("RGB")

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "info": print(len(OS), round(sum(ODUR), 1))
    elif m == "still":
        for a in sys.argv[2:]:
            si, t = a.split(":"); ofr(int(si), float(t)).save(f"os_{int(si):02d}_{t}.jpg", quality=85)
    elif m == "scene":
        si = int(sys.argv[2]); out = f"obr_sc{si:02d}"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for n in range(int(round(ODUR[si] * FPS))):
            p.stdin.write(ofr(si, n / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(out + ".tmp.mp4", out + ".mp4")
        else: sys.exit(1)
