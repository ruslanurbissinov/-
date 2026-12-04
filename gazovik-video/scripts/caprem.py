import sys, os, math, subprocess
os.environ["FAST"] = ""          # normal reading speed for a detailed video
_a = sys.argv; sys.argv = ["x", "lib"]
from voda import *
sys.argv = _a
from PIL import Image, ImageDraw

CASC, CASD2 = (140, 146, 158), (105, 110, 122)
BUN, BUND = (70, 110, 170), (50, 85, 140)
IMP, STL = (205, 210, 220), (175, 180, 190)
BRZ = (200, 150, 70)
DGSC, TERC = (60, 160, 100), (120, 190, 230)
OILC, GASC2, AIRC = (170, 110, 40), (60, 170, 90), (110, 190, 240)
SENS = (240, 120, 30)
AY = 400

def A(c, a): return c + (int(255 * a),)

# ------------- layout B: assembled unit, side section -------------
def unit(img, t, inst, focus=(), bundle_dx=0.0, temp=(), rails=0.0, extra=None):
    r = big_region(); d = D2(r); g = []
    def on(k): return k in inst
    def fa(k): return 1.0 if on(k) else 0.0
    # shaft
    d.rect((60, AY - 12, 1040, AY + 12), STL, 4)
    # casing
    d.rect((260, 190, 800, 250), CASC, 10); d.rect((260, 550, 800, 610), CASC, 10); d.rect((260, 190, 300, 610), CASD2, 8)
    d.rect((330, 120, 400, 195), CASC, 6); d.rect((660, 120, 730, 195), CASC, 6)
    d.text((365, 100), "вход", 22, DARK); d.text((695, 100), "выход", 22, DARK)
    if rails > 0:
        d.rect((300, 556, 1060, 566), (90, 90, 95, int(255 * rails)), 3)
    # bundle with rotor
    if on("bundle"):
        bx = bundle_dx
        d.rect((300 + bx, 252, 790 + bx, 548), BUN, 8)
        for x in (360, 460, 560, 660): d.line([(x + bx, 262), (x + bx, 538)], BUND, 4)
        for x in (400, 500, 600):
            d.poly([(x - 28 + bx, AY - 14), (x + 18 + bx, AY - 14), (x + 8 + bx, AY - 130), (x - 18 + bx, AY - 130)], IMP)
            d.poly([(x - 28 + bx, AY + 14), (x + 18 + bx, AY + 14), (x + 8 + bx, AY + 130), (x - 18 + bx, AY + 130)], IMP)
        d.rect((690 + bx, AY - 40, 740 + bx, AY + 40), (185, 190, 200), 4)
        d.rect((60 + bx, AY - 12, 1040 + bx, AY + 12), STL, 4) if bx else None
    if on("endcover"):
        d.rect((795, 200, 840, 600), CASD2, 6)
        if on("segments"):
            for y in (205, 585): d.rect((800, y - 6, 835, y + 10), (240, 200, 60), 3)
        g.append(("endcover", (790, 195, 845, 605)))
    # DE side (left)
    if on("de_lab"): d.rect((240, AY - 34, 258, AY + 34), (230, 230, 235), 3); g.append(("de_lab", (236, 360, 262, 440)))
    if on("dgs_de"): d.rect((205, AY - 42, 238, AY + 42), DGSC, 5); g.append(("dgs_de", (200, 352, 242, 448)))
    if on("tert_de"): d.rect((190, AY - 36, 204, AY + 36), TERC, 3); g.append(("tert_de", (186, 360, 208, 440)))
    if on("jb_de") or "jb_de" in temp:
        a = 0.55 if "jb_de" in temp else 1
        d.rect((120, AY - 48, 172, AY + 48), A(BRZ, a), 6); d.rect((112, AY - 60, 180, AY - 48), A(CASD2, a), 3); d.rect((112, AY + 48, 180, AY + 60), A(CASD2, a), 3)
        g.append(("jb_de", (108, 336, 184, 464)))
    if on("cover_de"): d.rect((105, AY - 92, 187, AY - 62), CASC, 6); g.append(("cover_de", (100, 300, 192, 342)))
    # NDE side (right)
    if on("nde_lab"): d.rect((843, AY - 34, 858, AY + 34), (230, 230, 235), 3); g.append(("nde_lab", (839, 360, 862, 440)))
    if on("dgs_nde"): d.rect((860, AY - 42, 893, AY + 42), DGSC, 5); g.append(("dgs_nde", (856, 352, 897, 448)))
    if on("tert_nde"): d.rect((895, AY - 36, 908, AY + 36), TERC, 3); g.append(("tert_nde", (891, 360, 912, 440)))
    if on("jb_nde") or "jb_nde" in temp:
        a = 0.55 if "jb_nde" in temp else 1
        d.rect((915, AY - 48, 960, AY + 48), A(BRZ, a), 6); g.append(("jb_nde", (910, 346, 965, 454)))
    if on("thrust") or "thrust" in temp:
        a = 0.55 if "thrust" in temp else 1
        d.rect((985, AY - 75, 995, AY + 75), A(STL, a), 2)
        for y in (AY - 65, AY - 35, AY + 25, AY + 55): d.rect((970, y, 983, y + 12), A(BRZ, a), 2); d.rect((997, y, 1010, y + 12), A(BRZ, a), 2)
        g.append(("thrust", (965, 318, 1015, 482)))
    if on("baldisk"): d.rect((1012, AY - 50, 1020, AY + 50), (200, 205, 215), 2); g.append(("baldisk", (1008, 345, 1024, 455)))
    if on("hsgear"):
        for k in range(8): d.rect((1022, AY - 60 + k * 15, 1040, AY - 52 + k * 15), (150, 155, 165), 2)
        g.append(("hsgear", (1018, 335, 1046, 465)))
    if on("gmn"):
        d.rect((975, 470, 1060, 560), (95, 100, 112), 10); d.ell((995, 485, 1040, 530), (150, 155, 165))
        d.text((1017, 545), "ГМН", 18, WHITE)
        g.append(("gmn", (970, 465, 1065, 565)))
    # sensors
    for k, pts in (("ts_nde", [(937, 340)]), ("ts_de", [(146, 330)]), ("vib_nde", [(925, 320), (950, 320)]), ("vib_de", [(130, 300), (160, 300)]), ("ax", [(1000, 300), (1012, 300), (1024, 300)])):
        if on(k):
            for x, y in pts:
                d.rect((x - 5, y - 26, x + 5, y + 4), SENS, 2); d.ell((x - 7, y - 33, x + 7, y - 19), SENS)
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            g.append((k, (min(xs) - 16, min(ys) - 40, max(xs) + 16, max(ys) + 12)))
    if on("cables"):
        for x in (146, 937, 1000): d.line([(x, 290), (x, 250), (x + 40, 230)], (30, 30, 34), 4)
        g.append(("cables", (130, 220, 1050, 300)))
    # pipes
    if on("oil_nde"): d.line([(937, 452), (937, 700)], OILC, 10); d.line([(990, 482), (990, 700)], OILC, 8); g.append(("oil_nde", (925, 450, 1000, 705)))
    if on("oil_de"): d.line([(146, 452), (146, 700)], OILC, 10); g.append(("oil_de", (134, 450, 158, 705)))
    if on("oil_gmn"): d.line([(1017, 560), (1017, 640), (760, 640), (760, 700)], OILC, 10); d.rect((720, 690, 800, 760), (120, 90, 50), 10); d.text((760, 725), "сепаратор", 16, WHITE); g.append(("oil_gmn", (715, 555, 1030, 765)))
    if on("sealgas"): d.line([(221, 442), (221, 690)], GASC2, 9); d.line([(876, 442), (876, 690)], GASC2, 9); g.append(("sealgas", (210, 440, 888, 695)))
    if on("air"): d.line([(197, 436), (197, 690)], AIRC, 7); d.line([(901, 436), (901, 690)], AIRC, 7); g.append(("air", (188, 434, 910, 695)))
    if on("falseshaft"):
        d.rect((0, AY - 20, 64, AY + 20), (110, 115, 125), 4); d.ell((10, AY - 90, 60, AY - 40), WHITE, outline=DARK, w=3); d.line([(35, AY - 65), (48, AY - 78)], RED, 3); d.line([(35, AY - 40), (35, AY - 20)], DARK, 3)
        g.append(("falseshaft", (0, AY - 95, 70, AY + 24)))
    for k, (x0, y0, x1, y1) in g:
        if k in focus:
            p = 0.55 + 0.45 * math.sin(t * 6)
            d.rect((x0 - 6, y0 - 6, x1 + 6, y1 + 6), None, 8, outline=A(ORANGE, p), w=5)
    put_region(img, r)
    if extra: extra(img, t)

