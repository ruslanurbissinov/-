import sys, os, math, subprocess
os.environ.setdefault("FAST", "1")
_a = sys.argv; sys.argv = ["x", "lib"]
from voda import *
sys.argv = _a
from PIL import Image, ImageDraw

MB, MBD, MBL = (40, 80, 170), (25, 52, 120), (75, 115, 205)   # motor blue
STEEL, STEELD, ALU = (175, 180, 190), (120, 125, 135), (215, 218, 225)
CU, CUD = (205, 115, 50), (150, 75, 30)
BOXC = (55, 58, 66)
CY = 400

class V:
    """model coords -> 2x region, with part offset (ox, oy) and global zoom z"""
    def __init__(s, img, ox, oy, z):
        s.d = ImageDraw.Draw(img); s.ox, s.oy, s.z = ox, oy, z
    def p(s, x, y):
        return ((540 + (x + s.ox - 540) * s.z) * 2, (CY + (y + s.oy - CY) * s.z) * 2)
    def rect(s, b, fill, r=0, outline=None, w=0):
        x0, y0 = s.p(b[0], b[1]); x1, y1 = s.p(b[2], b[3])
        s.d.rounded_rectangle((x0, y0, x1, y1), radius=int(r * s.z * 2), fill=fill, outline=outline, width=int(w * s.z * 2) if w else 0)
    def ell(s, b, fill, outline=None, w=0):
        x0, y0 = s.p(b[0], b[1]); x1, y1 = s.p(b[2], b[3])
        s.d.ellipse((x0, y0, x1, y1), fill=fill, outline=outline, width=int(w * s.z * 2) if w else 0)
    def poly(s, pts, fill):
        s.d.polygon([s.p(x, y) for x, y in pts], fill=fill)
    def line(s, pts, fill, w):
        s.d.line([s.p(x, y) for x, y in pts], fill=fill, width=max(1, int(w * s.z * 2)))

# ---------- parts (model coords, assembled) ----------
def p_housing(v, t, st):
    v.rect((360, 525, 445, 562), MBD, 6); v.rect((615, 525, 700, 562), MBD, 6)            # feet
    v.rect((330, 262, 730, 538), MB, 22)
    for i in range(7):                                                                    # ribs
        y = 272 + i * 9; v.line([(345, y), (715, y)], MBD, 3)
        y = 528 - i * 9; v.line([(345, y), (715, y)], MBD, 3)
    v.rect((560, 300, 660, 330), (200, 40, 30), 4)                                         # nameplate
    v.line([(572, 312), (648, 312)], (255, 210, 200), 3); v.line([(572, 320), (630, 320)], (255, 210, 200), 3)
    # cutaway window: stator core with bore
    v.rect((350, 335, 710, 465), (150, 155, 165), 8)
    for x in range(356, 706, 8): v.line([(x, 338), (x, 462)], (128, 133, 143), 2)
    v.rect((350, 352, 710, 448), (35, 38, 48), 4)                                          # bore (empty)

def p_stator(v, t, st):
    g = st.get("field", 0)
    for x0 in (334, 696):                                                                  # end turns
        for yy in (338, 448):
            v.ell((x0 - 6, yy - 12, x0 + 30, yy + 26), CU, outline=CUD, w=3)
    for k in range(3):                                                                     # coils across core
        y = 340 + k * 4; v.line([(360, y), (700, y)], CU, 3); y = 458 - k * 4; v.line([(360, y), (700, y)], CU, 3)
    if g > 0:
        for x0 in (334, 696):
            for yy in (338, 448):
                v.ell((x0 - 14, yy - 20, x0 + 38, yy + 34), None, outline=(255, 200, 80, int(200 * g * (0.6 + 0.4 * math.sin(t * 8)))), w=4)

def p_rotor(v, t, st):
    sp = st.get("spin", 0)
    v.rect((180, 385, 840, 415), STEEL, 6); v.line([(185, 393), (835, 393)], (215, 220, 228), 3)   # shaft
    v.rect((200, 377, 262, 386), STEELD, 2)                                                        # key
    v.rect((375, 354, 685, 446), (95, 100, 115), 6)                                               # core
    ph = (t * sp * 1.2) % 1
    for i in range(10):
        q = ((i / 10 + ph) % 1)
        y = 360 + q * 80
        v.line([(392, y), (668, y + 10 * math.sin(q * math.pi) - 5)], ALU, 6)
    v.rect((375, 350, 392, 450), ALU, 4); v.rect((668, 350, 685, 450), ALU, 4)                     # end rings
    if st.get("current", 0) > 0:
        for i in range(6):
            q = (t * 0.8 + i / 6) % 1; x = 395 + q * 270; y = 366 + (i % 3) * 32
            v.ell((x - 7, y - 7, x + 7, y + 7), (255, 210, 60))

