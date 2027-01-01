#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
25_thermal_prefix_and_frame_audit.py

Локальный аудит последних 25 изолированных слов MS 408 (0.066%):
  1. Отщепление интенсификатора предельного жара (oeee- / toeee- / poee- / -eeeb)
     и сверка оставшегося корня со словарём Tier 1 (DIRECT) против шаффлов;
  2. Проверка 2-частных композитов с 1 палеографической опиской в левой или правой части
     после нормализации периферийных росчерков (g->y, b->d, u->y, z->s, x->s).

Usage:
  python scripts/25_thermal_prefix_and_frame_audit.py

Standard library only. Python 3.8+.
"""

import re
import sys
import random
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

CORE_25 = [
    ('okshodeeeb', 'f7v.7'), ('toeoky', 'f9r.2'), ('oaorar', 'f16v.13'),
    ('zepchy', 'f17r.7'), ('pofochey', 'f20v.1'), ('peshy', 'f26v.9'),
    ('tdokchcfhy', 'f52r.1'), ('ycphko', 'f52r.1'), ('poeeockhey', 'f57r.1'),
    ('yf', 'f57v.4'), ('vo', 'f57v.4'), ('ofadain', 'f58r.26'),
    ('aofchal', 'f66v.9'), ('okydseog', 'f67v2.13'), ('oeepoaly', 'f67v2.13'),
    ('ypeeeg', 'f67v1.21'), ('chkchykoly', 'f68r1.7'), ('yakeg', 'f68v3.5'),
    ('toeeedchy', 'f86v3.29'), ('psheodshy', 'f87r.11'), ('oeeepchody', 'f87v.1'),
    ('rairapy', 'f105v.32'), ('fcheokair', 'f108r.17'), ('opailo', 'f114r.11'),
    ('ykedckhy', 'f114v.22')
]

THERMAL_PREFIXES = ('oeee', 'toeee', 'poeee', 'poee', 'toee', 'oee')
THERMAL_SUFFIXES = ('eeeb', 'eeed', 'eeeg', 'eeey')

SCRIBAL_PAIRS = {
    ('o', 'a'), ('a', 'o'), ('k', 't'), ('t', 'k'),
    ('d', 'l'), ('l', 'd'), ('r', 'n'), ('n', 'r'),
    ('c', 'e'), ('e', 'c'), ('p', 'f'), ('f', 'p'),
    ('y', 'o'), ('o', 'y')
}

def is_shift_1(w1, w2):
    if len(w1) == len(w2):
        diffs = [(a, b) for a, b in zip(w1, w2) if a != b]
        return len(diffs) == 1 and diffs[0] in SCRIBAL_PAIRS
    return False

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
    thermal_hits = []
    fuzzy_split_hits = []
    rem = []

    for w, loc in CORE_25:
        # 1. Отщепление интенсификатора предельного жара (eee)
        t_match = None
        for tp in THERMAL_PREFIXES:
            if w.startswith(tp) and len(w) - len(tp) >= 3:
                stem = w[len(tp):]
                if stem in direct_set:
                    t_match = f'{tp}[IGNIS_MAX] + {stem}{direct_gloss[stem]}'
                    break
        if not t_match:
            for ts in THERMAL_SUFFIXES:
                if w.endswith(ts) and len(w) - len(ts) >= 3:
                    stem = w[:-len(ts)]
                    if stem in direct_set:
                        t_match = f'{stem}{direct_gloss[stem]} + {ts}[IGNIS_MAX]'
                        break
        if t_match:
            thermal_hits.append(f'  * {loc:10s} | {w:13s} -> {t_match}')
            continue

        # 2. 2-частное разбиение с 1 опиской (включая y<->o)
        nw = w.replace('g', 'y').replace('b', 'd').replace('u', 'y').replace('z', 's').replace('x', 's')
        f_match = None
        for i in range(3, len(nw) - 2):
            p1, p2 = nw[:i], nw[i:]
            if p1 in direct_set:
                m2 = next((dw for dw in direct_set if len(dw) == len(p2) and is_shift_1(p2, dw)), None)
                if m2:
                    f_match = f'{p1}{direct_gloss[p1]} + {p2}(~{m2}{direct_gloss[m2]})'
                    break
            if p2 in direct_set:
                m1 = next((dw for dw in direct_set if len(dw) == len(p1) and is_shift_1(p1, dw)), None)
                if m1:
                    f_match = f'{p1}(~{m1}{direct_gloss[m1]}) + {p2}{direct_gloss[p2]}'
                    break
        if f_match:
            fuzzy_split_hits.append(f'  * {loc:10s} | {w:13s} -> {f_match}')
            continue

        rem.append((w, loc))

    # Null-контроль на 2,000 перемешанных словах
    null_t = 0
    trials = 2000
    for _ in range(trials):
        w, _ = random.choice(CORE_25)
        if len(w) >= 5:
            wl = list(w)
            random.shuffle(wl)
            rw = ''.join(wl)
            if any(rw.startswith(tp) and rw[len(tp):] in direct_set for tp in THERMAL_PREFIXES) or any(
                rw.endswith(ts) and rw[:-len(ts)] in direct_set for ts in THERMAL_SUFFIXES
            ):
                null_t += 1

    obs_r = len(thermal_hits) / len(CORE_25) * 100.0
    null_r = null_t / trials * 100.0
    lift = obs_r / max(null_r, 0.01)

    out = [
        '=' * 94,
        '  25 — THERMAL INTENSIFIER (EEE) & EXTENDED FUZZY COMPOUND AUDIT (CORE-25)',
        '=' * 94,
        f'  1. THERMAL INTENSIFIER SPLIT (oeee/toeee/poee/eeeb): {len(thermal_hits)}/25 ({obs_r:.2f}% vs {null_r:.2f}% null -> Lift = {lift:.2f}x)',
    ]
    out.extend(thermal_hits if thermal_hits else ['     (none)'])
    out.extend([
        f'\n  2. EXTENDED FUZZY 2-PART SPLIT (with y<->o scribal shift): {len(fuzzy_split_hits)}/25',
    ])
    out.extend(fuzzy_split_hits if fuzzy_split_hits else ['     (none)'])
    out.extend([
        f'\n  * REMAINING ISOLATED CORE : {len(rem)} tokens ({len(rem)/37839*100:.3f}% of MS 408)',
        '  * Remaining list          : ' + ', '.join(f'{w}@{loc}' for w, loc in rem),
        '=' * 94
    ])

    rep_path = repo_root / 'reports' / '25_thermal_and_frame_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()