# ------------- layout A: bundle on the stand -------------
def bundle_stand(img, t, rotor_y=0.0, cover_y=-1.0, focus=(), clean=0.0, rails=0.0, ring=False, labs=True):
    r = big_region(); d = D2(r); cy = 440
    d.rect((150, 620, 930, 650), (120, 110, 95), 6)                      # stand
    for x in (220, 860): d.rect((x - 20, 600, x + 20, 640), (100, 90, 80), 4)
    if rails > 0:
        d.rect((120, 652, 1060, 664), A((90, 90, 95), rails), 3); d.rect((120, 668, 1060, 680), A((90, 90, 95), rails), 3)
    d.rect((200, cy, 880, 600), BUN, 10)                                  # lower half
    for x in (320, 440, 560, 680): d.line([(x, cy + 10), (x, 590)], BUND, 4)
    if labs:
        for x in (280, 400, 520, 640, 760):
            for k in range(5): d.line([(x - 12 + k * 6, cy + 2), (x - 12 + k * 6, cy + 14)], (230, 230, 235), 2)
    if ring: d.rect((180, cy - 10, 200, 600), (240, 200, 60), 4)
    if "lab_de" in focus or "labs" in focus:
        p = 0.55 + 0.45 * math.sin(t * 6)
        xs = (280,) if "lab_de" in focus else (280, 400, 520, 640, 760)
        for x in xs: d.rect((x - 22, cy - 8, x + 22, cy + 24), None, 4, outline=A(ORANGE, p), w=4)
    # rotor
    ry = cy - 300 * rotor_y
    d.rect((90, ry - 12, 990, ry + 12), STL, 4)
    for x in (340, 460, 580):
        d.poly([(x - 24, ry - 12), (x + 16, ry - 12), (x + 6, ry - 110), (x - 14, ry - 110)], IMP)
        d.poly([(x - 24, ry + 12), (x + 16, ry + 12), (x + 6, ry + 110), (x - 14, ry + 110)], IMP)
    d.rect((700, ry - 36, 750, ry + 36), (185, 190, 200), 4)
    if "drum" in focus:
        p = 0.55 + 0.45 * math.sin(t * 6); d.rect((692, ry - 44, 758, ry + 44), None, 6, outline=A(ORANGE, p), w=5)
    # upper half (cover)
    if cover_y >= 0:
        uy = cy - 160 - 330 * cover_y
        d.rect((200, uy, 880, uy + 160), BUND, 10)
        for x in (320, 440, 560, 680): d.line([(x, uy + 10), (x, uy + 150)], BUN, 4)
        for x in (230, 540, 850): d.rect((x - 12, uy + 130, x + 12, uy + 170), (60, 60, 66), 3)
        if "seal" in focus:
            p = 0.55 + 0.45 * math.sin(t * 6); d.line([(200, cy - 2), (880, cy - 2)], A(ORANGE, p), 6)
    if clean > 0:
        for k in range(14):
            q = (t * 0.8 + k / 14) % 1; x = 150 + (k * 67) % 800; y = 240 + q * 330
            d.ell((x - 6, y - 6, x + 6, y + 6), (255, 255, 255, int(220 * clean * math.sin(q * math.pi))))
    put_region(img, r)

