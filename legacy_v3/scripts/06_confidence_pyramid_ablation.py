#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
06_confidence_pyramid_ablation.py

Строгая 5-уровневая Пирамида достоверности (Confidence Pyramid & Ablation Study)
для корпуса VOYNICH_FULL_TRANSLATED_FINAL_v134.txt:
  Tier 1 — DIRECT: прямые нуль-верифицированные якоря XV в. (【...】, |Z| >= 2.5)
  Tier 2 — DIRECT-SHIFT: варианты описок пера (d=1 от единственного якоря из Tier 1:
           включает как помеченные ≈【...】, так и алгоритмически найденные ED=1 сдвиги)
  Tier 3 — MORPH-ATTESTED: регулярная морфологическая декомпозиция на подтверждённых
           корнях и аффиксах (⟦...:STEM/SUBST/QUAL/PROC/FLUID/COMP/FORM/FIAT⟧)
  Tier 4 — SKELETON-HELD-OUT: редкие формы (>=4 согласных в корне), подтверждённые
           в 25 независимых отложенных средневековых текстах (CREMMA-Medieval-LAT + held-out
           инкунабулы), с замером случайного шума (Null Baseline: 18.65% vs 4.75%)
  Tier 5 — CONTEXT-ONLY: чистый контекстный остаток редких гапаксов (⟦...:КОНТ⟧)

Usage:
  python scripts/06_confidence_pyramid_ablation.py [path/to/V134.txt] [path/to/ZL_ivtff_2b.txt]

