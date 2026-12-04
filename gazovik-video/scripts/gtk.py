import sys, os, math, subprocess
_a = sys.argv; sys.argv = ["x", "lib"]
from gas import *
sys.argv = _a
from PIL import Image, ImageDraw

def plainbg():
    return grad((242, 236, 224), (226, 214, 196))

HOT, AIRC, WARM, EXH = (225, 60, 30), (90, 170, 230), (240, 150, 60), (150, 150, 150)
BOX = {"ОК": (55, 775, 335, 1025), "ТВД": (340, 785, 430, 1015), "ТНД": (460, 785, 550, 1015), "Н": (680, 785, 920, 1015),
       "КС": (140, 410, 350, 570), "РЕГ": (410, 370, 1000, 570)}
P_AIR = [(300, 790), (300, 640), (580, 640), (580, 560), (580, 470), (420, 470), (350, 490)]
P_HOT = [(245, 560), (245, 720), (385, 720), (385, 800), (385, 900), (505, 900)]
P_EXH = [(505, 800), (505, 700), (900, 700), (900, 560), (900, 470), (900, 330), (900, 240)]

def along(path, ph):
    L = [math.dist(path[i], path[i + 1]) for i in range(len(path) - 1)]
    s = ph * sum(L)
    for i, l in enumerate(L):
        if s <= l:
            a = s / l if l else 0
            return (path[i][0] + (path[i + 1][0] - path[i][0]) * a, path[i][1] + (path[i + 1][1] - path[i][1]) * a), i
        s -= l
    return path[-1], len(L) - 1

def scheme(img, t, hl=(), flows=("air", "hot", "exh"), show_labels=True):
    r = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0)); d = D2(r)
    # pipes
    for path, col in ((P_AIR, (170, 200, 225)), (P_HOT, (235, 170, 150)), (P_EXH, (190, 190, 190))):
        d.line(path, col, 34)
    # regenerator
    x0, y0, x1, y1 = BOX["РЕГ"]
    d.rect(BOX["РЕГ"], (230, 225, 215), 20, outline=(120, 120, 120), w=6)
    for k in range(12):
        x = x0 + 30 + k * 45
        d.line([(x, y0 + 20), (x + 20, y0 + 60), (x, y0 + 100), (x + 20, y0 + 140), (x, y0 + 180)], (170, 160, 150), 6)
    # combustion chamber
    d.rect(BOX["КС"], (180, 80, 60), 60); d.rect((165, 435, 325, 545), (250, 220, 200), 50)
    if "hot" in flows:
        for k in range(4): flame(d, 200 + k * 34, 520, 0.42, t + k)
    # compressor
    d.poly([(60, 780), (330, 830), (330, 970), (60, 1020)], (170, 175, 185), outline=(90, 95, 105), w=6)
    for k in range(10):
        x = 80 + k * 25; hh = 110 - k * 4.5
        off = (t * 120 + k * 7) % 20
        d.line([(x, 900 - hh + off), (x + 6, 900 + hh - 20 + off)], (100, 105, 120), 6)
    # shafts
    d.rect((40, 893, 430, 907), (60, 110, 190)); d.rect((470, 893, 700, 907), (200, 110, 30))
    # turbines
    for key, col in (("ТВД", (60, 110, 190)), ("ТНД", (200, 110, 30))):
        bx = BOX[key]; cx = (bx[0] + bx[2]) / 2
        d.rect((bx[0] + 10, 800, bx[2] - 10, 1000), (210, 210, 215), 14, outline=col, w=6)
        sp = 5200 if key == "ТВД" else 4800
        for k in range(7):
            y = 810 + ((t * sp / 60 * 4 + k * 26) % 180)
            d.line([(bx[0] + 18, y), (bx[2] - 18, y + 10)], col, 8)
    # blower
    bx = BOX["Н"]; cx, cy = (bx[0] + bx[2]) / 2, 900
    d.ell((cx - 110, cy - 110, cx + 110, cy + 110), (150, 156, 168)); d.ell((cx - 90, cy - 90, cx + 90, cy + 90), (220, 220, 225))
    for k in range(6):
        a = t * 4 + k * math.pi / 3
        d.line([(cx + 20 * math.cos(a), cy + 20 * math.sin(a)), (cx + 85 * math.cos(a + 0.4), cy + 85 * math.sin(a + 0.4))], (90, 95, 105), 10)
    d.rect((cx - 25, 730, cx + 25, 790), CAS); d.rect((cx - 25, 1010, cx + 25, 1070), CAS)
    # flows
    def run(path, n, speed, colf):
        for i in range(n):
            ph = (t * speed + i / n) % 1
            (x, y), seg = along(path, ph)
            dot(d, x, y, 10, colf(seg, ph))
    if "air" in flows: run(P_AIR, 10, 0.35, lambda s, p: AIRC if s < 4 else WARM)
    if "hot" in flows: run(P_HOT, 8, 0.45, lambda s, p: HOT)
    if "exh" in flows: run(P_EXH, 10, 0.35, lambda s, p: (210, 110, 60) if s < 4 else EXH)
    for i in range(4):  # inlet air
        x = 0 + ((t * 200 + i * 15) % 60); dot(d, x, 900 + (i - 1.5) * 40, 8, AIRC)
    # gas line to blower
    for i in range(4):
        ph = (t * 0.6 + i / 4) % 1; dot(d, cx, 1070 - ph * 70 if ph < 0.5 else 790 - (ph - 0.5) * 120, 9, FLD)
    img.alpha_composite(r.resize((W, H), Image.LANCZOS))
    dd = ImageDraw.Draw(img)
    for k in hl:
        b = BOX[k]; pulse = 4 + 3 * math.sin(t * 6)
        dd.rounded_rectangle((b[0] - 8, b[1] - 8, b[2] + 8, b[3] + 8), 24, outline=ORANGE, width=int(8 + pulse))
    if show_labels:
        lab = [("ОК", 195, 1065), ("ТВД", 385, 1065), ("ТНД", 505, 1065), ("НАГНЕТАТЕЛЬ", 800, 1095), ("КС", 245, 385), ("РЕГЕНЕРАТОР", 700, 345)]
        for n, x, y in lab:
            key = {"НАГНЕТАТЕЛЬ": "Н", "РЕГЕНЕРАТОР": "РЕГ"}.get(n, n)
            col = ORANGE if key in hl else DARK
            dd.text((x, y), n, font=F(34), fill=col, anchor="mm", stroke_width=3, stroke_fill=(250, 245, 235))
        dd.text((900, 215), "выхлоп", font=F(30), fill=(110, 110, 110), anchor="mm")
        dd.text((70, 840), "воздух", font=F(28), fill=AIRC, anchor="mm", stroke_width=3, stroke_fill=(250, 245, 235))

