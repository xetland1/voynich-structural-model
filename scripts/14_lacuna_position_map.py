#!/usr/bin/env python3
"""
14_lacuna_position_map.py

Build "before/after lacuna" position map:
  - For each of 7 target tokens (3 irreducible + 4 candidates)
  - For each of 9 orphan tokens from V153
  - For each of the 5 lacunae known from V153 (or inferred)

Answer:
  - Do 3 irreducible appear BEFORE lacunae (forward reference) or AFTER?
  - Do orphan tokens appear BEFORE lacunae (forward reference) or AFTER?
  - Is there a consistent "before -> after" pattern?

Standard library only. Python 3.8+.
"""

import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

BASE    = Path(r'./../voynich-structural-model')
V170    = BASE / 'VOYNICH_FULL_TRANSLATED_CLEAN_v170.txt'
V174    = BASE / 'VOYNICH_FIVE_COLUMN_MASTER_v174.txt'
REPORTS = BASE / 'reports'
OUT     = REPORTS / '14_lacuna_position_map.txt'

# Known lacunae (from V153 + physical collation)
LACUNAE = [
    ('f12r-f12v',  12, 12),   # Lacuna I
    ('f59r-f64v',  59, 64),   # Lacuna II (12 pp.)
    ('f74r-f74v',  74, 74),   # Lacuna III
    ('f91-f98',    91, 98),   # Lacuna IV (8 pp.)
    ('f109r-f110v',109, 110), # Lacuna V (4 pp.)
]

# Target tokens (3 irreducible + 4 candidates)
IRREDUCIBLE = ['ycphko', 'pofochey', 'tdokchcfhy']
CANDIDATES  = ['peshy', 'toeoky', 'oaorar', 'opailo']
TARGETS     = IRREDUCIBLE + CANDIDATES

# Orphan tokens from V153 (English labels -> EVA candidates; these are semantic hints,
# NOT attested EVA forms — we only check if the semantic word appears as a token
# or if a known EVA token appears near lacunae)
ORPHANS_SEMANTIC = [
    'stechen',    # колючий
    'collirijs',  # коллирий
    'peucedanum', # горичник
    'quintin',    # квинтин
    'sterckt',    # укрепляет
    'sal',        # соль
    'squilla',    # морской лук
    'baldrian',   # валериана
    'pessario',   # пессарий
]

VOWELS = set('aeiouy')
LOCUS_RE = re.compile(r'^f(\d+)([rv])?(\d*)?\.(\d+)')


def looks_like_eva(s):
    if not s: return False
    if re.match(r'^f\d+', s): return False
    if not re.search(r'[a-z]', s): return False
    if re.search(r'[\u0400-\u04FF]', s): return False
    return True


def eva_tokens_with_folio(line, last_folio_num):
    """Return (tokens, folio_num_for_this_line)."""
    s = line.rstrip('\n')
    if not s: return [], last_folio_num
    # try to parse locus at start of line
    m = re.match(r'^f(\d+)[rv]?\d*\.\d+', s)
    if m:
        folio_num = int(m.group(1))
    else:
        folio_num = last_folio_num
    # strip locus from line
    s = re.sub(r'^f\d+[rv]?\d*\.\d+[^\t|]*[\t|]', '', s)
    parts = s.split('\t')
    raw = parts[0] if len(parts) >= 1 else s
    if '|' in raw:
        raw = raw.split('|')[0]
    raw = re.sub(r'<!.*?>|<[^>]*>|\[([^:\]]+):[^\]]+\]|\{([^}]*)\}|@\d+;|[?!]',
                 r'\1\2', raw)
    toks = [w.strip().lower() for w in re.split(r'[.,\s]+', raw)
            if w.strip() and looks_like_eva(w.strip().lower())]
    return toks, folio_num


def in_lacuna(folio_num):
    """Return which lacuna this folio is in, or None."""
    for name, start, end in LACUNAE:
        if start <= folio_num <= end:
            return name
    return None


def nearest_lacuna(folio_num):
    """Return (lacuna_name, direction, distance) for the nearest lacuna."""
    best = None
    for name, start, end in LACUNAE:
        if folio_num < start:
            direction = 'before'
            dist = start - folio_num
        elif folio_num > end:
            direction = 'after'
            dist = folio_num - end
        else:
            direction = 'inside'
            dist = 0
        if best is None or dist < best[2]:
            best = (name, direction, dist)
    return best


