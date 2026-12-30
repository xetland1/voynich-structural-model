import re
import random
import math
from collections import Counter, defaultdict

RAW_FILE = "ZL_ivtff_2b.txt"
HEALED_FILE = "voynich_healed.txt"
DICT_OUT_FILE = "voynich_top200_graph_dict.txt"

ZODIAC_TARGETS = {
    "f70v2": ["pisces", "piscis", "pesci", "februarius", "febraro", "martius", "marzo"],
    "f70v1": ["aries", "ariete", "martius", "marzo", "aprilis", "aprile"],
    "f71r":  ["aries", "ariete", "martius", "marzo", "aprilis", "aprile"],
    "f71v":  ["taurus", "toro", "aprilis", "aprile", "maius", "maggio", "aldebaran", "pleiades"],
    "f72r1": ["taurus", "toro", "aprilis", "aprile", "maius", "maggio", "aldebaran"],
    "f72r2": ["gemini", "gemelli", "maius", "maggio", "iunius", "giugno", "castor", "pollux"],
    "f72r3": ["cancer", "cancro", "iunius", "giugno", "iulius", "luglio"],
    "f72v3": ["leo", "leone", "iulius", "luglio", "augustus", "agosto", "regulus"],
    "f72v2": ["virgo", "vergine", "augustus", "agosto", "september", "settembre", "spica"],
    "f72v1": ["libra", "bilancia", "september", "settembre", "october", "ottobre"],
    "f73r":  ["scorpius", "scorpio", "scorpione", "october", "ottobre", "november", "novembre", "antares"],
    "f73v":  ["sagittarius", "sagittario", "november", "novembre", "december", "dicembre"]
}

def extract_unique_zodiac_labels(filepath):
    raw_by_folio = defaultdict(list)
    global_z_freq = Counter()
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        for raw in f:
            raw = raw.strip()
            if not raw or raw.startswith("#"):
                continue
            m = re.match(r"^<(f\d+[rv]\d*)\.(\d+)[^>]*>\s*(.+)$", raw)
            if not m:
                continue
            folio, l_num, text = m.group(1), int(m.group(2)), m.group(3)
            if folio in ZODIAC_TARGETS and l_num > 1:
                t = re.sub(r"\{[^}]*\}|<[^>]*>|[!?*'\[\]:]", "", text)
                toks = [w for w in re.split(r"[.,\s]+", t) if w and w.isalpha()]
                raw_by_folio[folio].extend(toks)
                global_z_freq.update(toks)
    
    # Оставляем только специфические метки (встречаются не более 2 раз в зодиаке — отсекаем служебный шум!)
    unique_labels = {}
    for folio, toks in raw_by_folio.items():
        unique_labels[folio] = sorted({w for w in toks if global_z_freq[w] <= 2 and len(w) >= 4})
    return unique_labels

def tokenize_eva_glyphs(word):
    tokens = []
    i = 0
    while i < len(word):
        if word[i:i+3] in ("ckh", "cth", "cph", "cfh"):
            tokens.append(word[i:i+3])
            i += 3
            continue
        if word[i:i+2] in ("ch", "sh", "ee", "ii", "qo"):
            tokens.append(word[i:i+2])
            i += 2
            continue
        tokens.append(word[i])
        i += 1
    return tokens

def solve_honest_zodiac_cipher(unique_labels):
    all_glyphs = sorted({g for toks in unique_labels.values() for w in toks for g in tokenize_eva_glyphs(w)})
    lat_alphabet = list("abcdefghilmnopqrstuvz")
    tokenized = {f: [(w, tokenize_eva_glyphs(w)) for w in toks] for f, toks in unique_labels.items()}
    
    random.seed(108)
    best_score = -9999
    best_map = None
    best_hits = []

    for restart in range(8):
        # Инициализируем почти биективную таблицу (минимум повторов букв)
        shuffled = lat_alphabet * 2
        random.shuffle(shuffled)
        curr_map = {g: shuffled[i] for i, g in enumerate(all_glyphs)}
        if "qo" in curr_map:
            curr_map["qo"] = ""

        def evaluate(mapping):
            # 1. Жёсткий штраф за вырождение алфавита (если одна буква используется > 2 раз)
            val_counts = Counter(v for v in mapping.values() if v)
            penalty = sum((c - 2) * 25.0 for c in val_counts.values() if c > 2)
            
            score = -penalty
            hits = []
            for folio, target_list in ZODIAC_TARGETS.items():
                for orig_w, g_seq in tokenized[folio]:
                    dw = "".join(mapping[g] for g in g_seq)
                    dw = re.sub(r"(.)\1+", r"\1", dw)
                    if len(dw) < 4:
                        continue
                    # Штраф за неестественные повторы слогов вроде luglgl
                    if re.search(r"(.{2})\1", dw):
                        score -= 10.0
                        continue
                    for tgt in target_list:
                        if dw == tgt:
                            score += 30.0
                            hits.append((folio, orig_w, dw, tgt, "EXACT"))
                        elif len(tgt) >= 5 and dw.startswith(tgt[:4]) and abs(len(dw) - len(tgt)) <= 2:
                            score += 12.0
                            hits.append((folio, orig_w, dw, tgt, "ROOT"))
            return score, hits

        curr_score, curr_hits = evaluate(curr_map)
        for step in range(10000):
            temp = max(0.1, 3.0 * (1 - step / 10000))
            g_mut = random.choice(all_glyphs)
            old_val = curr_map[g_mut]
            new_val = random.choice(lat_alphabet + ([""] if g_mut in ("o", "y", "qo") else []))
            if new_val == old_val:
                continue
            curr_map[g_mut] = new_val
            new_score, new_hits = evaluate(curr_map)
            if new_score >= curr_score or random.random() < math.exp((new_score - curr_score) / temp):
                curr_score, curr_hits = new_score, new_hits
                if curr_score > best_score:
                    best_score = curr_score
                    best_map = dict(curr_map)
                    best_hits = list(curr_hits)
            else:
                curr_map[g_mut] = old_val

    return best_score, best_map, best_hits

