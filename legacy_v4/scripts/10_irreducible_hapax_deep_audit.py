#!/usr/bin/env python3
"""
10_irreducible_hapax_deep_audit.py

Deep audit of the 7+2 irreducible tokens in the final v4 model:
  toeoky@f9r.2, oaorar@f16v.13, pofochey@f20v.1, peshy@f26v.9,
  tdokchcfhy@f52r.1, ycphko@f52r.1, opailo@f114r.11,
  yf@f57v.4, vo@f57v.4

Paths:
  corpus   : C:\\Users\\Andrey\\Downloads\\voynich-structural-model\\VOYNICH_FULL_TRANSLATED_CLEAN_v170.txt
  master   : C:\\Users\\Andrey\\Downloads\\voynich-structural-model\\VOYNICH_FIVE_COLUMN_MASTER_v174.txt
  books    : C:\\Users\\Andrey\\Downloads\\voynich\\book\\ (recursive)
  reports  : C:\\Users\\Andrey\\Downloads\\voynich-structural-model\\reports\\

For each token:
  1. Frequency in corpus
  2. ED=1 / ED=2 neighbors (in corpus)
  3. Compound decomposition (both parts >= 2 occurrences)
  4. Skeleton match in 186 historical sources (held-out)
  5. Context: prev/next, section, line position
  6. Reverse check
  7. For 2-letter tokens: sigil analysis

Standard library only. Python 3.8+.
"""

import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# --- Paths ---
BASE      = Path(r'C:\Users\Andrey\Downloads\voynich-structural-model')
V170      = BASE / 'VOYNICH_FULL_TRANSLATED_CLEAN_v170.txt'
V174      = BASE / 'VOYNICH_FIVE_COLUMN_MASTER_v174.txt'
REPORTS   = BASE / 'reports'
BOOKS     = Path(r'C:\Users\Andrey\Downloads\voynich\book')
OUT       = REPORTS / '10_irreducible_hapax_deep_audit.txt'

TARGETS = [
    ('toeoky',    'f9r.2'),
    ('oaorar',    'f16v.13'),
    ('pofochey',  'f20v.1'),
    ('peshy',     'f26v.9'),
    ('tdokchcfhy','f52r.1'),
    ('ycphko',    'f52r.1'),
    ('opailo',    'f114r.11'),
    ('yf',        'f57v.4'),
    ('vo',        'f57v.4'),
]

TARGET_SET = {t[0] for t in TARGETS}
VOWELS = set('aeiouy')
LOCUS_RE = re.compile(r'^f\d+[rv]\d*\.\d+')

def ed1(a, b):
    if abs(len(a) - len(b)) > 1: return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    if len(a) > len(b): a, b = b, a
    i = j = diff = 0
    while i < len(a) and j < len(b):
        if a[i] != b[j]:
            diff += 1
            if diff > 1: return False
            j += 1
        else:
            i += 1; j += 1
    return True

def ed2(a, b):
    if abs(len(a) - len(b)) > 2: return False
    if len(a) > len(b): a, b = b, a
    for i in range(len(b)):
        for j in range(i, len(b)):
            if b[:i] + b[j+1:] == a: return True
    return False

def skeleton(w):
    return ''.join(c for c in w.lower() if c not in VOWELS)

def looks_like_eva(s):
    if not s: return False
    if LOCUS_RE.match(s): return False
    if not re.search(r'[a-z]', s): return False
    if re.search(r'[\u0400-\u04FF]', s): return False  # Cyrillic
    return True

def eva_tokens_from_line(line):
    """Try to extract EVA tokens from a mixed line (locus, tabs, pipes, glosses)."""
    s = line.rstrip('\n')
    if not s: return []
    # prefer tab-separated: locus \t eva \t gloss...
    parts = s.split('\t')
    if len(parts) >= 2 and looks_like_eva(parts[1]):
        raw = parts[1]
    elif '|' in s:
        parts = [p.strip() for p in s.split('|')]
        raw = parts[1] if len(parts) >= 2 else parts[0]
    else:
        raw = s
    raw = re.sub(r'<!.*?>|<[^>]*>|\[([^:\]]+):[^\]]+\]|\{([^}]*)\}|@\d+;|[?!]',
                 r'\1\2', raw)
    toks = [w.strip().lower() for w in re.split(r'[.,\s]+', raw) if w.strip()]
    return [t for t in toks if looks_like_eva(t)]

