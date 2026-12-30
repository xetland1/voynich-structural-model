import re
from collections import defaultdict

ATOMS_FILE = "voynich_atoms_classified.txt"
RAW_FILE = "ZL_ivtff_2b.txt"
OUT_FILE = "voynich_true_roots.txt"

PREFIXES = ["qok", "qot", "qop", "qof", "qol", "qo", "ot", "ok", "op", "ol", "or", "al", "ar", "y", "d", "s", "l", "p", "k", "t", "f"]
SUFFIXES = ["aiin", "oiin", "eedy", "eey", "edy", "ody", "ady", "ain", "air", "am", "ar", "al", "or", "ol", "dy", "ey", "y", "s", "g", "d"]

KNOWN_ROOTS = {
    "chol", "chal", "cheol", "chor", "cheor", "char", "chear", "cho", "cheo",
    "shol", "sheol", "shor", "sheor", "sho", "sheo", "dor", "dar", "dol", "dal",
    "dain", "daiin", "sain", "saiin", "sar", "sal", "sol", "sor", "chy", "chey",
    "shy", "shey", "cthy", "ckhy", "cphy", "cfhy", "keey", "ky", "kedy", "keedy",
    "chedy", "chody", "shedy", "shody", "kar", "kal", "kol", "kor", "chees", "chos",
    "loeees", "teod", "teeod", "teed", "pch", "cph", "cth", "ckh", "cfh"
}

def decompose_atom(word):
    w = word.lower()
    pref_found = ""
    suff_found = ""

    for p in PREFIXES:
        if w.startswith(p) and len(w) - len(p) >= 3:
            pref_found = p
            w = w[len(p):]
            break

    for s in SUFFIXES:
        if w.endswith(s) and len(w) - len(s) >= 3:
            suff_found = s
            w = w[:-len(s)]
            break

    if w in KNOWN_ROOTS:
        return "TRANSPARENT", f"{pref_found + '-' if pref_found else ''}[{w}]{'-' + suff_found if suff_found else ''}", w

    for i in range(2, len(w) - 1):
        p1, p2 = w[:i], w[i:]
        if p1 in KNOWN_ROOTS and p2 in KNOWN_ROOTS:
            return "COMPOUND", f"{pref_found + '-' if pref_found else ''}[{p1}+{p2}]{'-' + suff_found if suff_found else ''}", f"{p1}+{p2}"

    return "TRUE_ROOT", f"{pref_found + '-' if pref_found else ''}[{w}]{'-' + suff_found if suff_found else ''}", w

atoms_data = []
with open(ATOMS_FILE, "r", encoding="utf-8") as f:
    for line in f:
        m = re.match(r"^\s*([a-z]+)\s*\|\s*(f\d+[rv]\d*\s*\.\s*\d+)\s*\|\s*(.+)$", line)
        if m:
            loc_clean = re.sub(r"\s+", "", m.group(2))
            atoms_data.append((m.group(1), loc_clean, m.group(3).strip()))

cats = defaultdict(list)
root_families = defaultdict(list)

for atom, loc, ctx in atoms_data:
    kind, formula, stem = decompose_atom(atom)
    cats[kind].append((atom, loc, formula, stem))
    if kind == "TRUE_ROOT":
        root_families[stem].append((atom, loc, formula))

tot = len(atoms_data) or 1
print("=== 1. МОРФОЛОГИЧЕСКАЯ РАЗБОРКА ВСЕХ РЕДКИХ ЯКОРЕЙ ===")
print(f"Всего проанализировано якорей: {tot}")
print(f"  1) Прозрачные формы известных корней (префикс+корень+суффикс): {len(cats['TRANSPARENT'])} ({len(cats['TRANSPARENT'])/tot:.1%})")
print(f"  2) Склеенные пары известных корней (W1+W2 внутри якоря):         {len(cats['COMPOUND'])} ({len(cats['COMPOUND'])/tot:.1%})")
print(f"  3) НАСТОЯЩИЕ НЕРАЗЛОЖИМЫЕ КОРНИ (TRUE_ROOTS):                   {len(cats['TRUE_ROOT'])} ({len(cats['TRUE_ROOT'])/tot:.1%})\n")

print("--- ПРИМЕРЫ РАСКЛЕЕННЫХ КОМПОЗИТОВ (БЫЛИ 'НЕИЗВЕСТНЫМИ') ---")
for atom, loc, form, _ in cats["COMPOUND"][:15]:
    print(f"  {atom:16s} ({loc:8s}) -> {form}")
print()

print("--- ТОП-20 СЕМЕЙСТВ НАСТОЯЩИХ НЕРАЗЛОЖИМЫХ КОРНЕЙ (ВСТРЕЧАЮТСЯ НЕСКОЛЬКО РАЗ) ---")
multi_roots = [(st, items) for st, items in root_families.items() if len(items) >= 2 and len(st) >= 3]
for st, items in sorted(multi_roots, key=lambda x: len(x[1]), reverse=True)[:20]:
    ex_str = ", ".join(f"{a}@{l}" for a, l, _ in items[:4])
    print(f"  Корень [{st:8s}] ({len(items):2d} форм) -> {ex_str}")
print()

with open(OUT_FILE, "w", encoding="utf-8") as out:
    out.write("=== РЕЕСТР НАСТОЯЩИХ НЕРАЗЛОЖИМЫХ КОРНЕЙ МАНУСКРИПТА (TRUE ROOTS) ===\n\n")
    for st, items in sorted(root_families.items(), key=lambda x: len(x[1]), reverse=True):
        out.write(f"Корень [{st}] ({len(items)}x): " + ", ".join(f"{a} ({l}: {f})" for a, l, f in items) + "\n")

print("=== 2. АНАЛИЗ ПОСЛЕДНЕГО ЛИСТА f116v И ШИФРОВОГО ЛИСТА f57v (ИЗ ZL) ===")
with open(RAW_FILE, "r", encoding="utf-8", errors="ignore") as f:
    for raw in f:
        raw = raw.strip()
        if raw.startswith("<f116v.") or (raw.startswith("<f57v.") and any(x in raw for x in (".2>", ".4>", ".5>"))):
            print(f"  {raw}")

print(f"\nПолный список чистых неразложимых корней сохранён в: {OUT_FILE}")
