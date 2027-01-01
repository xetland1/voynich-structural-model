#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
15_abbreviation_and_label_audit.py

Аудит оставшихся чистых гапаксов (HAPAX-TRUE из reports/10_true_hapax_list.txt)
по двум неиспользованным ранее измерениям:
  1. Средневековые аптекарские сокращения, меры веса, минералы и стандартные
     фармакопейные аббревиатуры XV века (по своду Cappelli / Antidotarium);
  2. Кодикологическая стратификация по типу локуса IVTFF:
     - Изолированные подписи у рисунков/сосудов/звёзд (@Lf, @Ri, @L0, @Lr);
     - Концовки рецептурных абзацев (=P0) и внутристрочные формы (+P0, *P0).

Usage:
  python scripts/15_abbreviation_and_label_audit.py

Standard library only. Python 3.8+.
"""

import re
import sys
from pathlib import Path
from collections import Counter

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# Средневековые аптекарские аббревиатуры, меры веса и термины XV в. -> канонический консонантный каркас
MEDIEVAL_ABBREV_SKELETONS = {
    'rcp': 'recipe (возьми — стандартная аббревиатура Rp.)',
    'qnt': 'quintin / quantum (квинтин = 1/4 лота / сколько нужно)',
    'drch': 'drachma (драхма = 1/8 унции)',
    'scrp': 'scrupulus (скрупул = 1/3 драхмы)',
    'vnc': 'uncia (унция = 2 лота)',
    'lbr': 'libra (фунт аптекарский)',
    'mnp': 'manipulus (горсть, пучок травы)',
    'pgl': 'pugillus (щепоть)',
    'gtt': 'gutta / guttae (капли)',
    'cll': 'collyrium (глазная мазь / капли)',
    'plv': 'pulvis (порошок)',
    'ngn': 'unguentum (мазь)',
    'mpl': 'emplastrum (пластырь)',
    'lct': 'electuarium / lectum (электуарий / отборный)',
    'syr': 'syrupus (сироп)',
    'xym': 'oxymel (оксимель, уксусомёд)',
    'lmc': 'alumen / limatura (квасцы / опилки)',
    'vtr': 'vitriolum (купорос)',
    'slp': 'salpetrae / sulphur (селитра / сера)',
    'cmf': 'camphora (камфора)',
    'crx': 'crocus / cortex (шафран / кора)',
    'rsn': 'resina (смола)',
    'glm': 'galbanum (галбан, камедь)',
    'mrr': 'myrrha (мирра)',
    'thn': 'thus / thymiama (ладан)',
    'mst': 'mastix (мастика)',
    'cpr': 'cupra / cophinus / capparis (медь / сосуд / каперс)',
    'flc': 'filix / filicis (папоротник)',
    'plt': 'pultes / pulsatilla (кашица-припарка / прострел)',
    'dcts': 'decoctus (отвар / отваренный)',
    'cplr': 'capillorum / capillus Veneris (венерин волос)',
    'clcl': 'calculum (почечный/мочевой камень)',
    'frmt': 'firmat / format (сгущает / закрепляет)',
}

def consonant_skeleton(eva_word):
    w = re.sub(r'[^a-z]', '', eva_word.lower())
    for p in ('qok', 'qot', 'qo', 'ot', 'ok', 'op', 'ol', 'ch', 'sh', 'da', 'y'):
        if w.startswith(p) and len(w) > len(p) + 2:
            w = w[len(p):]
            break
    for s in ('eedy', 'edy', 'dy', 'aiin', 'ain', 'ey', 'y', 'ol', 'or', 'al', 'ar', 'am', 'om'):
        if w.endswith(s) and len(w) > len(s) + 2:
            w = w[:-len(s)]
            break
    sk = re.sub(r'[aeiouyh]+', '', w)
    sk = re.sub(r'(.)\1+', r'\1', sk)
    return sk

def locus_category(locus):
    if '@Lf' in locus or '@Lt' in locus:
        return 'BOTANICAL_PLANT_LABEL (@Lf/@Lt)'
    if '@Ri' in locus or '@Ro' in locus or '@Rr' in locus:
        return 'ZODIAC_RING_LABEL (@Ri/@Ro/@Rr)'
    if '@L0' in locus or '@Lr' in locus:
        return 'PHARMA_JAR_LABEL (@L0/@Lr)'
    if '=P0' in locus:
        return 'PARAGRAPH_FINAL_SIGIL (=P0)'
    return 'INLINE_PROSE_TOKEN (+P0/*P0/@P0)'

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    hapax_file = repo_root / 'reports' / '10_true_hapax_list.txt'
    exp_file = repo_root / 'reports' / '12_expanded_corpus_candidates.txt'

    if not hapax_file.exists():
        print('Error: reports/10_true_hapax_list.txt not found.')
        sys.exit(1)

    already_matched_22 = set()
    if exp_file.exists():
        for l in exp_file.read_text(encoding='utf-8').splitlines():
            m = re.match(r'^\s*\*\s*([^\s|]+)\s*\|', l)
            if m:
                already_matched_22.add(m.group(1))

    lines = [l for l in hapax_file.read_text(encoding='utf-8').splitlines() if l.strip()]
    cat_counts = Counter()
    abbrev_hits = []
    label_items = []
    remaining_prose = []

    for l in lines:
        parts = [p.strip() for p in l.split('|')]
        if len(parts) < 4:
            continue
        locus, eva_w, ctx, gloss = parts[0], parts[1], parts[2], parts[3]
        if locus in already_matched_22:
            continue

        cat = locus_category(locus)
        cat_counts[cat] += 1
        sk = consonant_skeleton(eva_w)

        matched_abbr = None
        for abbr_sk, desc in MEDIEVAL_ABBREV_SKELETONS.items():
            if sk == abbr_sk or (len(abbr_sk) >= 3 and abbr_sk in sk):
                matched_abbr = (abbr_sk, desc)
                break

        if matched_abbr:
            abbrev_hits.append(f'  * {locus:14s} | EVA: {eva_w:14s} | skel=[{sk}] -> {matched_abbr[1]}')
        elif 'LABEL' in cat:
            label_items.append(f'  * {locus:14s} | EVA: {eva_w:14s} | {cat}')
        else:
            remaining_prose.append(f'  * {locus:14s} | EVA: {eva_w:14s} | ctx: {ctx}')

    out = [
        '=' * 94,
        '  15 — MEDIEVAL APOTHECARY ABBREVIATIONS & ILLUSTRATION LABEL AUDIT (REMAINING 132 HAPAX)',
        '=' * 94,
        f'  Remaining unverified HAPAX-TRUE : {sum(cat_counts.values())} tokens (after 22 expanded-corpus hits)\n',
        '  1. CODICOLOGICAL DISTRIBUTION BY IVTFF LOCUS TYPE:'
    ]
    for k, v in cat_counts.most_common():
        out.append(f'     * {k:36s} : {v:3d} tokens')

    out.append(f'\n  2. APOTHECARY ABBREVIATION / MEASURE MATCHES ({len(abbrev_hits)} hits):')
    out.extend(abbrev_hits if abbrev_hits else ['     (none)'])

    out.append(f'\n  3. ISOLATED ILLUSTRATION / JAR / ZODIAC LABELS ({len(label_items)} items — require visual scan match):')
    out.extend(label_items[:20])

    out.append(f'\n  4. REMAINING INLINE PROSE HAPAXES ({len(remaining_prose)} items):')
    out.extend(remaining_prose[:20])
    out.append('=' * 94)

    rep_path = repo_root / 'reports' / '15_abbreviation_and_label_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