# ------------- helpers -------------
def tagx(img, x, y, s, a=1.0, tx=None, ty=None):
    if a <= 0: return
    d = ImageDraw.Draw(img); f = F(30); w = d.textlength(s, font=f)
    tx = x if tx is None else tx; ty = y - 70 if ty is None else ty
    tx = max(w / 2 + 30, min(W - w / 2 - 30, tx))
    d.line([(x, y), (tx, ty)], fill=(20, 30, 50, int(230 * a)), width=3)
    d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=ORANGE + (int(255 * a),))
    d.rounded_rectangle((tx - w / 2 - 18, ty - 26, tx + w / 2 + 18, ty + 26), 22, fill=(20, 30, 50, int(225 * a)))
    d.text((tx, ty), s, font=f, fill=(255, 255, 255, int(255 * a)), anchor="mm")

def bubble(img, t, s, x, y, t0=0.8, col=GREEN):
    q = ease((t - t0) / 0.35)
    if q <= 0: return
    d = ImageDraw.Draw(img); f = F(34); w = d.textlength(s, font=f)
    x = max(w / 2 + 40, min(W - w / 2 - 40, x))
    d.rounded_rectangle((x - w / 2 - 24, y - 34, x + w / 2 + 24, y + 34), 30, fill=col + (int(235 * q),))
    d.text((x, y), s, font=f, fill=(255, 255, 255, int(255 * q)), anchor="mm")

def inset_icon(img, t, kind, a=1.0, label=""):
    if a <= 0: return
    cx, cy, R = 905, 1150, 100
    d = ImageDraw.Draw(img); Aa = int(255 * a)
    d.ellipse((cx - R - 12, cy - R - 12, cx + R + 12, cy + R + 12), fill=(250, 250, 248, int(245 * a)), outline=(20, 30, 50, Aa), width=5)
    if kind in ("gear", "heat"):
        for k in range(12):
            an = k * math.pi / 6 + t * 0.6
            d.line([(cx + 42 * math.cos(an), cy + 42 * math.sin(an)), (cx + 60 * math.cos(an), cy + 60 * math.sin(an))], fill=(120, 125, 135, Aa), width=12)
        d.ellipse((cx - 45, cy - 45, cx + 45, cy + 45), fill=(150, 155, 165, Aa)); d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=(60, 60, 66, Aa))
        if kind == "heat":
            for k in range(5):
                q = (t * 0.7 + k / 5) % 1; x = cx - 50 + k * 25; y = cy - 50 - q * 40
                d.arc((x - 10, y - 14, x + 10, y + 14), 270, 90, fill=(230, 80, 30, int(Aa * (1 - q))), width=4)
    elif kind == "plates":
        for k in range(3): d.rounded_rectangle((cx - 60, cy - 50 + k * 34, cx + 60, cy - 30 + k * 34), 6, fill=(170, 175, 185, Aa))
    d.text((cx, cy + R + 32), label, font=F(26), fill=DARK + (Aa,), anchor="mm")

