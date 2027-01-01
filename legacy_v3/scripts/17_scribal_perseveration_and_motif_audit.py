#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
17_scribal_perseveration_and_motif_audit.py

Палеографический аудит последних 33 слов MS 408 (0.087%) на эффект
«персеверации писца» (Inter-Word Copy-Slip / Neighbor Assimilation):
  - Проверяет, насколько чаще редкое слово в CORE-33 разделяет длинный
    консонантный или слоговой фрагмент (>=3 символов) со своим непосредственным
    соседом слева или справа (напр., sokar -> oaorar, ofadain -> opsheolaiin),
    чем со случайным словом из того же раздела (Null Control, 2000 итераций).

Usage:
  python scripts/17_scribal_perseveration_and_motif_audit.py

Standard library only. Python 3.8+.
"""

import re
import sys
import random
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

CORE_33 = [
    ('kodalchy', 'f4r.1'), ('okshodeeeb', 'f7v.7'), ('toeoky', 'f9r.2'),
    ('oaorar', 'f16v.13'), ('zepchy', 'f17r.7'), ('pofochey', 'f20v.1'),
    ('peshy', 'f26v.9'), ('tdokchcfhy', 'f52r.1'), ('ycphko', 'f52r.1'),
    ('poeeockhey', 'f57r.1'), ('yf', 'f57v.4'), ('vo', 'f57v.4'),
    ('ofadain', 'f58r.26'), ('aofchal', 'f66v.9'), ('okydseog', 'f67v2.13'),
    ('oeepoaly', 'f67v2.13'), ('ypeeeg', 'f67v1.21'), ('chkchykoly', 'f68r1.7'),
    ('yakeg', 'f68v3.5'), ('stolpchy', 'f80v.7'), ('ofalsheky', 'f81v.1'),
    ('roseer', 'f85r2.6'), ('poraiiidy', 'f86v5.12'), ('toeeedchy', 'f86v3.29'),
    ('dcheeckhos', 'f87r.2'), ('psheodshy', 'f87r.11'), ('oeeepchody', 'f87v.1'),
    ('kesoar', 'f105r.14'), ('rairapy', 'f105v.32'), ('fcheokair', 'f108r.17'),
    ('kshartar', 'f111v.12'), ('opailo', 'f114r.11'), ('ykedckhy', 'f114v.22')
]

def shared_substrings_3(w1, w2):
    if len(w1) < 3 or len(w2) < 3:
        return []
    s1 = {w1[i:i+3] for i in range(len(w1) - 2)}
    s2 = {w2[i:i+3] for i in range(len(w2) - 2)}
    return sorted(s1 & s2)

def parse_zl_lines(zl_path):
    lines = {}
    with open(zl_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            if line.strip().startswith('#'):
                continue
            m = re.match(r'^<([^>]+)>\s*(.*)$', line)
            if m:
                clean = re.sub(r'<!.*?>|<[^>]*>|\[([^:\]]+):[^\]]+\]|\{([^}]*)\}|@\d+;|[?!*]', r'\1\2', m.group(2))
                toks = [w.strip().lower() for w in re.split(r'[.,\s]+', clean) if w.strip()]
                if toks:
                    lines[m.group(1)] = toks
    return lines

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    zl_path = Path(r'C:\Users\Andrey\Downloads\voynich\ZL_ivtff_2b.txt')
    if not zl_path.exists():
        zl_path = repo_root.parent / 'voynich' / 'ZL_ivtff_2b.txt'

    zl_lines = parse_zl_lines(zl_path)
    all_toks_pool = [w for toks in zl_lines.values() for w in toks if len(w) >= 4]

    pers_hits = []
    cands = []

    for w, loc_pref in CORE_33:
        if len(w) < 4:
            continue
        full_loc = next((k for k in zl_lines if k.startswith(loc_pref + ',')), '')
        toks = zl_lines.get(full_loc, [])
        if w not in toks:
            continue
        idx = toks.index(w)
        neighbors = []
        if idx > 0:
            neighbors.append(('L', toks[idx - 1]))
        if idx + 1 < len(toks):
            neighbors.append(('R', toks[idx + 1]))
        if not neighbors:
            continue
        cands.append((w, full_loc, neighbors))

        matched_nb = []
        for side, nb in neighbors:
            subs = shared_substrings_3(w, nb)
            if subs:
                matched_nb.append(f'{side}:{nb} (shared: {",".join(subs)})')
        if matched_nb:
            pers_hits.append(f'  * {full_loc:13s} | {w:13s} <- assimilated with {" ; ".join(matched_nb)}')

    # Null-контроль: 2,000 случайных сравнений тех же слов со случайными соседями из книги
    null_hits = 0
    trials = 2000
    for _ in range(trials):
        w, _, nbs = random.choice(cands)
        rnd_nbs = [random.choice(all_toks_pool) for _ in range(len(nbs))]
        if any(shared_substrings_3(w, rnb) for rnb in rnd_nbs):
            null_hits += 1

    obs_r = len(pers_hits) / max(len(cands), 1) * 100.0
    null_r = null_hits / trials * 100.0
    lift = obs_r / max(null_r, 0.01)

    out = [
        '=' * 94,
        '  17 — SCRIBAL PERSEVERATION / NEIGHBOR ASSIMILATION AUDIT (CORE-33)',
        '=' * 94,
        f'  Evaluated >=4-char tokens with neighbors : {len(cands)}',
        f'  Neighbor 3-gram Assimilation vs Null     : {len(pers_hits)}/{len(cands)} ({obs_r:.2f}% vs {null_r:.2f}% random neighbor -> Lift = {lift:.2f}x)\n',
        '  PERSEVERATION / COPY-SLIP MATCHES:'
    ]
    out.extend(pers_hits if pers_hits else ['  (none above baseline)'])
    out.append('=' * 94)

    rep_path = repo_root / 'reports' / '17_scribal_perseveration_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()

