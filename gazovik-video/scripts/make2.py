import sys, os, math, subprocess, json
sys.argv_saved = sys.argv; sys.argv = ["x", "lib"]
from make import *
sys.argv = sys.argv_saved
from PIL import Image, ImageDraw

STAGES = ["ЧТО ЭТО", "КТО ДОПУСКАЕТСЯ", "ДОКУМЕНТЫ", "ПОДГОТОВКА", "ВЫПОЛНЕНИЕ", "РАБОТА В ЁМКОСТИ", "КОЛОДЦЫ И ЛЮКИ", "ЗАВЕРШЕНИЕ"]

def card(img, t, big, sub, y, t0=0.3, col=ORANGE, bigsz=120, w=880):
    p = pop((t - t0) / 0.35)
    if p <= 0: return
    c = Image.new("RGBA", (w, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, w - 1, 299), 44, fill=(255, 255, 255, 240), outline=col, width=8)
    while bigsz > 30 and d.textlength(big, font=F(bigsz)) > w - 70: bigsz -= 4
    d.text((w / 2, 125), big, font=F(bigsz), fill=col, anchor="mm")
    fs = 40
    while fs > 24 and d.textlength(sub, font=F(fs)) > w - 70: fs -= 2
    d.text((w / 2, 245), sub, font=F(fs), fill=DARK, anchor="mm")
    c = c.resize((max(1, int(w * p)), max(1, int(300 * p))))
    img.alpha_composite(c, (int(W / 2 - c.width / 2), int(y + 150 - c.height / 2)))

def bullets(img, t, items, y0, t0, dt, x0=80, col=ORANGE, sz=44, gap=96, maxw=None):
    d = ImageDraw.Draw(img); f = F(sz)
    for i, s in enumerate(items):
        q = ease((t - t0 - i * dt) / 0.35)
        if q <= 0: continue
        a = int(255 * q); x = x0 - 40 * (1 - q); y = y0 + i * gap
        tw = d.textlength(s, font=f)
        d.rounded_rectangle((x, y - 40, x + tw + 120, y + 40), 40, fill=(255, 255, 255, int(230 * q)))
        d.ellipse((x + 14, y - 26, x + 66, y + 26), fill=col + (a,))
        d.line([(x + 27, y + 1), (x + 37, y + 12), (x + 54, y - 11)], fill=(255, 255, 255, a), width=7)
        d.text((x + 86, y), s, font=f, fill=DARK + (a,), anchor="lm")

def board(items=(), cards=(), char=None, bg=None, bt0=None, bstart=None):
    def fn(img, t, b):
        img.alpha_composite(b)
        if char:
            sp, x, h = char
            paste(img, scaled(sp, h), x, 1300 + 3 * math.sin(t * 3))
        for i, c in enumerate(cards):
            card(img, t, *c)
        if items:
            n = len(items)
            y0 = bstart if bstart else 1250 - n * 96 + 48
            bullets(img, t, items, y0, bt0 if bt0 is not None else 0.6, fn.dt)
    fn.dt = 0.6
    return fn, (bg or indoor)

def plakat_art(img, t, b):
    img.alpha_composite(b); d = ImageDraw.Draw(img)
    d.rounded_rectangle((640, 520, 900, 900), 20, fill=(120, 125, 135), outline=(70, 70, 75), width=6)
    d.rectangle((700, 600, 840, 700), fill=(60, 60, 65)); d.text((770, 650), "ПУСК", font=F(32), fill=(200, 200, 200), anchor="mm")
    d.line([(770, 900), (770, 1120)], fill=(70, 70, 75), width=18)
    p = pop((t - 1.0) / 0.4)
    if p > 0:
        s = Image.new("RGBA", (600, 340)); sd = ImageDraw.Draw(s)
        sd.rectangle((0, 0, 599, 339), fill=WHITE, outline=RED, width=22)
        sd.text((300, 115), "НЕ ВКЛЮЧАТЬ!", font=F(54), fill=RED, anchor="mm")
        sd.text((300, 225), "Работают люди", font=F(50), fill=DARK, anchor="mm")
        s = s.resize((int(600 * p), int(340 * p))).rotate(-4, expand=True, resample=Image.BICUBIC)
        img.alpha_composite(s, (int(540 - s.width / 2), int(470 - s.height / 2)))
    paste(img, scaled(GZ, 560), 230, 1300 + 3 * math.sin(t * 3))

