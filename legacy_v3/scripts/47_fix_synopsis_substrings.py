#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
47_fix_synopsis_substrings.py

Fixes substring overlap in the Editorial Preparation Synopsis generator
(preventing 'distillate water' from also triggering 'water', and 'fresh herb'
from also triggering 'herb') in VOYNICH_ENCYCLOPEDIA_ENGLISH_v177.html.

Usage:
  python scripts/47_fix_synopsis_substrings.py

Standard library only. Python 3.8+.
"""

import re
import sys
import html
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def build_clean_synopsis(eng_lines):
    full = ' '.join(eng_lines).lower()

    # Убираем составные фразы по мере распознавания, чтобы их подстроки не срабатывали повторно
    work_ing = full
    ingredients = []
    for kw, label in [
        ('fresh herb', 'fresh herb'),
        ('herb', 'medicinal herb'),
        ('root', 'root'),
        ('flower', 'flowers'),
        ('leaf', 'leaves'),
        ('styrax', 'styrax resin'),
        ('diluted powder', 'diluted powder'),
        ('powder', 'powder'),
        ('shavings', 'shavings'),
        ('thickened mass', 'thickened paste'),
    ]:
        if re.search(rf'\b{re.escape(kw)}\b', work_ing):
            work_ing = re.sub(rf'\b{re.escape(kw)}\b', ' ', work_ing)
            if label not in ingredients:
                ingredients.append(label)

    work_sol = full
    solvents = []
    for kw, label in [
        ('distillate water', 'distillate water'),
        ('raw water or wine', 'raw water or wine'),
        ('water', 'spring water'),
        ('liquid', 'aqueous liquid'),
        ('decoction', 'decoction'),
    ]:
        if re.search(rf'\b{re.escape(kw)}\b', work_sol):
            work_sol = re.sub(rf'\b{re.escape(kw)}\b', ' ', work_sol)
            if label not in solvents:
                solvents.append(label)

    vessels = []
    for kw, label in [
        ('alembic', 'an alembic'),
        ('cauldron', 'a cauldron'),
        ('steeping vessel', 'a steeping vessel'),
        ('vessel', 'a vessel'),
    ]:
        if re.search(rf'\b{re.escape(kw)}\b', full) and label not in vessels:
            vessels.append(label)

    actions = []
    for kw, label in [
        ('grind', 'grind finely'),
        ('mix', 'mix thoroughly'),
        ('warm digestion', 'digest warmly'),
        ('cold maceration', 'steep cold'),
        ('simmer', 'simmer'),
        ('boil', 'boil'),
        ('over high fire', 'heat over high fire'),
        ('pressed out', 'press out'),
    ]:
        if re.search(rf'\b{re.escape(kw)}\b', full) and label not in actions:
            actions.append(label)

    ing_str = ', '.join(ingredients[:4]) if ingredients else 'selected botanical ingredients'
    sol_str = f' with {" and ".join(solvents[:2])}' if solvents else ''
    ves_str = f' in {vessels[0]}' if vessels else ''
    act_str = ', '.join(actions[:4]) if actions else 'prepare carefully'

    return f'Take {ing_str}{sol_str}; {act_str}{ves_str} [until a uniform medicinal preparation is obtained].'

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    enc_path = repo_root / 'VOYNICH_ENCYCLOPEDIA_ENGLISH_v177.html'

    if not enc_path.exists():
        print('Error: VOYNICH_ENCYCLOPEDIA_ENGLISH_v177.html not found.')
        sys.exit(1)

    raw_html = enc_path.read_text(encoding='utf-8')
    rx_blocks = raw_html.split('<div class="rx">')
    updated_blocks = [rx_blocks[0]]
    samples = []

    for idx, blk in enumerate(rx_blocks[1:], 1):
        eng_cells = re.findall(r'<td class="eng">(.*?)</td>', blk, flags=re.DOTALL)
        clean_lines = [re.sub(r'<[^>]+>', '', c).strip() for c in eng_cells if c.strip()]
        new_syn = build_clean_synopsis(clean_lines)

        blk = re.sub(
            r'<strong>Editorial Preparation Synopsis \(Synthesized Summary\):</strong>.*?</div>',
            f'<strong>Editorial Preparation Synopsis (Synthesized Summary):</strong> {html.escape(new_syn)}</div>',
            blk,
            count=1,
            flags=re.DOTALL
        )
        if idx in (1, 15, 480, 521):
            samples.append(f'  * Prescription #{idx} -> {new_syn}')
        updated_blocks.append(blk)

    enc_path.write_text('<div class="rx">'.join(updated_blocks), encoding='utf-8')

    out = [
        '=' * 94,
        '  47 — SUBSTRING OVERLAP FIX IN EDITORIAL PREPARATION SYNOPSES (V177)',
        '=' * 94,
        '  CLEANED EDITORIAL SYNOPSES (ZERO DUPLICATE SUBSTRINGS):'
    ]
    out.extend(samples)
    out.append('=' * 94)

    (repo_root / 'reports' / '47_synopsis_fix_report.txt').write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
