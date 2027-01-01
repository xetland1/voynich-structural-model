#!/usr/bin/env python3
"""
13_ed1_books_null_baseline.py

Null baseline for ED=1-to-books: take random hapax (freq=1) tokens
of length 5-8 from the corpus, count how many have ED=1 neighbors in
the 186-book dictionary. Compare to oaorar / opailo / peshy / toeoky.

Standard library only.
"""
import re, sys, random
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

BASE    = Path(r'C:\Users\Andrey\Downloads\voynich-structural-model')
V174    = BASE / 'VOYNICH_FIVE_COLUMN_MASTER_v174.txt'
BOOKS   = Path(r'C:\Users\Andrey\Downloads\voynich\book')
REPORTS = BASE / 'reports'
OUT     = REPORTS / '13_ed1_books_null_baseline.txt'
LOCUS_RE = re.compile(r'^f\d+[rv]\d*\.\d+')

def looks_like_eva(s):
    if not s or LOCUS_RE.match(s): return False
    if not re.search(r'[a-z]', s): return False
    if re.search(r'[\u0400-\u04FF]', s): return False
    return True

def eva_tokens_from_line(line):
    s = line.rstrip('\n')
    if not s: return []
    parts = s.split('\t')
    raw = parts[1] if len(parts) >= 2 and looks_like_eva(parts[1]) else (
        s.split('|')[1].strip() if '|' in s and len(s.split('|')) >= 2 else s)
    raw = re.sub(r'<!.*?>|<[^>]*>|\[([^:\]]+):[^\]]+\]|\{([^}]*)\}|@\d+;|[?!]',
                 r'\1\2', raw)
    return [w.strip().lower() for w in re.split(r'[.,\s]+', raw)
            if w.strip() and looks_like_eva(w.strip().lower())]

def ed1(a, b):
    if abs(len(a) - len(b)) > 1: return False
    if len(a) == len(b): return sum(x != y for x, y in zip(a, b)) == 1
    if len(a) > len(b): a, b = b, a
    i = j = diff = 0
    while i < len(a) and j < len(b):
        if a[i] != b[j]:
            diff += 1
            if diff > 1: return False
            j += 1
        else: i += 1; j += 1
    return True

def main():
    tokens = Counter()
    with open(V174, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            for w in eva_tokens_from_line(line):
                tokens[w] += 1

    book_words = set()
    if BOOKS.exists():
        for p in BOOKS.rglob('*.txt'):
            try:
                text = p.read_text(encoding='utf-8', errors='ignore').lower()
            except Exception:
                continue
            for w in re.findall(r"[a-zæœüöäéèêáàâóòôíìîúùûç]+", text):
                if len(w) >= 3:
                    book_words.add(w)
    print(f"corpus tokens: {len(tokens)}, unique: {len(tokens)}")
    print(f"book_words: {len(book_words)}")

    # hapax length 5-8
    hapax = [w for w, c in tokens.items() if c == 1 and 5 <= len(w) <= 8]
    print(f"hapax len 5-8: {len(hapax)}")
    random.seed(42)
    sample = random.sample(hapax, min(200, len(hapax)))
    print(f"sample: {len(sample)}")

    # pre-index book words by length
    by_len = {}
    for w in book_words:
        by_len.setdefault(len(w), []).append(w)

    counts = []
    for w in sample:
        n = 0
        for L in (len(w) - 1, len(w), len(w) + 1):
            for bw in by_len.get(L, []):
                if ed1(w, bw):
                    n += 1
        counts.append(n)

    counts.sort()
    n = len(counts)
    print(f"\nED=1 to books (null sample):")
    print(f"  mean   = {sum(counts) / n:.2f}")
    print(f"  median = {counts[n // 2]}")
    print(f"  p90    = {counts[int(n * 0.9)]}")
    print(f"  p99    = {counts[int(n * 0.99)]}")
    print(f"  max    = {counts[-1]}")

    # targets
    print(f"\nTargets:")
    for w in ['oaorar', 'opailo', 'toeoky', 'peshy', 'ycphko', 'pofochey', 'tdokchcfhy']:
        n = 0
        for L in (len(w) - 1, len(w), len(w) + 1):
            for bw in by_len.get(L, []):
                if ed1(w, bw):
                    n += 1
        pct = sum(1 for c in counts if c >= n) / n * 100 if n else 0
        print(f"  {w:12s}: {n} hits, p={pct:.1f}%")

    print("\nInterpretation:")
    print("  If target hits > p95 -> signal.")
    print("  If within median -> not a signal.")

if __name__ == '__main__':
    main()