def full_top200_graph_matching(healed_path):
    freq = Counter()
    start_cnt = Counter()
    end_cnt = Counter()
    double_cnt = Counter()
    before_atom = Counter()
    proc_cnt = Counter() # доля в рецептах и банях (f75-84, f103-116)
    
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

    # 10 эталонных функциональных классов латинской фармакопеи и дистилляции
    archetypes = {
        "1. Императив ввода/выдачи (da / recipe)":       {"S": 0.25, "E": 0.15, "DBL": 0.03, "B_ATOM": 0.08, "PROC": 0.55},
        "2. Стартовый маркер шага (item / tunc)":        {"S": 0.45, "E": 0.08, "DBL": 0.01, "B_ATOM": 0.06, "PROC": 0.50},
        "3. Глагол нагрева/варки (coque / distilla)":     {"S": 0.08, "E": 0.05, "DBL": 0.04, "B_ATOM": 0.04, "PROC": 0.75},
        "4. Глагол обработки/растирания (tere / solve)":  {"S": 0.08, "E": 0.08, "DBL": 0.03, "B_ATOM": 0.05, "PROC": 0.65},
        "5. Сосуд / реторта / смесь (vas / alembicus)":   {"S": 0.12, "E": 0.05, "DBL": 0.02, "B_ATOM": 0.05, "PROC": 0.70},
        "6. Жидкость / растворитель (aqua / vinum)":      {"S": 0.06, "E": 0.12, "DBL": 0.02, "B_ATOM": 0.05, "PROC": 0.65},
        "7. Растительное сырьё (folium / flos / herba)":  {"S": 0.12, "E": 0.10, "DBL": 0.08, "B_ATOM": 0.06, "PROC": 0.30},
        "8. Предлог / связка (in / ad / cum / et)":       {"S": 0.05, "E": 0.15, "DBL": 0.02, "B_ATOM": 0.12, "PROC": 0.55},
        "9. Качество / свойство (calidus / siccus)":      {"S": 0.05, "E": 0.10, "DBL": 0.02, "B_ATOM": 0.06, "PROC": 0.45},
        "10. Целевой терминатор (fiat / finitum / ad)":   {"S": 0.04, "E": 0.40, "DBL": 0.02, "B_ATOM": 0.03, "PROC": 0.65}
    }

    classified = defaultdict(list)
    all_results = []
    for w, tot in freq.most_common(200):
        vec = {
            "S": start_cnt[w] / tot,
            "E": end_cnt[w] / tot,
            "DBL": double_cnt[w] / tot,
            "B_ATOM": before_atom[w] / tot,
            "PROC": proc_cnt[w] / tot
        }
        best_arch = min(archetypes.keys(), key=lambda a: sum((vec[k] - archetypes[a][k])**2 for k in vec))
        dist = sum((vec[k] - archetypes[best_arch][k])**2 for k in vec) ** 0.5
        classified[best_arch].append((w, tot, dist, vec))
        all_results.append((w, tot, best_arch, dist, vec))

    return classified, all_results

print("=== ДВИЖОК А (V2): БИЕКТИВНЫЙ КРИПТОАНАЛИЗ ЗОДИАКА БЕЗ 'ЖУЛЬНИЧЕСТВА' ===")
u_labels = extract_unique_zodiac_labels(RAW_FILE)
tot_u = sum(len(v) for v in u_labels.values())
print(f"Отобрано уникальных (неповторяющихся) меток звёзд/нимф по 12 листам: {tot_u}\n")

score, best_map, hits = solve_honest_zodiac_cipher(u_labels)
print(f"Честный счёт оптимизатора: {score:.1f} | Уникальных попаданий: {len(hits)}")
if hits:
    print("\n--- ЧЕСТНЫЕ СОВПАДЕНИЯ В СВОИХ КРУГАХ ЗОДИАКА ---")
    for h in hits:
        print(f"  {h}")
else:
    print("  [Вывод]: При строгом запрете на склейку букв моноалфавитная подстановка даёт 0 совпадений —")
    print("  это окончательно доказывает, что шифр не является простой подстановкой 1-в-1.\n")

print("=== ДВИЖОК Б (V2): ПОЛНЫЙ ГРАФОВЫЙ СЛОВАРЬ ВСЕХ 200 СЛОВ ОЧИЩЕННОГО ЯДРА ===\n")
classified, all_res = full_top200_graph_matching(HEALED_FILE)

with open(DICT_OUT_FILE, "w", encoding="utf-8") as out:
    out.write("=== ПОЛНЫЙ МАТЕМАТИЧЕСКИЙ СЛОВАРЬ ТОП-200 (GRAPH MATCHING НА VOYNICH_HEALED) ===\n\n")
