#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
35_trigram_benchmark_and_5col_master.py

Выполняет две задачи на базе реконструированных корпусов (V170, V172, V173):
  1. 3-Gram Latin Recipe-Template Benchmark against 15th–16th c. Incunabula:
     проверяет частоту трёхсловных латинских цепочек из V173 (напр. 'coque in vase',
     'da in aquam', 'purus et calidus', 'recipe et coque') в реальных книгах XV–XVI вв.
     против случайных троек тех же слов (Null Baseline, Lift & Z-score);
  2. Генерация единого 5-колоночного мастер-файла VOYNICH_FIVE_COLUMN_MASTER_v174.txt:
     Locus | Raw EVA | 15th-c. Latin-German (V173) | Glossed Analysis (V170) | Fluent Russian (V172).

Usage:
  python scripts/35_trigram_benchmark_and_5col_master.py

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

CORE_LATIN_WORDS = {
    'recipe', 'misce', 'coque', 'bulliat', 'tere', 'praepara', 'adde', 'da', 'fiat',
    'herbam', 'herbae', 'radicem', 'folium', 'florem', 'flores', 'aquam', 'aqua',
    'decoctionem', 'pulverem', 'partem', 'species', 'substantiam', 'vas', 'vase',
    'ollam', 'olla', 'in', 'et', 'cum', 'purus', 'siccus', 'calidus', 'subtiliter',
    'bene', 'est', 'item', 'odoris', 'utilis', 'succum', 'dilutam', 'pondere'
}

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    v170_path = repo_root / 'VOYNICH_FULL_TRANSLATED_CLEAN_v170.txt'
    v172_path = repo_root / 'VOYNICH_READABLE_TREATISE_v172.txt'
    v173_path = repo_root / 'VOYNICH_ORIGINAL_LATIN_TREATISE_v173.txt'
    zl_path = Path(r'C:\Users\Andrey\Downloads\voynich\ZL_ivtff_2b.txt')
    if not zl_path.exists():
        zl_path = repo_root.parent / 'voynich' / 'ZL_ivtff_2b.txt'
    book_root = Path(r'C:\Users\Andrey\Downloads\voynich\book')

    if not (v170_path.exists() and v172_path.exists() and v173_path.exists()):
        print('Error: V170, V172 or V173 files not found.')
        sys.exit(1)

    # 1. Загружаем все слои по локусам для сборки 5-колоночного мастер-текста
    eva_lines = {}
    if zl_path.exists():
        for line in zl_path.read_text(encoding='utf-8', errors='ignore').splitlines():
            m = re.match(r'^<([^>]+)>\s*(.*)$', line)
            if m:
                clean = re.sub(r'<!.*?>|<[^>]*>|\[([^:\]]+):[^\]]+\]|\{([^}]*)\}|@\d+;|[?!*]', r'\1\2', m.group(2))
                eva_lines[m.group(1)] = ' '.join(w.strip().lower() for w in re.split(r'[.,\s]+', clean) if w.strip())

    v170_map = {}
    v170_order = []
    for line in v170_path.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', line.strip())
        if m:
            v170_map[m.group(1)] = m.group(2)
            v170_order.append(m.group(1))

    v172_map = {}
    for line in v172_path.read_text(encoding='utf-8').splitlines():
        if '|' in line:
            loc, txt = [x.strip() for x in line.split('|', 1)]
            v172_map[loc] = txt

    v173_map = {}
    trigram_counts = Counter()
    all_lat_tokens = []

    for line in v173_path.read_text(encoding='utf-8').splitlines():
        if '|' not in line:
            continue
        loc, txt = [x.strip() for x in line.split('|', 1)]
        v173_map[loc] = txt
        clean = re.sub(r'[^a-z\s]', ' ', txt.lower())
        lat_only = [w for w in clean.split() if w in CORE_LATIN_WORDS]
        all_lat_tokens.extend(lat_only)
        for i in range(len(lat_only) - 2):
            tg = (lat_only[i], lat_only[i + 1], lat_only[i + 2])
            if len(set(tg)) >= 2:
                trigram_counts[tg] += 1

    # Собираем 5-колоночный мастер-файл V174
    master_lines = [
        'LOCUS\tRAW_EVA\tLATIN_GERMAN_15C_V173\tGLOSSED_MORPH_V170\tFLUENT_RUSSIAN_V172'
    ]
    for loc in v170_order:
        ev = eva_lines.get(loc, '')
        lt = v173_map.get(loc, '')
        gl = v170_map.get(loc, '')
        ru = v172_map.get(loc, '')
        master_lines.append(f'{loc}\t{ev}\t{lt}\t{gl}\t{ru}')

    v174_path = repo_root / 'VOYNICH_FIVE_COLUMN_MASTER_v174.txt'
    v174_path.write_text('\n'.join(master_lines) + '\n', encoding='utf-8')

    # 2. Бенчмарк 3-словных латинских цепочек из V173 против 186 книг XV–XVI вв.
    top_trigrams = [tg for tg, cnt in trigram_counts.most_common(30) if cnt >= 4]
    null_trigrams = []
    while len(null_trigrams) < len(top_trigrams):
        t1, t2, t3 = random.choice(all_lat_tokens), random.choice(all_lat_tokens), random.choice(all_lat_tokens)
        ntg = (t1, t2, t3)
        if len(set(ntg)) >= 2 and ntg not in trigram_counts:
            null_trigrams.append(ntg)

    real_tg_hits = Counter()
    null_tg_hits = Counter()
    books_scanned = 0

    if book_root.exists():
        for fp in book_root.rglob('*.txt'):
            raw = fp.read_text(encoding='utf-8', errors='ignore').lower()
            if len(raw) < 5000:
                continue
            books_scanned += 1
            norm_txt = ' ' + re.sub(r'[^a-z]+', ' ', raw) + ' '
            for tg in top_trigrams:
                if f' {tg[0]} {tg[1]} {tg[2]} ' in norm_txt:
                    real_tg_hits[tg] += 1
            for ntg in null_trigrams:
                if f' {ntg[0]} {ntg[1]} {ntg[2]} ' in norm_txt:
                    null_tg_hits[ntg] += 1

    mean_real = sum(real_tg_hits[tg] for tg in top_trigrams) / max(len(top_trigrams), 1)
    mean_null = sum(null_tg_hits[ntg] for ntg in null_trigrams) / max(len(null_trigrams), 1)
    lift = mean_real / max(mean_null, 0.001)
    sd_null = math.sqrt(sum((null_tg_hits[ntg] - mean_null) ** 2 for ntg in null_trigrams) / max(len(null_trigrams), 1))
    z_tg = (mean_real - mean_null) / max(sd_null / math.sqrt(len(top_trigrams)), 0.05)

    out = [
        '=' * 94,
        f'  35 — 3-GRAM LATIN RECIPE BENCHMARK ({books_scanned} BOOKS) & 5-COLUMN MASTER EDITION (V174)',
        '=' * 94,
        f'  Generated 5-Column Master File : {v174_path.name} ({len(v170_order):,} aligned lines)\n',
        '  1. 3-WORD LATIN PHRASE COLLOCATION BENCHMARK (15th–16th C. INCUNABULA):',
        f'     * Reconstructed V173 Latin Trigrams (N={len(top_trigrams)}) : Mean attestation = {mean_real:.2f} books / 3-gram',
        f'     * Shuffled Same-Lexicon Null 3-Grams (N={len(null_trigrams)}) : Mean attestation = {mean_null:.2f} books / 3-gram',
        f'     * 3-Gram Syntax Lift = {lift:.2f}x | Z-score vs Random Word Order = {z_tg:+.2f}\n',
        '     Attested 3-Word Latin Formulas from V173:'
    ]
    attested_tgs = [tg for tg in sorted(top_trigrams, key=lambda x: -real_tg_hits[x]) if real_tg_hits[tg] > 0]
    for tg in attested_tgs[:12]:
        phr = f'"{tg[0]} {tg[1]} {tg[2]}"'
        out.append(f'       - {phr:28s} : V173 freq={trigram_counts[tg]:3d}x | Attested in {real_tg_hits[tg]:2d} / {books_scanned} books')

    out.extend([
        '\n  2. SAMPLE 5-COLUMN ALIGNMENT FROM VOYNICH_FIVE_COLUMN_MASTER_v174.txt (f1r.8 & f107r.4):'
    ])
    for sample_loc in ('f1r.8,+P0', 'f107r.4,+P0', 'f116r.1,@P0'):
        if sample_loc in v170_map:
            out.append(
                f'     * [{sample_loc}]\n'
                f'       1) EVA   : {eva_lines.get(sample_loc, "")}\n'
                f'       2) LAT15 : {v173_map.get(sample_loc, "")}\n'
                f'       3) GLOSS : {v170_map.get(sample_loc, "")}\n'
                f'       4) RUS   : {v172_map.get(sample_loc, "")}'
            )
    out.append('=' * 94)

    rep_path = repo_root / 'reports' / '35_trigram_and_5col_master_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
