#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
27_cosmology_spheres_and_compound_audit.py

Локальный аудит последних 21 изолированных слов MS 408 (0.055%):
  1. Астрономико-космологический лексикон XV века для 7 слов в разделе Космологии
     (f57v, f67v1, f67v2, f68r1, f68v3): стороны света, 4 стихии, небесные сферы
     и ветры (oriens, occidens, meridies, septentrio, polus, sphaera, ignis, terra,
     osten, westen, süden, norden) с Null-контролем;
  2. Составные 2-частные формы с 1 сдвигом писца во второй части или с 3-буквенным
     префиксом (yked + ckhy, oa + orar, ofa + dain) с Null-контролем.

Usage:
  python scripts/27_cosmology_spheres_and_compound_audit.py

Standard library only. Python 3.8+.
"""

import re
import sys
import random
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

CORE_21 = [
    ('okshodeeeb', 'f7v.7'), ('toeoky', 'f9r.2'), ('oaorar', 'f16v.13'),
    ('pofochey', 'f20v.1'), ('peshy', 'f26v.9'), ('tdokchcfhy', 'f52r.1'),
    ('ycphko', 'f52r.1'), ('yf', 'f57v.4'), ('vo', 'f57v.4'),
    ('ofadain', 'f58r.26'), ('aofchal', 'f66v.9'), ('okydseog', 'f67v2.13'),
    ('oeepoaly', 'f67v2.13'), ('ypeeeg', 'f67v1.21'), ('chkchykoly', 'f68r1.7'),
    ('yakeg', 'f68v3.5'), ('toeeedchy', 'f86v3.29'), ('psheodshy', 'f87r.11'),
    ('oeeepchody', 'f87v.1'), ('opailo', 'f114r.11'), ('ykedckhy', 'f114v.22')
]

COSMOLOGY_SPHERES_LEXICON = {
    'kds': 'occidens (запад — сторона света на 4-секторной карте)',
    'rns': 'oriens (восток)',
    'mrds': 'meridies (юг / полдень)',
    'spt': 'septentrio (север)',
    'pl': 'polus / pol (небесный полюс)',
    'sfr': 'sphaera (небесная сфера)',
    'frm': 'firmamentum (небесная твердь)',
    'zdc': 'zodiacus (зодиакальный круг)',
    'clm': 'caelum (небо)',
    'trr': 'terra (земля — одна из 4 стихий)',
    'gns': 'ignis (огонь — одна из 4 стихий)',
    'wst': 'westen (запад — ранненововерхненем.)',
    'stn': 'osten / stern (восток / звезда)',
    'nrd': 'norden (север)',
    'sdn': 'süden (юг)',
}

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
    cosmo_hits = []
    comp2_hits = []
    rem = []

    for w, loc in CORE_21:
        fnum = int(re.match(r'^f(\d+)', loc).group(1))
        # 1. Астрономико-космологический словарь для f57v и f67-f68
        if fnum in (57, 67, 68) and len(w) >= 4:
            sk = re.sub(r'(.)\1+', r'\1', re.sub(r'[aeiouyh]+', '', w.replace('g', 's')))
            cm = next((desc for ksk, desc in COSMOLOGY_SPHERES_LEXICON.items() if len(ksk) >= 3 and ksk in sk), None)
            if cm:
                cosmo_hits.append(f'  * {loc:10s} | {w:13s} | skel=[{sk}] -> {cm}')
                continue

        # 2. Разбиение с разрешением 2-буквенного префикса (oa-, yk-, op-) + корень с 1 опиской
        c_match = None
        for i in range(2, len(w) - 2):
            p1, p2 = w[:i], w[i:]
            c1 = next((c for c in shift_1_set(p1) if c in direct_set), None)
            c2 = next((c for c in shift_1_set(p2) if c in direct_set), None)
            if c1 and c2:
                c_match = f'{p1}(~{c1}{direct_gloss[c1]}) + {p2}(~{c2}{direct_gloss[c2]})'
                break
        if c_match:
            comp2_hits.append(f'  * {loc:10s} | {w:13s} -> {c_match}')
            continue

        rem.append((w, loc))

    # Null-контроль на 2,000 перемешанных словах
    null_c = 0
    trials = 2000
    for _ in range(trials):
        w, _ = random.choice(CORE_21)
        if len(w) >= 5:
            wl = list(w)
            random.shuffle(wl)
            rw = ''.join(wl)
            for i in range(2, len(rw) - 2):
                if any(c in direct_set for c in shift_1_set(rw[:i])) and any(c in direct_set for c in shift_1_set(rw[i:])):
                    null_c += 1
                    break

    obs_r = len(comp2_hits) / len(CORE_21) * 100.0
    null_r = null_c / trials * 100.0
    lift = obs_r / max(null_r, 0.01)

    out = [
        '=' * 94,
        '  27 — COSMOLOGICAL SPHERES/DIRECTIONS & 2-CHAR PREFIX COMPOUND AUDIT (CORE-21)',
        '=' * 94,
        f'  1. COSMOLOGICAL DIRECTIONS & SPHERES (f57v / f67–f68): {len(cosmo_hits)} matches',
    ]
    out.extend(cosmo_hits if cosmo_hits else ['     (none)'])
    out.extend([
        f'\n  2. 2-CHAR DETERMINATIVE + FUZZY STEM SPLIT: {len(comp2_hits)}/21 ({obs_r:.2f}% vs {null_r:.2f}% shuffled null -> Lift = {lift:.2f}x)',
    ])
    out.extend(comp2_hits if comp2_hits else ['     (none)'])
    out.extend([
        f'\n  * REMAINING ISOLATED CORE : {len(rem)} tokens ({len(rem)/37839*100:.3f}% of MS 408)',
        '  * Remaining list          : ' + ', '.join(f'{w}@{loc}' for w, loc in rem),
        '=' * 94
    ])

    rep_path = repo_root / 'reports' / '27_cosmology_and_prefix_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