def measure(img, t, x0, x1, y, s, t0=0.8):
    q = ease((t - t0) / 0.4)
    if q <= 0: return
    d = ImageDraw.Draw(img); A_ = int(255 * q)
    d.line([(x0, y), (x1, y)], fill=(214, 36, 3, A_), width=4)
    for x in (x0, x1): d.line([(x, y - 14), (x, y + 14)], fill=(214, 36, 3, A_), width=4)
    bubble(img, t, s, (x0 + x1) / 2, y - 60, t0 + 0.2, RED)

# ------------- scenes -------------
ALL = ["bundle", "endcover", "segments", "de_lab", "dgs_de", "tert_de", "jb_de", "cover_de", "nde_lab", "dgs_nde", "tert_nde", "jb_nde", "thrust", "baldisk", "hsgear", "gmn",
       "ts_nde", "ts_de", "vib_nde", "vib_de", "ax", "cables", "oil_nde", "oil_de", "oil_gmn", "sealgas", "air", "falseshaft"]

def s_intro(img, t, bg):
    img.alpha_composite(bg); unit(img, t, ALL)
    put_name(img, t, "КАПРЕМОНТ ЦБН", "хронология работ по дням", ORANGE)
    bubble(img, t, "наработка 48 224 ч · план 20 дней", 540, 1210, 1.0, BLUE)

def s_arrive(img, t, bg):
    img.alpha_composite(bg)
    for i, x in enumerate((300, 440, 580)):
        q = ease((t - 0.2 - i * 0.25) / 0.4)
        if q > 0: paste(img, scaled(GZ if i != 1 else VK, 420), x - 120 * (1 - q), 1190)
    d = ImageDraw.Draw(img)
    for i, (x, y) in enumerate(((760, 1060), (880, 1060), (820, 960))):
        d.rounded_rectangle((x - 55, y - 45, x + 55, y + 45), 8, fill=(180, 140, 80), outline=(120, 90, 50), width=5)
        d.line([(x - 55, y), (x + 55, y)], fill=(120, 90, 50), width=4)
    tagx(img, 820, 940, "запчасти на станции", ease((t - 1.0) / 0.3), 820, 860)
    put_name(img, t, "ДЕНЬ 1 · ПРИЕЗД", "бригада на месте, инструктаж и планёрка", BLUE)
    bubble(img, t, "инструктаж по ТБ ✓", 300, 640, 2.0, GREEN)

def s_clean(img, t, bg):
    img.alpha_composite(bg); bundle_stand(img, t, rotor_y=0.75, cover_y=1.0 if False else -1, clean=1)
    put_name(img, t, "РАСКОНСЕРВАЦИЯ", "ротор, бандл, выходная крышка — растворителем", BLUE)

def s_labs(img, t, bg):
    img.alpha_composite(bg); bundle_stand(img, t, rotor_y=0.75, focus=("labs",))
    put_name(img, t, "ЛАБИРИНТНЫЕ УПЛОТНЕНИЯ", "новые — на бандл; 8 новых болтов на крышке", BLUE)
    d = ImageDraw.Draw(img); cx, cy = 905, 1150
    d.ellipse((cx - 112, cy - 112, cx + 112, cy + 112), fill=(250, 250, 248), outline=(20, 30, 50), width=5)
    d.ellipse((cx - 85, cy - 85, cx + 85, cy + 85), fill=CASC); d.ellipse((cx - 35, cy - 35, cx + 35, cy + 35), fill=(60, 62, 70))
    k = int((t - 1.0) / 0.3)
    for n in range(8):
        a = math.radians(-90 + n * 45); x = cx + 62 * math.cos(a); y = cy + 62 * math.sin(a)
        d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=GREEN if n <= k else (90, 95, 105))
    d.text((cx, cy + 144), "выходная крышка", font=F(26), fill=DARK, anchor="mm")