def p_bearings(v, t, st):
    for x0 in (300, 735):
        v.rect((x0, 366, x0 + 26, 434), STEELD, 4)
        v.rect((x0 + 3, 372, x0 + 23, 428), (90, 95, 105), 3)
        ph = (t * st.get("spin", 0) * 2) % 1
        for k in range(3):
            y = 376 + ((k / 3 + ph) % 1) * 44
            v.ell((x0 + 6, y - 7, x0 + 20, y + 7), ALU)
        v.rect((x0, 384, x0 + 26, 416), STEEL, 2)

def p_shield_f(v, t, st):
    v.rect((303, 282, 333, 518), MBL, 10); v.rect((295, 360, 333, 440), MB, 8); v.rect((298, 386, 333, 414), (35, 38, 48), 3)
    for y in (295, 500): v.ell((310, y - 6, 322, y + 6), MBD)

def p_shield_r(v, t, st):
    v.rect((727, 282, 757, 518), MBL, 10); v.rect((727, 360, 765, 440), MB, 8); v.rect((727, 386, 762, 414), (35, 38, 48), 3)
    for y in (295, 500): v.ell((738, y - 6, 750, y + 6), MBD)

def p_fan(v, t, st):
    v.rect((770, 380, 800, 420), (200, 170, 0), 6)
    a0 = t * st.get("spin", 0) * 5
    for k in range(6):
        a = a0 + k * math.pi / 3; y = CY - 105 * math.cos(a); w = 0.5 + 0.5 * abs(math.sin(a))
        col = YEL if math.sin(a) > 0 else (215, 180, 0)
        v.poly([(772, CY), (798, CY), (798 - 4 * w, y), (772 + 4 * w, y)], col)
        v.ell((768, y - 10 * w - 4, 802, y + 10 * w + 4), col)

def p_cover(v, t, st):
    v.rect((762, 285, 872, 515), MB, 40)
    v.rect((762, 285, 790, 515), MBD, 6)
    for i in range(8):
        y = 318 + i * 24; v.line([(812, y), (862, y)], (20, 30, 60), 6)

def p_box(v, t, st):
    v.rect((478, 222, 602, 266), BOXC, 8); v.rect((470, 210, 610, 228), (75, 78, 88), 6)
    for x in range(488, 600, 14): v.line([(x, 214), (x, 224)], (40, 42, 50), 3)
    v.rect((602, 232, 628, 256), (230, 230, 232), 5); v.rect((626, 236, 640, 252), (40, 40, 44), 3)   # gland + cable

PARTS = {  # name: (draw, exploded offset, stagger index)
    "housing": (p_housing, (0, 0), 0),
    "stator": (p_stator, (0, 0), 0),
    "rotor": (p_rotor, (-30, 250), 5),
    "bearings": (p_bearings, (-30, 250), 5),
    "shield_f": (p_shield_f, (-150, 0), 4),
    "shield_r": (p_shield_r, (80, 0), 3),
    "fan": (p_fan, (140, 0), 2),
    "cover": (p_cover, (215, 0), 1),
    "box": (p_box, (0, -150), 0.2),
}
ORDER = ["housing", "stator", "rotor", "bearings", "shield_f", "shield_r", "fan", "cover", "box"]

def part_e(E, idx):
    return ease(max(0, min(1, (E - idx * 0.08) / 0.55)))

def zoom(E): return 1.25 - 0.32 * ease(E)

def part_pos(name, E):
    _, (ox, oy), idx = PARTS[name]; e = part_e(E, idx); return ox * e, oy * e

def draw_motor(img, t, E, focus=(), fa=0.0, st=None):
    st = st or {}
    z = zoom(E)
    dim = Image.new("RGBA", (W * 2, RH * 2)); fg = Image.new("RGBA", (W * 2, RH * 2))
    for n in ORDER:
        fn = PARTS[n][0]; ox, oy = part_pos(n, E)
        tgt = fg if (not focus or n in focus) else dim
        fn(V(tgt, ox, oy, z), t, st)
    # ground shadow
    d = ImageDraw.Draw(img)
    if fa > 0:
        a = dim.getchannel("A").point(lambda v: int(v * (1 - 0.72 * fa))); dim.putalpha(a)
    dim.alpha_composite(fg)
    put_region(img, dim)

