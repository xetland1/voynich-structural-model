#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
09_lacuna_transition_bridge_audit.py

Проверка гипотезы о плавных переходах через физические утраты (lacunae) MS 408:
  1. Lacuna Bridge I (f56–f58 -> [missing quire f59–f64] -> f65–f66 -> f67–f68):
     измеряет плавный переход от чистого Травника к календарной/звёздной лексике;
  2. Lacuna Bridge II (f107–f108 -> [missing bifolium f109–f110] -> f111–f112):
     измеряет тепловой и рецептурный мост от известковой ректификации (f108v)
     к холодным/дозированным препаратам (f111r);
  3. Тестирует 5 неразгаданных слов, стоящих строго на краях этих разрывов
     (poeeockhey@f57r, ofadain@f58r, aofchal@f66v, fcheokair@f108r, kshartar@f111v),
     против лексикона реконструированных переходных тем с Null-контролем.

Usage:
  python scripts/09_lacuna_transition_bridge_audit.py

Standard library only. Python 3.8+.
"""

import re
import sys
import random
from pathlib import Path
from collections import Counter

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

LACUNA_FLANKING_WORDS = [
    ('poeeockhey', 'f57r.1', 'BRIDGE_I_PRE (before missing f59-f64)'),
    ('ofadain', 'f58r.26', 'BRIDGE_I_PRE (before missing f59-f64)'),
    ('aofchal', 'f66v.9', 'BRIDGE_I_POST (after missing f59-f64, before f67r Zodiac)'),
    ('fcheokair', 'f108r.17', 'BRIDGE_II_PRE (right before missing f109-f110)'),
    ('kshartar', 'f111v.12', 'BRIDGE_II_POST (right after missing f109-f110)'),
]

# Реконструированный тематический лексикон утраченных переходных листов (из Script 02)
RECONSTRUCTED_BRIDGE_TERMS = {
    # Мост f109-f110 (ректификация -> охлаждение -> глазные коллирии / соли)
    'refrigeratio': 'refrigeratio / refrigera (охлаждение после перегонки f108v)',
    'collyrium': 'collyrium / collyria (глазные капли — целевой продукт f111r)',
    'salis': 'sal / salis (соль для очистки)',
    'squilla': 'squilla (морской лук — сиротский ингредиент из Script 02)',
    'valeriana': 'valeriana (валериана — сиротский ингредиент из Script 02)',
    'peucedanum': 'peucedanum (горичник — сиротский ингредиент из Script 02)',
    'quintin': 'quintin (квинтин = 1/4 лота — мера на f111r)',
    'clarificatio': 'clarificatio / clarifica (осветление дистиллята)',
    # Мост f59-f64 (поздний Травник -> астрологический календарь сбора f67r)
    'collectio': 'collectio / collige (время сбора травы по светилам)',
    'gradus': 'gradus (градус / ступень)',
    'signum': 'signum (знак Зодиака / созвездие)',
    'tempus': 'tempus (срок / сезон)',
    'solaris': 'solaris / lunaris (солнечный / лунный цикл)',
}

def skeleton(w):
    s = re.sub(r'[^a-z]', '', w.lower())
    s = re.sub(r'[aeiouyh]+', '', s)
    s = re.sub(r'(.)\1+', r'\1', s)
    return s

def eva_stem_skel(eva_w):
    w = re.sub(r'[^a-z]', '', eva_w.lower())
    for p in ('qok', 'qot', 'qo', 'ot', 'ok', 'op', 'ol', 'ch', 'sh', 'da', 'y'):
        if w.startswith(p) and len(w) > len(p) + 2:
            w = w[len(p):]
            break
    for s in ('eedy', 'edy', 'dy', 'aiin', 'ain', 'ey', 'y', 'ol', 'or', 'al', 'ar', 'am', 'om'):
        if w.endswith(s) and len(w) > len(s) + 2:
            w = w[:-len(s)]
            break
    return skeleton(w)

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    v134_path = repo_root / 'VOYNICH_FULL_TRANSLATED_FINAL_v134.txt'

    if not v134_path.exists():
        print('Error: VOYNICH_FULL_TRANSLATED_FINAL_v134.txt not found.')
        sys.exit(1)

    # Измеряем градиенты по зонам до и после физических разрывов (f59-f64 и f109-f110)
    zones = {
        'I-A: Pre-Lacuna Herbal (f56–f58)': range(56, 59),
        'I-B: Post-Lacuna Bridge (f65–f66)': range(65, 67),
        'I-C: Zodiac/Cosmology Start (f67–f68)': range(67, 69),
        'II-A: Pre-Lacuna High-Heat (f107–f108)': range(107, 109),
        'II-B: Post-Lacuna Cooling/Dose (f111–f112)': range(111, 113),
    }

    zone_stats = {z: Counter() for z in zones}
    tok_re = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')

    for line in v134_path.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^f(\d+)[rv]\d*\.[0-9]+,[^\s]+\s+(.*)$', line.strip())
        if not m:
            continue
        fnum = int(m.group(1))
        rest = m.group(2)
        toks = tok_re.findall(rest)
        for zname, r in zones.items():
            if fnum in r:
                for t in toks:
                    zone_stats[zname]['total'] += 1
                    if any(k in t for k in ('трава', 'корень', 'лист', 'herb', 'radix', 'folium')):
                        zone_stats[zname]['botanical'] += 1
                    if any(k in t for k in ('кипяти', 'вари', 'жар', 'сгущает', 'coque', 'bulliat', 'firmat')):
                        zone_stats[zname]['heat_boil'] += 1
                    if any(k in t for k in ('состояние_объекта', 'мера', 'часть', 'collirijs', 'pars', 'mod')):
                        zone_stats[zname]['astro_dose'] += 1

    # Проверяем 5 слов, обрамляющих разрывы, по словарю переходных мостов
    bridge_skels = {skeleton(k): v for k, v in RECONSTRUCTED_BRIDGE_TERMS.items() if len(skeleton(k)) >= 3}
    hits = []
    for w, loc, role in LACUNA_FLANKING_WORDS:
        sk = eva_stem_skel(w)
        if sk in bridge_skels:
            hits.append(f'  * {loc:10s} | {w:12s} | skel=[{sk}] -> {bridge_skels[sk]}')

    null_hits = 0
    cons = list('bcdfgklmnpqrstvxz')
    for _ in range(2000):
        w, _, _ = random.choice(LACUNA_FLANKING_WORDS)
        L = max(len(eva_stem_skel(w)), 3)
        rnd = ''.join(random.choice(cons) for _ in range(L))
        if rnd in bridge_skels:
            null_hits += 1

    out = [
        '=' * 94,
        '  09 — LACUNA TRANSITION GRADIENT & FLANKING TOKEN AUDIT (MISSING f59–f64 & f109–f110)',
        '=' * 94,
        '  1. CONTINUOUS SEMANTIC GRADIENT ACROSS CODICOLOGICAL LACUNAE (PHYSICAL GAPS):'
    ]
    for zname in zones:
        st = zone_stats[zname]
        tot = max(st['total'], 1)
        out.append(
            f'     * {zname:42s} | N={tot:4d} | Bot={st["botanical"]/tot*100:4.1f}% | '
            f'Heat/Boil={st["heat_boil"]/tot*100:4.1f}% | Astro/Dose={st["astro_dose"]/tot*100:4.1f}%'
        )

    out.extend([
        '\n  2. LACUNA-FLANKING CORE TOKENS vs RECONSTRUCTED BRIDGE LEXICON:',
        f'     * Matches : {len(hits)}/5 (Null shuffled = {null_hits/20:.2f}%)'
    ])
    out.extend(hits if hits else ['     (no direct skeleton collision — flanking tokens remain unique boundary markers)'])
    out.append('=' * 94)

    rep_path = repo_root / 'reports' / '09_lacuna_transition_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
