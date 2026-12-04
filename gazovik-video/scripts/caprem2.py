import sys, os, math, subprocess
_a = sys.argv; sys.argv = ["x", "lib"]
from caprem import *
sys.argv = _a
from PIL import Image, ImageDraw

FULL = [k for k in ALL if k != "falseshaft"] + ["coupling", "guard", "crescent", "stcover"]

def extras(img, t, inst, focus):
    r = big_region(); d = D2(r); g = []
    on = lambda k: k in inst
    if on("coupling"):
        d.rect((0, AY - 16, 86, AY + 16), (120, 125, 135), 4); d.rect((80, AY - 40, 104, AY + 40), (150, 155, 165), 4)
        g.append(("coupling", (0, AY - 44, 108, AY + 44)))
    if on("guard"):
        d.rect((0, AY - 80, 108, AY + 80), (90, 140, 200, 120), 8, outline=(60, 100, 160), w=4)
        g.append(("guard", (0, AY - 84, 112, AY + 84)))
    if on("crescent"):
        d.arc((108, AY - 110, 188, AY - 30), 200, 340, (110, 115, 125), 10); d.arc((108, AY + 30, 188, AY + 110), 20, 160, (110, 115, 125), 10)
        g.append(("crescent", (104, AY - 112, 192, AY + 112)))
    if on("stcover"):
        d.rect((0, 130, 60, 250), (110, 115, 125), 6); d.text((30, 190), "СТ", 22, WHITE)
        g.append(("stcover", (0, 126, 64, 254)))
    if on("align"):
        d.ell((40, AY - 150, 100, AY - 90), WHITE, outline=DARK, w=3); d.line([(70, AY - 120), (70 + 18 * math.cos(t * 3), AY - 120 + 18 * math.sin(t * 3))], RED, 3)
        d.line([(70, AY - 90), (92, AY - 40)], DARK, 4)
        g.append(("align", (34, AY - 156, 106, AY - 36)))
    if on("heat"):
        for k in range(10): d.line([(160 + k * 90, 700), (200 + k * 90, 700)], (200, 60, 40), 5)
        g.append(("heat", (150, 690, 1060, 710)))
    if on("rails2"):
        d.rect((300, 612, 1080, 622), (90, 90, 95), 3); d.rect((300, 626, 1080, 636), (90, 90, 95), 3)
        for x in (420, 700, 980): d.rect((x - 18, 636, x + 18, 690), (220, 60, 40), 4)
        g.append(("rails2", (296, 608, 1080, 694)))
    for k, (x0, y0, x1, y1) in g:
        if k in focus:
            p = 0.55 + 0.45 * math.sin(t * 6)
            d.rect((x0 - 6, y0 - 6, x1 + 6, y1 + 6), None, 8, outline=A(ORANGE, p), w=5)
    put_region(img, r)

def U(before, removed=(), added=(), name="", sub="", col=BLUE, t_sw=2.2, temp=(), extra=None, dx=None):
    """parts in `removed` glow then disappear; parts in `added` appear and glow"""
    def s(img, t, bg):
        img.alpha_composite(bg)
        inst = list(before) + (list(added) if t > 0.6 else [])
        if t > t_sw: inst = [k for k in inst if k not in removed]
        foc = tuple(removed) if t <= t_sw else tuple(added)
        bdx = 0 if dx is None else dx(t)
        unit(img, t, inst, foc, bdx, temp, 0, None)
        extras(img, t, inst, foc)
        if extra: extra(img, t)
        put_name(img, t, name, sub, col)
    return s

