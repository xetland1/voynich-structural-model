#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
14_deep_structural_validation_suite.py

Проверка трёх макро-структурных гипотез о содержании и происхождении MS 408
по всем 186 историческим источникам XV–XVI веков (book/ + подпапки):
  1. Физико-химическая логика рецептов (Heat-to-Substrate Coupling):
     сравнение интенсивности огня (-ee-/-eee- и кипячения) для жёсткого сырья
     (корни, смолы, известь) против деликатного сырья (цветки, листья) с 500 шаффлами;
  2. Сквозной производственный конвейер (Cross-Section Pipeline Linking):
     проверка преемственности формул 'орган + среда + процесс' между Травником (f1–f66),
     Аптекой (f87–f102) и Сводными рецептами (f103–f116) против случайного шума;
  3. Пораздельная карта «Рабочего стола автора» (6 разделов MS 408 x все 186 книг):
     определение доминирующих первоисточников для каждого раздела кодекса.

Usage:
  python scripts/14_deep_structural_validation_suite.py

Standard library only. Python 3.8+.
"""

import re
import sys
import math
import random
from pathlib import Path
from collections import Counter, defaultdict

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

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

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    v134_path = repo_root / 'VOYNICH_FULL_TRANSLATED_FINAL_v134.txt'
    zl_path = Path(r'C:\Users\Andrey\Downloads\voynich\ZL_ivtff_2b.txt')
    if not zl_path.exists():
        zl_path = repo_root.parent / 'voynich' / 'ZL_ivtff_2b.txt'
    book_root = Path(r'C:\Users\Andrey\Downloads\voynich\book')

    if not v134_path.exists() or not zl_path.exists():
        print('Error: V134 or ZL_ivtff_2b.txt not found.')
        sys.exit(1)

    locus_map = parse_zl_locus_map(zl_path)
    tok_re = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')

    line_records = []
    sec_eva_words = defaultdict(Counter)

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
        low = rest.lower()

        for w in eva_toks:
            sec_eva_words[sec][w] += 1

        has_hard = any(k in low for k in ('корень', 'radix', 'извест', 'calx', 'камень', 'calculum', 'папоротник', 'filicis', 'каперс', 'capparis', 'орех', 'haselnus'))
        has_delicate = any(k in low for k in ('цветок', 'flos', 'лист', 'folium', 'венерин_волос', 'capillorum'))
        high_heat_cnt = sum(1 for w in eva_toks if 'ee' in w) + sum(1 for k in ('кипяти', 'bulliat', 'сгущает', 'firmat', 'отжатый', 'getruckt') if k in low)

        tags = set()
        for k, tag in [
            ('корень', 'ROOT'), ('цветок', 'FLOWER'), ('лист', 'LEAF'),
            ('жидкость', 'AQUA'), ('настой', 'INFUSION'), ('отвар', 'DECOCT'),
            ('вари', 'BOIL'), ('смешай', 'MIX'), ('сосуд', 'VESSEL'),
            ('мелко', 'FINE'), ('хорошо', 'BENE'), ('порошок', 'PULVIS')
        ]:
            if k in low:
                tags.add(tag)

        line_records.append((sec, locus, has_hard, has_delicate, high_heat_cnt / max(len(eva_toks), 1), frozenset(tags)))

    # --- ТЕСТ 1: ФИЗИКО-ХИМИЧЕСКАЯ ЛОГИКА (ЖЁСТКОЕ СЫРЬЁ vs ДЕЛИКАТНОЕ СЫРЬЁ) ---
    hard_heats = [r[4] for r in line_records if r[2] and not r[3]]
    del_heats = [r[4] for r in line_records if r[3] and not r[2]]
    mean_hard = sum(hard_heats) / max(len(hard_heats), 1)
    mean_del = sum(del_heats) / max(len(del_heats), 1)
    obs_diff = mean_hard - mean_del

    pool = hard_heats + del_heats
    n_h = len(hard_heats)
    null_diffs = []
    for _ in range(500):
        sh = pool[:]
        random.shuffle(sh)
        null_diffs.append(sum(sh[:n_h]) / max(n_h, 1) - sum(sh[n_h:]) / max(len(sh) - n_h, 1))
    m_nd = sum(null_diffs) / len(null_diffs)
    sd_nd = math.sqrt(sum((x - m_nd) ** 2 for x in null_diffs) / len(null_diffs))
    z_chem = (obs_diff - m_nd) / max(sd_nd, 1e-9)

    # --- ТЕСТ 2: СКВОЗНОЙ ПРОИЗВОДСТВЕННЫЙ КОНВЕЙЕР (HERBAL/PHARMA -> RECIPES) ---
    early_triples = Counter(r[5] for r in line_records if r[0] in ('1_HERBAL', '5_PHARMA') and len(r[5]) >= 3)
    recipe_triples = Counter(r[5] for r in line_records if r[0] == '6_RECIPES' and len(r[5]) >= 3)

    shared_triples = set(early_triples.keys()) & set(recipe_triples.keys())
    shared_coverage = sum(recipe_triples[t] for t in shared_triples) / max(sum(recipe_triples.values()), 1) * 100.0

    all_tags_pool = [t for r in line_records if r[0] == '6_RECIPES' for t in r[5]]
    null_covs = []
    rec_lengths = [len(r[5]) for r in line_records if r[0] == '6_RECIPES' and len(r[5]) >= 3]
    for _ in range(300):
        sh_tags = all_tags_pool[:]
        random.shuffle(sh_tags)
        idx = 0
        hits = 0
        for L in rec_lengths:
            cand = frozenset(sh_tags[idx:idx + L])
            idx += L
            if cand in early_triples:
                hits += 1
        null_covs.append(hits / max(len(rec_lengths), 1) * 100.0)
    m_nc = sum(null_covs) / len(null_covs)
    sd_nc = math.sqrt(sum((x - m_nc) ** 2 for x in null_covs) / len(null_covs))
    z_pipe = (shared_coverage - m_nc) / max(sd_nc, 1e-9)

    top_pipelines = sorted(shared_triples, key=lambda t: -(early_triples[t] + recipe_triples[t]))[:6]

    # --- ТЕСТ 3: ПОРАЗДЕЛЬНАЯ КАРТА "РАБОЧЕГО СТОЛА АВТОРА" ПО ВСЕМ 186 КНИГАМ ---
    sec_skels = defaultdict(set)
    for sec, wcnt in sec_eva_words.items():
        for w, c in wcnt.items():
            if c >= 2:
                st = re.sub(r'^(qok|qot|qo|ot|ok|op|ol|ch|sh|da)', '', w)
                st = re.sub(r'(eedy|edy|dy|aiin|ain|ey|y|ol|or|al|ar)$', '', st)
                sk = re.sub(r'(.)\1+', r'\1', re.sub(r'[aeiouyh]+', '', st))
                if len(sk) >= 4:
                    sec_skels[sec].add(sk)

    sec_top_books = defaultdict(list)
    scanned_books = 0
    if book_root.exists():
        all_books = [p for p in book_root.rglob('*.txt') if p.stat().st_size > 20000]
        for fp in all_books:
            raw = fp.read_text(encoding='utf-8', errors='ignore').lower()
            words = [w for w in re.findall(r'[a-z]{5,15}', raw) if sum(1 for ch in w if ch in 'aeiouy') >= 2]
            if len(words) < 1500:
                continue
            scanned_books += 1
            b_skels = {re.sub(r'(.)\1+', r'\1', re.sub(r'[aeiouyh]+', '', w)) for w in words}
            b_skels = {s for s in b_skels if len(s) >= 4}
            norm_factor = len(words) / 10000.0
            for sec in sorted(sec_skels.keys()):
                overlap = len(sec_skels[sec] & b_skels) / max(norm_factor, 1.0)
                sec_top_books[sec].append((overlap, fp.name[:36]))

    out = [
        '=' * 94,
        f'  14 — DEEP STRUCTURAL VALIDATION ACROSS ALL {scanned_books} HISTORICAL BOOKS (MS 408)',
        '=' * 94,
        '  1. HISTORICAL CHEMISTRY & HEAT-TO-SUBSTRATE COUPLING (500 SHUFFLES):',
        f'     * Hard Substrates (Roots / Lime / Minerals, N={len(hard_heats)}) : High-Heat Index = {mean_hard*100:.2f}%',
        f'     * Delicate Substrates (Flowers / Leaves, N={len(del_heats)})    : High-Heat Index = {mean_del*100:.2f}%',
        f'     * Thermal Contrast Lift = {mean_hard/max(mean_del,0.001):.2f}x | Z-score vs Random = {z_chem:+.2f}\n',
        '  2. CROSS-SECTION PRODUCTION PIPELINE (HERBAL/PHARMA -> RECIPES, 300 SHUFFLES):',
        f'     * Multi-stage Recipe Formulas Reused in RECIPES : {shared_coverage:.2f}% vs {m_nc:.2f}% random null -> Lift = {shared_coverage/max(m_nc,0.1):.2f}x | Z = {z_pipe:+.2f}',
        '     * Top Cross-Section Workflows:'
    ]
    for tp in top_pipelines:
        out.append(f'       - {" + ".join(sorted(tp)):44s} (Herbal/Pharma: {early_triples[tp]:2d}x -> Recipes: {recipe_triples[tp]:2d}x)')

    out.append(f'\n  3. SECTION-BY-SECTION "AUTHOR\'S WORKBENCH" AFFINITY (ACROSS {scanned_books} BOOKS):')
    for sec in sorted(sec_top_books.keys()):
        top3 = sorted(sec_top_books[sec], reverse=True)[:3]
        top_str = ' | '.join(f'{name} ({sc:.2f}/10k)' for sc, name in top3)
        out.append(f'     * {sec:15s} -> {top_str}')
    out.append('=' * 94)

    rep_path = repo_root / 'reports' / '14_deep_structural_validation_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
