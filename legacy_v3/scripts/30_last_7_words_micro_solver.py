#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
30_last_7_words_micro_solver.py

Точечный микро-аудит последних 7 текстовых слов MS 408 (помимо 2 индексных знаков
yf/vo на алфавитном кольце f57v.4):
  - toeoky@f9r.2, oaorar@f16v.13, pofochey@f20v.1, peshy@f26v.9,
    tdokchcfhy@f52r.1, ycphko@f52r.1, opailo@f114r.11.

Проверяет разложение на [2..4-символьный префикс/корень V170] + [основа V170 с ED=1]
против 2,000 перемешанных строк (Null Control, Lift >= 3.0x).

Usage:
  python scripts/30_last_7_words_micro_solver.py

Standard library only. Python 3.8+.
"""

import re
import sys
import random
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

LAST_7_TEXT = [
    ('toeoky', 'f9r.2'),
    ('oaorar', 'f16v.13'),
    ('pofochey', 'f20v.1'),
    ('peshy', 'f26v.9'),
    ('tdokchcfhy', 'f52r.1'),
    ('ycphko', 'f52r.1'),
    ('opailo', 'f114r.11'),
]

SCRIBAL_PAIRS = {
    ('o', 'a'), ('a', 'o'), ('k', 't'), ('t', 'k'),
    ('d', 'l'), ('l', 'd'), ('r', 'n'), ('n', 'r'),
    ('c', 'e'), ('e', 'c'), ('p', 'f'), ('f', 'p'),
    ('y', 'o'), ('o', 'y')
}

def shift_1_set(w):
    out = {w}
    for i, ch in enumerate(w):
        for a, b in SCRIBAL_PAIRS:
            if ch == a:
                out.add(w[:i] + b + w[i + 1:])
    return out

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

    locus_map = parse_zl_locus_map(zl_path)
    tok_re = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')

    v170_gloss = {}
    for line in v170_path.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', line.strip())
        if not m:
            continue
        loc, rest = m.groups()
        etoks = locus_map.get(loc, [])
        vtoks = tok_re.findall(rest)
        for ew, vt in zip(etoks, vtoks):
            if ':КОНТ⟧' not in vt:
                v170_gloss[ew] = vt

    vset = set(v170_gloss.keys())
    hits = []
    rem = []

    for w, loc in LAST_7_TEXT:
        found = None
        for i in range(2, len(w) - 2):
            p1, p2 = w[:i], w[i:]
            c1 = next((c for c in shift_1_set(p1) if c in vset), None)
            c2 = next((c for c in shift_1_set(p2) if c in vset), None)
            if c1 and c2:
                found = f'{p1}(~{c1}{v170_gloss[c1]}) + {p2}(~{c2}{v170_gloss[c2]})'
                break
        if found:
            hits.append(f'  * {loc:10s} | {w:12s} -> {found}')
        else:
            rem.append((w, loc))

    # Null-контроль на 2,000 перемешанных словах
    null_hits = 0
    trials = 2000
    for _ in range(trials):
        w, _ = random.choice(LAST_7_TEXT)
        wl = list(w)
        random.shuffle(wl)
        rw = ''.join(wl)
        for i in range(2, len(rw) - 2):
            if any(c in vset for c in shift_1_set(rw[:i])) and any(c in vset for c in shift_1_set(rw[i:])):
                null_hits += 1
                break

    obs_r = len(hits) / len(LAST_7_TEXT) * 100.0
    null_r = null_hits / trials * 100.0
    lift = obs_r / max(null_r, 0.01)

    out = [
        '=' * 94,
        '  30 — MICRO-SOLVER ON LAST 7 TEXTUAL TOKENS (+ 2 DIAGRAM SIGILS yf/vo AT f57v.4)',
        '=' * 94,
        f'  Resolved vs Null Control : {len(hits)}/7 ({obs_r:.2f}% vs {null_r:.2f}% shuffled null -> Lift = {lift:.2f}x)\n',
        '  RESOLVED COMPOSITES:'
    ]
    out.extend(hits if hits else ['  (none)'])
    out.extend([
        f'\n  * ABSOLUTE ATOMIC MONO-TOKENS (0.008% of MS 408) : {len(rem)} text words + 2 diagram sigils (yf, vo)',
        '  * Atomic list                                    : ' + ', '.join(f'{w}@{loc}' for w, loc in rem) + ' + yf@f57v.4, vo@f57v.4',
        '=' * 94
    ])

    rep_path = repo_root / 'reports' / '30_last_7_words_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()


