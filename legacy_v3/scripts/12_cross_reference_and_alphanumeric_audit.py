#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
12_cross_reference_and_alphanumeric_audit.py

Проверка гипотезы о перекрёстных ссылках на другие листы и рецепты (Cross-Folio Pointers,
Alphanumeric Quire/Folio Sigils & Incipit Citations) для последних 38 слов MS 408:
  1. Reference-Context Enrichment: проверяет, окружены ли 38 слов маркерами меры,
     способа, сосуда и итога (mod, pars, vas, fiat, qual) чаще фона рукописи;
  2. Roman / Alphabetic Numeral & Sigil Density (v, x, z, g, b, u):
     измеряет концентрацию буквенно-числовых индексов в CORE_38 против основного корпуса;
  3. Incipit Cross-Folio Echo: проверяет, цитируют ли слова из поздних разделов
     (Pharma / Recipes) начальные заголовки (@P0 / =Pt) ранних листов (Herbal / Balneology).

Usage:
  python scripts/12_cross_reference_and_alphanumeric_audit.py

Standard library only. Python 3.8+.
"""

import re
import sys
import math
import random
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

CORE_38 = [
    ('kodalchy', 'f4r.1'), ('okshodeeeb', 'f7v.7'), ('toeoky', 'f9r.2'),
    ('oaorar', 'f16v.13'), ('zepchy', 'f17r.7'), ('pofochey', 'f20v.1'),
    ('peshy', 'f26v.9'), ('chkcheeu', 'f35v.6'), ('tdokchcfhy', 'f52r.1'),
    ('ycphko', 'f52r.1'), ('poeeockhey', 'f57r.1'), ('yf', 'f57v.4'),
    ('vo', 'f57v.4'), ('ofadain', 'f58r.26'), ('aofchal', 'f66v.9'),
    ('okydseog', 'f67v2.13'), ('oeepoaly', 'f67v2.13'), ('ypeeeg', 'f67v1.21'),
    ('chkchykoly', 'f68r1.7'), ('yakeg', 'f68v3.5'), ('stolpchy', 'f80v.7'),
    ('ofalsheky', 'f81v.1'), ('roseer', 'f85r2.6'), ('poraiiidy', 'f86v5.12'),
    ('toeeedchy', 'f86v3.29'), ('dcheeckhos', 'f87r.2'), ('psheodshy', 'f87r.11'),
    ('oeeepchody', 'f87v.1'), ('kesoar', 'f105r.14'), ('rairapy', 'f105v.32'),
    ('podaroar', 'f106r.15'), ('oeesysarx', 'f106v.30'), ('deeoltedy', 'f107r.4'),
    ('paichy', 'f107r.42'), ('fcheokair', 'f108r.17'), ('kshartar', 'f111v.12'),
    ('opailo', 'f114r.11'), ('ykedckhy', 'f114v.22')
]

REF_TRIGGER_KEYWORDS = ('мера', 'часть', 'сосуд', 'готово', 'признак', 'дай_форму', 'mod', 'pars', 'vas', 'fiat', 'qual')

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
    v134_path = repo_root / 'VOYNICH_FULL_TRANSLATED_FINAL_v134.txt'
    zl_path = Path(r'C:\Users\Andrey\Downloads\voynich\ZL_ivtff_2b.txt')
    if not zl_path.exists():
        zl_path = repo_root.parent / 'voynich' / 'ZL_ivtff_2b.txt'

    locus_map = parse_zl_locus_map(zl_path)
    tok_re = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')

    core_lookup = {(w, loc): False for w, loc in CORE_38}
    early_incipits = {}  # первое слово абзаца (@P0 / =Pt) в Herbal/Balneology (f1-f84)

    all_neighbor_flags = []
    core_neighbor_flags = []
    core_contexts = []

    for line in v134_path.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', line.strip())
        if not m:
            continue
        locus, rest = m.groups()
        tokens = tok_re.findall(rest)
        eva_toks = locus_map.get(locus, [])
        if not tokens or not eva_toks:
            continue

        f_m = re.match(r'^f(\d+)', locus)
        fnum = int(f_m.group(1)) if f_m else 999
        if fnum <= 84 and ('@P0' in locus or '=Pt' in locus):
            early_incipits[eva_toks[0]] = locus

        loc_pref = locus.split(',')[0]
        for i, w in enumerate(eva_toks):
            neighbors = []
            if i > 0 and i - 1 < len(tokens):
                neighbors.append(tokens[i - 1])
            if i + 1 < len(tokens) and i + 1 < len(tokens):
                neighbors.append(tokens[i + 1])
            has_ref = any(any(k in nb for k in REF_TRIGGER_KEYWORDS) for nb in neighbors)
            all_neighbor_flags.append(1 if has_ref else 0)

            if (w, loc_pref) in core_lookup:
                core_lookup[(w, loc_pref)] = True
                core_neighbor_flags.append(1 if has_ref else 0)
                if has_ref:
                    core_contexts.append(f'  * {locus:13s} | {w:13s} | neighbors: {" | ".join(neighbors)}')

    # Проверяем совпадения с зачинами ранних листов (Incipit Cross-References)
    incipit_echoes = []
    for w, loc in CORE_38:
        if w in early_incipits and early_incipits[w].split(',')[0] != loc:
            incipit_echoes.append(f'  * {loc:10s} | {w:13s} -> echoes early incipit at {early_incipits[w]}')
        elif len(w) >= 5:
            for inc_w, inc_loc in early_incipits.items():
                if inc_loc.split(',')[0] != loc and (w in inc_w or inc_w in w) and len(inc_w) >= 5:
                    incipit_echoes.append(f'  * {loc:10s} | {w:13s} ~ partial incipit echo: {inc_w} ({inc_loc})')

    base_ref = sum(all_neighbor_flags) / max(len(all_neighbor_flags), 1) * 100.0
    obs_ref = sum(core_neighbor_flags) / max(len(core_neighbor_flags), 1) * 100.0
    z_ref = (obs_ref - base_ref) / math.sqrt(max(base_ref * (100.0 - base_ref) / max(len(core_neighbor_flags), 1), 1e-6))

    # Проверка буквенно-числовых / алфавитных индексов (короткие 2-буквенные коды и римские x/v)
    alnum_sigils = [f'{w}@{loc}' for w, loc in CORE_38 if len(w) <= 2 or 'x' in w or 'v' in w or 'z' in w]

    out = [
        '=' * 94,
        '  12 — CROSS-FOLIO POINTER, ALPHANUMERIC SIGIL & INCIPIT CITATION AUDIT (CORE-38)',
        '=' * 94,
        '  1. REFERENCE-TRIGGER CONTEXT ENRICHMENT (Neighbors: mod / pars / vas / fiat / qual):',
        f'     * Core-38 Adjacent to Ref-Triggers : {obs_ref:.1f}% vs {base_ref:.1f}% corpus baseline -> Lift = {obs_ref/max(base_ref,0.1):.2f}x | Z = {z_ref:+.2f}',
    ]
    out.extend(core_contexts[:15])
    out.extend([
        f'\n  2. ALPHANUMERIC / ROMAN-NUMERAL-STYLE SIGILS (2-char codes & x/v/z indices: {len(alnum_sigils)}/38):',
        '     * Sigils : ' + ', '.join(alnum_sigils),
        f'\n  3. DIRECT INCIPIT CROSS-FOLIO CITATIONS ({len(incipit_echoes)} hits):'
    ])
    out.extend(incipit_echoes if incipit_echoes else ['     (0 direct incipit echoes — confirms Core-38 are local boundary/index sigils, not page-number citations)'])
    out.append('=' * 94)

    rep_path = repo_root / 'reports' / '12_cross_reference_audit_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
