import re
from collections import Counter, defaultdict

HEALED_FILE = "voynich_healed.txt"
DICT_OUT_FILE = "voynich_top200_graph_dict.txt"
ATOMS_OUT_FILE = "voynich_atoms_classified.txt"

SHORT_TAGS = {
    "1": "IMP(Ввод/Выдача)",
    "2": "START(Старт)",
    "3": "BOIL(Варка)",
    "4": "PROC(Обработка)",
    "5": "VESSEL(Сосуд/Смесь)",
    "6": "LIQ(Жидкость)",
    "7": "HERB(Сырьё)",
    "8": "PREP(Предлог)",
    "9": "QUAL(Свойство)",
    "10": "END(Финал)"
}

def build_engine_b_dict(healed_path):
    freq = Counter()
    start_cnt = Counter()
    end_cnt = Counter()
    double_cnt = Counter()
    before_atom = Counter()
    proc_cnt = Counter()
    
    with open(healed_path, "r", encoding="utf-8") as f:
        for line in f:
            m = re.match(r"^\[(f(\d+)[rv]\d*)\.\d+\]\s*(.+)$", line.strip())
            if not m:
                continue
            f_num = int(m.group(2))
            is_proc = (75 <= f_num <= 84) or (103 <= f_num <= 116)
            toks = [t.lstrip("~") for t in m.group(3).split()]
            for i, w in enumerate(toks):
                if w.startswith("["):
                    continue
                freq[w] += 1
                if is_proc:
                    proc_cnt[w] += 1
                if i == 0:
                    start_cnt[w] += 1
                if i == len(toks) - 1:
                    end_cnt[w] += 1
                if i < len(toks) - 1 and toks[i+1] == w:
                    double_cnt[w] += 1
                if i < len(toks) - 1 and toks[i+1].startswith("["):
                    before_atom[w] += 1

    archetypes = {
        "1":  ("1. Императив ввода/выдачи (da / recipe)",      {"S": 0.25, "E": 0.15, "DBL": 0.03, "B_ATOM": 0.08, "PROC": 0.55}),
        "2":  ("2. Стартовый маркер шага (item / tunc)",       {"S": 0.45, "E": 0.08, "DBL": 0.01, "B_ATOM": 0.06, "PROC": 0.50}),
        "3":  ("3. Глагол нагрева/варки (coque / distilla)",    {"S": 0.08, "E": 0.05, "DBL": 0.04, "B_ATOM": 0.04, "PROC": 0.75}),
        "4":  ("4. Глагол обработки/растирания (tere / solve)", {"S": 0.08, "E": 0.08, "DBL": 0.03, "B_ATOM": 0.05, "PROC": 0.65}),
        "5":  ("5. Сосуд / реторта / смесь (vas / alembicus)",  {"S": 0.12, "E": 0.05, "DBL": 0.02, "B_ATOM": 0.05, "PROC": 0.70}),
        "6":  ("6. Жидкость / растворитель (aqua / vinum)",     {"S": 0.06, "E": 0.12, "DBL": 0.02, "B_ATOM": 0.05, "PROC": 0.65}),
        "7":  ("7. Растительное сырьё (folium / flos / herba)", {"S": 0.12, "E": 0.10, "DBL": 0.08, "B_ATOM": 0.06, "PROC": 0.30}),
        "8":  ("8. Предлог / связка (in / ad / cum / et)",      {"S": 0.05, "E": 0.15, "DBL": 0.02, "B_ATOM": 0.12, "PROC": 0.55}),
        "9":  ("9. Качество / свойство (calidus / siccus)",     {"S": 0.05, "E": 0.10, "DBL": 0.02, "B_ATOM": 0.06, "PROC": 0.45}),
        "10": ("10. Целевой терминатор (fiat / finitum / ad)",  {"S": 0.04, "E": 0.40, "DBL": 0.02, "B_ATOM": 0.03, "PROC": 0.65})
    }

    w2c = {}
    grouped = defaultdict(list)
    for w, tot in freq.most_common(250):
        vec = {
            "S": start_cnt[w] / tot,
            "E": end_cnt[w] / tot,
            "DBL": double_cnt[w] / tot,
            "B_ATOM": before_atom[w] / tot,
            "PROC": proc_cnt[w] / tot
        }
        best_id = min(archetypes.keys(), key=lambda cid: sum((vec[k] - archetypes[cid][1][k])**2 for k in vec))
        w2c[w] = best_id
        grouped[best_id].append((w, tot))

    with open(DICT_OUT_FILE, "w", encoding="utf-8") as out:
        out.write("=== ПОЛНЫЙ МАТЕМАТИЧЕСКИЙ СЛОВАРЬ ЯДРА (GRAPH MATCHING НА VOYNICH_HEALED) ===\n\n")
        for cid in sorted(grouped.keys(), key=int):
            title = archetypes[cid][0]
            items = grouped[cid]
            out.write(f"{title} [{len(items)} слов]:\n")
            out.write("  " + ", ".join(f"{w}({t})" for w, t in items) + "\n\n")

    return w2c

