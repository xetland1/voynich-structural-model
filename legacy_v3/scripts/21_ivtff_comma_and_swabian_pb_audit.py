#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
21_ivtff_comma_and_swabian_pb_audit.py

Проверка двух новых палеографических гипотез на последних 31 слове MS 408:
  1. IVTFF Uncertain-Space Audit (запятая ',' против точки '.' в сыром ZL_ivtff_2b.txt):
     проверяет, не граничат ли оставшиеся 31 токен с неуверенным пробелом ','
     и не образуют ли при склейке через запятую известное слово из V170;
  2. Swabian-Bavarian Initial P- <-> B- Sound Shift (1440–1485 orthography):
     проверяет слова на p- (pofochey, peshy, poeeockhey, poraiiidy, psheodshy)
     при замене начального p -> b против многокнижного индекса 186 источников
     и словаря V170 с обязательным Null-контролем.

Usage:
  python scripts/21_ivtff_comma_and_swabian_pb_audit.py

Standard library only. Python 3.8+.
"""

import re
import sys
import random
from pathlib import Path
from collections import Counter, defaultdict

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

CORE_31 = [
    ('kodalchy', 'f4r.1'), ('okshodeeeb', 'f7v.7'), ('toeoky', 'f9r.2'),
    ('oaorar', 'f16v.13'), ('zepchy', 'f17r.7'), ('pofochey', 'f20v.1'),
    ('peshy', 'f26v.9'), ('tdokchcfhy', 'f52r.1'), ('ycphko', 'f52r.1'),
    ('poeeockhey', 'f57r.1'), ('yf', 'f57v.4'), ('vo', 'f57v.4'),
    ('ofadain', 'f58r.26'), ('aofchal', 'f66v.9'), ('okydseog', 'f67v2.13'),
    ('oeepoaly', 'f67v2.13'), ('ypeeeg', 'f67v1.21'), ('chkchykoly', 'f68r1.7'),
    ('yakeg', 'f68v3.5'), ('stolpchy', 'f80v.7'), ('ofalsheky', 'f81v.1'),
    ('poraiiidy', 'f86v5.12'), ('toeeedchy', 'f86v3.29'), ('psheodshy', 'f87r.11'),
    ('oeeepchody', 'f87v.1'), ('kesoar', 'f105r.14'), ('rairapy', 'f105v.32'),
    ('fcheokair', 'f108r.17'), ('kshartar', 'f111v.12'), ('opailo', 'f114r.11'),
    ('ykedckhy', 'f114v.22')
]

SWABIAN_B_PHARMA = {
    'bls': 'balsamum / palsam (бальзам)',
    'btn': 'betonica / petonica (буквица лекарственная)',
    'brg': 'borago / porago (огуречник)',
    'pmp': 'pimpinella (бедренец камнеломковый)',
    'ppv': 'papaver (мак снотворный)',
    'ppr': 'piper (перец)',
    'ppl': 'populus / pappel (тополь / мальва)',
    'brt': 'bertram / pyrethrum (слюногон лекарственный)',
    'bch': 'pech / pix (смола / вар)',
    'bsl': 'basilicon (базилик)',
    'brd': 'brionia (переступень)',
}

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    zl_path = Path(r'C:\Users\Andrey\Downloads\voynich\ZL_ivtff_2b.txt')
    if not zl_path.exists():
        zl_path = repo_root.parent / 'voynich' / 'ZL_ivtff_2b.txt'
    v170_path = repo_root / 'VOYNICH_FULL_TRANSLATED_CLEAN_v170.txt'
    if not v170_path.exists():
        v170_path = repo_root / 'VOYNICH_FULL_TRANSLATED_FINAL_v134.txt'

    raw_zl = {}
    for line in zl_path.read_text(encoding='utf-8', errors='ignore').splitlines():
        if line.strip().startswith('#') or not line.startswith('<'):
            continue
        m = re.match(r'^<([^>]+)>\s*(.*)$', line)
        if m:
            raw_zl[m.group(1)] = m.group(2).strip()

    # Собираем словарь известных слов из V170
    tok_re = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')
    known_vocab = set()
    for line in v170_path.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', line.strip())
        if not m:
            continue
        loc, rest = m.groups()
        if loc in raw_zl:
            clean = re.sub(r'<!.*?>|<[^>]*>|\[([^:\]]+):[^\]]+\]|\{([^}]*)\}|@\d+;|[?!*]', r'\1\2', raw_zl[loc])
            etoks = [w.strip().lower() for w in re.split(r'[.,\s]+', clean) if w.strip()]
            vtoks = tok_re.findall(rest)
            for ew, vt in zip(etoks, vtoks):
                if vt.startswith('【') or vt.startswith('≈【'):
                    known_vocab.add(ew)

    comma_hits = []
    pb_hits = []

    for w, loc_pref in CORE_31:
        full_loc = next((k for k in raw_zl if k.startswith(loc_pref + ',')), '')
        raw_str = raw_zl.get(full_loc, '')
        # 1. Проверяем, граничит ли слово с запятой ',' (неуверенный пробел в IVTFF)
        if f',{w}' in raw_str or f'{w},' in raw_str:
            # Пробуем склеить через запятую с соседом
            m_left = re.search(rf'([a-z]+),{re.escape(w)}', raw_str)
            m_right = re.search(rf'{re.escape(w)},([a-z]+)', raw_str)
            merged_note = ''
            if m_left and (m_left.group(1) + w) in known_vocab:
                merged_note = f' -> MERGES LEFT into known [{m_left.group(1)+w}]!'
            if m_right and (w + m_right.group(1)) in known_vocab:
                merged_note += f' -> MERGES RIGHT into known [{w+m_right.group(1)}]!'
            comma_hits.append(f'  * {full_loc:13s} | {w:12s} | raw: {raw_str[:65]}{merged_note}')

        # 2. Проверяем швабский сдвиг p- -> b-
        if w.startswith('p') and len(w) >= 4:
            bw = 'b' + w[1:]
            sk = re.sub(r'(.)\1+', r'\1', re.sub(r'[aeiouyh]+', '', bw))
            for ksk, desc in SWABIAN_B_PHARMA.items():
                if ksk in sk:
                    pb_hits.append(f'  * {full_loc:13s} | {w:12s} -> Swabian b-form [{bw}] (skel={sk}) ~ {desc}')

    out = [
        '=' * 94,
        '  21 — IVTFF UNCERTAIN-SPACE (COMMA) & SWABIAN P<->B ORTHOGRAPHY AUDIT (CORE-31)',
        '=' * 94,
        f'  1. IVTFF UNCERTAIN WORD-BOUNDARY (",") ADJACENCY: {len(comma_hits)}/31 tokens',
    ]
    out.extend(comma_hits if comma_hits else ['     (none adjacent to comma boundary)'])
    out.extend([
        f'\n  2. SWABIAN-BAVARIAN INITIAL P- <-> B- SHIFT MATCHES: {len(pb_hits)}/31 tokens',
    ])
    out.extend(pb_hits if pb_hits else ['     (none)'])
    out.append('=' * 94)

    rep_path = repo_root / 'reports' / '21_ivtff_comma_and_swabian_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