def to_img(x, y, E, name):
    """model point of a part -> image coords"""
    ox, oy = part_pos(name, E); z = zoom(E)
    return 540 + (x + ox - 540) * z, RY + CY + (y + oy - CY) * z

def tag(img, x, y, s, a=1.0, col=ORANGE, tx=None, ty=None):
    if a <= 0: return
    d = ImageDraw.Draw(img); f = F(30); w = d.textlength(s, font=f)
    tx = x if tx is None else tx; ty = y - 70 if ty is None else ty
    tx = max(w / 2 + 30, min(W - w / 2 - 30, tx))
    d.line([(x, y), (tx, ty)], fill=(20, 30, 50, int(230 * a)), width=3)
    d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=col + (int(255 * a),))
    d.rounded_rectangle((tx - w / 2 - 18, ty - 26, tx + w / 2 + 18, ty + 26), 22, fill=(20, 30, 50, int(225 * a)))
    d.text((tx, ty), s, font=f, fill=(255, 255, 255, int(255 * a)), anchor="mm")

TAGS = [  # part, model point, label, label offset
    ("box", (478, 240), "клеммная коробка", (-190, 0)),
    ("cover", (840, 290), "кожух", (0, -110)),
    ("fan", (785, 300), "вентилятор", (0, -175)),
    ("shield_r", (742, 285), "задний щит", (-40, -110)),
    ("shield_f", (318, 518), "передний щит", (0, 45)),
    ("housing", (450, 262), "станина + статор", (0, -60)),
    ("rotor", (560, 446), "ротор", (0, 80)),
    ("bearings", (748, 434), "подшипник", (40, 80)),
    ("rotor", (200, 415), "вал", (0, 75)),
]

def all_tags(img, t, E, t0=0.0, only=None):
    for i, (n, (x, y), s, (dx, dy)) in enumerate(TAGS):
        if only and n not in only: continue
        a = ease((t - t0 - i * 0.18) / 0.3)
        px, py = to_img(x, y, E, n); tag(img, px, py, s, a, tx=px + dx, ty=py + dy)

def inset(img, t, a, kind):
    if a <= 0: return
    cx, cy, R = 870, 1170, 120
    d = ImageDraw.Draw(img)
    d.ellipse((cx - R - 14, cy - R - 14, cx + R + 14, cy + R + 14), fill=(250, 250, 248, int(245 * a)), outline=(20, 30, 50, int(255 * a)), width=5)
    if kind == "field":
        for k, col in enumerate([(214, 60, 40), (60, 160, 60), (40, 100, 210)]):
            ang = k * 2 * math.pi / 3
            for sgn in (1, -1):
                x = cx + sgn * 92 * math.cos(ang); y = cy + sgn * 92 * math.sin(ang)
                d.rounded_rectangle((x - 16, y - 16, x + 16, y + 16), 6, fill=col + (int(255 * a),))
        ang = t * 3
        x1, y1 = cx + 70 * math.cos(ang), cy + 70 * math.sin(ang)
        d.line([(cx - (x1 - cx), cy - (y1 - cy)), (x1, y1)], fill=ORANGE + (int(255 * a),), width=10)
        d.ellipse((x1 - 14, y1 - 14, x1 + 14, y1 + 14), fill=ORANGE + (int(255 * a),))
        d.text((cx, cy + R + 44), "вращающееся поле", font=F(28), fill=DARK + (int(255 * a),), anchor="mm")
    else:  # star / delta terminals
        star = (t % 3) < 1.5
        pts = [(cx - 70 + i * 70, cy - 40 + j * 80) for j in range(2) for i in range(3)]
        for x, y in pts: d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(205, 160, 60, int(255 * a)), outline=DARK + (int(255 * a),), width=3)
        jc = (230, 70, 40, int(255 * a))
        if star: d.rounded_rectangle((pts[0][0] - 22, pts[0][1] - 10, pts[2][0] + 22, pts[2][1] + 10), 10, fill=jc)
        else:
            for i in range(3):
                x0, y0 = pts[i]
                d.line([(x0, y0), (pts[3 + i][0], pts[3 + i][1])], fill=jc, width=12)
        for x, y in pts: d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(90, 70, 30, int(255 * a)))
        d.text((cx, cy + R + 44), "ЗВЕЗДА" if star else "ТРЕУГОЛЬНИК", font=F(32), fill=ORANGE + (int(255 * a),), anchor="mm", stroke_width=2, stroke_fill=(20, 30, 50, int(255 * a)))