# ---- GMN bench ----
def gmn_bench(img, t, mode="dis", newp=()):
    r = big_region(); d = D2(r)
    e = ease((t - 0.6) / 2.0) if mode == "dis" else 1 - ease((t - 2.8) / 1.6)
    parts = [("корпус", (540, 220), (540, 120)), ("винтовой блок", (420, 420), (230, 420)), ("обгонная муфта", (560, 420), (560, 600)),
             ("большая шестерня", (680, 420), (860, 420)), ("подшипник", (790, 420), (980, 640))]
    out = []
    for i, (nm, p0, p1) in enumerate(parts):
        x = p0[0] + (p1[0] - p0[0]) * e; y = p0[1] + (p1[1] - p0[1]) * e
        if nm == "корпус":
            d.rect((x - 260, y - 50, x + 260, y + 50), (95, 100, 112), 14)
        elif nm == "винтовой блок":
            d.rect((x - 90, y - 70, x + 90, y + 70), (130, 135, 145), 10)
            for k in range(2):
                yy = y - 30 + k * 60
                for j in range(8): d.ell((x - 80 + j * 20, yy - 18, x - 60 + j * 20, yy + 18), (210, 215, 225) if "винты" in newp else (180, 185, 195))
        elif nm == "обгонная муфта":
            d.ell((x - 45, y - 45, x + 45, y + 45), (160, 165, 175)); d.ell((x - 20, y - 20, x + 20, y + 20), (70, 72, 80))
        elif nm == "большая шестерня":
            for k in range(16):
                a = k * math.pi / 8
                d.line([(x + 70 * math.cos(a), y + 70 * math.sin(a)), (x + 90 * math.cos(a), y + 90 * math.sin(a))], (130, 135, 145), 14)
            d.ell((x - 75, y - 75, x + 75, y + 75), (150, 155, 165)); d.ell((x - 22, y - 22, x + 22, y + 22), (70, 72, 80))
        else:
            d.ell((x - 40, y - 40, x + 40, y + 40), BRZ if "подшипник" in newp else (160, 165, 175)); d.ell((x - 18, y - 18, x + 18, y + 18), (70, 72, 80))
        out.append((nm, x, y))
    put_region(img, r)
    for i, (nm, x, y) in enumerate(out):
        lab = nm + (" — новые винты" if nm == "винтовой блок" and "винты" in newp else "") + (" — новый" if nm == "подшипник" and "подшипник" in newp else "")
        ta = ease((t - 2.2 - i * 0.2) / 0.3) if mode == "dis" else ease((t - 0.4 - i * 0.2) / 0.3) * (1 - ease((t - 2.5) / 0.3))
        tagx(img, x, RY + y + (70 if nm != "корпус" else 0), lab, ta, x, RY + y + (130 if i % 2 else 170) if nm != "корпус" else RY + y - 80)

# ---- inspection overlays on the bundle stand ----
def s_scan(name, sub, rotor=True, cover=True, oxide=False, col=BLUE):
    def s(img, t, bg):
        img.alpha_composite(bg)
        bundle_stand(img, t, rotor_y=0.75 if rotor else 2.5, cover_y=0.0 if cover else -1, labs=False)
        d = ImageDraw.Draw(img)
        if oxide:
            q = ease((t - 0.8) / 1.2)
            d.rounded_rectangle((200, RY + 120, 880, RY + 280), 10, fill=(235, 120, 40, int(170 * q)))
        x = 200 + (680 * ((t * 0.35) % 1))
        d.line([(x, RY + 60), (x, RY + 620)], fill=(255, 40, 40, 200), width=5)
        d.ellipse((x - 10, RY + 50, x + 10, RY + 70), fill=(255, 40, 40))
        put_name(img, t, name, sub, col)
    return s

def s_penetrant(img, t, bg):
    img.alpha_composite(bg)
    bundle_stand(img, t, rotor_y=0.75, cover_y=-1)
    d = ImageDraw.Draw(img); ry = RY + 440 - 225
    q1 = ease((t - 0.6) / 0.8); q2 = ease((t - 2.4) / 0.8)
    d.rounded_rectangle((90, ry - 120, 990, ry + 120), 20, fill=(220, 40, 40, int(90 * q1 * (1 - q2))))
    d.rounded_rectangle((90, ry - 120, 990, ry + 120), 20, fill=(250, 250, 250, int(170 * q2)))
    bubble(img, t, "трещин не выявлено", 540, RY + 760, 3.6, GREEN)
    put_name(img, t, "КАПИЛЛЯРНЫЙ КОНТРОЛЬ", "пенетрант → проявитель", RED)

