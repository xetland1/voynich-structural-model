#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
53_polish_monograph_typography.py

Performs final camera-ready typographical cleanup on VOYNICH_ACADEMIC_MONOGRAPH_v4.md
and VOYNICH_ACADEMIC_MONOGRAPH_v4.html:
  1. Fixes escaped tab characters in \text{Lift} (2.86x and 4.82x);
  2. Separates the Within-Hand Control table from surrounding horizontal rules;
  3. Renders clean HTML superscripts/math formatting in VOYNICH_ACADEMIC_MONOGRAPH_v4.html
     for camera-ready PDF export.

Usage:
  python scripts/53_polish_monograph_typography.py

Standard library only. Python 3.8+.
"""

import re
import sys
from pathlib import Path
from importlib.machinery import SourceFileLoader

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    mono_path = repo_root / 'VOYNICH_ACADEMIC_MONOGRAPH_v4.md'
    html_path = repo_root / 'VOYNICH_ACADEMIC_MONOGRAPH_v4.html'

    if not mono_path.exists():
        print('Error: VOYNICH_ACADEMIC_MONOGRAPH_v4.md not found.')
        sys.exit(1)

    m_txt = mono_path.read_text(encoding='utf-8')

    # 1. Исправляем табуляцию в \text{Lift} и двойной разделитель ---
    m_txt = m_txt.replace('\t\\text{Lift}', '\\text{Lift}').replace('\text{Lift}', '\\text{Lift}')
    m_txt = m_txt.replace('---\n\n---', '---')
    m_txt = m_txt.replace('not scribal habit.\n---', 'not scribal habit.\n\n---')
    m_txt = m_txt.replace('not scribal habit.---', 'not scribal habit.\n\n---')

    mono_path.write_text(m_txt, encoding='utf-8')

    # 2. Пересобираем HTML-версию и дочищаем оставшиеся LaTeX-символы для PDF
    mod51 = SourceFileLoader('mod51', str(here / '51_davis_hands_and_academic_html.py')).load_module()
    h_txt = mod51.md_to_academic_html(m_txt)

    h_txt = h_txt.replace('<em>p &lt; 10^{-165.8}</em>', '<em>p</em> &lt; 10<sup>&minus;165.8</sup>')
    h_txt = h_txt.replace('<em>\\text{Lift} = 2.86\\times</em>', 'Lift = 2.86&times;')
    h_txt = h_txt.replace('<em>\\text{Lift} = 4.82\\times</em>', 'Lift = 4.82&times;')
    h_txt = h_txt.replace('<em>+10.47\\%</em>', '+10.47%')
    h_txt = h_txt.replace('<em>+14.65\\%</em>', '+14.65%')
    h_txt = h_txt.replace('<em>+8.98\\%</em>', '+8.98%')
    h_txt = h_txt.replace('<em>N=11,683</em>', '<em>N</em> = 11,683')
    h_txt = h_txt.replace('<em>N=17,837</em>', '<em>N</em> = 17,837')

    html_path.write_text(h_txt, encoding='utf-8')
    print('Camera-ready typography applied to VOYNICH_ACADEMIC_MONOGRAPH_v4.md and VOYNICH_ACADEMIC_MONOGRAPH_v4.html!')

if __name__ == '__main__':
    main()