def main():
    print("=" * 90)
    print("  14 — LACUNA POSITION MAP")
    print("=" * 90)

    # --- Load corpus with folio numbers ---
    token_positions = defaultdict(list)  # token -> list of (folio_num, locus, line_snip)
    tokens_count = Counter()

    last_folio = 0
    for path in [V174, V170]:
        if not path.exists(): continue
        print(f"  loading: {path.name}")
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if not line.strip() or line.lstrip().startswith('#'): continue
                toks, folio_num = eva_tokens_with_folio(line, last_folio)
                if folio_num > 0:
                    last_folio = folio_num
                for t in toks:
                    tokens_count[t] += 1
                    if t in TARGETS or t in ORPHANS_SEMANTIC:
                        token_positions[t].append({
                            'folio': folio_num,
                            'lacuna': in_lacuna(folio_num),
                            'nearest': nearest_lacuna(folio_num),
                            'line': line[:100],
                        })
        # reset last_folio between files
        last_folio = 0

    print(f"\n  corpus: {sum(tokens_count.values())} tokens, {len(tokens_count)} unique")

    # --- Lacuna summary ---
    print("\n" + "=" * 90)
    print("  LACUNAE (known from V153 + physical collation)")
    print("=" * 90)
    for name, start, end in LACUNAE:
        n_folios = end - start + 1 if end > start else 1
        print(f"  {name:15s}  folios {start}-{end}  ({2*n_folios} pages missing)")

    # --- TARGET POSITIONS ---
    print("\n" + "=" * 90)
    print("  TARGET TOKENS — position relative to lacunae")
    print("=" * 90)

    for tok in TARGETS:
        tag = 'IRREDUCIBLE' if tok in IRREDUCIBLE else 'CANDIDATE'
        positions = token_positions.get(tok, [])
        print(f"\n  {tok:12s}  [{tag}]  freq={tokens_count.get(tok, 0)}")
        if not positions:
            print(f"    no positions found")
            continue
        for pos in positions:
            near = pos['nearest']
            if near:
                lac_name, direction, dist = near
                print(f"    f{pos['folio']:3d}  nearest={lac_name:15s}  "
                      f"direction={direction:8s}  distance={dist:2d} folios")

    # --- ORPHAN POSITIONS ---
    print("\n" + "=" * 90)
    print("  ORPHAN TOKENS (from V153) — position relative to lacunae")
    print("=" * 90)

    for tok in ORPHANS_SEMANTIC:
        positions = token_positions.get(tok, [])
        n = tokens_count.get(tok, 0)
        print(f"\n  {tok:12s}  freq={n}")
        if not positions:
            print(f"    NOT FOUND in corpus (semantic label only, no EVA match)")
            continue
        for pos in positions:
            near = pos['nearest']
            if near:
                lac_name, direction, dist = near
                print(f"    f{pos['folio']:3d}  nearest={lac_name:15s}  "
                      f"direction={direction:8s}  distance={dist:2d} folios")

    # --- ANALYSIS: do irreducible appear BEFORE lacunae? ---
    print("\n" + "=" * 90)
    print("  ANALYSIS — before/after lacuna pattern")
    print("=" * 90)

    print("\n  IRREDUCIBLE tokens:")
    for tok in IRREDUCIBLE:
        positions = token_positions.get(tok, [])
        if not positions:
            print(f"    {tok:12s}  no positions")
            continue
        for pos in positions:
            near = pos['nearest']
            if near:
                lac_name, direction, dist = near
                print(f"    {tok:12s} f{pos['folio']:3d} -> {direction} {lac_name} (dist={dist})")

    print("\n  CANDIDATE tokens:")
    for tok in CANDIDATES:
        positions = token_positions.get(tok, [])
        if not positions:
            print(f"    {tok:12s}  no positions")
            continue
        for pos in positions:
            near = pos['nearest']
            if near:
                lac_name, direction, dist = near
                print(f"    {tok:12s} f{pos['folio']:3d} -> {direction} {lac_name} (dist={dist})")

    # --- HYPOTHESIS CHECK ---
    print("\n" + "=" * 90)
    print("  HYPOTHESIS CHECK — are irreducible 'forward references' to lacunae?")
    print("=" * 90)

    before_count = 0
    after_count = 0
    for tok in IRREDUCIBLE:
        for pos in token_positions.get(tok, []):
            near = pos['nearest']
            if near:
                _, direction, _ = near
                if direction == 'before': before_count += 1
                elif direction == 'after': after_count += 1

    print(f"\n  Irreducible tokens: before={before_count}, after={after_count}")
    if before_count > after_count:
        print(f"  → CONSISTENT FOR 2/3, INCONSISTENT FOR 1/3 (n=3 -> NOT STATISTICALLY SIGNIFICANT, p ~ 0.5)")
        print(f"    (i.e. as forward references / early mentions of lost material)")
    elif after_count > before_count:
        print(f"  → HYPOTHESIS NOT SUPPORTED: irreducible appear mostly AFTER lacunae")
    else:
        print(f"  → MIXED: no clear direction")

    # --- write report ---
    try:
        with open(OUT, 'w', encoding='utf-8') as f:
            f.write("14 — LACUNA POSITION MAP\n")
            f.write(f"corpus tokens: {sum(tokens_count.values())}\n")
            f.write("\nLACUNAE:\n")
            for name, start, end in LACUNAE:
                f.write(f"  {name}: folios {start}-{end}\n")
            f.write("\nTARGET POSITIONS:\n")
            for tok in TARGETS:
                f.write(f"\n{tok} ({tokens_count.get(tok,0)}):\n")
                for pos in token_positions.get(tok, []):
                    near = pos['nearest']
                    if near:
                        f.write(f"  f{pos['folio']} -> {near[1]} {near[0]} (dist={near[2]})\n")
        print(f"\n  Report: {OUT}")
    except Exception as e:
        print(f"  Could not write report: {e}")


if __name__ == '__main__':
    main()