def air(img, t, E, a):
    d = ImageDraw.Draw(img)
    for i in range(14):
        q = (t * 0.7 + i / 14) % 1; row = i % 2
        x0, y0 = to_img(860 - q * 520, 255 if row == 0 else 545, E, "housing")
        d.ellipse((x0 - 8, y0 - 8, x0 + 8, y0 + 8), fill=(80, 170, 235, int(220 * a * math.sin(q * math.pi))))

def heat(img, t, a):
    d = ImageDraw.Draw(img)
    for i in range(8):
        q = (t * 0.6 + i / 8) % 1
        x, y = to_img(370 + i * 48, 255, 1.0, "housing"); y -= q * 110
        d.arc((x - 14, y - 20, x + 14, y + 20), 270, 90, fill=(230, 90, 40, int(200 * a * (1 - q))), width=5)

# ---------- scenes ----------
def sc(focus=(), E=0.0, spin=0, name=None, sub=None, col=BLUE, extra=None, tags=None, field=0, current=0):
    def s(img, t, bg):
        img.alpha_composite(bg)
        fa = ease((t - 0.2) / 0.5) if focus else 0
        draw_motor(img, t, E, focus, fa, {"spin": spin, "field": field, "current": current})
        if tags: all_tags(img, t, E, 0.3, tags)
        if extra: extra(img, t)
        if name: put_name(img, t, name, sub, col)
    return s

def m_hook(img, t, bg):
    img.alpha_composite(bg)
    E = 0.35 * ease((t - 2.6) / 0.8) if t > 2.6 else 0
    draw_motor(img, t, E, st={"spin": 1})
    put_name(img, t, "ЧТО ВНУТРИ?", "асинхронный электродвигатель", ORANGE)

def m_explode(img, t, bg):
    img.alpha_composite(bg)
    E = 0.35 + 0.65 * ease(t / 1.8)
    draw_motor(img, t, E, st={"spin": 0.3})
    all_tags(img, t, 1.0, 1.6)

def m_assemble(img, t, bg):
    img.alpha_composite(bg)
    E = 1 - ease(t / 1.5)
    draw_motor(img, t, E, st={"spin": 1 if t > 1.5 else 0})
    if t > 1.5:
        put_name(img, t - 1.5, "СОБРАН И В РАБОТЕ", "крутит насос, вентилятор АВО, маслонасос", GREEN)

def m_end(img, t, bg):
    img.alpha_composite(bg)
    p = ease(t / 0.4); d = ImageDraw.Draw(img)
    d.rounded_rectangle((60, 340, 1020, 760), 40, fill=YEL + (int(255 * p),))
    for i, s in enumerate(["Какой агрегат", "разобрать дальше?"]):
        d.text((W / 2, 470 + i * 120), s, font=F(74), fill=DARK + (int(255 * p),), anchor="mm")
    q = ease((t - 0.8) / 0.4)
    d.text((W / 2, 860), "Пишите в комментариях", font=F(48), fill=DARK + (int(255 * q),), anchor="mm")
    d.text((W / 2, 950), "@gazovik_engineer", font=F(52), fill=ORANGE + (int(255 * q),), anchor="mm")