def hook_art(img, t, b):
    img.alpha_composite(b); d = ImageDraw.Draw(img)
    p = pop((t - 0.5) / 0.4)
    if p > 0:  # crossed hammer
        cx, cy, r = 300, 560, 180 * p
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WHITE)
        d.line([(cx - r*0.5, cy + r*0.5), (cx + r*0.3, cy - r*0.3)], fill=(120, 80, 40), width=int(28 * p))
        d.rounded_rectangle((cx + r*0.05, cy - r*0.65, cx + r*0.65, cy - r*0.05), 10, fill=(90, 90, 95))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=RED, width=int(26 * p))
        d.line([(cx - r*0.7, cy + r*0.7), (cx + r*0.7, cy - r*0.7)], fill=RED, width=int(26 * p))
    q = pop((t - 2.8) / 0.4)
    if q > 0:  # bronze hook
        cx, cy = 760, 560
        col = (200, 140, 70)
        d.line([(cx, cy - 170 * q), (cx, cy + 120 * q)], fill=col, width=int(22 * q))
        d.arc((cx - 70 * q, cy + 60 * q, cx + 70 * q, cy + 200 * q), 0, 180, fill=col, width=int(22 * q))
        d.rounded_rectangle((cx - 80 * q, cy - 200 * q, cx + 80 * q, cy - 160 * q), 14, fill=col)
        d.text((cx, cy + 260 * q), "≥ 500 мм", font=F(int(52 * q) + 1), fill=DARK, anchor="mm")
        d.text((cx, cy + 320 * q), "цветной металл", font=F(int(38 * q) + 1, False), fill=DARK, anchor="mm")

