#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
38_micro_recipe_segmentation_and_index.py

Сегментация 252 длинных абзацев MS 408 на атомарные 2–4-строчные микро-рецепты
(по естественным границам средневековых рецептариев: 'item / recipe' и финальным
клаузулам 'fiat / est / bene') на базе VOYNICH_FIVE_COLUMN_MASTER_v174.txt:
  1. Проверяет прогрессию стадий (Stage I Prep -> Stage IV Output) уже внутри
     отдельных атомарных микро-рецептов против 1,000 перемешиваний (Z-score);
  2. Подсчитывает точное общее число отдельных прописей в кодексе MS 408
     и формирует сводный индекс по целевому сырью и технологиям.

Usage:
  python scripts/38_micro_recipe_segmentation_and_index.py

Standard library only. Python 3.8+.
"""

import re
import sys
import math
import random
from pathlib import Path
from collections import Counter

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    v174_path = repo_root / 'VOYNICH_FIVE_COLUMN_MASTER_v174.txt'
    if not v174_path.exists():
        print('Error: VOYNICH_FIVE_COLUMN_MASTER_v174.txt not found.')
        sys.exit(1)

    rows = []
    for line in v174_path.read_text(encoding='utf-8').splitlines()[1:]:
        parts = line.split('\t')
        if len(parts) >= 5:
            rows.append(parts[:5])

    # Разбиваем текст на атомарные микро-рецепты по естественным маркерам начала новой прописи:
    # (@P0 / *P0 / =Pt ИЛИ строка, начинающаяся с 'Item' / 'Recipe' после завершения предыдущей)
    micro_recipes = []
    cur_mr = []
    for loc, eva, lat15, gloss, rus in rows:
        is_hard_start = ('@P0' in loc or '*P0' in loc or '=Pt' in loc)
        is_item_start = lat15.startswith(('Item ', 'Recipe ')) and len(cur_mr) >= 2
        if (is_hard_start or is_item_start) and cur_mr:
            micro_recipes.append(cur_mr)
            cur_mr = []
        cur_mr.append((loc, eva, lat15, gloss, rus))
    if cur_mr:
        micro_recipes.append(cur_mr)

    # Проверяем прогрессию внутри атомарных микро-рецептов (длина >= 3 строк)
    multi_mrs = [mr for mr in micro_recipes if len(mr) >= 3]

    def calc_mr_progression(mr_list):
        s1, s4 = [], []
        for mr in mr_list:
            n = len(mr)
            for idx, (_, _, lat15, _, _) in enumerate(mr):
                rel = idx / (n - 1)
                low = lat15.lower()
                if any(k in low for k in ('recipe', 'herbam', 'radicem', 'florem', 'tere')):
                    s1.append(rel)
                if any(k in low for k in ('fiat', 'subtiliter', 'pulverem', 'bene')):
                    s4.append(rel)
        m1 = sum(s1) / max(len(s1), 1)
        m4 = sum(s4) / max(len(s4), 1)
        return m1, m4, m4 - m1

    obs_m1, obs_m4, obs_span = calc_mr_progression(multi_mrs)
    null_spans = []
    for _ in range(1000):
        sh_list = []
        for mr in multi_mrs:
            cp = mr[:]
            random.shuffle(cp)
            sh_list.append(cp)
        _, _, sp = calc_mr_progression(sh_list)
        null_spans.append(sp)

    m_ns = sum(null_spans) / len(null_spans)
    sd_ns = math.sqrt(sum((x - m_ns) ** 2 for x in null_spans) / len(null_spans))
    z_mr = (obs_span - m_ns) / max(sd_ns, 1e-6)

    # Инвентаризация всех микро-рецептов по тематике и сырью
    topic_counts = Counter()
    for mr in micro_recipes:
        full_lat = ' '.join(x[2].lower() for x in mr)
        full_gls = ' '.join(x[3].lower() for x in mr)
        if 'radicem' in full_lat:
            topic_counts['1. Прописи на основе корней (Radices)'] += 1
        if 'herbam' in full_lat:
            topic_counts['2. Прописи на основе свежей/сухой травы (Herbae)'] += 1
        if 'florem' in full_lat or 'flores' in full_lat:
            topic_counts['3. Прописи на основе цветков (Flores)'] += 1
        if 'folium' in full_lat:
            topic_counts['4. Прописи на основе листьев (Folia)'] += 1
        if 'destillatam' in full_lat or 'alembico' in full_lat:
            topic_counts['5. Паровая перегонка / дистилляты (Aquae destillatae)'] += 1
        if 'pulverem' in full_lat or 'dilutam' in full_lat:
            topic_counts['6. Порошки и растворы (Pulveres & Diluta)'] += 1
        if 'styracem' in full_lat or 'rasuram' in full_lat or 'calx' in full_gls or 'извест' in full_gls:
            topic_counts['7. Смолы, стружки и известковая ректификация (Resinae & Calx)'] += 1
        if 'collirijs' in full_gls or 'пессар' in full_gls or 'камень' in full_gls:
            topic_counts['8. Специальные клинические формы (Collyria / Pessaria / Lithontriptica)'] += 1

    avg_len = sum(len(mr) for mr in micro_recipes) / max(len(micro_recipes), 1)

    out = [
        '=' * 94,
        '  38 — ATOMIC MICRO-RECIPE SEGMENTATION & COMPLETE PHARMACOPOEIAL INDEX (MS 408)',
        '=' * 94,
        f'  Total atomic micro-recipes segmented : {len(micro_recipes):,} individual prescriptions (mean length = {avg_len:.2f} lines)',
        f'  Multi-line prescriptions (>=3 lines) : {len(multi_mrs):,}\n',
        '  1. WITHIN-MICRO-RECIPE PROGRESSION (STAGE I PREP -> STAGE IV OUTPUT, 1,000 SHUFFLES):',
        f'     * Stage I  (Raw Material & Prep)   : Mean relative position = {obs_m1:.4f}',
        f'     * Stage IV (Quality & Output)      : Mean relative position = {obs_m4:.4f}',
        f'     * Progression Span (IV - I)        : {obs_span:+.4f} vs {m_ns:+.4f} shuffled null -> Z-score = {z_mr:+.2f}\n',
        '  2. COMPLETE SUBJECT & INGREDIENT INDEX ACROSS ALL INDIVIDUAL PRESCRIPTIONS:'
    ]
    for label, cnt in sorted(topic_counts.items()):
        out.append(f'     * {label:74s} : {cnt:4d} prescriptions ({cnt/max(len(micro_recipes),1)*100:5.1f}%)')
    out.append('=' * 94)

    rep_path = repo_root / 'reports' / '38_micro_recipe_index_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