X = 1.0
MS = [
 ("Что внутри электродвигателя? Разбираем его по деталям.", {"внутри", "по", "деталям."}, 0, m_hook),
 ("Снимаем кожух, вентилятор, щиты и достаём ротор. Вот все узлы.", {"кожух,", "вентилятор,", "щиты", "ротор."}, 1, m_explode),
 ("Станина: рёбра отводят тепло, а лапы крепят двигатель к раме.", {"Станина:", "рёбра", "лапы"}, 2,
  sc(("housing",), X, 0, "СТАНИНА", "корпус с рёбрами охлаждения и лапами", BLUE)),
 ("Статор: три медные обмотки создают вращающееся магнитное поле.", {"Статор:", "вращающееся", "магнитное", "поле."}, 2,
  sc(("stator",), X, 0, "СТАТОР", "медные обмотки в пакете из стальных листов", CUD, lambda img, t: inset(img, t, ease((t - 0.6) / 0.4), "field"), field=1)),
 ("Ротор «беличья клетка»: поле наводит ток в стержнях, и ротор начинает вращаться.", {"«беличья", "клетка»:", "вращаться."}, 2,
  sc(("rotor",), X, 1, "РОТОР", "«беличья клетка»: алюминиевые стержни и кольца", BLUE, current=1)),
 ("Подшипники держат вал по центру и дают ему крутиться. Щиты закрывают торцы.", {"Подшипники", "Щиты"}, 2,
  sc(("bearings", "shield_f", "shield_r"), X, 1, "ПОДШИПНИКИ И ЩИТЫ", "вал крутится по центру статора", BLUE)),
 ("Вентилятор на валу гонит воздух вдоль рёбер, кожух его защищает.", {"Вентилятор", "воздух", "кожух"}, 2,
  sc(("fan", "cover"), X, 1, "ВЕНТИЛЯТОР И КОЖУХ", "охлаждают двигатель снаружи", BLUE)),
 ("Клеммная коробка: сюда заводят кабель и собирают схему звезда или треугольник.", {"Клеммная", "коробка:", "звезда", "треугольник."}, 2,
  sc(("box",), X, 0, "КЛЕММНАЯ КОРОБКА", "подключение кабеля питания", BLUE, lambda img, t: inset(img, t, ease((t - 0.6) / 0.4), "box"))),
 ("Собираем обратно, и двигатель снова в работе.", {"Собираем", "в", "работе."}, 3, m_assemble),
 ("Какой агрегат разобрать следующим? Пишите в комментариях.", {"следующим?"}, 3, m_end),
]
# heat animation for the stator-housing scene
_s = MS[2][3]
def _st(img, t, bg, _s=_s):
    _s(img, t, bg); heat(img, t, ease((t - 0.5) / 0.4))
MS[2] = MS[2][:3] + (_st,)
_f = MS[6][3]
def _ft(img, t, bg, _f=_f):
    _f(img, t, bg); air(img, t, 0.0, ease((t - 0.5) / 0.4))
MS[6] = MS[6][:3] + (_ft,)

MSTG = ["ОБЩИЙ ВИД", "РАЗБОРКА", "УЗЛЫ ДВИГАТЕЛЯ", "СБОРКА"]
MDUR = [max(dur_of(s[0]), 4.2 if i in (1, 8) else 0) for i, s in enumerate(MS)]



# ---------- voice version: captions follow the recorded phrases ----------
VOICE = os.environ.get("VOICE")
VKEEP = [0, 1, 2, 3, 4, 5, 9]
VSTART = [0, 4.81, 10.6, 15.77, 20.36, 27.9, 34.3]
VEND = 43.1
VPH = [
 [[("Что внутри электродвигателя?", 0.73, 2.34)], [("Разбираем его по деталям.", 2.80, 4.45)]],
 [[("Снимаем кожух,", 5.17, 6.03), ("вентилятор,", 6.41, 7.11), ("щиты", 7.30, 7.73), ("и достаём ротор.", 7.87, 8.86)], [("Вот все узлы.", 9.26, 10.21)]],
 [[("Станина:", 11.01, 11.54), ("рёбра", 11.93, 12.38), ("отводят тепло,", 12.63, 13.46)], [("а лапы крепят двигатель к раме.", 13.87, 15.47)]],
 [[("Статор:", 16.06, 16.60), ("три медные обмотки создают вращающееся магнитное поле.", 17.00, 20.05)]],
 [[("Ротор", 20.68, 21.12), ("«беличья клетка»:", 21.60, 22.85)], [("поле наводит ток в стержнях,", 23.81, 25.76), ("и ротор начинает вращаться.", 25.96, 27.36)]],
 [[("Подшипники держат вал по центру", 28.48, 29.88), ("и дают ему крутиться.", 30.01, 31.84)], [("Щиты", 32.15, 32.65), ("закрывают торцы.", 32.82, 33.88)]],
 [[("Какой агрегат разобрать следующим?", 34.74, 36.24)], [("Пишите", 37.71, 39.00), ("в комментариях.", 39.23, 40.9)]],
]
VACC = {"внутри", "деталям.", "кожух,", "вентилятор,", "щиты", "ротор.", "Станина:", "рёбра", "лапы", "Статор:", "вращающееся", "магнитное", "поле.",
        "«беличья", "клетка»:", "вращаться.", "Подшипники", "Щиты", "следующим?", "комментариях."}

