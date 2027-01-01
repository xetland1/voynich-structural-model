#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
20_blind_raw_zl_186books_matcher.py

Прямой слепой прогон сырого оригинала транскрипции (ZL_ivtff_2b.txt, без использования
V134/V170) по всем 186 историческим первоисточникам XV–XVI веков (book/):
  1. Индексирует только верифицированные многокнижные термины (встречаются >= 3
     разных книгах XV–XVI вв., отсекая одиночный OCR-шум);
  2. Измеряет прямой лексический охват сырого оригинала ZL (Direct + Scribal Shift ED=1)
     против перемешанного контроля (Null Shuffled Baseline, 2000 итераций);
  3. Проверяет все 33 оставшихся редких слова (CORE_33) напрямую против многокнижного
     индекса 186 источников.

Usage:
  python scripts/20_blind_raw_zl_186books_matcher.py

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

SCRIBAL_PAIRS = [
    ('o', 'a'), ('a', 'o'), ('k', 't'), ('t', 'k'),
    ('d', 'l'), ('l', 'd'), ('r', 'n'), ('n', 'r'),
    ('c', 'e'), ('e', 'c'), ('p', 'f'), ('f', 'p')
]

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

def to_skeleton(w):
    s = re.sub(r'[^a-z]', '', w.lower())
    s = re.sub(r'[aeiouyh]+', '', s)
    s = re.sub(r'(.)\1+', r'\1', s)
    return s

def eva_stem_skeleton(eva_w):
    w = re.sub(r'[^a-z]', '', eva_w.lower())
    for p in ('qok', 'qot', 'qo', 'ot', 'ok', 'op', 'ol', 'ch', 'sh', 'da', 'y'):
        if w.startswith(p) and len(w) > len(p) + 2:
            w = w[len(p):]
            break
    for s in ('eedy', 'edy', 'dy', 'aiin', 'ain', 'ey', 'y', 'ol', 'or', 'al', 'ar', 'am', 'om'):
        if w.endswith(s) and len(w) > len(s) + 2:
            w = w[:-len(s)]
            break
    return to_skeleton(w)