def s_diffusers(mode):
    def s(img, t, bg):
        img.alpha_composite(bg)
        bundle_stand(img, t, rotor_y=2.5, cover_y=-1, labs=False)
        r = big_region(); d = D2(r)
        e = ease((t - 0.6) / 1.6); e = e if mode == "out" else 1 - e
        for i, x in enumerate((320, 440, 560, 680)):
            y = 440 - 260 * e
            d.rect((x - 14, y + 10, x + 14, y + 150), (225, 228, 235), 6)
        put_region(img, r)
        if mode == "out": measure(img, t, 306, 334, RY + 150, "замер диффузоров", 2.4)
        put_name(img, t, "ПРОМЕЖУТОЧНЫЕ ДИФФУЗОРЫ", "снять, очистить, замерить" if mode == "out" else "сканирование и обратный монтаж", BLUE)
    return s

def s_rollout(img, t, bg):
    img.alpha_composite(bg)
    inst = ["bundle"] + (["endcover"] if t < 1.2 else [])
    unit(img, t, inst, ("endcover",) if t < 1.2 else ("bundle",), 300 * ease((t - 1.4) / 2.2), (), 1, None)
    extras(img, t, ["rails2"], ())
    put_name(img, t, "ВЫКАТКА СПЧ", "торцевая крышка снята, СПЧ — по рельсам", BLUE)

def s_open_spch(img, t, bg):
    img.alpha_composite(bg)
    bundle_stand(img, t, rotor_y=0, cover_y=ease((t - 0.4) / 1.6))
    put_name(img, t, "ВСКРЫТИЕ СПЧ", "верхняя половина и выхлопная улитка", BLUE)

def s_rotor_out(img, t, bg):
    img.alpha_composite(bg)
    bundle_stand(img, t, rotor_y=0.75 * ease((t - 0.3) / 1.4), cover_y=-1, clean=ease((t - 2.2) / 0.5), labs=t < 1.8)
    put_name(img, t, "РОТОР ИЗ СПЧ", "лабиринты сняты, всё — на чистку", BLUE)

def s_cleaning_bench(name, sub, items):
    def s(img, t, bg):
        img.alpha_composite(bg)
        card_bench(img, t, items)
        put_name(img, t, name, sub, BLUE)
    return s

def card_bench(img, t, items):
    d = ImageDraw.Draw(img)
    for i, s in enumerate(items):
        q = ease((t - 0.3 - i * 0.5) / 0.3)
        if q <= 0: continue
        y = 560 + i * 140
        d.rounded_rectangle((70, y - 52, W - 70, y + 52), 30, fill=(255, 255, 255, int(240 * q)), outline=BLUE + (int(255 * q),), width=5)
        d.ellipse((100, y - 28, 156, y + 28), fill=GREEN + (int(255 * q),))
        d.line([(114, y), (125, y + 13), (144, y - 13)], fill=WHITE, width=7)
        d.text((185, y), s, font=F(38), fill=DARK + (int(255 * q),), anchor="lm")

def s_vibsens(img, t, bg):
    img.alpha_composite(bg)
    inst = [k for k in FULL if k not in ("vib_de", "vib_nde")] + (["vib_de", "vib_nde"] if t > 1.0 else [])
    inst = [k for k in inst if k in ("bundle", "endcover", "segments", "jb_de", "jb_nde", "vib_de", "vib_nde")]
    unit(img, t, inst, ("vib_de", "vib_nde"), 0, (), 0, None)
    bubble(img, t, "8 новых датчиков: 4 DE + 4 NDE", 540, RY + 760, 1.4, GREEN)
    put_name(img, t, "ДАТЧИКИ ВИБРАЦИИ", "замена всех восьми", GREEN)

# assembly reused from first video
def re_name(fn, name, sub, col=BLUE):
    def s(img, t, bg):
        fn(img, t, bg); put_name(img, t, name, sub, col)
    return s