def load_corpus(paths):
    tokens = Counter()
    contexts = defaultdict(list)
    for path in paths:
        if not path.exists():
            print(f"  (skip, not found): {path.name}")
            continue
        print(f"  loading: {path.name} ({path.stat().st_size//1024} KB)")
        n_lines = 0
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if not line.strip(): continue
                if line.lstrip().startswith('#'): continue
                n_lines += 1
                toks = eva_tokens_from_line(line)
                if not toks: continue
                n = len(toks)
                for i, w in enumerate(toks):
                    tokens[w] += 1
                    if w in TARGET_SET:
                        prev = toks[i-1] if i > 0 else '<START>'
                        nxt  = toks[i+1] if i < n - 1 else '<END>'
                        pos  = 'start' if i == 0 else ('end' if i == n-1 else 'mid')
                        # section guess by folio prefix in locus
                        loc_m = re.match(r'^(f\d+)', line)
                        sec = 'unknown'
                        if loc_m:
                            fn = int(re.match(r'f(\d+)', loc_m.group(1)).group(1))
                            sec = ('herbal' if fn <= 66 else 'cosmo' if fn <= 73 else
                                   'baln' if fn <= 84 else 'rosettes' if fn <= 86 else
                                   'pharma' if fn <= 102 else 'recipes')
                        contexts[w].append((prev, nxt, sec, pos, line.split('\t',1)[0][:24]))
        print(f"    -> lines: {n_lines}")
    return tokens, contexts

def load_book_skeletons(books_dir):
    """Skeleton -> set of source filenames."""
    sk_to_sources = defaultdict(set)
    n_files = 0
    if not books_dir.exists():
        print(f"  (books dir not found): {books_dir}")
        return sk_to_sources, 0
    for p in books_dir.rglob('*.txt'):
        n_files += 1
        try:
            text = p.read_text(encoding='utf-8', errors='ignore').lower()
        except Exception:
            continue
        # simple word extraction
        for w in re.findall(r"[a-zæœüöäéèêáàâóòôíìîúùûç]+", text):
            if len(w) < 3: continue
            sk = skeleton(w)
            if len(sk) >= 3:
                sk_to_sources[sk].add(p.name)
    print(f"  books scanned: {n_files} files, {len(sk_to_sources)} unique skeletons")
    return sk_to_sources, n_files