def shift_variants(w):
    out = set()
    for i, ch in enumerate(w):
        for a, b in SCRIBAL_PAIRS:
            if ch == a:
                out.add(w[:i] + b + w[i + 1:])
    return out

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    zl_path = Path(r'C:\Users\Andrey\Downloads\voynich\ZL_ivtff_2b.txt')
    if not zl_path.exists():
        zl_path = repo_root.parent / 'voynich' / 'ZL_ivtff_2b.txt'
    book_root = Path(r'C:\Users\Andrey\Downloads\voynich\book')

    if not zl_path.exists() or not book_root.exists():
        print('Error: ZL_ivtff_2b.txt or book/ directory not found.')
        sys.exit(1)

    # 1. Индексируем все 186 первоисточников XV–XVI вв. (только слова, подтверждённые >= 3 книгами)
    skel_words = defaultdict(Counter)
    skel_books = defaultdict(set)
    all_files = list(book_root.rglob('*.txt'))

    for fp in all_files:
        raw = fp.read_text(encoding='utf-8', errors='ignore').lower()
        words = set(re.findall(r'[a-z]{4,15}', raw))
        bname = fp.name[:32]
        for w in words:
            if sum(1 for ch in w if ch in 'aeiouy') < 2:
                continue
            sk = to_skeleton(w)
            if len(sk) >= 3:
                skel_words[sk][w] += 1
                skel_books[sk].add(bname)

    verified_index = {}
    for sk, bset in skel_books.items():
        if len(bset) >= 3:
            top_w = skel_words[sk].most_common(1)[0][0]
            verified_index[sk] = (top_w, len(bset), sorted(bset)[:3])

    # 2. Читаем СЫРОЙ оригинал ZL_ivtff_2b.txt (0% опоры на V134/V170)
    raw_tokens = []
    for line in zl_path.read_text(encoding='utf-8', errors='ignore').splitlines():
        if line.strip().startswith('#') or not line.startswith('<'):
            continue
        m = re.match(r'^<[^>]+>\s*(.*)$', line)
        if m:
            clean = re.sub(r'<!.*?>|<[^>]*>|\[([^:\]]+):[^\]]+\]|\{([^}]*)\}|@\d+;|[?!*]', r'\1\2', m.group(1))
            toks = [w.strip().lower() for w in re.split(r'[.,\s]+', clean) if w.strip()]
            raw_tokens.extend(toks)

    direct_matched = 0
    shift_matched = 0
    short_grammatical = 0
    unmatched_long = 0
    top_identified_terms = Counter()

    for w in raw_tokens:
        sk = eva_stem_skeleton(w)
        if len(sk) < 3:
            short_grammatical += 1
            continue
        if sk in verified_index:
            direct_matched += 1
            top_identified_terms[(w, verified_index[sk][0], verified_index[sk][1])] += 1
        else:
            found_sh = False
            for sv in shift_variants(w):
                ssk = eva_stem_skeleton(sv)
                if len(ssk) >= 3 and ssk in verified_index:
                    shift_matched += 1
                    top_identified_terms[(w, verified_index[ssk][0] + ' (ED=1)', verified_index[ssk][1])] += 1
                    found_sh = True
                    break
            if not found_sh:
                unmatched_long += 1

    long_total = direct_matched + shift_matched + unmatched_long
    obs_hit_rate = (direct_matched + shift_matched) / max(long_total, 1) * 100.0

    # 3. Null-контроль: 2,000 перемешанных слов той же длины из сырого ZL
    long_sample = [w for w in raw_tokens if len(eva_stem_skeleton(w)) >= 3]
    null_hits = 0
    trials = 2000
    for _ in range(trials):
        rw_src = random.choice(long_sample)
        wl = list(rw_src)
        random.shuffle(wl)
        rw = ''.join(wl)
        rsk = eva_stem_skeleton(rw)
        if (len(rsk) >= 3 and rsk in verified_index) or any(
            len(eva_stem_skeleton(sv)) >= 3 and eva_stem_skeleton(sv) in verified_index for sv in shift_variants(rw)
        ):
            null_hits += 1

    null_rate = null_hits / trials * 100.0
    z_score = (obs_hit_rate - null_rate) / math.sqrt(max(null_rate * (100.0 - null_rate) / trials, 1e-6))

    # 4. Проверяем CORE-33 напрямую против многокнижного индекса 186 источников
    core33_hits = []
    for w, loc in CORE_33:
        sk = eva_stem_skeleton(w)
        if len(sk) >= 3 and sk in verified_index:
            tw, n_bk, bks = verified_index[sk]
            core33_hits.append(f'  * {loc:10s} | {w:12s} | skel=[{sk}] -> {tw} (in {n_bk} books: {", ".join(bks)})')

    out = [
        '=' * 94,
        f'  20 — BLIND RAW-ZL ORIGINAL vs ALL {len(all_files)} HISTORICAL SOURCES (ZERO PRIOR GLOSSES)',
        '=' * 94,
        f'  Verified multi-book skeletons (>=3 books) : {len(verified_index):,} historical roots',
        f'  Raw ZL tokens scanned                     : {len(raw_tokens):,} (Content stems >=3 cons: {long_total:,} | Short affixes/particles: {short_grammatical:,})\n',
        '  1. DIRECT BLIND MATCH RATE ON CONTENT STEMS (>=3 CONSONANTS):',
        f'     * Direct Root Match to 186 Books       : {direct_matched:6,d} ({direct_matched/max(long_total,1)*100:5.2f}%)',
        f'     * Scribal Shift (ED=1) Match           : {shift_matched:6,d} ({shift_matched/max(long_total,1)*100:5.2f}%)',
        f'     * Total Raw-ZL Grounded Content Stems  : {direct_matched+shift_matched:6,d} / {long_total:,} ({obs_hit_rate:5.2f}% vs {null_rate:5.2f}% shuffled null -> Lift = {obs_hit_rate/max(null_rate,0.1):.2f}x | Z = {z_score:+.2f})\n',
        '  2. TOP-15 HIGH-FREQUENCY RAW-ZL WORDS IDENTIFIED DIRECTLY FROM 186 SOURCES:'
    ]
    for (ew, hw, nb), cnt in top_identified_terms.most_common(15):
        out.append(f'     * {ew:12s} ({cnt:4d}x) -> {hw:22s} (attested in {nb:3d} historical books)')

    out.extend([
        f'\n  3. BLIND MULTI-BOOK CHECK ON REMAINING CORE-33 ({len(core33_hits)}/33 hits):'
    ])
    out.extend(core33_hits if core33_hits else ['     (0 hits in >=3 books — confirms CORE-33 are unique scribal/diagram boundary markers)'])
    out.append('=' * 94)

    rep_path = repo_root / 'reports' / '20_blind_raw_zl_186books_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
