#!/usr/bin/env python3
"""
12_last_resort_audit.py

Six checks NOT covered by scripts 10/11:

  A. ZL transcription flags (fixed regex) — ? / {} / [] around target tokens
  B. Direct ED=1 to words in 186 books (not skeleton — full word)
  C. Char 3-gram overlap with 186 books
  D. Latin/German endings after prefix stripping
  E. Adjacent-token concatenation (tdokchcfhy + ycphko = one word?)
  F. Substring search — target inside longer corpus words

Standard library only. Python 3.8+.
"""

import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

BASE    = Path(r'C:\Users\Andrey\Downloads\voynich-structural-model')
V170    = BASE / 'VOYNICH_FULL_TRANSLATED_CLEAN_v170.txt'
V174    = BASE / 'VOYNICH_FIVE_COLUMN_MASTER_v174.txt'
ZL      = Path(r'C:\Users\Andrey\Downloads\voynich\ZL_ivtff_2b.txt')
BOOKS   = Path(r'C:\Users\Andrey\Downloads\voynich\book')
REPORTS = BASE / 'reports'
OUT     = REPORTS / '12_last_resort_audit.txt'

# Focus on the 2-3 truly irreducible after script 11
TARGETS = [
    ('ycphko',    'f52r.1'),
    ('pofochey',  'f20v.1'),
    ('tdokchcfhy','f52r.1'),
]
# Plus the "probable variants" for confirmation
EXTRA = [
    ('peshy',     'f26v.9'),
    ('toeoky',    'f9r.2'),
    ('oaorar',    'f16v.13'),
    ('opailo',    'f114r.11'),
]

VOWELS = set('aeiouy')
LOCUS_RE = re.compile(r'^f\d+[rv]\d*\.\d+')


def looks_like_eva(s):
    if not s: return False
    if LOCUS_RE.match(s): return False
    if not re.search(r'[a-z]', s): return False
    if re.search(r'[\u0400-\u04FF]', s): return False
    return True


def eva_tokens_from_line(line):
    s = line.rstrip('\n')
    if not s: return []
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


def char_ngrams(w, n=3):
    return {w[i:i+n] for i in range(max(0, len(w) - n + 1))}


