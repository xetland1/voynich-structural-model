import re
from collections import Counter, defaultdict

HEALED_FILE = "voynich_healed.txt"
ROOTS_FILE = "voynich_true_roots.txt"

BALN_ROS_OUT = "voynich_baln_rosettes_translated.txt"
ATLAS_OUT = "voynich_herbal_atlas.txt"

GLOSSARY = {
    "qokedy": "нагреть-в-кубе", "qokeedy": "уварить-в-кубе", "qokey": "сгустить-в-кубе",
    "qokeey": "выпарить-в-кубе", "qoky": "острое-в-кубе", "qokain": "в-реторту",
    "qokaiin": "в-реторту(крепк.)", "qokar": "кубовый-сбор", "qokal": "кубовая-доля",
    "qokol": "состав-в-кубе", "qokam": "выход-из-куба", "qokeol": "кубовый-конденсат",
    "qodaiin": "влить-в-куб", "qopchedy": "подготовить-в-кубе", "qopchey": "подготовка-в-кубе",
    "qotedy": "подогреть-в-кубе", "qoteedy": "томить-в-кубе", "qoteey": "тёплое-в-кубе",
    "qotaiin": "из-куба-в-приёмник", "qotain": "отвести-из-куба", "qotar": "смешанный-сбор",
    "qotal": "смешанная-доля", "qotol": "внешняя-смесь", "qoty": "сухое-в-кубе",
    "qotchy": "выпарить-досуха", "qokchy": "крепко-в-кубе", "qokchdy": "прокипятить-в-кубе",
    "qokchedy": "растворить-в-кубе", "qokor": "кубовый-остаток", "qokeody": "перегнать-в-кубе",
    "otain": "в-приёмник", "otaiin": "в-приёмник(полн.)", "otar": "отведённый-сбор",
    "otal": "отведённая-доля", "otol": "внешний-состав", "otam": "готовый-выход",
    "otedy": "отвести-наружу", "oteedy": "перегнать-в-приёмник", "otey": "наружное",
    "oteey": "чистый-отгон", "oty": "на-выход", "otchy": "в-приёмник(сух.)",
    "otchol": "верхний-отгон", "oteody": "конденсация", "oteol": "внешняя-флегма",
    "otor": "из-приёмника", "otchedy": "очистить-перегонкой", "otchey": "внешний-конденсат",
    "opchedy": "подготовить-перегонку", "opchey": "подготовка",
    "shedy": "отогнать", "shody": "перегнать", "chedy": "растворить", "chody": "растереть",
    "lshedy": "слегка-отогнать", "lchedy": "слегка-растворить", "dshedy": "отделить-фракцию",
    "tchedy": "нагреть", "pchedy": "заложить", "kedy": "сгустить", "keedy": "уварить",
    "keey": "густое", "ky": "острое", "okedy": "обработать", "okeedy": "уварить-основу",
    "okey": "основа", "okeey": "густая-основа", "okeody": "перегнать-основу",
    "cheody": "обработка-флегмы", "sheody": "отгонка-пара", "tedy": "подогреть",
    "ykeey": "сгустить(нач.)", "ykeedy": "уварить(нач.)", "yteey": "отогнать(нач.)",
    "chol": "летучая-фракция", "chal": "доля-фракции", "cheal": "чистая-фракция",
    "cheol": "конденсат-фракции", "chor": "возгон", "cheor": "эфирный-возгон",
    "char": "растительный-сбор", "chear": "вытяжка-сбора", "cho": "фракция",
    "cheo": "конденсат", "sho": "пар", "shol": "верхний-пар", "sheol": "лёгкий-пар",
    "shor": "верх", "sheor": "летучий-верх", "dor": "осадок", "dar": "остаток",
    "dol": "часть-осадка", "dal": "мера", "dain": "вода", "daiin": "СЛИТЬ/ПОДАТЬ",
    "daiiin": "ПОЛНЫЙ-СЛИВ", "aiin": "флегма", "ain": "спирт/влага", "aiiin": "чистая-влага",
    "oiin": "жидкая-фаза", "air": "эфир/газ", "sain": "настой", "saiin": "крепкий-настой",
    "sar": "сбор-настоя", "sal": "доля-настоя", "sol": "малый-пар", "sor": "малый-верх",
    "okaiin": "исходная-влага", "okain": "влага-основы", "okar": "сбор-основы",
    "okal": "доля-основы", "okol": "состав-основы", "okam": "фиксация-основы",
    "okeol": "конденсат-основы", "oky": "основа(кач.)", "chaiin": "растительная-влага",
    "chodaiin": "слить-фракцию", "chedaiin": "подать-раствор", "odaiin": "влить-основу",
    "olaiin": "состав-влаги", "oraiin": "из-влаги", "kaiin": "крепкая-влага",
    "kain": "крепость", "ykaiin": "взять-влагу", "ytaiin": "взять-на-выход",
    "lkaiin": "малая-влага", "lkain": "малая-крепость", "lkar": "малый-сбор",
    "lkeey": "слегка-густое", "lkeedy": "слегка-уварить", "lchey": "малый-конденсат",
    "olkain": "состав-крепости", "olkeedy": "уварить-состав", "olkeey": "густой-состав",
    "olchedy": "растворить-состав", "tol": "часть", "tar": "взять-сбор", "taiin": "взять-жидкость",
    "kar": "сбор", "kol": "густая-масса", "kor": "твёрдый-остаток", "chl": "летучее(сокр.)",
    "shy": "летучее", "shey": "эфирное", "sheey": "сильно-эфирное",
    "chy": "влажное", "chey": "конденсат(кач.)", "cheey": "густой-конденсат",
    "cthy": "сухое", "ckhy": "едкое", "chcthy": "сухо-вяжущее", "chckhy": "остро-едкое",
    "checkhy": "терпкая-вытяжка", "cthey": "сухость", "shckhy": "эфирно-едкое",
    "shcthy": "сухой-пар", "checthy": "сухой-конденсат", "chckhey": "едкость",
    "cheky": "травянистое", "sheky": "пахучее", "choky": "горячее-острое",
    "choty": "горячее", "kchy": "крепко-едкое", "cthol": "сухая-фракция",
    "cthor": "сухой-возгон", "ches": "проба", "cheos": "паровая-проба",
    "chos": "проба-фракции", "chees": "зелёная-проба",
    "ol": "состав", "al": "доля", "ar": "в/для", "or": "из/от", "qo": "в-куб",
    "y": "взять", "d": "дать", "s": "и", "l": "мало", "r": "к", "o": "его",
    "am": "ГОТОВО", "dam": "ВЫДАТЬ-ИТОГ", "dy": "СДЕЛАТЬ", "oldy": "СОСТАВ-ГОТОВ",
    "chdy": "ОБРАБОТАТЬ", "shdy": "ОТОГНАТЬ", "oly": "ВСЁ-ГОТОВО", "aly": "ДОЛЯ-ГОТОВА",
    "ary": "СБОР-ГОТОВ", "sy": "ЗАВЕРШИТЬ", "lol": "малый-состав", "lor": "малый-остаток",
    "ody": "основа-готова", "os": "и-состав"
}

