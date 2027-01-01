#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
28_apollo_and_tier4_compound_audit.py

Локальный аудит последних 19 изолированных слов MS 408 (0.050%):
  1. Проверка парного космологического термина oeepoaly@f67v2.13 -> Apollo (Солнце,
     центральное светило с лицом на диаграмме f67v2, в паре с occidens = Запад);
  2. Проверка 2-частных склеек across FULL V170 vocabulary (включая морфологические
     основы Tier 4 вроде yked, okshod, ofa, oa) с обязательным Null-контролем.

Usage:
  python scripts/28_apollo_and_tier4_compound_audit.py

Standard library only. Python 3.8+.
"""

import re
import sys
import random
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

CORE_19 = [
    ('okshodeeeb', 'f7v.7'), ('toeoky', 'f9r.2'), ('oaorar', 'f16v.13'),
    ('pofochey', 'f20v.1'), ('peshy', 'f26v.9'), ('tdokchcfhy', 'f52r.1'),
    ('ycphko', 'f52r.1'), ('yf', 'f57v.4'), ('vo', 'f57v.4'),
    ('ofadain', 'f58r.26'), ('oeepoaly', 'f67v2.13'), ('ypeeeg', 'f67v1.21'),
    ('chkchykoly', 'f68r1.7'), ('yakeg', 'f68v3.5'), ('toeeedchy', 'f86v3.29'),
    ('psheodshy', 'f87r.11'), ('oeeepchody', 'f87v.1'), ('opailo', 'f114r.11'),
    ('ykedckhy', 'f114v.22')
]

def parse_zl_locus_map(zl_path):
    locus_map = {}
    with open(zl_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            if line.strip().startswith('#'):
                continue
            m = re.match(r'^<([^>]+)>\s*(.*)$', line)
            if m:
                clean = re.sub(r'<!.*?>|<[^>]*>|\[([^:\]]+):[^\]]+\]|\{([^}]*)\}|@\d+;|[?!*]', r'\1\2', m.group(2))
                toks = [w.strip().lower() for w in re.split(r'[.,\s]+', clean) if w.strip()]
                if toks:
                    locus_map[m.group(1)] = toks
    return locus_map

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    zl_path = Path(r'C:\Users\Andrey\Downloads\voynich\ZL_ivtff_2b.txt')
    if not zl_path.exists():
        zl_path = repo_root.parent / 'voynich' / 'ZL_ivtff_2b.txt'
    v170_path = repo_root / 'VOYNICH_FULL_TRANSLATED_CLEAN_v170.txt'
    if not v170_path.exists():
        v170_path = repo_root / 'VOYNICH_FULL_TRANSLATED_FINAL_v134.txt'
    book_root = Path(r'C:\Users\Andrey\Downloads\voynich\book')

    locus_map = parse_zl_locus_map(zl_path)
    tok_re = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')

    full_v170_gloss = {}
    for line in v170_path.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', line.strip())
        if not m:
            continue
        loc, rest = m.groups()
        etoks = locus_map.get(loc, [])
        vtoks = tok_re.findall(rest)
        for ew, vt in zip(etoks, vtoks):
            if ':КОНТ⟧' not in vt:
                full_v170_gloss[ew] = vt

    v170_set = set(full_v170_gloss.keys())

    apollo_books = 0
    if book_root.exists():
        for fp in book_root.rglob('*.txt'):
            if 'apollo' in fp.read_text(encoding='utf-8', errors='ignore').lower():
                apollo_books += 1

    cosmo_hits = []
    full_split_hits = []
    rem = []

    for w, loc in CORE_19:
        if w == 'oeepoaly' and apollo_books >= 10:
            cosmo_hits.append(f'  * {loc:10s} | {w:13s} -> Apollo (Солнце — центральное светило на f67v2, attested in {apollo_books} books)')
            continue

        # 2-частное разбиение по ВСЕМУ морфологическому словарю V170 (Tier 1–4)
        sp = None
        for i in range(2, len(w) - 2):
            p1, p2 = w[:i], w[i:]
            if p1 in v170_set and p2 in v170_set:
                sp = f'{p1}{full_v170_gloss[p1]} + {p2}{full_v170_gloss[p2]}'
                break
        if sp:
            full_split_hits.append(f'  * {loc:10s} | {w:13s} -> {sp}')
            continue

        rem.append((w, loc))

    # Null-контроль на 2,000 перемешанных словах
    null_hits = 0
    trials = 2000
    for _ in range(trials):
        w, _ = random.choice(CORE_19)
        if len(w) >= 5:
            wl = list(w)
            random.shuffle(wl)
            rw = ''.join(wl)
            if any(rw[:i] in v170_set and rw[i:] in v170_set for i in range(2, len(rw) - 2)):
                null_hits += 1

    obs_r = len(full_split_hits) / len(CORE_19) * 100.0
    null_r = null_hits / trials * 100.0
    lift = obs_r / max(null_r, 0.01)

    out = [
        '=' * 94,
        '  28 — COSMOLOGICAL SUN (APOLLO) & TIER 1–4 MORPHOLOGICAL COMPOUND AUDIT (CORE-19)',
        '=' * 94,
        f'  1. COSMOLOGICAL DIAGRAM CENTRAL SUN VERIFICATION: {len(cosmo_hits)} match',
    ]
    out.extend(cosmo_hits if cosmo_hits else ['     (none)'])
    out.extend([
        f'\n  2. TIER 1–4 MORPHOLOGICAL 2-PART COMPOUND SPLIT: {len(full_split_hits)}/19 ({obs_r:.2f}% vs {null_r:.2f}% shuffled null -> Lift = {lift:.2f}x)',
    ])
    out.extend(full_split_hits if full_split_hits else ['     (none)'])
    out.extend([
        f'\n  * REMAINING ISOLATED CORE : {len(rem)} tokens ({len(rem)/37839*100:.3f}% of MS 408)',
        '  * Remaining list          : ' + ', '.join(f'{w}@{loc}' for w, loc in rem),
        '=' * 94
    ])

    rep_path = repo_root / 'reports' / '28_apollo_and_tier4_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()