def s_drum2(img, t, bg):
    img.alpha_composite(bg); bundle_stand(img, t, rotor_y=0.75 * (1 - ease((t - 3.0) / 1.5)), focus=("drum", "labs"))
    measure(img, t, 700, 750, RY + 280, "зазор барабана", 1.0)
    put_name(img, t, "УПЛОТНЕНИЕ БАРАБАНА", "предварительная установка и замеры", BLUE)

def s_inter(img, t, bg):
    img.alpha_composite(bg); bundle_stand(img, t, rotor_y=0.75 * (1 - ease((t - 2.6) / 1.5)), focus=("labs",))
    measure(img, t, 270, 290, RY + 425, "зазоры уплотнений", 1.2)
    put_name(img, t, "МЕЖСТУПЕНЧАТЫЕ УПЛОТНЕНИЯ", "замер зазоров, ротор — в нижний корпус", BLUE)

def s_close2(img, t, bg):
    img.alpha_composite(bg); bundle_stand(img, t, rotor_y=0, cover_y=1 - ease((t - 0.6) / 1.5), focus=("seal", "drum"))
    put_name(img, t, "ЗАКРЫТИЕ СПЧ", "кольцо барабана, разъём, динамометрический ключ", BLUE)

def s_in2(img, t, bg):
    img.alpha_composite(bg)
    p = ease((t - 0.3) / 2.2)
    unit(img, t, ["bundle"], ("bundle",), 300 * (1 - p), (), 0, None)
    extras(img, t, ["rails2"] if t < 3.4 else [], ())
    put_name(img, t, "СПЧ В КОРПУС", "по рельсам, затем направляющие снимают", BLUE)

def x_meas(s, x0, x1, y, t0=1.2):
    return lambda img, t: measure(img, t, x0, x1, RY + y, s, t0)
def x_bub(s, t0=1.5, col=BLUE):
    return lambda img, t: bubble(img, t, s, 540, RY + 760, t0, col)

# ---- assembly states ----
D_ALL = FULL
D1_REM = ["oil_nde", "oil_de", "oil_gmn", "vib_de", "vib_nde"]
D1 = [k for k in D_ALL if k not in D1_REM]
D2_REM = ["guard", "ts_de", "ts_nde", "ax", "cables", "sealgas", "air"]
DD2 = [k for k in D1 if k not in D2_REM]
D2b_REM = ["gmn", "hsgear"]
D2b = [k for k in DD2 if k not in D2b_REM]
D3_REM = ["coupling"]
D3 = [k for k in D2b if k not in D3_REM]
D3b_REM = ["crescent", "cover_de"]
D3b = [k for k in D3 if k not in D3b_REM]
D4_REM = ["thrust", "baldisk", "jb_de"]
D4 = [k for k in D3b if k not in D4_REM]
D7a_REM = ["tert_nde", "dgs_nde", "nde_lab", "jb_nde"]
D7a = [k for k in D4 if k not in D7a_REM]
D7b_REM = ["tert_de", "segments"]
D7b = [k for k in D7a if k not in D7b_REM]
ROLL = [k for k in D7b if k not in ("endcover",)]

A24 = ["bundle", "endcover", "segments", "oil_nde", "stcover"]
A28 = A24 + ["nde_lab", "dgs_nde"]
A29 = A28 + ["tert_nde", "jb_nde"]
A30 = A29 + ["ts_nde", "vib_nde", "thrust", "baldisk", "ax", "de_lab"]
A33a = A30 + ["hsgear", "cables"]
A33b = A33a + ["dgs_de", "tert_de", "jb_de", "ts_de", "vib_de"]
A33c = A33b + ["cover_de", "crescent", "coupling"]
A34 = A33c + ["gmn", "oil_de", "oil_gmn", "guard"]
A35 = A34 + ["sealgas", "air", "heat"]

