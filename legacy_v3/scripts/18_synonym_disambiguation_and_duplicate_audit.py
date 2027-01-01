#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
18_synonym_disambiguation_and_duplicate_audit.py

Верификация всего словаря Tier 1 (DIRECT) на дубли и скрытые оттенки значений
(Distributional Synonym vs Sub-Term Disambiguation):
  1. Группирует все войничевские лексемы, имеющие одинаковую глоссу в V134
     (например, все слова с глоссой 【жидкость/aqua】, 【трава/herba】, 【вари/coque】);
  2. Вычисляет для каждой пары внутри одной глоссы косинусную близость их
     контекстно-секционных профилей (соседи + 6 разделов + тепловой индекс -ee-):
     - Cosine >= 0.80 -> ИСТИННЫЙ ДУБЛЬ / АЛЛОГРАФ (напр. qokaiin ~ okaiin);
     - Cosine <  0.50 -> РАЗНЫЕ ТЕХНОЛОГИЧЕСКИЕ СУБ-ТЕРМИНЫ (напр. холодная вода
       vs кипящий дистиллят vs уксусная/масляная среда), требующие уточнения глоссы!

Usage:
  python scripts/18_synonym_disambiguation_and_duplicate_audit.py

Standard library only. Python 3.8+.
"""

import re
import sys
import math
from pathlib import Path
from collections import Counter, defaultdict

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def folio_section(fid):
    m = re.match(r'^f(\d+)', fid)
    if not m:
        return 'OTHER'
    num = int(m.group(1))
    if num <= 66:
        return '1_HERBAL'
    if num <= 73:
        return '2_ZODIAC'
    if num <= 84:
        return '3_BALNEOLOGY'
    if num <= 86:
        return '4_ROSETTES'
    if num <= 102:
        return '5_PHARMA'
    return '6_RECIPES'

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

def cosine_sim(c1, c2):
    common = set(c1.keys()) & set(c2.keys())
    if not common:
        return 0.0
    dot = sum(c1[k] * c2[k] for k in common)
    n1 = math.sqrt(sum(x * x for x in c1.values()))
    n2 = math.sqrt(sum(x * x for x in c2.values()))
    return dot / max(n1 * n2, 1e-12)

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    v134_path = repo_root / 'VOYNICH_FULL_TRANSLATED_FINAL_v134.txt'
    zl_path = Path(r'C:\Users\Andrey\Downloads\voynich\ZL_ivtff_2b.txt')
    if not zl_path.exists():
        zl_path = repo_root.parent / 'voynich' / 'ZL_ivtff_2b.txt'

    locus_map = parse_zl_locus_map(zl_path)
    tok_re = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')

    word_freq = Counter()
    word_gloss = Counter()
    word_profile = defaultdict(Counter)
    word_sec = defaultdict(Counter)
    word_heat = Counter()

    for line in v134_path.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', line.strip())
        if not m:
            continue
        locus, rest = m.groups()
        tokens = tok_re.findall(rest)
        eva_toks = locus_map.get(locus, [])
        if not tokens or not eva_toks:
            continue
        sec = folio_section(locus)
        line_has_ee = any('ee' in w for w in eva_toks)

        for i, tok in enumerate(tokens):
            if i >= len(eva_toks):
                continue
            w = eva_toks[i]
            word_freq[w] += 1
            word_sec[w][sec] += 1
            word_profile[w][f'SEC:{sec}'] += 2.0
            if line_has_ee:
                word_heat[w] += 1
                word_profile[w]['HEAT_EE'] += 1.5
            if i > 0 and i - 1 < len(tokens):
                word_profile[w][f'L:{tokens[i-1]}'] += 1.0
            if i + 1 < len(tokens):
                word_profile[w][f'R:{tokens[i+1]}'] += 1.0

            if tok.startswith('【'):
                word_gloss[(w, tok)] += 1

    # Назначаем основную глоссу Tier 1 для каждого частотного слова (freq >= 10)
    primary_gloss = {}
    for (w, g), cnt in word_gloss.most_common():
        if w not in primary_gloss and word_freq[w] >= 10:
            primary_gloss[w] = g

    gloss_groups = defaultdict(list)
    for w, g in primary_gloss.items():
        gloss_groups[g].append(w)

    true_duplicates = []
    hidden_subterms = []

    for g, words in sorted(gloss_groups.items(), key=lambda x: -len(x[1])):
        if len(words) < 2:
            continue
        words_sorted = sorted(words, key=lambda x: -word_freq[x])
        for i in range(len(words_sorted)):
            for j in range(i + 1, len(words_sorted)):
                w1, w2 = words_sorted[i], words_sorted[j]
                sim = cosine_sim(word_profile[w1], word_profile[w2])
                dom1 = word_sec[w1].most_common(1)[0][0]
                dom2 = word_sec[w2].most_common(1)[0][0]
                h1 = word_heat[w1] / max(word_freq[w1], 1) * 100.0
                h2 = word_heat[w2] / max(word_freq[w2], 1) * 100.0

                if sim >= 0.85:
                    true_duplicates.append((sim, f'  * {g:26s} | {w1:10s}({word_freq[w1]:3d}) == {w2:10s}({word_freq[w2]:3d}) | cos={sim:.3f} (Allograph/Duplicate)'))
                elif sim < 0.55 and word_freq[w1] >= 25 and word_freq[w2] >= 20:
                    hidden_subterms.append((sim, f'  * {g:26s} | {w1:10s}({word_freq[w1]:3d}, {dom1}, ee={h1:4.1f}%) vs {w2:10s}({word_freq[w2]:3d}, {dom2}, ee={h2:4.1f}%) | cos={sim:.3f}'))

    true_duplicates.sort(key=lambda x: -x[0])
    hidden_subterms.sort(key=lambda x: x[0])

    out = [
        '=' * 94,
        '  18 — LEXICON DUPLICATE (ALLOGRAPH) vs HIDDEN SUB-TERM DISAMBIGUATION AUDIT',
        '=' * 94,
        f'  Evaluated Tier-1 frequent words (freq >= 10) : {len(primary_gloss)}',
        f'  Shared-gloss groups analyzed                 : {sum(1 for v in gloss_groups.values() if len(v) >= 2)}\n',
        f'  1. VERIFIED GRAPHIC DUPLICATES / ALLOGRAPHS (Cosine >= 0.85, {len(true_duplicates)} pairs):'
    ]
    out.extend([x[1] for x in true_duplicates[:20]] if true_duplicates else ['     (none)'])

    out.extend([
        f'\n  2. HIDDEN TECHNOLOGICAL SUB-TERMS UNDER UMBRELLA GLOSSES (Cosine < 0.55, {len(hidden_subterms)} pairs):',
        '     (Same umbrella gloss in V134, but statistically distinct section & thermal behavior!)'
    ])
    out.extend([x[1] for x in hidden_subterms[:25]] if hidden_subterms else ['     (none)'])
    out.append('=' * 94)

    rep_path = repo_root / 'reports' / '18_lexicon_duplicate_and_subterm_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()

