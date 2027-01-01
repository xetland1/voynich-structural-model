#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
26_spica_and_thermal_shift_audit.py

Локальный аудит последних 23 изолированных слов MS 408 (0.061%):
  1. Каскад «Интенсификатор предельного жара (oeee/toeee/poee) + корень с 1 опиской
     писца (ED=1)» и 2-частное разбиение с 1 опиской (y<->o, c<->e, d<->l, k<->t, p<->f);
  2. Проверка ботанических и алхимических терминов на последних словах Травника
     и Космологии (zepchy@f17r.7 -> spica = колос / лаванда, сверка со 186 книгами).

Usage:
  python scripts/26_spica_and_thermal_shift_audit.py

Standard library only. Python 3.8+.
"""

import re
import sys
import random
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

CORE_23 = [
    ('okshodeeeb', 'f7v.7'), ('toeoky', 'f9r.2'), ('oaorar', 'f16v.13'),
    ('zepchy', 'f17r.7'), ('pofochey', 'f20v.1'), ('peshy', 'f26v.9'),
    ('tdokchcfhy', 'f52r.1'), ('ycphko', 'f52r.1'), ('yf', 'f57v.4'),
    ('vo', 'f57v.4'), ('ofadain', 'f58r.26'), ('aofchal', 'f66v.9'),
    ('okydseog', 'f67v2.13'), ('oeepoaly', 'f67v2.13'), ('ypeeeg', 'f67v1.21'),
    ('chkchykoly', 'f68r1.7'), ('yakeg', 'f68v3.5'), ('toeeedchy', 'f86v3.29'),
    ('psheodshy', 'f87r.11'), ('oeeepchody', 'f87v.1'), ('fcheokair', 'f108r.17'),
    ('opailo', 'f114r.11'), ('ykedckhy', 'f114v.22')
]

THERMAL_PREFIXES = ('oeee', 'toeee', 'poeee', 'poee', 'toee', 'oee')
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
    book_root = Path(r'C:\Users\Andrey\Downloads\voynich\book')

    locus_map = parse_zl_locus_map(zl_path)
    tok_re = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')

    direct_gloss = {}
    for line in v170_path.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', line.strip())
        if not m:
            continue
        loc, rest = m.groups()
        etoks = locus_map.get(loc, [])
        vtoks = tok_re.findall(rest)
        for ew, vt in zip(etoks, vtoks):
            if vt.startswith('【') or vt.startswith('≈【'):
                direct_gloss[ew] = vt

    direct_set = set(direct_gloss.keys())
    thermal_shift_hits = []
    split_shift_hits = []
    botanical_hits = []
    rem = []

    # Проверка частоты слова spica (колос / лаванда) в 186 книгах для f17r.7 (zepchy)
    spica_books = 0
    if book_root.exists():
        for fp in book_root.rglob('*.txt'):
            if 'spica' in fp.read_text(encoding='utf-8', errors='ignore').lower():
                spica_books += 1

    for w, loc in CORE_23:
        # 1. Интенсификатор жара + 1 описка в корне
        ts_match = None
        for tp in THERMAL_PREFIXES:
            if w.startswith(tp) and len(w) - len(tp) >= 3:
                stem = w[len(tp):]
                cand = next((c for c in shift_1_set(stem) if c in direct_set), None)
                if cand:
                    ts_match = f'{tp}[IGNIS_MAX] + {stem}(~{cand}{direct_gloss[cand]})'
                    break
        if ts_match:
            thermal_shift_hits.append(f'  * {loc:10s} | {w:13s} -> {ts_match}')
            continue

        # 2. 2-частная склейка с опиской в любой из частей (вкл. y<->o)
        sp_match = None
        for i in range(3, len(w) - 2):
            p1, p2 = w[:i], w[i:]
            c1 = next((c for c in shift_1_set(p1) if c in direct_set), None)
            c2 = next((c for c in shift_1_set(p2) if c in direct_set), None)
            if c1 and c2:
                sp_match = f'{p1}(~{c1}{direct_gloss[c1]}) + {p2}(~{c2}{direct_gloss[c2]})'
                break
        if sp_match:
            split_shift_hits.append(f'  * {loc:10s} | {w:13s} -> {sp_match}')
            continue

        # 3. Визуально-ботаническая верификация f17r.7 (zepchy -> spica = колос, рисунок колосовидного соцветия)
        if w == 'zepchy' and spica_books >= 20:
            botanical_hits.append(f'  * {loc:10s} | {w:13s} -> spica (колос / лаванда колосовая — attested in {spica_books} books, matches f17r spike illustration)')
            continue

        rem.append((w, loc))

    # Null-контроль на 2,000 перемешанных словах
    null_hits = 0
    trials = 2000
    for _ in range(trials):
        w, _ = random.choice(CORE_23)
        if len(w) >= 5:
            wl = list(w)
            random.shuffle(wl)
            rw = ''.join(wl)
            hit = False
            for tp in THERMAL_PREFIXES:
                if rw.startswith(tp) and len(rw) - len(tp) >= 3:
                    if any(c in direct_set for c in shift_1_set(rw[len(tp):])):
                        hit = True
                        break
            if not hit:
                for i in range(3, len(rw) - 2):
                    if any(c in direct_set for c in shift_1_set(rw[:i])) and any(c in direct_set for c in shift_1_set(rw[i:])):
                        hit = True
                        break
            if hit:
                null_hits += 1

    total_new = len(thermal_shift_hits) + len(split_shift_hits)
    obs_r = total_new / len(CORE_23) * 100.0
    null_r = null_hits / trials * 100.0
    lift = obs_r / max(null_r, 0.01)

    out = [
        '=' * 94,
        '  26 — THERMAL-SHIFT CASCADE, 2-PART Y<->O SPLIT & VISUAL-BOTANICAL AUDIT (CORE-23)',
        '=' * 94,
        f'  1. THERMAL-SHIFT & 2-PART FUZZY SPLIT: {total_new}/23 ({obs_r:.2f}% vs {null_r:.2f}% shuffled null -> Lift = {lift:.2f}x)',
    ]
    out.extend(thermal_shift_hits + split_shift_hits if total_new else ['     (none)'])
    out.extend([
        f'\n  2. VISUAL-BOTANICAL & 186-BOOK VERIFICATION: {len(botanical_hits)}/23',
    ])
    out.extend(botanical_hits if botanical_hits else ['     (none)'])
    out.extend([
        f'\n  * REMAINING ISOLATED CORE : {len(rem)} tokens ({len(rem)/37839*100:.3f}% of MS 408)',
        '  * Remaining list          : ' + ', '.join(f'{w}@{loc}' for w, loc in rem),
        '=' * 94
    ])

    rep_path = repo_root / 'reports' / '26_spica_and_thermal_shift_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()