def bearings_parts(img, t, wrap=0.0, which="thrust"):
    r = big_region(); d = D2(r)
    if which == "thrust":
        cx, cy = 330, 400
        d.ell((cx - 150, cy - 150, cx + 150, cy + 150), (160, 165, 175)); d.ell((cx - 60, cy - 60, cx + 60, cy + 60), (60, 62, 70))
        for k in range(8):
            a = k * math.pi / 4
            pts = [(cx + 75 * math.cos(a - 0.3), cy + 75 * math.sin(a - 0.3)), (cx + 140 * math.cos(a - 0.3), cy + 140 * math.sin(a - 0.3)),
                   (cx + 140 * math.cos(a + 0.3), cy + 140 * math.sin(a + 0.3)), (cx + 75 * math.cos(a + 0.3), cy + 75 * math.sin(a + 0.3))]
            d.poly(pts, BRZ)
        d.text((cx, cy + 190), "новый упорный", 30, DARK)
        ox = 760
        d.rect((ox - 160, 470, ox + 160, 640), (180, 140, 80), 10); d.line([(ox - 160, 520), (ox + 160, 520)], (120, 90, 50), 5)
        oy = 330 + 180 * ease(wrap)
        d.ell((ox - 100, oy - 100, ox + 100, oy + 100), (130, 120, 110)); d.ell((ox - 40, oy - 40, ox + 40, oy + 40), (60, 62, 70))
        if wrap > 0:
            for k in range(6): d.arc((ox - 106, oy - 106, ox + 106, oy + 106), k * 60 + t * 40, k * 60 + 25 + t * 40, (200, 230, 255, 200), 10)
        d.text((ox, 700), "старый — в ящик", 30, DARK)
    else:
        for i, (cx, lab) in enumerate(((290, "приводная"), (790, "неприводная"))):
            cy = 380
            d.ell((cx - 140, cy - 140, cx + 140, cy + 140), (160, 165, 175)); d.ell((cx - 75, cy - 75, cx + 75, cy + 75), (60, 62, 70))
            for k in range(5):
                a = k * 2 * math.pi / 5 + 0.3
                d.arc((cx - 112, cy - 112, cx + 112, cy + 112), math.degrees(a), math.degrees(a) + 52, BRZ, 30)
            d.text((cx, cy + 190), lab, 30, DARK)
    put_region(img, r)
    for k in range(12):
        q = (t * 0.8 + k / 12) % 1; x = 150 + (k * 79) % 780; y = RY + 220 + q * 330
        ImageDraw.Draw(img).ellipse((x - 6, y - 6, x + 6, y + 6), fill=(255, 255, 255, int(220 * math.sin(q * math.pi))))

def s_thrust(img, t, bg):
    img.alpha_composite(bg); bearings_parts(img, t, ease((t - 2.5) / 1.5), "thrust")
    put_name(img, t, "УПОРНЫЙ ПОДШИПНИК", "новый — отмыть, старый — законсервировать", BLUE)

def s_journal(img, t, bg):
    img.alpha_composite(bg); bearings_parts(img, t, 0, "journal")
    put_name(img, t, "ОПОРНЫЕ ПОДШИПНИКИ", "новые и демонтированные — очистка от консервации", BLUE)

def s_rotor_in(img, t, bg):
    img.alpha_composite(bg); bundle_stand(img, t, rotor_y=0.75 * (1 - ease((t - 0.8) / 1.5)), focus=("labs",) if t > 2.5 else ())
    put_name(img, t, "РОТОР В БАНДЛ", "газоопасные работы — по наряду-допуску", RED)
    measure(img, t, 270, 290, RY + 425, "зазоры по лабиринтам", 3.0)

def s_drum(img, t, bg):
    img.alpha_composite(bg); bundle_stand(img, t, rotor_y=0, focus=("lab_de", "drum"))
    put_name(img, t, "ЛАБИРИНТ DE И БАРАБАН", "зазор балансировочного барабана", BLUE)
    measure(img, t, 700, 750, RY + 380, "0,3 мм", 1.2)

def s_close(img, t, bg):
    img.alpha_composite(bg); bundle_stand(img, t, rotor_y=0, cover_y=1 - ease((t - 0.6) / 1.5), focus=("seal",))
    put_name(img, t, "ЗАКРЫТИЕ БАНДЛА", "уплотнения в разъём, болты — динамометром", BLUE)
    if t > 2.4:
        d = ImageDraw.Draw(img)
        for i, x in enumerate((230, 540, 850)):
            if t > 2.4 + i * 0.5: d.ellipse((x - 26, RY + 300 - 26, x + 26, RY + 300 + 26), outline=GREEN, width=6)

def s_ring(img, t, bg):
    img.alpha_composite(bg); bundle_stand(img, t, rotor_y=0, cover_y=0, ring=t > 0.6, rails=ease((t - 1.8) / 0.6))
    put_name(img, t, "КОЛЬЦО И НАПРАВЛЯЮЩИЕ", "подкатной специнструмент для бандла", BLUE)
    tagx(img, 190, RY + 380, "уплотняющее кольцо", ease((t - 0.9) / 0.3), 260, RY + 200)
    tagx(img, 900, RY + 666, "рельсовые направляющие", ease((t - 2.2) / 0.3), 760, RY + 760)