PS = [
 ("Капитальный ремонт центробежного нагнетателя: полная разборка, дефектовка и сборка по дням. Наработка — 78 024 часа.", {"разборка,", "дефектовка", "сборка", "78 024"}, 0, None,
  U(D_ALL, (), (), "КАПРЕМОНТ ЦБН", "разборка · дефектовка · сборка", ORANGE)),
 ("День 1. Снимают болты кожуха силовой турбины, отключают датчики вибрации, снимают манометры, термометры и маслопроводы.", {"кожуха", "датчики", "вибрации,", "маслопроводы."}, 1, 4,
  U(D_ALL, D1_REM + ["stcover"], (), "НАЧАЛО РАЗБОРКИ", "датчики, КИП и маслопроводы", RED)),
 ("День 2. Снимают корпус промежуточного вала и его болты. Отключают датчики температуры и осевого сдвига, снимают трубопроводы СГУ и масла.", {"промежуточного", "вала", "трубопроводы", "СГУ"}, 2, 8,
  U(D1, D2_REM, (), "ПРОМВАЛ И ОБВЯЗКА", "корпус вала, кабели, трубы СГУ", RED)),
 ("Демонтаж главного маслонасоса: снимают его корпус, сам насос и шестерню на валу нагнетателя.", {"главного", "маслонасоса:", "шестерню"}, 2, 8,
  U(DD2, D2b_REM, (), "ДЕМОНТАЖ ГМН", "корпус, насос, шестерня на валу", RED)),
 ("День 3. Снимают термокомпенсаторный корпус, промежуточный вал, полумуфты с обеих сторон и диск полумуфты со стороны турбины.", {"термокомпенсаторный", "промежуточный", "полумуфты"}, 3, 10,
  U(D2b, D3_REM, (), "ПРОМЕЖУТОЧНЫЙ ВАЛ", "вал, полумуфты, диск полумуфты", RED)),
 ("Снимают крышки-полумесяцы с приводной стороны, ставят центровочный инструмент и записывают предварительную центровку.", {"полумесяцы", "предварительную", "центровку."}, 3, 10,
  U(D3, D3b_REM, ("align",), "ПРЕДВАРИТЕЛЬНАЯ ЦЕНТРОВКА", "замер «как было» до разборки", BLUE, 1.4, extra=x_bub("данные центровки записаны", 2.6, GREEN))),
 ("День 4. Разбирают упорный подшипник: активная и неактивная части, упорный диск, упорно-стопорное кольцо. Снимают опорный подшипник приводной стороны.", {"упорный", "подшипник:", "опорный"}, 4, 16,
  U(D3b, D4_REM, (), "УПОРНЫЙ И ОПОРНЫЙ", "разборка подшипниковых узлов", RED)),
 ("Разборка маслонасоса: корпус между винтовым блоком и большой шестернёй, обгонная муфта, винтовой блок, полумуфта и подшипник шестерни.", {"обгонная", "муфта,", "винтовой", "блок,"}, 4, 16,
  lambda img, t, bg: (img.alpha_composite(bg), gmn_bench(img, t, "dis"), put_name(img, t, "РАЗБОРКА ГМН", "винтовой маслонасос", RED))),
 ("День 5. Сборка маслонасоса: новые ведущий и ведомый винты, роликовый подшипник, подшипник, стопорное кольцо и полумуфта большой шестерни.", {"новые", "винты,", "роликовый"}, 5, 20,
  lambda img, t, bg: (img.alpha_composite(bg), gmn_bench(img, t, "as", ("винты", "подшипник")), put_name(img, t, "СБОРКА ГМН", "замена винтов и подшипников", GREEN))),
 ("День 6. Ставят спецприспособления для выкатки: рельсовые балки, подушки и домкраты. Меняют сегменты на обойме упорного подшипника.", {"рельсовые", "домкраты.", "сегменты"}, 6, 21,
  U(D4, (), ("rails2",), "ОСНАСТКА ДЛЯ ВЫКАТКИ", "рельсы, подушки, домкраты", BLUE, 99, extra=x_bub("новые сегменты упорного подшипника", 2.8, GREEN))),
 ("День 7. Неприводная сторона: снимают третичное уплотнение с лабиринтами, четыре сегмента, сухое газовое уплотнение, стопорное кольцо и лабиринт.", {"третичное", "сухое", "газовое"}, 7, 26,
  U(D4 + ["rails2"], D7a_REM, (), "РАЗБОРКА NDE", "третичное уплотнение, сегменты, СГУ", RED)),
 ("Приводная сторона: третичное уплотнение и сегменты перед СГУ. Снимают сегменты торцевой крышки.", {"Приводная", "сегменты"}, 7, 26,
  U(D7a + ["rails2"], D7b_REM, (), "РАЗБОРКА DE", "и сегменты торцевой крышки", RED)),
 ("День 8. Снимают торцевую крышку, по рельсам выкатывают сменную проточную часть.", {"торцевую", "крышку,", "выкатывают"}, 8, 30, s_rollout),
 ("Сменную проточную часть вскрывают: снимают верхнюю половину и выхлопную улитку.", {"вскрывают:", "улитку."}, 8, 30, s_open_spch),
 ("День 9. Ротор вынимают из нижнего корпуса, снимают лабиринты. Корпуса, улитку, ротор и лабиринты чистят снаружи и внутри.", {"Ротор", "вынимают", "чистят"}, 9, 35, s_rotor_out),
 ("День 10. Замеры верхнего корпуса, сканирование кольца балансировочного барабана и нижнего корпуса. Контактная печать оранжевым оксидом железа.", {"сканирование", "Контактная", "печать"}, 10, 40,
  s_scan("ЗАМЕРЫ И СКАНИРОВАНИЕ", "контактная печать по разъёму", True, True, True)),
 ("Ротор проверяют капиллярной дефектоскопией: пенетрант, затем проявитель показывают трещины, если они есть.", {"капиллярной", "дефектоскопией:", "трещины,"}, 10, 40, s_penetrant),
 ("День 11. Промежуточные диффузоры снимают с обоих корпусов, чистят и замеряют.", {"диффузоры", "замеряют."}, 11, 45, s_diffusers("out")),
 ("День 12. Чистка торцевой крышки, сканирование ротора, диффузоров и верхнего корпуса. Диффузоры ставят обратно.", {"сканирование", "обратно."}, 12, 47, s_diffusers("in")),
 ("Дни 13 и 14. Чистка полости корпуса, замеры торцевой крышки и ротора, сканирование улитки, замер опорных подшипников.", {"полости", "корпуса,", "опорных"}, 13, 50,
  s_cleaning_bench("ДЕФЕКТОВКА", "корпус, крышка, ротор, подшипники", ["чистка полости корпуса", "замер торцевой крышки", "замер и скан ротора", "скан выхлопной улитки", "замер опорных подшипников"])),
 ("Дни 15 и 16. Уплотнительную поверхность крышки муфты выравнивают напильником, снимают старый герметик, чистят крышки подшипников и стопорное кольцо.", {"напильником,", "герметик,"}, 15, 52,
  s_cleaning_bench("ПОДГОТОВКА ПОВЕРХНОСТЕЙ", "зачистка и очистка", ["крышка муфты: напильник", "старый герметик — удалить", "крышка ГМН — без герметика", "крышки подшипников DE/NDE", "стопорное кольцо NDE"])),
 ("День 17. Заменены восемь датчиков вибрации: по четыре с приводной и неприводной стороны.", {"восемь", "датчиков", "вибрации:"}, 17, 53, s_vibsens),
 ("Дни 18–20. Очистка стопорного кольца на крышке, крепёжных болтов неприводной стороны и болтов крышки муфты.", {"стопорного", "болтов"}, 18, 56,
  s_cleaning_bench("КРЕПЁЖ", "всё чистое перед сборкой", ["стопорное кольцо крышки", "болты неприводной стороны", "болты крышки муфты"])),
 ("День 22. Уплотнение балансировочного барабана чистят и предварительно ставят на вал: замеряют зазор и установочные размеры в улитке.", {"балансировочного", "барабана", "зазор"}, 22, 60, s_drum2),
 ("Межступенчатые уплотнения ставят в оба корпуса и замеряют зазоры, затем лабиринты по концам вала. Ротор укладывают в нижний корпус.", {"Межступенчатые", "зазоры,", "Ротор"}, 22, 60, s_inter),
 ("День 23. Кольцо на балансировочный барабан, уплотнения в разъём, верхнюю крышку тянут динамометрическим ключом.", {"динамометрическим"}, 23, 65, s_close2),
 ("Уплотнительное кольцо СПЧ, затем сборку с ротором закатывают в корпус. Рельсовые направляющие снимают.", {"закатывают", "корпус."}, 23, 65, s_in2),
 ("День 24. Уплотнения и торцевая крышка неприводной стороны, её сегменты, маслопроводы и дренажи.", {"торцевая", "крышка", "сегменты,"}, 24, 75,
  U(["bundle", "stcover"], (), ("endcover", "segments", "oil_nde"), "ТОРЦЕВАЯ КРЫШКА", "уплотнения, сегменты, маслопроводы", GREEN)),
 ("День 25. Маслонасос собран. Ждут инженера по монтажу сухих газовых уплотнений.", {"собран.", "газовых"}, 25, 80,
  U(A24, (), ("gmn",), "ГМН СОБРАН", "ожидание инженера по СГУ", GREEN, 99)),
 ("День 28. Неприводная сторона: замер посадки, стопорное кольцо и лабиринт, монтаж СГУ со снятием транспортировочных колец, контрольный замер.", {"транспортировочных", "СГУ", "контрольный"}, 28, 84,
  U(A24 + ["gmn"], (), ("nde_lab", "dgs_nde"), "СГУ NDE", "транспортировочные кольца — снять", GREEN, 99, extra=x_meas("посадка СГУ", 860, 893, 300, 2.5))),
 ("День 29. Сегменты после СГУ, третичное уплотнение с лабиринтами, маслоотражательное кольцо и опорный подшипник неприводной стороны.", {"третичное", "маслоотражательное", "опорный"}, 29, 86,
  U(A28 + ["gmn"], (), ("tert_nde", "jb_nde"), "СБОРКА NDE", "barrier seal, маслоотражатель, подшипник", GREEN, 99)),
 ("День 30. Датчики на опорный подшипник, упорный подшипник с датчиками, упорный диск, стопорное кольцо и крышка. На приводной стороне — кольцо, шайба и лабиринт.", {"упорный", "подшипник", "шайба"}, 30, 87,
  U(A29 + ["gmn"], (), ("ts_nde", "vib_nde", "thrust", "baldisk", "ax", "de_lab"), "УПОРНЫЙ УЗЕЛ", "и лабиринт приводной стороны", GREEN, 99)),
 ("День 32. Неприводную сторону собирают повторно: СГУ с заменой уплотнений, сегменты, третичное уплотнение, маслоотражатель, подшипники, упорный диск и кольцо.", {"повторно:", "заменой", "уплотнений,"}, 32, 87,
  U(A30 + ["gmn"], ("dgs_nde", "tert_nde", "jb_nde", "thrust"), ("dgs_nde", "tert_nde", "jb_nde", "thrust"), "ПОВТОРНЫЙ МОНТАЖ NDE", "СГУ с заменой уплотнений", ORANGE, 1.4)),
 ("День 33. Неприводная сторона: шестерня на ротор, стопорное кольцо, крышки, кабели датчиков подключены.", {"шестерня", "кабели"}, 33, 88,
  U(A30 + ["gmn"], (), ("hsgear", "cables"), "ШЕСТЕРНЯ И КАБЕЛИ", "неприводная сторона готова", GREEN, 99)),
 ("Приводная сторона: кольцо, шайба, лабиринт, СГУ с заменой уплотнений, сегменты, третичное уплотнение, маслоотражатель и опорный подшипник.", {"Приводная", "СГУ", "опорный"}, 33, 88,
  U(A33a + ["gmn"], (), ("dgs_de", "tert_de", "jb_de", "ts_de", "vib_de"), "СБОРКА DE", "СГУ, barrier seal, подшипник", GREEN, 99)),
 ("Центровка турбины и нагнетателя специнструментом, крышки подшипника, диск полумуфты и полумуфты промежуточного вала.", {"Центровка", "полумуфты"}, 33, 88,
  U(A33b + ["gmn"], (), ("align", "cover_de", "crescent", "coupling"), "ЦЕНТРОВКА СТ / ЦБН", "расчёт и монтаж полумуфт", BLUE, 99)),
 ("День 34. Маслонасос на месте, маслопроводы, промежуточный вал, термокомпенсаторный корпус и кожух.", {"промежуточный", "вал,", "кожух."}, 34, 89,
  U(A33c, (), ("gmn", "oil_de", "oil_gmn", "guard"), "ПРОМВАЛ И МАСЛО", "вал, кожух, трубопроводы", GREEN, 99)),
 ("День 35. Крышка маслонасоса, завершена обвязка масла, третичного воздуха, свечей и подачи газа на СГУ. Греющие кабели, кожух турбины закрыт.", {"обвязка", "Греющие", "кабели,"}, 35, 90,
  U(A34, (), ("sealgas", "air", "heat"), "ОБВЯЗКА ЗАВЕРШЕНА", "готовность 90 %", GREEN, 99, extra=x_bub("впереди — проверки и пуск", 3.0, GREEN))),
 ("Какой этап капремонта самый ответственный? Пишите в комментариях.", {"ответственный?"}, -1, 90, s_end),
]
PDUR = [dur_of(s[0]) + (0.6 if i in (12, 14, 22, 23, 24, 25) else 0) for i, s in enumerate(PS)]