def main():
    w2c = build_engine_b_dict(HEALED_FILE)
    print(f"Построено и загружено слов ядра из Движка Б: {len(w2c)} (сохранено в {DICT_OUT_FILE})\n")

    formula_counter = Counter()
    folio_stats = defaultdict(Counter)
    atom_contexts = defaultdict(list)

    with open(HEALED_FILE, "r", encoding="utf-8") as f:
        for line in f:
            m = re.match(r"^\[(f\d+[rv]\d*)\.(\d+)\]\s*(.+)$", line.strip())
            if not m:
                continue
            folio, l_num, text = m.group(1), int(m.group(2)), m.group(3)
            raw_toks = text.split()
            
            seq_tags = []
            for i, tok in enumerate(raw_toks):
                clean = tok.lstrip("~")
                if clean.startswith("[") and clean.endswith("]"):
                    atom = clean[1:-1]
                    tag = "ATOM"
                    l_clean = raw_toks[i-1].lstrip("~") if i > 0 else "<S>"
                    r_clean = raw_toks[i+1].lstrip("~") if i < len(raw_toks)-1 else "<E>"
                    l_tag = "<S>" if l_clean == "<S>" else ("ATOM" if l_clean.startswith("[") else w2c.get(l_clean, "UNK"))
                    r_tag = "<E>" if r_clean == "<E>" else ("ATOM" if r_clean.startswith("[") else w2c.get(r_clean, "UNK"))
                    atom_contexts[atom].append((folio, l_num, l_tag, r_tag))
                else:
                    c_id = w2c.get(clean, "UNK")
                    tag = c_id
                    folio_stats[folio][c_id] += 1
                
                if not seq_tags or seq_tags[-1] != tag:
                    seq_tags.append(tag)

            if 3 <= len(seq_tags) <= 6:
                formula = " -> ".join(SHORT_TAGS.get(t, f"[{t}]") for t in seq_tags)
                formula_counter[formula] += 1

    print("=== 1. ТОП-15 ГЛАВНЫХ СИНТАКСИЧЕСКИХ ФОРМУЛ (ГРАММАТИЧЕСКИЙ СКЕЛЕТ) ===")
    for form, cnt in formula_counter.most_common(15):
        print(f"  {cnt:3d}x | {form}")
    print()

    catalog_folios = []
    for folio, st in folio_stats.items():
        tot = sum(st.values())
        if tot < 35:
            continue
        verbs = st["3"] + st["4"]
        nouns_end = st["5"] + st["6"] + st["7"] + st["10"]
        catalog_folios.append((verbs / tot, nouns_end / tot, folio, tot))

    print("=== 2. ТОП-10 СТРАНИЦ-КАТАЛОГОВ (МИНИМУМ ГЛАГОЛОВ 3+4, МАКСИМУМ ОБЪЕКТОВ) ===")
    for v_rat, n_rat, folio, tot in sorted(catalog_folios)[:10]:
        print(f"  {folio:7s} (слов ядра: {tot:3d}) | Глаголы (3+4): {v_rat:5.1%} | Объекты/Финал (5+6+7+10): {n_rat:5.1%}")
    print()

    classified_atoms = defaultdict(list)
    for atom, occs in atom_contexts.items():
        folio, l_num, l_tag, r_tag = occs[0]
        if l_tag == "<S>" and l_num == 1:
            role = "1. Рубрикатор / Заголовок статьи"
        elif r_tag in ("<E>", "10") or l_tag == "8":
            role = "2. Целевой термин / Назначение / Болезнь (конец цикла)"
        elif l_tag in ("1", "2", "5", "6", "7") or r_tag in ("3", "4", "1"):
            role = "3. Ингредиент / Сырьё / Фракция (объект действия)"
        else:
            role = "4. Срединный модификатор / Уточнение"
        
        l_name = SHORT_TAGS.get(l_tag, l_tag)
        r_name = SHORT_TAGS.get(r_tag, r_tag)
        classified_atoms[role].append((atom, folio, l_num, f"{l_name} -> [ATOM] -> {r_name}"))

    print("=== 3. АВТОМАТИЧЕСКАЯ КЛАССИФИКАЦИЯ НЕИЗВЕСТНЫХ ЯКОРЕЙ ПО ДВИЖКУ Б ===")
    with open(ATOMS_OUT_FILE, "w", encoding="utf-8") as out:
        out.write("=== РАЗМЕТКА УНИКАЛЬНЫХ ЯКОРЕЙ ПО СИНТАКСИЧЕСКИМ РОЛЯМ (ДВИЖОК Б) ===\n\n")
        for role in sorted(classified_atoms.keys()):
            items = classified_atoms[role]
            print(f"  {role:58s}: {len(items):4d} слов")
            out.write(f"--- {role} ({len(items)} слов) ---\n")
            for atom, folio, l_num, pattern in items:
                out.write(f"  {atom:18s} | {folio:7s}.{l_num:<2d} | {pattern}\n")
            out.write("\n")

    print(f"\nГотово! Размеченный реестр якорей сохранён в: {ATOMS_OUT_FILE}")

main()
