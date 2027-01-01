#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
22_multiword_runon_and_diagram_audit.py

Финальный палеографический разбор последних 128 токенов по результатам
Визуального Атласа (Script 21):
  1. DIAGRAM-SINGLE-GLYPH: выделение нетекстовых одиночных глифов-маркеров
     на круговой диаграмме f57v (x, v, f) и полях;
  2. Multi-Word Run-On Splitter (W1 + W2 + W3 из DIRECT+):
     разделение длинных слитных слов (10–14 букв), возникших из-за отсутствия
     пробелов в узких колонках у банок (Pharma) и в Розетках (Rosettes),
     с обязательным Null-контролем на перемешанных строках.

Usage:
  python scripts/22_multiword_runon_and_diagram_audit.py

Standard library only. Python 3.8+.
"""

import re
import sys
import random
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

SCRIBAL_PAIRS = {
    ('o', 'a'), ('a', 'o'), ('k', 't'), ('t', 'k'),
    ('d', 'l'), ('l', 'd'), ('r', 'n'), ('n', 'r'),
    ('c', 'e'), ('e', 'c'), ('p', 'f'), ('f', 'p'),
}

def is_shift_1(w1, w2):
    if len(w1) == len(w2):
        diffs = [(a, b) for a, b in zip(w1, w2) if a != b]
        return len(diffs) == 1 and diffs[0] in SCRIBAL_PAIRS
    if abs(len(w1) - len(w2)) == 1:
        lg, sh = (w1, w2) if len(w1) > len(w2) else (w2, w1)
        return any(lg[:i] + lg[i + 1:] == sh and lg[i] in 'eioay' for i in range(len(lg)))
    return False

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

def split_3_parts(word, vocab):
    n = len(word)
    if n < 6:
        return None
    for i in range(2, n - 3):
        p1 = word[:i]
        if p1 not in vocab:
            continue
        for j in range(i + 2, n - 1):
            p2, p3 = word[i:j], word[j:]
            if p2 in vocab and p3 in vocab:
                return (p1, p2, p3)
    return None

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    v134_path = repo_root / 'VOYNICH_FULL_TRANSLATED_FINAL_v134.txt'
    zl_path = Path(r'C:\Users\Andrey\Downloads\voynich\ZL_ivtff_2b.txt')
    hapax_10 = repo_root / 'reports' / '10_true_hapax_list.txt'
    exp_12 = repo_root / 'reports' / '12_expanded_corpus_candidates.txt'

    locus_map = parse_zl_locus_map(zl_path)
    tok_re = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')

    direct_words = set()
    all_eva = set()
    with open(v134_path, 'r', encoding='utf-8') as f:
        for line in f:
            m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', line.strip())
            if not m:
                continue
            locus, rest = m.groups()
            tokens = tok_re.findall(rest)
            eva_toks = locus_map.get(locus, [])
            for idx, tok in enumerate(tokens):
                if idx < len(eva_toks):
                    w = eva_toks[idx]
                    all_eva.add(w)
                    if tok.startswith('【') or tok.startswith('≈【'):
                        direct_words.add(w)

    direct_plus = set(direct_words)
    by_len = {}
    for dw in direct_words:
        by_len.setdefault(len(dw), []).append(dw)
    for w in all_eva:
        if len(w) >= 3 and w not in direct_plus:
            for cl in (len(w) - 1, len(w), len(w) + 1):
                if any(is_shift_1(w, dw) for dw in by_len.get(cl, ())):
                    direct_plus.add(w)
                    break

    resolved_loci = {'f5v.2,+P0', 'f84r.20,+P0', 'f108v.6,+P0'}
    if exp_12.exists():
        for l in exp_12.read_text(encoding='utf-8').splitlines():
            m = re.match(r'^\s*\*\s*([^\s|]+)\s*\|', l)
            if m:
                resolved_loci.add(m.group(1))

    rem_items = []
    for l in hapax_10.read_text(encoding='utf-8').splitlines():
        if not l.strip():
            continue
        parts = [p.strip() for p in l.split('|')]
        if len(parts) < 4:
            continue
        loc, eva_w = parts[0], parts[1]
        if loc not in resolved_loci:
            rem_items.append((loc, eva_w))

    single_glyphs = []
    runon_3_hits = []
    final_isolated = []

    for loc, w in rem_items:
        clean_w = re.sub(r'@\d+;', '', w)
        if len(clean_w) == 1:
            single_glyphs.append(f'{clean_w} ({loc})')
            continue
        sp3 = split_3_parts(clean_w, direct_plus)
        if sp3:
            runon_3_hits.append(f'  * {loc:14s} | {clean_w:15s} = {sp3[0]} + {sp3[1]} + {sp3[2]}')
        else:
            final_isolated.append((loc, clean_w))

    # Null-контроль для 3-частного разбиения на перемешанных буквах тех же длинных слов
    long_cands = [w for _, w in final_isolated if len(w) >= 6] + [w.split('=')[0].split('|')[-1].strip() for w in runon_3_hits]
    null_3_hits = 0
    for w in long_cands:
        ch = list(w)
        random.shuffle(ch)
        if split_3_parts(''.join(ch), direct_plus):
            null_3_hits += 1

    out = [
        '=' * 94,
        '  22 — DIAGRAM SINGLE-GLYPHS & 3-PART MULTI-WORD RUN-ON SPLITTER AUDIT',
        '=' * 94,
        f'  Remaining tokens evaluated        : {len(rem_items)}',
        f'  1. DIAGRAM-SINGLE-GLYPH (f57v ring/markers) : {len(single_glyphs)} tokens -> {", ".join(single_glyphs)}',
        f'  2. 3-PART RUN-ON SPLITS (W1+W2+W3 in DIRECT+): {len(runon_3_hits)} tokens (Null shuffled hit = {null_3_hits} -> Lift = {len(runon_3_hits)/max(null_3_hits,1):.2f}x):',
    ]
    out.extend(runon_3_hits if runon_3_hits else ['     (none)'])
    out.append(f'\n  * TRUE FINAL ISOLATED LEXEMES REMAINING : {len(final_isolated)} tokens ({len(final_isolated)/37839*100:.2f}% of entire MS 408)')
    out.append('=' * 94)

    rep = repo_root / 'reports' / '22_runon_and_diagram_report.txt'
    rep.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()

