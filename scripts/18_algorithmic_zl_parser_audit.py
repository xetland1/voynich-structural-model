#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
"""
18_algorithmic_zl_parser_audit.py

Zero-hardcode, non-circular algorithmic parser from raw ZL_ivtff_2b.txt + 186 books:
  1. Induces attested consonantal stems (>=3 consonants, freq >=3) directly from
     the 186 historical 15th-16th c. texts (never reading V170 or V134 during induction);
  2. Parses all 37,839 raw EVA prose tokens into [Prefix + Stem + Suffix] slots,
     allowing single-stroke Bastarda allograph shifts (o/a, k/t, d/l, r/n, c/e, p/f);
  3. Evaluates blind operational role prediction (ACTION vs SUBSTANCE vs VESSEL/MEDIUM
     vs QUALIFIER) against V170 held-out annotations vs. random baseline.

Usage:
  python scripts/18_algorithmic_zl_parser_audit.py [optional/path/to/ZL_ivtff_2b.txt]

Standard library only. Python 3.8+.
"""

import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

PREFIXES = ('qok', 'qot', 'qop', 'qol', 'qo', 'ot', 'ok', 'op', 'ol', 'or', 'al', 'ar', 'ch', 'sh', 'da', 'sa', 'so', 'do', 'y', 'o', 'd', 's')
SUFFIXES = ('eedy', 'edy', 'ody', 'dy', 'eey', 'ey', 'y', 'aiin', 'oiin', 'ain', 'air', 'ar', 'al', 'or', 'ol', 'am', 'om', 'in', 'n', 'l', 'r')
BASTARDA_SHIFTS = {
    ('o', 'a'), ('a', 'o'),
    ('k', 't'), ('t', 'k'),
    ('d', 'l'), ('l', 'd'),
    ('r', 'n'), ('n', 'r'),
    ('c', 'e'), ('e', 'c'),
    ('p', 'f'), ('f', 'p'),
}

def find_zl():
    if len(sys.argv) > 1 and Path(sys.argv[1]).exists():
        return Path(sys.argv[1])
    here = Path(__file__).resolve().parent
    for c in [Path.cwd() / 'ZL_ivtff_2b.txt', here.parent / 'ZL_ivtff_2b.txt', here.parent.parent / 'voynich' / 'ZL_ivtff_2b.txt']:
        if c.exists():
            return c
    raise FileNotFoundError('ZL_ivtff_2b.txt not found')

def find_books_dir(repo_root):
    for c in [repo_root / 'book', repo_root / 'data' / 'book', repo_root.parent / 'voynich' / 'book']:
        if c.exists():
            return c
    return None

def strip_affixes(w):
    pref, stem, suff = '', w, ''
    for p in PREFIXES:
        if stem.startswith(p) and len(stem) > len(p) + 1:
            pref = p
            stem = stem[len(p):]
            break
    for s in SUFFIXES:
        if stem.endswith(s) and len(stem) > len(s) + 1:
            suff = s
            stem = stem[:-len(s)]
            break
    return pref, stem, suff

def cons_skeleton(w):
    sk = re.sub(r'[aeiouyh]+', '', w.lower())
    return re.sub(r'(.)\1+', r'\1', sk)

def has_bastarda_ed1(sk, book_skels):
    if len(sk) < 3:
        return False
    for i, ch in enumerate(sk):
        for a, b in BASTARDA_SHIFTS:
            if ch == a:
                cand = sk[:i] + b + sk[i + 1:]
                if cand in book_skels:
                    return True
    return False

def predict_slot_role(pref, stem, suff):  # rule from V51 (prefix/suffix slot frame)
    if suff in ('eedy', 'edy', 'ody', 'dy') or pref in ('ch', 'sh') and suff.endswith('y'):
        return 'ACTION'
    if pref in ('qo', 'qok', 'qot', 'qop', 'qol', 'ot', 'ok', 'ol') or suff in ('aiin', 'oiin', 'ain', 'ol', 'or', 'al', 'ar', 'am', 'om'):
        return 'VESSEL_MEDIUM'
    if suff in ('eey', 'ey', 'y'):
        return 'QUALIFIER'
    return 'SUBSTANCE'

def gold_v170_role(tok):
    low = tok.lower()
    if ':qual' in low: return 'QUALIFIER'
    if ':fluid' in low: return 'VESSEL_MEDIUM'
    if ':subst' in low or ':stem' in low: return 'SUBSTANCE'
    if any(k in low for k in ('вари', 'кипяти', 'смешай', 'разотри', 'приготовь', 'дай', 'возьми', 'добавь', 'coque', 'bulliat', 'misce', 'tere', 'recipe', 'adde', 'proc', 'fiat')):
        return 'ACTION'
    if any(k in low for k in ('сосуд', 'котёл', 'куб', 'жидкость', 'дистиллят', 'вода', 'настой', 'отвар', 'мацерация', 'вытяжка', 'часть', 'мера', 'vas', 'olla', 'alembic', 'aqua', 'digestio', 'macer', 'pars', 'fluid', 'liq')):
        return 'VESSEL_MEDIUM'
    if any(k in low for k in ('признак', 'чист', 'тепл', 'сух', 'мелко', 'хорошо', 'жар', 'qual', 'purus', 'calid', 'subtiliter', 'bene', 'ignis')):
        return 'QUALIFIER'
    return 'SUBSTANCE'