# ---- scenes: (text, accents, stage, art_fn, bg_fn) ----
B = board
S = [
 ("Газоопасные работы: здесь не бывает «я быстро». Разбираем все требования Правил эксплуатации магистральных газопроводов.", {"«я", "быстро».", "все", "требования"}, 0, s1, manhole_bg),
 ("Газоопасная работа — это работа в загазованной среде или там, где возможен выход газа.", {"газа."}, 0, s2, pipe_bg),
 ("Газоопасное место — где кислорода меньше 18 % или газа больше ПДК. Опасная концентрация — 20 % нижнего предела воспламенения.", {"18 %", "ПДК.", "20 %"}, 0,
   *B(cards=[("O₂ < 18 %", "или газ выше ПДК — газоопасное место", 330, 0.4, BLUE), ("20 % НКПР", "опасная концентрация газа", 720, 3.6, RED)], char=(GZ, 540, 380))),
 ("Виды работ: врезка газопроводов, пуск газа, ремонт, удаление гидратных пробок, заглушки, продувка, вскрытие ёмкостей и колодцев.", {"Виды", "работ:"}, 0,
   *B(items=["врезка газопроводов", "пуск газа", "ремонт и обслуживание", "гидратные пробки", "заглушки и продувка", "вскрытие ёмкостей, колодцев"], bstart=420, bt0=0.8)),
 ("Допускаются обученные, сдавшие экзамен, прошедшие медосмотр и допущенные к работе в противогазе. Обязательно — умение оказать первую помощь.", {"первую", "помощь."}, 1,
   *B(items=["обучение и экзамен", "медосмотр", "допуск к работе в противогазе", "первая помощь"], bstart=380, char=(GZ, 820, 520))),
 ("Перерыв в такой работе больше года — снова обучение по безопасности.", {"года"}, 1,
   *B(cards=[("> 1 года", "перерыв → повторное обучение", 420, 0.5)], char=(VK, 540, 440))),
 ("Ответственного назначают приказом из инженерно-технических работников. На предприятии — производственная инструкция, подрядчики работают по инструкции заказчика.", {"приказом", "инструкция,"}, 1,
   *B(items=["ответственный — приказом", "ИТР с проверкой знаний", "производственная инструкция", "подрядчик — по инструкции заказчика"], bstart=380, char=(VK, 870, 500))),
 ("В каждом цехе — перечень газоопасных работ: по наряду-допуску, без наряда с записью в журнале и аварийные — по плану ликвидации аварий.", {"перечень"}, 2,
   *B(cards=[("ПЕРЕЧЕНЬ", "газоопасных работ цеха", 300, 0.3, BLUE, 100)], items=["по наряду-допуску", "без наряда — запись в журнале", "аварийные — по ПЛА"], bstart=760, bt0=2.0)),
 ("Перечень пересматривают не реже раза в год. Работу вне перечня ведут по наряду и вносят в перечень в течение 10 дней.", {"раза", "год.", "10", "дней."}, 2,
   *B(cards=[("1 раз в год", "пересмотр перечня", 330, 0.4, BLUE, 100), ("10 дней", "внести новую работу в перечень", 720, 3.0, ORANGE, 100)])),
 ("Работы по наряду-допуску — днём. Ночью — только неотложные, при представителе службы ОТ и ТБ или аварийной службы. Журнал хранят не меньше года.", {"днём.", "неотложные,"}, 2,
   *B(items=["по наряду — в дневное время", "ночью — только неотложные", "при представителе ОТ и ТБ", "журнал хранят ≥ 1 года"], bstart=420, char=(GZ, 880, 460))),
 ("Каждая газоопасная работа — три этапа: подготовка, выполнение, завершение.", {"три", "этапа:"}, 3,
   *B(cards=[("1  ПОДГОТОВКА", "", 300, 1.6, BLUE, 80), ("2  ВЫПОЛНЕНИЕ", "", 620, 2.3, ORANGE, 80), ("3  ЗАВЕРШЕНИЕ", "", 940, 3.0, GREEN, 80)])),
 ("Подготовка: сбросить давление, удалить вредные и взрывоопасные продукты, отсечь от смежных систем, убрать источники огня, оградить зону.", {"Подготовка:"}, 3,
   *B(items=["сбросить давление", "удалить продукт", "отсечь от смежных систем", "убрать источники огня", "оградить зону"], bstart=420, bt0=1.0)),
 ("Приводы оборудования отключают с видимым разрывом. На пускателях — плакат «Не включать — работают люди!».", {"видимым", "разрывом.", "плакат"}, 3, plakat_art, indoor),
 ("Перед началом — анализ воздуха. Проверить СИЗ и инструмент, умение пользоваться ими и оказать помощь. Отметить в наряде-допуске.", {"анализ", "воздуха."}, 3, s5, indoor),
 ("Начинать можно только после выполнения всех мер подготовки по наряду-допуску.", {"только", "после"}, 3, s3, permit_bg),
 ("Бригада — не меньше трёх человек. Инструктаж — прямо перед работой, затем ответственный спрашивает каждого о самочувствии.", {"трёх", "самочувствии."}, 4, s4, outdoor),
 ("Инструмент — не дающий искр. Искрящий электроинструмент — нельзя. Светильники — взрывозащищённые, не выше 12 вольт.", {"искр.", "нельзя.", "12", "вольт."}, 4, s7, indoor),
 ("В шланговом противогазе — не больше 15 минут без перерыва. Потом не меньше 15 минут отдыха вне загазованной зоны.", {"15", "минут"}, 4,
   *B(cards=[("≤ 15 мин", "работа в шланговом противогазе", 330, 0.5, ORANGE), ("≥ 15 мин", "отдых вне загазованной зоны", 720, 3.6, GREEN)])),
 ("Ёмкость освобождают, отглушают, промывают, пропаривают или продувают. Перед входом — остудить до 30 градусов.", {"30", "градусов."}, 5,
   *B(cards=[("≤ 30 °C", "температура перед входом в ёмкость", 300, 3.4, RED)], items=["освободить и отглушить", "промыть, пропарить или продуть"], bstart=760, bt0=0.6)),
 ("В ёмкости — один человек: один работает, двое наблюдают. Пояс с крестообразными лямками и сигнально-спасательная верёвка.", {"один", "человек:", "верёвка."}, 5, s6, outdoor),
 ("Только шланговый или изолирующий противогаз. Фильтрующий — нельзя.", {"Фильтрующий", "нельзя."}, 5,
   *B(cards=[("ФИЛЬТРУЮЩИЙ ✕", "в замкнутом пространстве — запрещён", 760, 2.4, RED, 90)], items=["шланговый противогаз", "кислородно-изолирующий", "воздушный изолирующий аппарат"], bstart=380, bt0=0.4)),
 ("Забор воздуха — в чистой зоне, шланг без изломов. Без принудительной подачи — не длиннее 10 метров.", {"10", "метров."}, 5,
   *B(cards=[("≤ 10 м", "шланг без принудительной подачи", 720, 2.4)], items=["забор — в чистой зоне", "шланг закреплён, без изломов"], bstart=420, bt0=0.4)),
 ("Наблюдающий у люка — в том же снаряжении, с противогазом наготове. Следит за сигналами, временем и шлангом. Нет видимости — условные сигналы.", {"Наблюдающий", "наготове."}, 5, s8, shaft_bg),
 ("Недомогание или попытка снять маску — работу немедленно прекратить, работника эвакуировать.", {"прекратить,", "эвакуировать."}, 5,
   *B(cards=[("СТОП", "работу прекратить, человека — наверх", 330, 0.3, RED, 140)], items=["признаки недомогания", "попытка снять маску", "угроза безопасности"], bstart=780, bt0=1.0)),
 ("Крышку люка нельзя греть паяльной лампой и бить кувалдой или ломом. Открывают крюком из цветного металла, длиной от 500 мм.", {"нельзя", "крюком"}, 6, hook_art, manhole_bg),
 ("Примёрзшую крышку оттаивают горячей водой или паром. Открытый люк ограждают, ночью освещают. Появился газ или гроза — работы прекратить.", {"газ", "гроза", "прекратить."}, 6,
   *B(items=["примёрзла — горячая вода, пар", "открытый люк — ограждение", "ночью — освещение", "газ или гроза — СТОП"], bstart=420, bg=outdoor)),
 ("Завершение: убрать место, вывести людей. Перед закрытием люка проверить, что внутри никого и ничего. Наряд закрывает тот, кто его выдал.", {"никого", "ничего.", "выдал."}, 7,
   *B(items=["убрать рабочее место", "вывести людей", "внутри — никого и ничего", "наряд закрывает выдавший"], bstart=420, char=(VK, 880, 460))),
 ("Воздух вытесняют газом под давлением не более 0,1 МПа, пока кислорода на выходе не станет не больше 1 %.", {"0,1", "МПа,", "1 %."}, 7,
   *B(cards=[("≤ 0,1 МПа", "давление газа при вытеснении", 330, 0.5, BLUE), ("O₂ ≤ 1 %", "на выходе из свечи — продувка окончена", 720, 3.2, GREEN)], bg=outdoor)),
 ("Сохрани и перешли напарнику. Видео не заменяет инструктаж — работайте по наряду и своей инструкции.", {"Сохрани", "инструктаж"}, 7, None, outdoor),
]