lines_data = []
word_neighbors = defaultdict(Counter)
word_sections = defaultdict(Counter)

with open(HEALED_FILE, "r", encoding="utf-8") as f:
    for line in f:
        m = re.match(r"^\[(f(\d+)[rv]\d*)\.(\d+)\]\s*(.+)$", line.strip())
        if not m:
            continue
        folio, f_num, l_num, text = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
        if f_num <= 66:
            sec = "herbal"
        elif f_num <= 73:
            sec = "cosmo"
        elif f_num <= 84:
            sec = "baln"
        elif f_num <= 86:
            sec = "rosettes"
        elif f_num <= 102:
            sec = "pharma"
        else:
            sec = "recipes"

        raw_toks = text.split()
        clean_toks = [t.strip("~[]") for t in raw_toks]
        lines_data.append((folio, f_num, l_num, sec, raw_toks, clean_toks))

        for i, cw in enumerate(clean_toks):
            word_sections[cw][sec] += 1
            if i > 0:
                word_neighbors[cw][f"L:{clean_toks[i-1]}"] += 1
            if i < len(clean_toks) - 1:
                word_neighbors[cw][f"R:{clean_toks[i+1]}"] += 1

# --- УДАР 1: ПЕРЕВОД "БАНЬ" (f75-84) И "РОЗЕТОК" (f85-86) ---
baln_ros_lines = []
for folio, f_num, l_num, sec, raw_toks, clean_toks in lines_data:
    if sec in ("baln", "rosettes"):
        glossed = []
        for rw, cw in zip(raw_toks, clean_toks):
            if rw.lstrip("~").startswith("["):
                glossed.append(f"ЯКОРЬ[{cw}]")
            elif cw in GLOSSARY:
                glossed.append(GLOSSARY[cw])
            else:
                glossed.append(f"({cw})")
        baln_ros_lines.append((sec, folio, l_num, " ".join(glossed)))

with open(BALN_ROS_OUT, "w", encoding="utf-8") as out:
    out.write("=== ПОЛНЫЙ ДИСТИЛЛЯЦИОННЫЙ ПЕРЕВОД 'БАНЬ' (f75-84) И 'РОЗЕТОК' (f85-86) ===\n\n")
    for sec, folio, l_num, g_txt in baln_ros_lines:
        out.write(f"[{sec:8s}] {folio:7s}.{l_num:<2d}: {g_txt}\n")

print("=== УДАР 1: ПЕРЕВОД ЦЕНТРАЛЬНОЙ СОЛНЕЧНОЙ РОЗЕТКИ (f85r2) И НАЧАЛА БАНЬ (f75r) ===")
for sec, folio, l_num, g_txt in baln_ros_lines:
    if (folio == "f85r2" and l_num <= 10) or (folio == "f75r" and l_num <= 8):
        print(f"  {folio:7s}.{l_num:<2d}: {g_txt}")
