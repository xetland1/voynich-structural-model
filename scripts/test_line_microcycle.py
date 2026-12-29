import re
from collections import Counter

RAW_FILE = "ZL_ivtff_2b.txt"

def main():
    lines = []
    with open(RAW_FILE, "r", encoding="utf-8", errors="ignore") as f:
        for raw in f:
            raw = raw.strip()
            if not raw or raw.startswith("#"):
                continue
            m = re.match(r"^<f(\d+)[rv]\d*\.\d+[^>]*>\s*(.+)$", raw)
            if not m:
                continue
            f_num = int(m.group(1))
            if (75 <= f_num <= 84) or (103 <= f_num <= 116):
                text = re.sub(r"\{[^}]*\}|<[^>]*>|[!?*'\[\]:]", "", m.group(2))
                tokens = [w for w in re.split(r"[.,\s]+", text) if w and w.isalpha()]
                if len(tokens) >= 6:
                    lines.append(tokens)

    zones = {
        "1. НАЧАЛО СТРОКИ (Левая треть)": Counter(),
        "2. СЕРЕДИНА СТРОКИ (Центр)": Counter(),
        "3. КОНЕЦ СТРОКИ (Правая треть)": Counter()
    }
    zone_totals = Counter()

    for toks in lines:
        n = len(toks)
        for i, w in enumerate(toks):
            rel = i / n
            if rel < 1/3:
                z = "1. НАЧАЛО СТРОКИ (Левая треть)"
            elif rel < 2/3:
                z = "2. СЕРЕДИНА СТРОКИ (Центр)"
            else:
                z = "3. КОНЕЦ СТРОКИ (Правая треть)"

            zone_totals[z] += 1
            if w.startswith("qo"):
                zones[z]["QO- (смесь/куб)"] += 1
            if w.endswith("edy") or w.endswith("eey"):
                zones[z]["-EDY/-EEY (процесс)"] += 1
            if w in ("daiin", "dain", "daiiin"):
                zones[z]["DAIIN (подача/слив)"] += 1
            if w.startswith("ot"):
                zones[z]["OT- (приёмник/выход)"] += 1
            if w.endswith("am"):
                zones[z]["-AM (замыкатель)"] += 1

    print(f"Проанализировано длинных строк (>= 6 слов) в Рецептах и Банях: {len(lines)}\n")
    print(f"{'Зона внутри строки':30s} | {'QO-':>7s} | {'-EDY':>7s} | {'DAIIN':>7s} | {'OT-':>7s} | {'-AM':>7s}")
    print("-" * 80)
    for z in zones:
        tot = zone_totals[z] or 1
        c = zones[z]
        print(f"{z:30s} | {c['QO- (смесь/куб)']/tot:6.1%} | {c['-EDY/-EEY (процесс)']/tot:6.1%} | "
              f"{c['DAIIN (подача/слив)']/tot:6.1%} | {c['OT- (приёмник/выход)']/tot:6.1%} | "
              f"{c['-AM (замыкатель)']/tot:6.1%}")

if __name__ == "__main__":
    main()