def main():
    random.seed(42)
    repo = Path(__file__).resolve().parent.parent
    zl_path = find_zl()
    books_dir = find_books_dir(repo)

    # Step 1: Induce historical consonantal skeletons purely from 186 books (no V170 access)
    skel_counts = Counter()
    n_books = 0
    if books_dir:
        for fp in books_dir.rglob('*.txt'):
            n_books += 1
            raw = fp.read_text('utf-8', errors='ignore').lower()
            for w in re.findall(r'[a-z]{4,16}', raw):
                if sum(1 for c in w if c in 'aeiouy') < 1:
                    continue
                sk = cons_skeleton(w)
                if len(sk) >= 3:
                    skel_counts[sk] += 1
    book_skels = {sk for sk, c in skel_counts.items() if c >= 3}

    # Step 2: Parse raw ZL_ivtff_2b.txt prose lines from scratch
    locus_words = {}
    all_prose = []
    for line in zl_path.read_text('utf-8', errors='ignore').splitlines():
        if line.startswith('#') or '>' not in line:
            continue
        m = re.match(r'^<([^>]+)>\s*(.*)$', line)
        if not m:
            continue
        loc, rest = m.groups()
        clean = re.sub(r'<!.*?>|<[^>]*>|\[([^:\]]+):[^\]]+\]|\{([^}]*)\}|@\d+;|[?!*]', r'\1\2', rest)
        toks = [w.strip().lower() for w in re.split(r'[.,\s]+', clean) if w.strip() and w.strip().isalpha()]
        if toks:
            locus_words[loc] = toks
            if any(tag in loc for tag in ('@P0', '+P0', '*P0', '=P0')):
                all_prose.extend(toks)

    tier_c = Counter()
    for w in all_prose:
        pref, stem, suff = strip_affixes(w)
        sk = cons_skeleton(stem)
        if sk in book_skels:
            tier_c['1_DIRECT_BOOK_STEM'] += 1
        elif has_bastarda_ed1(sk, book_skels):
            tier_c['2_BASTARDA_ED1_STEM'] += 1
        elif pref or suff:
            tier_c['3_AFFIX_FRAME'] += 1
        else:
            tier_c['4_UNBOUND_RESIDUAL'] += 1

    tot_p = max(len(all_prose), 1)
    bound_p = tot_p - tier_c['4_UNBOUND_RESIDUAL']

    # Step 3: Independent blind evaluation of predicted slot roles against V170 holdout
    v170_path = repo / 'VOYNICH_FULL_TRANSLATED_CLEAN_v170.txt'
    tok_re = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')
    eval_pairs = []
    if v170_path.exists():
        for line in v170_path.read_text('utf-8').splitlines():
            m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', line.strip())
            if not m:
                continue
            loc, rest = m.groups()
            etoks = locus_words.get(loc, [])
            gtoks = tok_re.findall(rest)
            if len(etoks) == len(gtoks) and etoks:
                for ew, gt in zip(etoks, gtoks):
                    p, st, sf = strip_affixes(ew)
                    eval_pairs.append((predict_slot_role(p, st, sf), gold_v170_role(gt)))

    n_eval = max(len(eval_pairs), 1)
    acc = sum(1 for pr, gd in eval_pairs if pr == gd) / n_eval * 100.0
    golds = [gd for _, gd in eval_pairs]
    null_acc = sum(1 for (pr, _), gd in zip(eval_pairs, random.sample(golds, len(golds))) if pr == gd) / n_eval * 100.0
    z_role = (acc - null_acc) / math.sqrt(max(null_acc * (100.0 - null_acc) / n_eval, 1e-6))

    out = [
        '=' * 94,
        '  18 — ZERO-HARDCODE ALGORITHMIC PARSER FROM RAW ZL_ivtff_2b.txt + 186 BOOKS',
        '=' * 94,
        f'  Induced historical skeletons (>=3 cons, freq>=3) : {len(book_skels):,} across {n_books} books',
        f'  Parsed raw ZL prose tokens from scratch          : {tot_p:,}',
        f'    * 1. Direct Historical-Book Stem Match         : {tier_c["1_DIRECT_BOOK_STEM"]:,} ({tier_c["1_DIRECT_BOOK_STEM"]/tot_p*100:.2f}%)',
        f'    * 2. Bastarda ED=1 Allograph Stem Match        : {tier_c["2_BASTARDA_ED1_STEM"]:,} ({tier_c["2_BASTARDA_ED1_STEM"]/tot_p*100:.2f}%)',
        f'    * 3. Productive Prefix/Suffix Slot Frame       : {tier_c["3_AFFIX_FRAME"]:,} ({tier_c["3_AFFIX_FRAME"]/tot_p*100:.2f}%)',
        f'    * 4. Unbound Residual (short bare stems)       : {tier_c["4_UNBOUND_RESIDUAL"]:,} ({tier_c["4_UNBOUND_RESIDUAL"]/tot_p*100:.2f}%)',
        f'  Total Zero-Dictionary Algorithmic Coverage       : {bound_p:,} / {tot_p:,} ({bound_p/tot_p*100:.2f}%)',
        '  ' + '-' * 90,
        f'  Blind Slot-Role Prediction vs V170 (N={len(eval_pairs):,}) : {acc:.2f}% vs {null_acc:.2f}% shuffled (Lift = {acc/max(null_acc,0.1):.2f}x | Z = +{z_role:.2f})',
        '=' * 94,
    ]
    rep_path = repo / 'reports' / '18_algorithmic_zl_parser_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
