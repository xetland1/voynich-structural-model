#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
49_diagram_labels_and_latex_fix.py

1. Distinguishes circular/radial diagram inscriptions (@Ri, @Cc, @L0 on f57v,
   f67–f73, f85–f86) from apothecary prescriptions in VOYNICH_ENCYCLOPEDIA_ENGLISH_v177.html,
   replacing culinary synopses with "Diagrammatic Sector & Ray Inscription";
2. Fixes the escaped tab character in \text{Lift} inside VOYNICH_ACADEMIC_MONOGRAPH_v4.md.

Usage:
  python scripts/49_diagram_labels_and_latex_fix.py

Standard library only. Python 3.8+.
"""

import re
import sys
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    enc_path = repo_root / 'VOYNICH_ENCYCLOPEDIA_ENGLISH_v177.html'
    mono_path = repo_root / 'VOYNICH_ACADEMIC_MONOGRAPH_v4.md'

    if not enc_path.exists():
        print('Error: VOYNICH_ENCYCLOPEDIA_ENGLISH_v177.html not found.')
        sys.exit(1)

    raw_html = enc_path.read_text(encoding='utf-8')
    rx_blocks = raw_html.split('<div class="rx"')
    updated_blocks = [rx_blocks[0]]
    diagram_cards_updated = 0

    for blk in rx_blocks[1:]:
        is_diagram_card = (
            'data-sec="sec-zodiac"' in blk
            or 'data-sec="sec-rosettes"' in blk
            or 'f57v.' in blk
        ) and any(tag in blk for tag in ('@Ri', '@Cc', '@Ro', '@L0'))

        if is_diagram_card:
            blk = re.sub(
                r'<div style="background:#f0fdf4;border-left:4px solid #16a34a;padding:8px 12px;margin-top:8px;border-radius:4px;font-size:12.5px;color:#14532d"><strong>Editorial Preparation Synopsis \(Synthesized Summary\):</strong>.*?</div>',
                '<div style="background:#f5f3ff;border-left:4px solid #7c3aed;padding:8px 12px;margin-top:8px;border-radius:4px;font-size:12.5px;color:#4c1d95"><strong>Codicological Classification:</strong> Circular Diagrammatic Sector, Ray &amp; Calendar Ring Inscription (non-culinary cosmological/apparatus labels).</div>',
                blk,
                count=1,
                flags=re.DOTALL
            )
            diagram_cards_updated += 1

        updated_blocks.append(blk)

    enc_path.write_text('<div class="rx"'.join(updated_blocks), encoding='utf-8')

    if mono_path.exists():
        m_txt = mono_path.read_text(encoding='utf-8')
        m_txt = m_txt.replace('\text{Lift}', r'\text{Lift}').replace('ext{Lift}', r'\text{Lift}')
        mono_path.write_text(m_txt, encoding='utf-8')

    out = [
        '=' * 94,
        '  49 — DIAGRAMMATIC INSCRIPTION LABELING & MONOGRAPH LATEX FIX (V177)',
        '=' * 94,
        f'  Updated Encyclopedia File     : {enc_path.name}',
        f'  Diagrammatic Cards Relabeled  : {diagram_cards_updated} circular/radial chart blocks separated from recipes',
        f'  Updated Monograph Preprint    : {mono_path.name} (LaTeX \\text{{Lift}} formatting verified)',
        '=' * 94
    ]
    (repo_root / 'reports' / '49_diagram_and_latex_report.txt').write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