def sc(hl=(), flows=("air", "hot", "exh"), cards=(), chipt=None):
    def fn(img, t, bg):
        img.alpha_composite(bg)
        scheme(img, t, hl, flows)
        for c in cards: card(img, t, *c)
        if chipt: chip(img, t, chipt, 1.0)
    return fn

def numbers(img, t, bg):
    img.alpha_composite(bg)
    rows = [("Мощность", "10 МВт"), ("КПД", "≈ 28 %"), ("T перед ТВД", "780 °C"), ("Степень сжатия", "≈ 4,6"), ("Обороты ТВД/ТНД", "5200/4800"), ("Масса ГТУ", "≈ 56 т")]
    d = ImageDraw.Draw(img)
    for i, (k, v) in enumerate(rows):
        q = ease((t - 0.3 - i * 0.35) / 0.35)
        if q <= 0: continue
        y = 330 + i * 160; a = int(255 * q)
        d.rounded_rectangle((70, y, 1010, y + 130), 36, fill=(255, 255, 255, int(235 * q)), outline=ORANGE + (a,), width=6)
        d.text((110, y + 65), k, font=F(40), fill=DARK + (a,), anchor="lm")
        d.text((970, y + 65), v, font=F(52), fill=ORANGE + (a,), anchor="rm")

def tend(img, t, bg):
    img.alpha_composite(bg)
    p = ease(t / 0.5)
    img.alpha_composite(Image.new("RGBA", (W, H), (20, 32, 60, int(230 * p))))
    d = ImageDraw.Draw(img)
    d.text((W / 2, 340), "ГТК-10-4", font=F(100), fill=ORANGE + (int(255 * p),), anchor="mm")
    items = ["воздух → ОК (×4,6)", "регенератор: подогрев выхлопом", "КС: 780 °C перед ТВД", "ТВД крутит компрессор", "ТНД крутит нагнетатель", "10 МВт · КПД ≈ 28 %"]
    for i, s in enumerate(items):
        q = ease((t - 0.3 - i * 0.15) / 0.3)
        d.text((110, 480 + i * 88), f"• {s}", font=F(46), fill=(255, 255, 255, int(255 * q)), anchor="lm")
    q = ease((t - 1.6) / 0.4)
    d.text((W / 2, 1100), "@gazovik_engineer", font=F(58), fill=ORANGE + (int(255 * q),), anchor="mm")

