import re
import random
from collections import Counter

RAW_FILE = "ZL_ivtff_2b.txt"

def levenshtein(s1, s2):
    if abs(len(s1) - len(s2)) > 2:
        return 3
    if len(s1) < len(s2):
        return levenshtein(s2, s1)
    if not s2:
        return len(s1)
    prev = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        curr = [i + 1]
        for j, c2 in enumerate(s2):
            curr.append(min(prev[j + 1] + 1, curr[j] + 1, prev[j] + (c1 != c2)))
        prev = curr
    return prev[-1]

def measure_collapse_rate(tokens, top_n=200, max_dist=2):
    freq = Counter(tokens)
    core = [w for w, _ in freq.most_common(top_n)]
    core_set = set(core)
    
    core_by_len = {}
    for cw in core:
        core_by_len.setdefault(len(cw), []).append(cw)

    matched = 0
    cache = {}
    for w in tokens:
        if w in cache:
            matched += cache[w]
            continue
        if w in core_set:
            cache[w] = 1
            matched += 1
            continue
        found = 0
        for l in range(max(1, len(w) - max_dist), len(w) + max_dist + 1):
            for cw in core_by_len.get(l, []):
                if levenshtein(w, cw) <= max_dist:
                    found = 1
                    break
            if found:
                break
        cache[w] = found
        matched += found
    return matched / len(tokens)

def main():
    tokens = []
    with open(RAW_FILE, "r", encoding="utf-8", errors="ignore") as f:
        for raw in f:
            if not raw.strip() or raw.startswith("#"):
                continue
            m = re.match(r"^<f\d+[rv]\d*\.\d+[^>]*>\s*(.+)$", raw.strip())
            if m:
                t = re.sub(r"\{[^}]*\}|<[^>]*>|[!?*'\[\]:]", "", m.group(1))
                tokens.extend(w for w in re.split(r"[.,\s]+", t) if w and w.isalpha())

    real_rate = measure_collapse_rate(tokens)

    random.seed(42)
    all_chars = [c for w in tokens for c in w]
    random.shuffle(all_chars)
    null_tokens = []
    idx = 0
    for w in tokens:
        null_tokens.append("".join(all_chars[idx:idx+len(w)]))
        idx += len(w)
    null_rate = measure_collapse_rate(null_tokens)

    print(f"Всего токенов: {len(tokens)}")
    print(f"Реальный MS 408 (сжатие к Топ-200 при d<=2): {real_rate:.2%}")
    print(f"Нулевая модель (случайные слова той же длины): {null_rate:.2%}")
    print(f"Разница (структурный сигнал): {(real_rate - null_rate):+.2%}")

if __name__ == "__main__":
    main()
