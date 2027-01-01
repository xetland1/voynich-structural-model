#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
13_refine_generic_glosses.py

Поиск конкретных видовых названий растений и фармакопейных терминов XV–XVI вв.
по всем 45 первоисточникам (17 базовых + 28 расширенных) для обобщённых форм
(⟦трава...⟧, ⟦корень...⟧, ⟦редк...⟧) с жёстким фильтром против OCR-мусора
(требуется >= 2 гласных в латинской/немецкой лексеме и частота >= 10).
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

def is_clean_historical_word(w):
    """Отсеивает OCR-мусор: слово должно иметь минимум 2 гласные и нормальную структуру."""
    if len(w) < 5 or len(w) > 16:
        return False
    vowels = sum(1 for ch in w if ch in 'aeiouy')
    if vowels < 2:
        return False
    if re.search(r'([bcdfghjklmnpqrstvwxz])\1\1', w):
        return False
    return True

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    v134_path = repo_root / 'VOYNICH_FULL_TRANSLATED_FINAL_v134.txt'
    zl_path = Path(r'C:\Users\Andrey\Downloads\voynich\ZL_ivtff_2b.txt')
    book_root = Path(r'C:\Users\Andrey\Downloads\voynich\book')

    if not v134_path.exists() or not zl_path.exists() or not book_root.exists():
        print('Error: Required files not found.')
        sys.exit(1)

    # Загружаем все 45 книг (17 базовых + 28 расширенных) с жёсткой очисткой OCR-артефактов
    all_txts = list(book_root.rglob('*.txt'))
    skel_words = defaultdict(Counter)
    for fp in all_txts:
        raw = fp.read_text(encoding='utf-8', errors='ignore')
        for w in re.findall(r'[a-zA-Z]{5,16}', raw):
            wl = w.lower()
            if not is_clean_historical_word(wl):
                continue
            sk = re.sub(r'[aeiouyh]+', '', wl)
            sk = re.sub(r'(.)\1+', r'\1', sk)
            if len(sk) >= 4:
                skel_words[sk][wl] += 1

    # Загружаем ZL и ищем обобщённые формы в V134
    locus_map = {}
    with open(zl_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            m = re.match(r'^<([^>]+)>\s*(.*)$', line)
            if m and not line.strip().startswith('#'):
                clean = re.sub(r'<!.*?>|<[^>]*>|\[([^:\]]+):[^\]]+\]|\{([^}]*)\}|@\d+;|[?!]', r'\1\2', m.group(2))
                toks = [w.strip().lower() for w in re.split(r'[.,\s]+', clean) if w.strip()]
                if toks:
                    locus_map[m.group(1)] = toks

    tok_re = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')
    generic_hits = defaultdict(list)

    with open(v134_path, 'r', encoding='utf-8') as f:
        for line in f:
            s = line.strip()
            m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', s)
            if not m:
                continue
            locus, rest = m.groups()
            tokens = tok_re.findall(rest)
            eva_toks = locus_map.get(locus, [])
            for idx, tok in enumerate(tokens):
                if not tok.startswith('⟦') or idx >= len(eva_toks):
                    continue
                if not any(k in tok for k in ('редк', 'трава', 'корень', 'субст')):
                    continue
                eva_w = eva_toks[idx]
                sk = consonant_skeleton(eva_w)
                if len(sk) >= 4 and sk in skel_words:
                    top_w, top_c = skel_words[sk].most_common(1)[0]
                    if top_c >= 15:
                        generic_hits[(eva_w, sk, tok)].append((locus, top_w, top_c))

    ranked = sorted(generic_hits.items(), key=lambda x: (-len(x[1]), -x[1][0][2]))

    out = [
        '=' * 94,
        '  13 — TOP BOTANICAL & PHARMACOPOEIAL REFINEMENTS ACROSS ALL 45 BOOKS (OCR-FILTERED)',
        '=' * 94,
        f'  Total source books scanned : {len(all_txts)} | Clean >=4-cons skeletons : {len(skel_words)}\n'
    ]
    for (eva_w, sk, old_tok), occs in ranked[:25]:
        top_cands = [f'{w} ({c})' for w, c in skel_words[sk].most_common(3)]
        sample_loci = ', '.join(x[0] for x in occs[:3])
        out.append(
            f'  * EVA: {eva_w:14s} (freq={len(occs):2d}) | skel=[{sk}] | current={old_tok}\n'
            f'      -> Clean 15th–16th c. terms : {", ".join(top_cands)}\n'
            f'      -> Sample folios            : {sample_loci}'
        )

    rep_path = repo_root / 'reports' / '13_botanical_refinements.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