import os as _os
def dur_of(text):
    if _os.environ.get("FAST"): return round(len(text.split()) * 0.33 + 0.9, 2)
    return round(len(text.split()) * 0.40 + 1.2, 2)

def chunks(words):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 9 or (w[-1] == "," and len(cur) >= 6) or (w[-1] in ".!?" and len(cur) >= 3) or (w[-1] in ":—" and len(cur) >= 6):
            out.append(cur); cur = []
    if cur:
        if out and len(cur) < 3: out[-1] += cur
        else: out.append(cur)
    return out

def caption2(img, text, acc, t, dur):
    words = text.replace(" — ", "\u00a0— ").replace("18 %", "18 %").replace("20 %", "20 %").replace("1 %", "1 %").replace("0,1 МПа", "0,1 МПа").replace("500 мм", "500 мм").split(" ")
    acc2 = {a.replace(" ", " ") for a in acc}
    ch = chunks(words); tot = sum(len(c) for c in ch)
    if _os.environ.get("VTIMING"):
        global _VT
        try: _VT
        except NameError:
            import json as _j; _VT = _j.load(open(_os.environ["VTIMING"]))["wt"]
        tm = _VT.get(text)
        if tm and len(tm) == len(words):
            idx = 0; cur = ch[0]; pos = 0
            for c in ch:
                if tm[pos] <= t + 0.05: cur = c; idx = pos
                pos += len(c)
            k = sum(1 for q in range(len(cur)) if tm[idx + q] <= t + 0.05)
            k = max(k, 1)
            d = ImageDraw.Draw(img); lines = layout(cur, d); y0 = 1420
            d.rounded_rectangle((30, y0 - 60, W - 30, y0 + (len(lines) - 1) * 84 + 60), 40, fill=(20, 30, 50, 170))
            i = 0
            for li, ln in enumerate(lines):
                total = d.textlength(" ".join(ln), font=CAP_F)
                x = W / 2 - total / 2; y = y0 + li * 84
                for w in ln:
                    if i < k:
                        d.text((x, y), w, font=CAP_F, fill=ORANGE if w in acc2 else WHITE, anchor="lm", stroke_width=3, stroke_fill=(10, 15, 30))
                    x += d.textlength(w + " ", font=CAP_F); i += 1
            return
    usable = dur - 0.6; t0 = 0.2
    for c in ch:
        L = usable * len(c) / tot
        if t < t0 + L or c is ch[-1]:
            k = int((t - t0) / (L * (0.45 if _os.environ.get("FAST") else 0.85)) * len(c)) + 3
            d = ImageDraw.Draw(img); lines = layout(c, d)
            y0 = 1420
            d.rounded_rectangle((30, y0 - 60, W - 30, y0 + (len(lines) - 1) * 84 + 60), 40, fill=(20, 30, 50, 170))
            i = 0
            for li, ln in enumerate(lines):
                total = d.textlength(" ".join(ln), font=CAP_F)
                x = W / 2 - total / 2; y = y0 + li * 84
                for w in ln:
                    if i < k:
                        d.text((x, y), w, font=CAP_F, fill=ORANGE if w in acc2 else WHITE, anchor="lm", stroke_width=3, stroke_fill=(10, 15, 30))
                    x += d.textlength(w + " ", font=CAP_F); i += 1
            return
        t0 += L