def main():
    print("=" * 90)
    print("  10 — DEEP AUDIT OF 7+2 IRREDUCIBLE TOKENS (v4 model)")
    print("=" * 90)
    print(f"  V170: {V170}")
    print(f"  V174: {V174}")
    print(f"  BOOKS: {BOOKS}")
    print(f"  OUT:   {OUT}")

    print("\n  Loading corpus...")
    tokens, contexts = load_corpus([V170, V174])
    print(f"  total unique tokens: {len(tokens)}")
    print(f"  total token occurrences: {sum(tokens.values())}")

    print("\n  Loading historical skeletons...")
    sk_to_sources, n_files = load_book_skeletons(BOOKS)

    # null baseline: for a skeleton of length L, how often does a random
    # 4+ consonant skeleton appear in sources?
    # sample 200 random corpus skeletons of length>=4
    import random
    random.seed(42)
    cand = [skeleton(w) for w in tokens if len(skeleton(w)) >= 4]
    sample = random.sample(cand, min(200, len(cand)))
    hits = sum(1 for sk in sample if sk in sk_to_sources)
    null_rate = hits / max(len(sample), 1)
    print(f"  null skeleton hit rate (4+ consonants): {100*null_rate:.2f}%")

    # audit each target
    for tok, locus in TARGETS:
        print("\n" + "=" * 90)
        print(f"  TARGET: {tok} @ {locus}")
        print("=" * 90)

        freq = tokens.get(tok, 0)
        print(f"\n  1. FREQUENCY: {freq}")
        if freq == 0:
            print("     !!! NOT FOUND — possible transcription/spacing mismatch")
            # try substring search
            subs = [(w, c) for w, c in tokens.items() if tok in w and c >= 1]
            subs.sort(key=lambda x: -x[1])
            if subs:
                print("     Substring matches in corpus:")
                for w, c in subs[:10]:
                    print(f"       {w:24s} freq={c}")

        # ED=1
        ed1_n = [(w, c) for w, c in tokens.items()
                 if w != tok and c >= 2 and ed1(tok, w)]
        ed1_n.sort(key=lambda x: -x[1])
        print(f"\n  2. ED=1 NEIGHBORS (freq>=2): {len(ed1_n)}")
        for w, c in ed1_n[:10]:
            print(f"       {w:20s} freq={c}")

        # ED=2
        ed2_n = [(w, c) for w, c in tokens.items()
                 if w != tok and c >= 5 and ed2(tok, w)]
        ed2_n.sort(key=lambda x: -x[1])
        print(f"\n  3. ED=2 NEIGHBORS (freq>=5): {len(ed2_n)}")
        for w, c in ed2_n[:10]:
            print(f"       {w:20s} freq={c}")

        # Compound split
        print(f"\n  4. COMPOUND SPLIT (both parts freq>=2):")
        n_splits = 0
        for i in range(2, len(tok) - 1):
            a, b = tok[:i], tok[i:]
            if tokens.get(a, 0) >= 2 and tokens.get(b, 0) >= 2:
                print(f"       {a} ({tokens[a]}) + {b} ({tokens[b]})")
                n_splits += 1
        if n_splits == 0:
            print("       (no plausible splits)")

        # Skeleton
        sk = skeleton(tok)
        print(f"\n  5. SKELETON: {sk} (len={len(sk)})")
        if sk in sk_to_sources:
            src = sorted(sk_to_sources[sk])
            print(f"       FOUND in books: {len(src)} sources, e.g. {src[:8]}")
        else:
            print("       not found in books")
        # same-skeleton words in corpus
        sk_words = [(w, c) for w, c in tokens.items()
                    if skeleton(w) == sk and w != tok]
        if sk_words:
            sk_words.sort(key=lambda x: -x[1])
            print(f"       same-skeleton corpus words: {sk_words[:5]}")

        # Context
        print(f"\n  6. CONTEXT (all occurrences):")
        for prev, nxt, sec, pos, loc in contexts.get(tok, []):
            print(f"       {loc:24s} sec={sec:10s} pos={pos:5s} "
                  f"prev={prev:12s} next={nxt:12s}")

        # Reverse
        rev = tok[::-1]
        if tokens.get(rev, 0) >= 2:
            print(f"\n  7. REVERSE FOUND: {rev} (freq={tokens[rev]})")

        # Sigil analysis for 2-letter tokens
        if len(tok) <= 2:
            print(f"\n  8. SIGIL ANALYSIS")
            two = [(w, c) for w, c in tokens.items()
                   if len(w) == 2 and c >= 2]
            two.sort(key=lambda x: -x[1])
            print(f"       all 2-letter tokens (freq>=2): {two[:20]}")
            print(f"       char 1: {tok[0]}, char 2: {tok[1]}")

    print("\n" + "=" * 90)
    print("  DONE — candidates only, NOT proof")
    print("=" * 90)

    # write report
    try:
        with open(OUT, 'w', encoding='utf-8') as f:
            f.write("10 — DEEP AUDIT OF 7+2 IRREDUCIBLE TOKENS\n")
            f.write(f"corpus tokens: {sum(tokens.values())}\n")
            f.write(f"null skeleton hit rate: {100*null_rate:.2f}%\n")
            for tok, locus in TARGETS:
                f.write(f"\n{tok}@{locus}: freq={tokens.get(tok,0)}\n")
        print(f"\n  Report: {OUT}")
    except Exception as e:
        print(f"\n  Could not write report: {e}")

if __name__ == '__main__':
    main()