B0 = ["bundle"]
def S_unit(inst, focus=(), name="", sub="", col=BLUE, temp=(), extra=None, dx=None, rails=None):
    def s(img, t, bg):
        img.alpha_composite(bg)
        bdx = 0 if dx is None else dx(t); rl = 0 if rails is None else rails(t)
        unit(img, t, inst, focus, bdx, temp, rl, extra)
        put_name(img, t, name, sub, col)
    return s

I10 = ["bundle", "endcover", "segments"]
I11 = I10 + ["ts_nde", "ts_de"]
I13 = I11
I14 = I13 + ["oil_nde", "gmn"]
I15 = I14 + ["nde_lab"]
I17 = I15 + ["dgs_nde", "tert_nde", "jb_nde", "vib_nde"]
I19 = I17 + ["thrust", "baldisk", "hsgear"]
I20 = I19 + ["de_lab", "dgs_de", "tert_de"]
I21 = I20 + ["ax", "jb_de", "vib_de", "oil_de"]
I22 = I21 + ["cables", "cover_de"]
I23 = I22 + ["oil_gmn", "sealgas", "air"]
I24 = I23 + ["falseshaft"]

def x_measure_thrust(img, t): measure(img, t, 985, 1010, RY + 300, "осевой разбег", 0.8)
def x_radial(img, t):
    measure(img, t, 915, 960, RY + 470, "радиальный зазор", 1.0)
    inset_icon(img, t, "plates", ease((t - 3.0) / 0.4), "прижимные пластины")
def x_lock(img, t): bubble(img, t, "ротор зафиксирован (DE)", 330, RY + 760, 2.0, BLUE)
def x_gmn13(img, t): inset_icon(img, t, "gear", ease((t - 1.5) / 0.4), "сальник, подшипник")
def x_seat(img, t): measure(img, t, 860, 893, RY + 300, "посадка СГУ", 2.0)
def x_heat(img, t): inset_icon(img, t, "heat", ease((t - 0.3) / 0.4), "редуктор ГМН")
def x_hot(img, t): inset_icon(img, t, "heat", 1.0, "горячая посадка")
def x_gmn_ok(img, t): bubble(img, t, "маслонасос собран ✓", 540, RY + 760, 3.0, GREEN)
def x_align(img, t): bubble(img, t, "дальше — центровка и пуск", 540, RY + 760, 2.5, GREEN)

def s_bundle_in(img, t, bg):
    img.alpha_composite(bg)
    p = ease((t - 0.3) / 2.2)
    rl = 1 if t < 4.5 else 1 - ease((t - 4.5) / 0.6)
    inst = ["bundle"] + (["endcover", "segments"] if t > 3.0 else [])
    unit(img, t, inst, ("endcover",) if t > 3.0 else ("bundle",), 300 * (1 - p), (), rl)
    put_name(img, t, "БАНДЛ В КОРПУС", "по направляющим, затем торцевая крышка NDE", BLUE)

def s_end(img, t, bg):
    img.alpha_composite(bg)
    p = ease(t / 0.4); d = ImageDraw.Draw(img)
    d.rounded_rectangle((60, 340, 1020, 760), 40, fill=YEL + (int(255 * p),))
    for i, s in enumerate(["Какой этап самый", "ответственный?"]):
        d.text((W / 2, 470 + i * 120), s, font=F(70), fill=DARK + (int(255 * p),), anchor="mm")
    q = ease((t - 0.8) / 0.4)
    d.text((W / 2, 860), "Пишите в комментариях", font=F(48), fill=DARK + (int(255 * q),), anchor="mm")
    d.text((W / 2, 950), "@gazovik_engineer", font=F(52), fill=ORANGE + (int(255 * q),), anchor="mm")