def header2(img, si, stage):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 60, W - 40, 250), 36, fill=(20, 30, 50, 215))
    d.text((76, 120), "ГАЗООПАСНЫЕ РАБОТЫ", font=F(48), fill=WHITE, anchor="lm")
    d.text((76, 192), f"{stage + 1}/8 · {STAGES[stage]}", font=F(38), fill=ORANGE, anchor="lm")
    frac = (si + 1) / len(S)
    d.rounded_rectangle((780, 110, 1000, 130), 10, fill=(70, 80, 100))
    d.rounded_rectangle((780, 110, 780 + 220 * frac, 130), 10, fill=ORANGE)
    d.text((1000, 192), "ПЭМГ · гл. 3", font=F(28, False), fill=(190, 200, 215), anchor="rm")
    d.text((W // 2, 1860), "ГАЗОВИК · @gazovik_engineer", font=F(34), fill=(255, 255, 255, 200), anchor="mm", stroke_width=2, stroke_fill=(20, 30, 50))

def endcard2(img, t):
    p = ease(t / 0.5)
    img.alpha_composite(Image.new("RGBA", (W, H), (20, 32, 60, int(230 * p))))
    d = ImageDraw.Draw(img)
    d.text((W // 2, 420), "8 ЭТАПОВ БЕЗОПАСНОСТИ", font=F(64), fill=ORANGE + (int(255 * p),), anchor="mm")
    for i, s in enumerate(STAGES):
        q = ease((t - 0.3 - i * 0.12) / 0.3)
        d.text((150, 540 + i * 80), f"{i+1}. {s.capitalize()}", font=F(48), fill=(255, 255, 255, int(255 * q)), anchor="lm")
    q = ease((t - 1.5) / 0.4)
    d.text((W // 2, 1230), "@gazovik_engineer", font=F(58), fill=ORANGE + (int(255 * q),), anchor="mm")
    d.text((W // 2, 1300), "Правила эксплуатации МГ, приказ МЭ РК № 33, пп. 181–207", font=F(28, False), fill=(200, 205, 220, int(255 * q)), anchor="mm")

BGS = {}
def frame2(si, t):
    text, acc, stage, fn, bgf = S[si]
    dur = DURS[si]
    if si not in BGS: BGS[si] = bgf()
    img = Image.new("RGBA", (W, H))
    if fn: fn(img, t, BGS[si])
    else: img.alpha_composite(BGS[si]); endcard2(img, t)
    header2(img, si, stage)
    caption2(img, text, acc, t, dur)
    fd = 0.15
    a = min(1, t / fd, (dur - t) / fd)
    if si == 0: a = min(1, (dur - t) / fd)
    if si == len(S) - 1: a = min(1, t / fd)
    if a < 1: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - a)))))
    return img.convert("RGB")

PART = int(os.environ.get("PART", "1"))
S[0] = ("Газоопасные работы: здесь не бывает «я быстро». Разбираем все требования Правил эксплуатации магистральных газопроводов. Часть первая.", S[0][1] | {"Часть", "первая."}, 0, s1, manhole_bg)
P1_END = ("Во второй части — выполнение работ, ёмкости, колодцы и завершение. Подпишись, чтобы не пропустить.", {"второй", "части", "Подпишись,"}, 3,
   *B(cards=[("ЧАСТЬ 2 →", "выполнение · ёмкости · люки · завершение", 420, 0.4, ORANGE, 110)], char=(GZ_UP, 540, 420)))
P2_START = ("Газоопасные работы, часть вторая. Подготовку прошли — теперь выполнение, работа в ёмкости, колодцы и завершение.", {"часть", "вторая."}, 4, s1, manhole_bg)
if PART == 1:
    S[0] = ("Добрый день. Газоопасные работы — это работы на местах, где возможен выход газа.", {"Газоопасные", "газа."}, 0, s1, manhole_bg)
    S[1] = ("По Правилам сюда же относится любая работа в загазованной среде. Разбираем все требования Правил эксплуатации магистральных газопроводов. Часть первая.", {"загазованной", "среде.", "Часть", "первая."}, 0, s2, pipe_bg)
S = (S[:15] + [P1_END]) if PART == 1 else ([P2_START] + S[15:])
DURS = [dur_of(s[0]) for s in S]
if os.path.exists(f"/home/claude/gazvid/durs{PART}.json"):
    DURS = json.load(open(f"/home/claude/gazvid/durs{PART}.json"))

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "info":
        print(len(S), sum(DURS)); json.dump([s[0] for s in S], open(f"texts{PART}.json", "w"), ensure_ascii=False, indent=1)
    elif mode == "still":
        for arg in sys.argv[2:]:
            si, t = arg.split(":"); frame2(int(si), float(t)).save(f"st{PART}_{int(si):02d}_{t}.jpg", quality=85)
    elif mode == "scene":
        si = int(sys.argv[2]); out = f"p{PART}_sc{si:02d}"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for n in range(int(round(DURS[si] * FPS))):
            p.stdin.write(frame2(si, n / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(out + ".tmp.mp4", out + ".mp4")
        else: sys.exit(1)