print(f"-> Полный перевод Бань и Розеток ({len(baln_ros_lines)} строк) сохранён в: {BALN_ROS_OUT}\n")

# --- УДАР 2: СЕМАНТИЧЕСКИЙ ПРОФИЛЬ ТОП-20 НЕРАЗЛОЖИМЫХ КОРНЕЙ ---
root_families = []
with open(ROOTS_FILE, "r", encoding="utf-8") as f:
    for line in f:
        m = re.match(r"^Корень \[([^\]]+)\] \((\d+)x\): (.+)$", line.strip())
        if m and int(m.group(2)) >= 4 and len(m.group(1)) >= 3:
            root_name = m.group(1)
            cnt = int(m.group(2))
            forms = re.findall(r"\b([a-z]+)\s*\(", m.group(3))
            root_families.append((cnt, root_name, forms))

print("=== УДАР 2: СЕМАНТИЧЕСКИЙ ПРОФИЛЬ ТОП-20 НЕРАЗЛОЖИМЫХ КОРНЕЙ (ПО ИХ СОСЕДЯМ В ТЕКСТЕ) ===")
for cnt, r_name, forms in sorted(root_families, reverse=True)[:20]:
    agg_nb = Counter()
    agg_sec = Counter()
    for fm in forms:
        agg_nb.update(word_neighbors[fm])
        agg_sec.update(word_sections[fm])
    top_sec = ", ".join(f"{k}:{v}" for k, v in agg_sec.most_common(2))
    top_nb = []
    for nb_tag, nb_c in agg_nb.most_common(4):
        side, w_nb = nb_tag.split(":")
        meaning = GLOSSARY.get(w_nb, w_nb)
        top_nb.append(f"{side}={meaning}({nb_c})")
    print(f"  Корень [{r_name:7s}] ({cnt:2d}x) | Разделы: {top_sec:18s} | Соседи: {', '.join(top_nb)}")
print()

# --- УДАР 3: СПЛОШНОЙ ГУМОРАЛЬНЫЙ АТЛАС ВСЕХ СТРАНИЦ ТРАВНИКА (f1r - f66v) ---
herbal_folios = defaultdict(Counter)
for folio, f_num, l_num, sec, raw_toks, clean_toks in lines_data:
    if sec == "herbal":
        for cw in clean_toks:
            herbal_folios[folio][cw] += 1

atlas_groups = defaultdict(list)
with open(ATLAS_OUT, "w", encoding="utf-8") as out:
    out.write("=== СПЛОШНОЙ ГУМОРАЛЬНЫЙ АТЛАС ВСЕХ СТРАНИЦ ТРАВНИКА (f1r - f66v) ===\n\n")
    for folio, prof in sorted(herbal_folios.items(), key=lambda x: (int(re.search(r"\d+", x[0]).group()), x[0])):
        l_c = prof["chol"] + prof["chal"] + prof["cheol"]
        fl_c = prof["chor"] + prof["shor"]
        rt_c = prof["dor"] + prof["dar"]
        dry = prof["cthy"] + prof["chcthy"] + prof["cthor"]
        bit = prof["qoky"] + prof["kchy"] + prof["chckhy"]
        ext = sum(v for k, v in prof.items() if k.startswith("ot"))

        if bit >= 4 and ext >= 6:
            grp = "Группа 1: Сверхгорькие / едкие для наружных мазей"
        elif dry >= 5:
            grp = "Группа 2: Сухие и вяжущие травы"
        elif rt_c >= 4 and rt_c > fl_c:
            grp = "Группа 3: Корневые и клубневые растения"
        elif l_c >= 8 or fl_c >= 7:
            grp = "Группа 4: Листовые и цветочные сборы (мягкие)"
        else:
            grp = "Группа 5: Сбалансированные / водные травы"

        atlas_groups[grp].append((folio, l_c, fl_c, rt_c, dry, bit, ext))
        out.write(f"{folio:7s} | {grp:48s} | Л:{l_c:2d} Ц:{fl_c:2d} К:{rt_c:2d} | Сух:{dry:2d} Гор:{bit:2d} Нар:{ext:2d}\n")

print("=== УДАР 3: СПЛОШНОЙ ГУМОРАЛЬНЫЙ АТЛАС ТРАВНИКА (РАСПРЕДЕЛЕНИЕ ВСЕХ ЛИСТОВ ПО 5 ГРУППАМ) ===")
for grp in sorted(atlas_groups.keys()):
    items = atlas_groups[grp]
    sample = ", ".join(x[0] for x in items[:8])
    print(f"  {grp:50s}: {len(items):2d} листов (напр.: {sample})")
print(f"\n-> Полный гуморальный атлас Травника сохранён в: {ATLAS_OUT}")
