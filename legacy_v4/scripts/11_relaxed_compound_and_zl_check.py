#!/usr/bin/env python3
"""
11_relaxed_compound_and_zl_check.py

Three checks NOT covered by script 10:

  A. RELAXED COMPOUND SPLIT (any part frequency):
     For each irreducible token, enumerate ALL partitions
     (2-part, 3-part, 4-part) where EVERY part has frequency >= 1
     and AT LEAST ONE part has frequency >= 5.
     Report candidates sorted by min-part-frequency.

  B. 2-LETTER COMPOUND CHECK (yf, vo):
     Check if yf = y + f, vo = v + o (both parts freq >= 2).

  C. ZL TRANSCRIPTION CHECK:
     Open ZL_ivtff_2b.txt and print raw lines for f9r.2, f16v.13,
     f20v.1, f26v.9, f52r.1, f114r.11, f57v.4 — with ? / { } / [ ]
     markers intact, so we can see if any token has an uncertainty flag.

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
REPORTS = BASE / 'reports'
OUT     = REPORTS / '11_relaxed_compound_and_zl_check.txt'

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


def load_tokens(paths):
    tokens = Counter()
    for path in paths:
        if not path.exists(): continue
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if not line.strip() or line.lstrip().startswith('#'): continue
                toks = eva_tokens_from_line(line)
                for w in toks:
                    tokens[w] += 1
    return tokens


def all_partitions(word, min_len=1, max_parts=4):
    """All ways to split word into 1..max_parts segments of length >= min_len."""
    n = len(word)
    out = []
    def rec(start, parts):
        if start == n:
            if 1 <= len(parts) <= max_parts:
                out.append(tuple(parts))
            return
        if len(parts) >= max_parts:
            return
        for end in range(start + min_len, n + 1):
            parts.append(word[start:end])
            rec(end, parts)
            parts.pop()
    rec(0, [])
    return out


def main():
    print("=" * 90)
    print("  11 — RELAXED COMPOUND + 2-LETTER + ZL CHECK")
    print("=" * 90)

    tokens = load_tokens([V170, V174])
    print(f"  corpus: {sum(tokens.values())} tokens, {len(tokens)} unique")

    # =====================================================================
    print("\n" + "=" * 90)
    print("  A. RELAXED COMPOUND SPLIT (any part freq >= 1, at least one >= 5)")
    print("=" * 90)

    for tok, locus in TARGETS:
        print(f"\n  TARGET: {tok} @ {locus}  (freq={tokens.get(tok, 0)})")

        # 2-letter compound check (for yf/vo)
        if len(tok) == 2:
            a, b = tok[0], tok[1]
            fa, fb = tokens.get(a, 0), tokens.get(b, 0)
            print(f"    2-letter split: {a}({fa}) + {b}({fb})")
            if fa >= 2 and fb >= 2:
                print(f"    → COMPOUND CANDIDATE (both parts freq>=2)")
            else:
                print(f"    → not compound (part freq < 2)")

        # enumerate all partitions
        partitions = all_partitions(tok, min_len=1, max_parts=4)
        candidates = []
        for parts in partitions:
            if len(parts) < 2: continue
            freqs = [tokens.get(p, 0) for p in parts]
            if all(f >= 1 for f in freqs) and any(f >= 5 for f in freqs):
                candidates.append((parts, freqs))

        if candidates:
            candidates.sort(key=lambda x: -min(x[1]))
            print(f"    {len(candidates)} relaxed candidates (top 15 by min-freq):")
            for parts, freqs in candidates[:15]:
                s = ' + '.join(f"{p}({f})" for p, f in zip(parts, freqs))
                print(f"      {s}")
        else:
            print(f"    no relaxed candidates (no partition where all parts freq>=1 and one>=5)")

    # =====================================================================
    print("\n" + "=" * 90)
    print("  B. 2-LETTER COMPOUND CHECK (yf, vo) — CONTEXT")
    print("=" * 90)

    # check where y and f appear (to see if y+f makes sense as compound)
    for part in ['y', 'f', 'v', 'o']:
        print(f"\n  part '{part}': freq={tokens.get(part, 0)}")
        # show context: 5 random examples
        examples = []
        for path in [V174]:
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    toks = eva_tokens_from_line(line)
                    for i, w in enumerate(toks):
                        if w == part:
                            prev = toks[i-1] if i > 0 else '<START>'
                            nxt = toks[i+1] if i < len(toks)-1 else '<END>'
                            examples.append((prev, part, nxt, line[:24]))
                            if len(examples) >= 5: break
                    if len(examples) >= 5: break
        for ex in examples[:5]:
            print(f"    {ex[3]:24s} ... {ex[0]} [{ex[1]}] {ex[2]}")

    # =====================================================================
    print("\n" + "=" * 90)
    print("  C. ZL TRANSCRIPTION CHECK (raw lines with ? / { } / [ ] markers)")
    print("=" * 90)

    if not ZL.exists():
        print(f"  ZL not found: {ZL}")
    else:
        # collect raw lines for target loci
        target_loci_prefixes = set()
        for tok, locus in TARGETS:
            # locus like f9r.2 — split into f9r + .2
            m = re.match(r'^(f\d+[rv])(\.\d+)$', locus)
            if m:
                target_loci_prefixes.add((m.group(1), m.group(2)))

        found_lines = defaultdict(list)
        with open(ZL, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                m = re.match(r'^<(f\d+[rv])\.(\d+)[^>]*>\s*(.*)$', line)
                if not m: continue
                folio, ln, rest = m.groups()
                for tf, tl in target_loci_prefixes:
                    if folio == tf and ln == tl:
                        found_lines[(folio, ln)].append(line.rstrip())

        for (folio, ln), lines in sorted(found_lines.items()):
            print(f"\n  <{folio}.{ln}>")
            for l in lines:
                print(f"    {l[:200]}")

        if not found_lines:
            print("  (no matching loci found in ZL — check spelling of locus)")

    # =====================================================================
    print("\n" + "=" * 90)
    print("  D. SUMMARY — what each check found")
    print("=" * 90)

    print("""
  Interpretation guide:

  - A. RELAXED COMPOUND: if a partition has both parts with freq>=5 (or one>=10),
    that's a STRONG compound candidate (like pofochey = pof + ochey where ochey
    is frequent). If only hapax+hapax, that's just random.

  - B. 2-LETTER: if yf = y(301) + f(10), that's compound candidate
    ("procedural + folium"). If vo = v(9) + o(188), same. Then yf/vo are NOT
    diagram sigils but 2-letter compounds.

  - C. ZL RAW: if any target has ? or {} around it, that's a transcription
    uncertainty — the token is NOT a real hapax, just a damaged reading.
""")

    try:
        with open(OUT, 'w', encoding='utf-8') as f:
            f.write("11 — RELAXED COMPOUND + 2-LETTER + ZL CHECK\n")
            f.write(f"corpus tokens: {sum(tokens.values())}\n")
        print(f"  Report: {OUT}")
    except Exception as e:
        print(f"  Could not write report: {e}")


if __name__ == '__main__':
    main()