# (text, accents, date, readiness %, fn)
CS = [
 ("Капитальный ремонт центробежного нагнетателя: вся хронология по дням. Наработка — 48 224 часа, план — 20 дней.", {"хронология", "48 224", "20"}, "ОБЗОР", None, s_intro),
 ("30 апреля. Бригада подрядчика прибыла на станцию, запчасти уже на месте. Инструктаж по безопасности и планёрка.", {"Инструктаж"}, "30.04", None, s_arrive),
 ("1 мая. Ротор, бандл и выходную крышку очищают растворителем от консервационной смазки.", {"растворителем"}, "01.05", None, s_clean),
 ("2 мая. На бандл ставят новые лабиринтные уплотнения, на выходной крышке меняют восемь болтов.", {"лабиринтные", "восемь"}, "02.05", None, s_labs),
 ("4 мая. Новый упорный подшипник отмывают от консервации. Старый смазывают, заматывают плёнкой и укладывают в ящик.", {"упорный", "плёнкой"}, "04.05", None, s_thrust),
 ("5 мая. Так же готовят опорные подшипники приводной и неприводной стороны: новые и демонтированные.", {"опорные"}, "05.05", None, s_journal),
 ("8 мая. Работы идут по наряду-допуску как газоопасные. Ротор укладывают в бандл и замеряют зазоры по лабиринтам.", {"наряду-допуску", "газоопасные.", "зазоры"}, "08.05", 5, s_rotor_in),
 ("9 мая. Монтаж лабиринта с приводной стороны и проверка зазора балансировочного барабана: 0,3 мм.", {"балансировочного", "барабана:", "0,3"}, "09.05", 15, s_drum),
 ("Уплотнения между половинами бандла, верхнюю крышку закрывают и тянут болты динамометрическим ключом.", {"динамометрическим"}, "09.05", 15, s_close),
 ("Монтируют уплотняющее кольцо бандла и подкатной специнструмент: рельсовые направляющие.", {"уплотняющее", "рельсовые"}, "09.05", 15, s_ring),
 ("10 мая. Бандл с ротором закатывают в корпус. Ставят уплотнения и торцевую крышку неприводной стороны, её сегменты, направляющие снимают.", {"корпус.", "торцевую", "крышку"}, "10.05", 23, s_bundle_in),
 ("11 мая. Монтаж наружных сегментов крышки. Датчики температуры подшипников ставят и проверяют по сопротивлению.", {"Датчики", "температуры", "сопротивлению."}, "11.05", 31,
  S_unit(I11, ("ts_nde", "ts_de", "endcover"), "ДАТЧИКИ ТЕМПЕРАТУРЫ", "проверка сопротивления", BLUE)),
 ("Опорные и упорный подшипники ставят временно, чтобы замерить радиальный зазор. Токарь тем временем делает прижимные пластины.", {"временно,", "радиальный", "зазор."}, "11.05", 31,
  S_unit(I11, ("jb_de", "jb_nde", "thrust"), "ВРЕМЕННЫЙ МОНТАЖ", "подшипники только для замеров", BLUE, ("jb_de", "jb_nde", "thrust"), x_radial)),
 ("12 мая. Замер осевого разбега по упорному подшипнику. Ротор фиксируют с приводной стороны, подшипники неприводной стороны снимают.", {"осевого", "разбега", "фиксируют"}, "12.05", 39,
  S_unit(I13, ("thrust",), "ОСЕВОЙ РАЗБЕГ", "затем подготовка к монтажу СГУ", BLUE, ("thrust", "jb_nde", "jb_de"), lambda img, t: (x_measure_thrust(img, t), x_lock(img, t)))),
 ("13 мая. Маслопроводы и дренажи неприводной стороны. На главном маслонасосе меняют сальник и подшипник крышки. Приезжает инженер по СГУ, уплотнения осматривают.", {"Маслопроводы", "маслонасосе", "СГУ,"}, "13.05", 47,
  S_unit(I14, ("oil_nde", "gmn"), "МАСЛОСИСТЕМА И ГМН", "токарь делает оправку и болты М5", BLUE, ("jb_de",), x_gmn13)),
 ("14 мая. Неприводная сторона: внутренний лабиринт, стопорное кольцо и регулирующая прокладка с выставлением зазоров. Замер посадочного места СГУ на валу.", {"лабиринт,", "стопорное", "регулирующая", "СГУ"}, "14.05", 55,
  S_unit(I15, ("nde_lab",), "НЕПРИВОДНАЯ СТОРОНА", "лабиринт, кольцо, прокладка — по зазорам", BLUE, ("jb_de",), x_seat)),
 ("Редуктор главного маслонасоса снимают с прогревом в сварочном цехе, меняют два шестерённых вала и подшипник.", {"с", "прогревом", "шестерённых"}, "14.05", 55,
  S_unit(I15, ("gmn",), "РЕДУКТОР ГМН", "демонтаж с прогревом", RED, ("jb_de",), x_heat)),
 ("15 мая. Неприводная сторона: сухое газовое уплотнение, третичное уплотнение, опорный подшипник, датчики вибрации и температуры.", {"сухое", "газовое", "третичное", "вибрации"}, "15.05", 63,
  S_unit(I17, ("dgs_nde", "tert_nde", "jb_nde", "vib_nde"), "СГУ NDE", "сухое газовое и третичное уплотнения", GREEN, ("jb_de",))),
 ("Редуктор маслонасоса садят на вал маховика горячей посадкой.", {"горячей", "посадкой."}, "15.05", 63,
  S_unit(I17, ("gmn",), "ГОРЯЧАЯ ПОСАДКА", "редуктор ГМН на вал маховика", RED, ("jb_de",), x_hot)),
 ("16 мая. Неприводная сторона: упорный подшипник, балансировочный диск и высокоскоростная шестерня.", {"упорный", "балансировочный", "шестерня."}, "16.05", 71,
  S_unit(I19, ("thrust", "baldisk", "hsgear"), "УПОРНЫЙ УЗЕЛ NDE", "подшипник, диск, шестерня", BLUE, ("jb_de",))),
 ("Приводная сторона: лабиринт, стопорное кольцо и прокладка по зазорам, замер посадки, затем СГУ и третичное уплотнение. Маслонасос собран.", {"Приводная", "СГУ", "собран."}, "16.05", 71,
  S_unit(I20, ("de_lab", "dgs_de", "tert_de"), "СГУ DE", "приводная сторона", GREEN, (), x_gmn_ok)),
 ("17 мая. Настройка датчиков осевого сдвига. На приводной стороне: датчики температуры, опорный подшипник, датчики вибрации. Монтаж маслонасоса и маслопроводов.", {"осевого", "сдвига.", "опорный"}, "17.05", 79,
  S_unit(I21, ("ax", "jb_de", "vib_de", "ts_de", "oil_de"), "ДАТЧИКИ И ПОДШИПНИК DE", "осевой сдвиг, вибрация, температура", BLUE)),
 ("18 мая. Расключение кабелей датчиков, крышка опорного подшипника, монтаж трубопроводов системы смазки.", {"Расключение", "крышка"}, "18.05", 87,
  S_unit(I22, ("cables", "cover_de"), "КАБЕЛИ И КРЫШКИ", "расключение датчиков", BLUE)),
 ("19 мая. Крышка маслонасоса, герметизация кабелей. Обвязка маслонасоса и сепаратора паров масла, уплотнительного газа и воздуха на третичное уплотнение.", {"герметизация", "уплотнительного", "газа", "воздуха"}, "19.05", 95,
  S_unit(I23, ("oil_gmn", "sealgas", "air"), "ТРУБНАЯ ОБВЯЗКА", "масло · газ на СГУ · воздух", BLUE)),
 ("Последний шаг дня: фальш-вал для центровки. Готовность 95 процентов, впереди центровка и пуск.", {"фальш-вал", "95", "процентов,"}, "19.05", 95,
  S_unit(I24, ("falseshaft",), "ФАЛЬШ-ВАЛ", "подготовка к центровке", GREEN, (), x_align)),
 ("Какой этап капремонта самый ответственный? Пишите в комментариях.", {"ответственный?"}, "ИТОГ", 95, s_end),
]
CDUR = [dur_of(s[0]) + (0.8 if i in (6, 10) else 0) for i, s in enumerate(CS)]