TS = [
 ("ГТК-10-4 — легенда газопроводов. В серии с 1968 года и до сих пор качает газ. Как она устроена?", {"ГТК-10-4", "1968"}, 0, sc(cards=[("ГТК-10-4", "газотурбинный агрегат · Невский завод", 1120 - 330, 0.3, ORANGE, 110)]), plainbg),
 ("Это газоперекачивающий агрегат мощностью 10 мегаватт. Газовая турбина вращает центробежный нагнетатель природного газа.", {"10", "мегаватт."}, 0, sc(hl=("Н",), cards=[("10 МВт", "на муфте нагнетателя", 1120 - 330, 0.5, ORANGE, 120)]), plainbg),
 ("Схема двухвальная. Первый вал — осевой компрессор и турбина высокого давления. Второй — силовая турбина и нагнетатель.", {"двухвальная.", "Первый", "Второй"}, 1, sc(hl=("ОК", "ТВД", "ТНД", "Н"), chipt="синий вал: ОК + ТВД · оранжевый: ТНД + Н"), plainbg),
 ("Воздух засасывается в осевой компрессор: 10 ступеней, давление растёт примерно в 4,6 раза.", {"осевой", "компрессор:", "4,6"}, 1, sc(hl=("ОК",), flows=("air",), chipt="10 ступеней · сжатие ≈ 4,6"), plainbg),
 ("Дальше — регенератор. Горячий выхлоп подогревает сжатый воздух перед камерой сгорания, и топлива нужно меньше.", {"регенератор.", "выхлоп"}, 1, sc(hl=("РЕГ",), chipt="выхлоп греет воздух → меньше топлива"), plainbg),
 ("В камере сгорания горит природный газ из газопровода. Температура газа перед турбиной — 780 градусов.", {"камере", "сгорания", "780"}, 2, sc(hl=("КС",), chipt="780 °C перед ТВД"), plainbg),
 ("Горячий газ крутит одноступенчатую турбину высокого давления, а она — компрессор. Около 5200 оборотов в минуту.", {"турбину", "высокого", "давления,", "5200"}, 2, sc(hl=("ТВД", "ОК"), chipt="ТВД → компрессор · 5200 об/мин"), plainbg),
 ("Затем — силовая турбина, около 4800 оборотов. С первым валом она механически не связана, поэтому обороты нагнетателя меняют под режим газопровода.", {"силовая", "турбина,", "4800", "не", "связана,"}, 2, sc(hl=("ТНД",), chipt="ТНД · 4800 об/мин · свободная турбина"), plainbg),
 ("Силовая турбина вращает нагнетатель, например 370-18 на давление около 7,5 мегапаскаля. Он и сжимает газ в магистрали.", {"нагнетатель,", "370-18"}, 2, sc(hl=("Н",), chipt="ЦБН 370-18 · ≈ 7,5 МПа"), plainbg),
 ("Запускают агрегат турбодетандером на природном газе. Он раскручивает компрессор и отключается примерно на 2500 оборотах.", {"турбодетандером", "2500"}, 3, sc(hl=("ОК",), flows=("air",), chipt="пуск: турбодетандер → отключение ≈ 2500 об/мин"), plainbg),
 ("Итог: 10 мегаватт и КПД около 28 процентов. По нынешним меркам немного, но её до сих пор ценят за надёжность и ремонтопригодность.", {"28", "процентов.", "надёжность"}, 3, numbers, plainbg),
 ("Работал на ГТК-10-4? Напиши, на какой КС, и сохрани ролик.", {"ГТК-10-4?", "сохрани"}, 3, tend, plainbg),
]
TSTAGES = ["ЧТО ЭТО", "КАК ИДЁТ ВОЗДУХ", "ТУРБИНЫ И НАГНЕТАТЕЛЬ", "ЦИФРЫ"]
TDURS = [dur_of(s[0]) for s in TS]

def theader(img, si, stage):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 60, W - 40, 250), 36, fill=(20, 30, 50, 215))
    d.text((76, 120), "ТУРБИНА ГТК-10-4", font=F(48), fill=WHITE, anchor="lm")
    d.text((76, 192), TSTAGES[stage], font=F(38), fill=ORANGE, anchor="lm")
    frac = (si + 1) / len(TS)
    d.rounded_rectangle((780, 110, 1000, 130), 10, fill=(70, 80, 100))
    d.rounded_rectangle((780, 110, 780 + 220 * frac, 130), 10, fill=ORANGE)
    d.text((W // 2, 1860), "ГАЗОВИК · @gazovik_engineer", font=F(34), fill=(255, 255, 255, 200), anchor="mm", stroke_width=2, stroke_fill=(20, 30, 50))

TBG = {}
def tframe(si, t):
    text, acc, stage, fn, bgf = TS[si]; dur = TDURS[si]
    if si not in TBG: TBG[si] = bgf()
    img = Image.new("RGBA", (W, H)); fn(img, t, TBG[si])
    theader(img, si, stage); caption2(img, text, acc, t, dur)
    fd = 0.15; a = min(1, t / fd, (dur - t) / fd)
    if si == 0: a = min(1, (dur - t) / fd)
    if si == len(TS) - 1: a = min(1, t / fd)
    if a < 1: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - a)))))
    return img.convert("RGB")

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "info": print(len(TS), round(sum(TDURS), 1))
    elif m == "still":
        for a in sys.argv[2:]:
            si, t = a.split(":"); tframe(int(si), float(t)).save(f"tst_{int(si):02d}_{t}.jpg", quality=85)
    elif m == "scene":
        si = int(sys.argv[2]); out = f"gtk_sc{si:02d}"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for n in range(int(round(TDURS[si] * FPS))):
            p.stdin.write(tframe(si, n / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(out + ".tmp.mp4", out + ".mp4")
        else: sys.exit(1)