def main():
    print("=" * 90)
    print("  12 — LAST RESORT AUDIT (6 checks)")
    print("=" * 90)

    # ---------- Load corpus ----------
    tokens = Counter()
    adjacent_pairs = Counter()
    for path in [V170, V174]:
        if not path.exists(): continue
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if not line.strip() or line.lstrip().startswith('#'): continue
                toks = eva_tokens_from_line(line)
                for w in toks:
                    tokens[w] += 1
                for i in range(len(toks) - 1):
                    adjacent_pairs[(toks[i], toks[i+1])] += 1

    print(f"  corpus: {sum(tokens.values())} tokens, {len(tokens)} unique")

    # ---------- Load books: words, skeletons, ngrams ----------
    print("\n  Loading 186 books (words + skeletons + 3-grams)...")
    book_words = set()          # full words
    book_skeletons = set()      # skeletons (for completeness)
    book_ngrams = defaultdict(int)   # char 3-gram -> count of books containing it
    book_files = []
    if BOOKS.exists():
        for p in BOOKS.rglob('*.txt'):
            book_files.append(p.name)
            try:
                text = p.read_text(encoding='utf-8', errors='ignore').lower()
            except Exception:
                continue
            words_in_file = set()
            for w in re.findall(r"[a-zæœüöäéèêáàâóòôíìîúùûç]+", text):
                if len(w) < 3: continue
                book_words.add(w)
                words_in_file.add(w)
                sk = ''.join(c for c in w if c not in VOWELS)
                if len(sk) >= 3:
                    book_skeletons.add(sk)
            ngrams_in_file = set()
            for w in words_in_file:
                for ng in char_ngrams(w, 3):
                    ngrams_in_file.add(ng)
            for ng in ngrams_in_file:
                book_ngrams[ng] += 1

    print(f"  books: {len(book_files)} files")
    print(f"  book_words: {len(book_words)} unique")
    print(f"  book_ngrams: {len(book_ngrams)} unique 3-grams")

    # ---------- A. ZL transcription flags ----------
    print("\n" + "=" * 90)
    print("  A. ZL TRANSCRIPTION FLAGS (fixed regex)")
    print("=" * 90)

    if not ZL.exists():
        print(f"  ZL not found: {ZL}")
    else:
        # fixed regex: locus can be like f52r.1,@P0 or f52r.1,+P0 or f52r1.1
        target_folio_ln = []
        for tok, locus in TARGETS + EXTRA:
            m = re.match(r'^(f\d+[rv]\d*)\.(\d+)$', locus)
            if m:
                target_folio_ln.append((m.group(1), m.group(2), tok))
            else:
                print(f"  WARN: locus '{locus}' not parseable")

        print(f"  target folio.line pairs: {len(target_folio_ln)}")

        found = defaultdict(list)
        with open(ZL, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                # broad match: <f52r.1,...> or <f52r.1> or <f52r1.1>
                m = re.match(r'^<(f\d+[rv]\d*)\.(\d+)[^>]*>\s*(.*)$', line)
                if not m: continue
                folio, ln, rest = m.groups()
                for tf, tl, tok in target_folio_ln:
                    if folio == tf and ln == tl:
                        found[(tf, tl, tok)].append(line.rstrip())

        for (tf, tl, tok), lines in sorted(found.items()):
            print(f"\n  <{tf}.{tl}>  target={tok}")
            for l in lines:
                print(f"    {l[:220]}")
                # check for ? / {} / []
                if '?' in l:
                    print(f"      ⚠ '?' FOUND — transcription uncertainty")
                if '{' in l:
                    print(f"      ⚠ '{{}}' FOUND — uncertain reading")
                if '[' in l and ']' in l:
                    # [] in ZL often means alternative reading
                    print(f"      ⚠ '[]' FOUND — alternative reading")

        if not found:
            print("\n  (still no matches — check ZL file format vs locus spelling)")

    # ---------- B. Direct ED=1 to book words ----------
    print("\n" + "=" * 90)
    print("  B. DIRECT ED=1 TO BOOK WORDS (full word, not skeleton)")
    print("=" * 90)

    # pre-filter book words by length
    book_by_len = defaultdict(list)
    for w in book_words:
        book_by_len[len(w)].append(w)

    for tok, locus in TARGETS + EXTRA:
        print(f"\n  TARGET: {tok} (freq={tokens.get(tok, 0)})")
        hits = []
        for L in (len(tok) - 1, len(tok), len(tok) + 1):
            for w in book_by_len.get(L, []):
                if ed1(tok, w):
                    hits.append(w)
        if hits:
            print(f"    ED=1 hits in books: {len(hits)}")
            for h in hits[:15]:
                print(f"      {h}")
        else:
            print(f"    no ED=1 hits in books")

    # ---------- C. Char 3-gram overlap ----------
    print("\n" + "=" * 90)
    print("  C. CHAR 3-GRAM OVERLAP WITH BOOKS")
    print("=" * 90)

    for tok, locus in TARGETS + EXTRA:
        ngs = char_ngrams(tok, 3)
        if not ngs:
            print(f"\n  TARGET: {tok} — too short for 3-grams")
            continue
        hits = [(ng, book_ngrams.get(ng, 0)) for ng in ngs]
        hits.sort(key=lambda x: -x[1])
        n_with_hit = sum(1 for _, c in hits if c > 0)
        print(f"\n  TARGET: {tok} — {n_with_hit}/{len(ngs)} 3-grams found in books")
        for ng, c in hits:
            print(f"      {ng}: {c} books")

    # ---------- D. Latin/German endings after stripping prefixes ----------
    print("\n" + "=" * 90)
    print("  D. LATIN/GERMAN ENDINGS AFTER PREFIX STRIPPING")
    print("=" * 90)

    LATIN_ENDINGS = ('us', 'um', 'is', 'ae', 'or', 'ar', 'am', 'em',
                     'im', 'it', 'et', 'at', 'unt', 'ent', 'ant', 'tur',
                     'tis', 'ris', 'ia', 'io', 'ium', 'ius')
    GERMAN_ENDINGS = ('en', 'er', 'es', 'el', 'et', 'lich', 'keit',
                      'ung', 'heit', 'schaft', 'chen', 'lein', 'ig', 'isch')

    for tok, locus in TARGETS + EXTRA:
        print(f"\n  TARGET: {tok}")
        # try all prefixes (longest first)
        possible_prefixes = ['y', 'o', 'p', 't', 'td', 'yp', 'qo', 'ot', 'ok',
                             'yq', 'op', 'sp', 'kp', 'ych', 'op', 'td']
        for pref in sorted(possible_prefixes, key=len, reverse=True):
            if tok.startswith(pref):
                rest = tok[len(pref):]
                if not rest: continue
                lat_hits = [e for e in LATIN_ENDINGS if rest.endswith(e)]
                ger_hits = [e for e in GERMAN_ENDINGS if rest.endswith(e)]
                if lat_hits or ger_hits:
                    print(f"    prefix '{pref}' → rest '{rest}':"
                          f" latin={lat_hits} german={ger_hits}")

    # ---------- E. Adjacent-token concatenation ----------
    print("\n" + "=" * 90)
    print("  E. ADJACENT-TOKEN CONCATENATION")
    print("=" * 90)

    for tok, locus in TARGETS:
        # find all adjacent pairs where tok is either left or right
        print(f"\n  TARGET: {tok}")
        neighbors = [(a, b) for (a, b) in adjacent_pairs if a == tok or b == tok]
        if not neighbors:
            print(f"    no adjacent pairs found in corpus")
            continue
        print(f"    adjacent pairs: {len(neighbors)}")
        for a, b in neighbors:
            print(f"      {a} + {b}  (pair freq={adjacent_pairs[(a, b)]})")
            # concatenated form
            concat = a + b
            print(f"        concat: {concat}  (freq={tokens.get(concat, 0)})")
            # if concat is a real word in corpus
            if tokens.get(concat, 0) > 0:
                print(f"        ⚠ concat IS a corpus word — possible split error")

    # ---------- F. Substring search ----------
    print("\n" + "=" * 90)
    print("  F. SUBSTRING SEARCH (target inside longer corpus words)")
    print("=" * 90)

    for tok, locus in TARGETS + EXTRA:
        print(f"\n  TARGET: {tok}")
        subs = [(w, c) for w, c in tokens.items()
                if tok in w and w != tok and c >= 1]
        subs.sort(key=lambda x: -x[1])
        if subs:
            print(f"    substring matches in corpus: {len(subs)}")
            for w, c in subs[:15]:
                print(f"      {w} (freq={c})")
        else:
            print(f"    no substring matches")

    print("\n" + "=" * 90)
    print("  DONE")
    print("=" * 90)

    try:
        with open(OUT, 'w', encoding='utf-8') as f:
            f.write("12 — LAST RESORT AUDIT\n")
            f.write(f"corpus tokens: {sum(tokens.values())}\n")
            f.write(f"books: {len(book_files)} files\n")
        print(f"\n  Report: {OUT}")
    except Exception as e:
        print(f"\n  Could not write report: {e}")


if __name__ == '__main__':
    main()