#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
12_extract_expanded_glosses.py

Извлекает конкретные исторические лексемы XV–XVI веков из расширенного корпуса
(book/expanded_corpus/) для:
  1. 22 новых подтверждённых гапаксов (из HAPAX-TRUE);
  2. Обобщённых форм (⟦трава...⟧, ⟦редк...⟧) с длинным корнем (>=4 согласных),
     чтобы точечно уточнить видовые названия растений и термины в мастер-корпусе.
"""

import re
import sys
from pathlib import Path
from collections import Counter, defaultdict

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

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

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    exp_dir = Path(r'C:\Users\Andrey\Downloads\voynich\book\expanded_corpus')
    if not exp_dir.exists():
        exp_dir = repo_root / 'expanded_corpus'

    txts = list(exp_dir.glob('*.txt'))
    if not txts:
        print('Error: expanded_corpus/*.txt not found.')
        sys.exit(1)

    skel_words = defaultdict(Counter)
    skel_books = defaultdict(set)

    for fp in txts:
        raw = fp.read_text(encoding='utf-8', errors='ignore')
        for w in re.findall(r'[a-zA-Z]{4,}', raw):
            wl = w.lower()
            sk = re.sub(r'[aeiouyh]+', '', wl)
            sk = re.sub(r'(.)\1+', r'\1', sk)
            if len(sk) >= 4:
                skel_words[sk][wl] += 1
                skel_books[sk].add(fp.name[:35])

    verified_skels = {sk for sk, cnt in skel_words.items() if sum(cnt.values()) >= 3}

    hapax_file = repo_root / 'reports' / '10_true_hapax_list.txt'
    out_lines = [
        '=' * 94,
        '  12 — HISTORICAL LEXICAL CANDIDATES FROM EXPANDED CORPUS (22 VERIFIED HAPAXES)',
        '=' * 94,
        f'  Expanded corpus books : {len(txts)} | Verified >=4-cons skeletons : {len(verified_skels)}\n'
    ]

    if hapax_file.exists():
        for l in hapax_file.read_text(encoding='utf-8').splitlines():
            if not l.strip():
                continue
            parts = [p.strip() for p in l.split('|')]
            if len(parts) < 4:
                continue
            locus, eva_w, ctx, old_gloss = parts[0], parts[1], parts[2], parts[3]
            sk = consonant_skeleton(eva_w)
            if len(sk) >= 4 and sk in verified_skels:
                top_cands = [f'{w} ({c})' for w, c in skel_words[sk].most_common(4)]
                books_sample = ', '.join(sorted(skel_books[sk])[:2])
                out_lines.append(
                    f'  * {locus:12s} | EVA: {eva_w:14s} | skel=[{sk}] | old={old_gloss}\n'
                    f'      -> Top 15th–16th c. words : {", ".join(top_cands)}\n'
                    f'      -> Attested in books      : {books_sample}'
                )

    rep_path = repo_root / 'reports' / '12_expanded_corpus_candidates.txt'
    rep_path.write_text('\n'.join(out_lines) + '\n', encoding='utf-8')
    print('\n'.join(out_lines))

if __name__ == '__main__':
    main()