def chead(img, si):
    _, _, date, pct, _ = CS[si]
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 60, W - 40, 250), 36, fill=(20, 30, 50, 215))
    d.text((76, 120), "КАПРЕМОНТ ЦБН · ПО ДНЯМ", font=F(46), fill=WHITE, anchor="lm")
    d.text((76, 192), date if date in ("ОБЗОР", "ИТОГ") else f"ДАТА {date}", font=F(36), fill=ORANGE, anchor="lm")
    p = pct or 0
    d.text((1000, 158), f"готовность {p} %" if pct is not None else "подготовка", font=F(26), fill=(190, 200, 220), anchor="rm")
    d.rounded_rectangle((760, 180, 1000, 200), 10, fill=(70, 80, 100))
    if p: d.rounded_rectangle((760, 180, 760 + 240 * p / 100, 200), 10, fill=ORANGE)
    d.text((W // 2, 1860), "ГАЗОВИК · @gazovik_engineer", font=F(34), fill=(255, 255, 255, 200), anchor="mm", stroke_width=2, stroke_fill=(20, 30, 50))

def cfr(si, t):
    text, acc = CS[si][0], CS[si][1]; fn = CS[si][4]; dur = CDUR[si]
    img = Image.new("RGBA", (W, H)); fn(img, t, UBG)
    chead(img, si); caption2(img, text, acc, t, dur)
    fd = 0.15
    a = min(1 if si == 0 else min(1, t / fd), 1 if si == len(CS) - 1 else min(1, (dur - t) / fd))
    if a < 1: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - a)))))
    return img.convert("RGB")

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "info": print(len(CS), round(sum(CDUR), 1), CDUR)
    elif m == "still":
        for a in sys.argv[2:]:
            si, t = a.split(":"); cfr(int(si), float(t)).save(f"cs_{int(si):02d}_{t}.jpg", quality=85)
    elif m == "scene":
        si = int(sys.argv[2]); out = f"cr_sc{si:02d}"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for n in range(int(round(CDUR[si] * FPS))):
            p.stdin.write(cfr(si, n / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(out + ".tmp.mp4", out + ".mp4")
        else: sys.exit(1)