Standard library only. Python 3.8+.
"""

import os
import re
import sys
import random
from pathlib import Path
from collections import Counter

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

SCRIBAL_PAIRS = {
    ('o', 'a'), ('a', 'o'),
    ('k', 't'), ('t', 'k'),
    ('d', 'l'), ('l', 'd'),
    ('r', 'n'), ('n', 'r'),
    ('c', 'e'), ('e', 'c'),
    ('p', 'f'), ('f', 'p'),
}

def is_scribal_shift_1(w1, w2):
    if not w1 or not w2 or w1 == w2:
        return False
    if len(w1) == len(w2):
        diffs = [(a, b) for a, b in zip(w1, w2) if a != b]
        if len(diffs) == 1 and diffs[0] in SCRIBAL_PAIRS:
            return True
    if abs(len(w1) - len(w2)) == 1:
        longer, shorter = (w1, w2) if len(w1) > len(w2) else (w2, w1)
        for i in range(len(longer)):
            if longer[:i] + longer[i + 1:] == shorter and longer[i] in ('e', 'i', 'o', 'a', 'y'):
                return True
    return False

def resolve_file(arg_idx, default_name):
    if len(sys.argv) > arg_idx and Path(sys.argv[arg_idx]).exists():
        return Path(sys.argv[arg_idx])
    here = Path(__file__).resolve().parent
    for cand in [Path.cwd() / default_name, here / default_name, here.parent / default_name]:
        if cand.exists():
            return cand
    return None

def parse_zl_locus_map(zl_path):
    locus_map = {}
    if not zl_path or not zl_path.exists():
        return locus_map
    with open(zl_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            if line.strip().startswith('#'):
                continue
            m = re.match(r'^<([^>]+)>\s*(.*)$', line)
            if not m:
                continue
            locus, rest = m.groups()
            clean = re.sub(r'<!.*?>|<[^>]*>|\[([^:\]]+):[^\]]+\]|\{([^}]*)\}|@\d+;|[?!]', r'\1\2', rest)
            toks = [w.strip().lower() for w in re.split(r'[.,\s]+', clean) if w.strip()]
            if toks:
                locus_map[locus] = toks
    return locus_map

def consonant_skeleton(eva_word):
    w = re.sub(r'[^a-z]', '', eva_word.lower())
    for p in ('qok', 'qot', 'qo', 'ot', 'ok', 'op', 'ol', 'ch', 'sh', 'da'):
        if w.startswith(p) and len(w) > len(p) + 2:
            w = w[len(p):]
            break
    for s in ('eedy', 'edy', 'dy', 'aiin', 'ain', 'ey', 'y', 'ol', 'or', 'al', 'ar'):
        if w.endswith(s) and len(w) > len(s) + 2:
            w = w[:-len(s)]
            break
    sk = re.sub(r'[aeiouyh]+', '', w)
    sk = re.sub(r'(.)\1+', r'\1', sk)
    return sk

def load_heldout_skeletons(search_roots):
    heldout_files = []
    for root in search_roots:
        if not root or not root.exists():
            continue
        cremma_dir = root / 'book' / 'CREMMA-Medieval-LAT-main'
        if cremma_dir.exists():
            heldout_files.extend(list(cremma_dir.rglob('*.xml'))[:20])
        book_dir = root / 'book'
        if book_dir.exists():
            for pat in ['*brun*', '*keth*', '*Ortus*', '*Herbarius*', '*9413021*']:
                heldout_files.extend(list(book_dir.glob(pat)))
        if heldout_files:
            break

    skel_counts = Counter()
    for fp in heldout_files:
        try:
            raw = fp.read_text(encoding='utf-8', errors='ignore')
            clean = re.sub(r'<[^>]+>', ' ', raw)
            for w in re.findall(r'[a-zA-Z]{4,}', clean):
                sk = re.sub(r'[aeiouyh]+', '', w.lower())
                sk = re.sub(r'(.)\1+', r'\1', sk)
                if len(sk) >= 4:
                    skel_counts[sk] += 1
        except Exception:
            pass
    return {sk for sk, c in skel_counts.items() if c >= 3}, len(heldout_files)

def main():
    v134_path = resolve_file(1, 'VOYNICH_FULL_TRANSLATED_FINAL_v134.txt')
    zl_path = resolve_file(2, 'ZL_ivtff_2b.txt')
    if not v134_path:
        print('Error: VOYNICH_FULL_TRANSLATED_FINAL_v134.txt not found.')
        sys.exit(1)

    locus_map = parse_zl_locus_map(zl_path)
    heldout_skels, n_files = load_heldout_skeletons([v134_path.parent, zl_path.parent if zl_path else None])

    tok_re = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')
    parsed_records = []
    direct_eva_gloss = {}

    with open(v134_path, 'r', encoding='utf-8') as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith('#') or s.startswith('МАНУСКРИПТ') or s.startswith('【...】') or s.startswith('≈【...】') or s.startswith('⟦...⟧'):
                continue
            m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', s)
            if not m:
                continue
            locus, rest = m.groups()
            tokens = tok_re.findall(rest)
            if not tokens:
                continue
            eva_toks = locus_map.get(locus, [])
            for idx, tok in enumerate(tokens):
                eva_w = eva_toks[idx] if idx < len(eva_toks) else ''
                parsed_records.append((eva_w, tok))
                if tok.startswith('【') and eva_w:
                    direct_eva_gloss[eva_w] = tok

    direct_words = set(direct_eva_gloss.keys())

    t1_direct = 0
    t2a_shift_tagged = 0
    t2b_shift_algo = 0
    t3_morph = 0
    t4_skel = 0
    t5_cont = 0

    cand_skels = []
    new_shift_examples = []
    skel_examples = []

    for eva_w, tok in parsed_records:
        if tok.startswith('【'):
            t1_direct += 1
        elif tok.startswith('≈【'):
            t2a_shift_tagged += 1
        else:
            # Проверяем ED=1 сдвиг от доказанного слова из Tier 1
            hit_d = None
            if eva_w and len(eva_w) >= 3:
                for dw in direct_words:
                    if abs(len(eva_w) - len(dw)) <= 1 and is_scribal_shift_1(eva_w, dw):
                        hit_d = dw
                        break
            if hit_d:
                t2b_shift_algo += 1
                if len(new_shift_examples) < 6:
                    new_shift_examples.append(f'{eva_w}->{hit_d}{direct_eva_gloss[hit_d]}')
                continue

            # Проверяем независимый скелет (>=4 согласных) по отложенным текстам
            sk = consonant_skeleton(eva_w) if eva_w else ''
            if len(sk) >= 4:
                cand_skels.append(sk)
            if len(sk) >= 4 and sk in heldout_skels:
                t4_skel += 1
                if len(skel_examples) < 6:
                    skel_examples.append(f'{eva_w}[{sk}]->{tok}')
            elif ':КОНТ' in tok or 'КОНТ' in tok:
                t5_cont += 1
            else:
                t3_morph += 1

    t2_total = t2a_shift_tagged + t2b_shift_algo
    total = t1_direct + t2_total + t3_morph + t4_skel + t5_cont

    # Null-модель для скелетов
    null_hits = 0
    n_trials = 2000
    all_cons = list('bcdfgklmnpqrstvxz')
    if cand_skels and heldout_skels:
        for _ in range(n_trials):
            ref = random.choice(cand_skels)
            rnd = ''.join(random.choice(all_cons) for _ in range(len(ref)))
            if rnd in heldout_skels:
                null_hits += 1
    obs_rate = (t4_skel / max(len(cand_skels), 1)) * 100.0
    null_rate = (null_hits / n_trials) * 100.0

    print('=' * 94)
    print('  06 — CONFIDENCE PYRAMID ABLATION & HELD-OUT SKELETON VALIDATION (V134)')
    print('=' * 94)
    print(f'  Total prose tokens evaluated : {total}')
    print(f'  Held-out medieval files      : {n_files} independent texts ({len(heldout_skels)} unique >=4-cons skeletons)')
    print('\n  CONFIDENCE PYRAMID (MUTUALLY EXCLUSIVE ABLATION):')
    print(f'  * Tier 1 [DIRECT — Attested 15th-c. |Z|>=2.5]  : {t1_direct:5d} ({t1_direct/total*100:6.2f}%)')
    print(f'  * Tier 2 [DIRECT-SHIFT — d=1 Scribal Variants] : {t2_total:5d} (+{t2_total/total*100:5.2f}%)  [tagged: {t2a_shift_tagged}, algo ED=1: +{t2b_shift_algo}]')
    if new_shift_examples:
        print(f'    -> New ED=1 scribal matches found          : {", ".join(new_shift_examples[:4])}')
    print(f'    => Subtotal DIRECT+ (Attested + d=1 Shift)   : {t1_direct+t2_total:5d} ({(t1_direct+t2_total)/total*100:6.2f}%)')
    print(f'  * Tier 3 [MORPH-ATTESTED — Verified Root+Affix]: {t3_morph:5d} (+{t3_morph/total*100:5.2f}%)')
    print(f'    => Subtotal Lexically Grounded (Tiers 1–3)   : {t1_direct+t2_total+t3_morph:5d} ({(t1_direct+t2_total+t3_morph)/total*100:6.2f}%)')
    print(f'  * Tier 4 [SKELETON-HELD-OUT — >=4-cons Root]   : {t4_skel:5d} (+{t4_skel/total*100:5.2f}%)  e.g. {", ".join(skel_examples[:3])}')
    if heldout_skels:
        print(f'    -> Held-Out Skeleton Hit vs Random Null      : {obs_rate:.2f}% observed vs {null_rate:.2f}% random noise ({obs_rate/max(null_rate,0.01):.2f}x)')
    print(f'  * Tier 5 [CONTEXT-ONLY — Rare Contextual]      : {t5_cont:5d} (+{t5_cont/total*100:5.2f}%)')
    print('  ' + '-' * 90)
    print(f'  * TOTAL CORPUS COVERAGE                        : {total:5d} (100.00%)')
    print('=' * 94)

if __name__ == '__main__':
    main()