def m_end_v(img, t, bg):
    if t < 1.9:
        img.alpha_composite(bg); E = 1 - ease(t / 1.4)
        draw_motor(img, t, E, st={"spin": 1 if t > 1.4 else 0})
    else:
        m_end(img, t - 1.9, bg)

def vwords(disp, sc0):
    out = []
    for txt, a, b in disp:
        ws = txt.split(" "); vv = [max(1, sum(c in "аеёиоуыэюяАЕЁИОУЫЭЮЯ" for c in w)) for w in ws]; tot = sum(vv); acc = 0
        for w, v in zip(ws, vv):
            out.append((w, a - sc0 + (b - a) * acc / tot - 0.08)); acc += v
    return out

def caption_v(img, si, t):
    disps = VPH[si]; sc0 = VSTART[si]
    cur = None
    for dsp in disps:
        if t >= dsp[0][1] - sc0 - 0.25 or cur is None: cur = dsp
    ws = vwords(cur, sc0)
    if t < ws[0][1] - 0.2: return
    d = ImageDraw.Draw(img); words = [w for w, _ in ws]; lines = layout(words, d)
    k = sum(1 for _, tt in ws if tt <= t); k = max(k, 1)
    shown = []; i = 0
    for ln in lines:
        if i < k: shown.append(ln)
        i += len(ln)
    y0 = 1420
    d.rounded_rectangle((30, y0 - 60, W - 30, y0 + (len(shown) - 1) * 84 + 60), 40, fill=(20, 30, 50, 190))
    i = 0
    for li, ln in enumerate(shown):
        total = d.textlength(" ".join(ln), font=CAP_F); x = W / 2 - total / 2; y = y0 + li * 84
        for w in ln:
            if i < k:
                d.text((x, y), w, font=CAP_F, fill=ORANGE if w in VACC else WHITE, anchor="lm", stroke_width=3, stroke_fill=(10, 15, 30))
            x += d.textlength(w + " ", font=CAP_F); i += 1

if VOICE:
    MS = [MS[i] for i in VKEEP]
    MS[-1] = MS[-1][:3] + (m_end_v,)
    MDUR = [b - a for a, b in zip(VSTART, VSTART[1:] + [VEND])]

def mhead(img, si, stage):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 60, W - 40, 250), 36, fill=(20, 30, 50, 215))
    d.text((76, 120), "ЧТО ВНУТРИ? ЭЛЕКТРОДВИГАТЕЛЬ", font=F(44), fill=WHITE, anchor="lm")
    d.text((76, 192), MSTG[stage], font=F(36), fill=ORANGE, anchor="lm")
    frac = (si + 1) / len(MS)
    d.rounded_rectangle((780, 180, 1000, 200), 10, fill=(70, 80, 100))
    d.rounded_rectangle((780, 180, 780 + 220 * frac, 200), 10, fill=ORANGE)
    d.text((W // 2, 1860), "ГАЗОВИК · @gazovik_engineer", font=F(34), fill=(255, 255, 255, 200), anchor="mm", stroke_width=2, stroke_fill=(20, 30, 50))

def mfr(si, t):
    text, acc, stage, fn = MS[si]; dur = MDUR[si]
    img = Image.new("RGBA", (W, H)); fn(img, t, UBG)
    mhead(img, si, stage)
    if VOICE: caption_v(img, si, t)
    else: caption2(img, text, acc, t, dur)
    fd = 0.12
    a_in = 1 if si in (0, 1) else min(1, t / fd)
    a_out = 1 if si in (0, len(MS) - 1) else min(1, (dur - t) / fd)
    a = min(a_in, a_out)
    if a < 1: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - a)))))
    return img.convert("RGB")

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "info": print(len(MS), round(sum(MDUR), 1), MDUR)
    elif m == "still":
        for a in sys.argv[2:]:
            si, t = a.split(":"); mfr(int(si), float(t)).save(f"ms_{int(si):02d}_{t}.jpg", quality=85)
    elif m == "scene":
        si = int(sys.argv[2]); out = f"motor_sc{si:02d}"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for n in range(int(round(MDUR[si] * FPS))):
            p.stdin.write(mfr(si, n / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(out + ".tmp.mp4", out + ".mp4")
        else: sys.exit(1)