def phead(img, si):
    _, _, day, pct, _ = PS[si]
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 60, W - 40, 250), 36, fill=(20, 30, 50, 215))
    d.text((76, 120), "КАПРЕМОНТ ЦБН · ПО ДНЯМ", font=F(46), fill=WHITE, anchor="lm")
    txt = "ОБЗОР" if day == 0 else ("ИТОГ" if day == -1 else f"ДЕНЬ {day}")
    if si in (19, 20): txt = {19: "ДНИ 13–14", 20: "ДНИ 15–16"}[si]
    if si == 22: txt = "ДНИ 18–20"
    d.text((76, 192), txt, font=F(40), fill=ORANGE, anchor="lm")
    p = pct or 0
    d.text((1000, 158), f"готовность {p} %", font=F(26), fill=(190, 200, 220), anchor="rm")
    d.rounded_rectangle((760, 180, 1000, 200), 10, fill=(70, 80, 100))
    if p: d.rounded_rectangle((760, 180, 760 + 240 * p / 100, 200), 10, fill=ORANGE)
    d.text((W // 2, 1860), "ГАЗОВИК · @gazovik_engineer", font=F(34), fill=(255, 255, 255, 200), anchor="mm", stroke_width=2, stroke_fill=(20, 30, 50))

def pfr(si, t):
    text, acc = PS[si][0], PS[si][1]; fn = PS[si][4]; dur = PDUR[si]
    img = Image.new("RGBA", (W, H)); fn(img, t, UBG)
    phead(img, si); caption2(img, text, acc, t, dur)
    fd = 0.15
    a = min(1 if si == 0 else min(1, t / fd), 1 if si == len(PS) - 1 else min(1, (dur - t) / fd))
    if a < 1: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - a)))))
    return img.convert("RGB")

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "info": print(len(PS), round(sum(PDUR), 1))
    elif m == "still":
        for a in sys.argv[2:]:
            si, t = a.split(":"); pfr(int(si), float(t)).save(f"ps_{int(si):02d}_{t}.jpg", quality=85)
    elif m == "scene":
        si = int(sys.argv[2]); out = f"p2_sc{si:02d}"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for n in range(int(round(PDUR[si] * FPS))):
            p.stdin.write(pfr(si, n / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(out + ".tmp.mp4", out + ".mp4")
        else: sys.exit(1)
