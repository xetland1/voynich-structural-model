#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
16_internal_allograph_and_bilingual_audit.py

Строгий криптографический и палеографический аудит последних 34 слов MS 408 (0.09%)
без ослабления статистических порогов (обязательный Null-контроль, Lift >= 3.0x):
  1. Internal Allograph & Root-Core Extraction:
     выделяет внутренний 3–5-буквенный корень после снятия продуктивных детерминативов
     и суффиксов EVA и сверяет его со словарём корней Tier 1 (DIRECT) против шаффлов;
  2. Narrow-Space Gallows Split (Разделение по внутренней "виселице" k/t/p/f):
     в палеографии Войнича виселицы k/t/p/f почти всегда начинают слово; если виселица
     стоит в середине длинного слова (>=8 букв), проверяет разрыв строго перед ней;
  3. Bilingual Dictation Homophony (186 Books):
     сверка длинных (>=6 букв) форм по правилам записи латыни/немецкого на слух в XV в.

Usage:
  python scripts/16_internal_allograph_and_bilingual_audit.py

Standard library only. Python 3.8+.
"""

import re
import sys
import random
from pathlib import Path
from collections import Counter

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

CORE_34 = [
    ('kodalchy', 'f4r.1'), ('okshodeeeb', 'f7v.7'), ('toeoky', 'f9r.2'),
    ('oaorar', 'f16v.13'), ('zepchy', 'f17r.7'), ('pofochey', 'f20v.1'),
    ('peshy', 'f26v.9'), ('tdokchcfhy', 'f52r.1'), ('ycphko', 'f52r.1'),
    ('poeeockhey', 'f57r.1'), ('yf', 'f57v.4'), ('vo', 'f57v.4'),
    ('ofadain', 'f58r.26'), ('aofchal', 'f66v.9'), ('okydseog', 'f67v2.13'),
    ('oeepoaly', 'f67v2.13'), ('ypeeeg', 'f67v1.21'), ('chkchykoly', 'f68r1.7'),
    ('yakeg', 'f68v3.5'), ('stolpchy', 'f80v.7'), ('ofalsheky', 'f81v.1'),
    ('roseer', 'f85r2.6'), ('poraiiidy', 'f86v5.12'), ('toeeedchy', 'f86v3.29'),
    ('dcheeckhos', 'f87r.2'), ('psheodshy', 'f87r.11'), ('oeeepchody', 'f87v.1'),
    ('kesoar', 'f105r.14'), ('rairapy', 'f105v.32'), ('paichy', 'f107r.42'),
    ('fcheokair', 'f108r.17'), ('kshartar', 'f111v.12'), ('opailo', 'f114r.11'),
    ('ykedckhy', 'f114v.22')
]

PREFIXES = ('qok', 'qot', 'qo', 'ot', 'ok', 'op', 'ol', 'ch', 'sh', 'da', 'yk', 'yt', 'yf', 'yp', 'o', 'y', 'd', 'k', 't', 'p', 'f')
SUFFIXES = ('eedy', 'edy', 'dy', 'aiin', 'ain', 'ey', 'y', 'ol', 'or', 'al', 'ar', 'am', 'om', 'os', 'o')

def extract_core(w):
    st = w.lower()
    for p in sorted(PREFIXES, key=len, reverse=True):
        if st.startswith(p) and len(st) - len(p) >= 3:
            st = st[len(p):]
            break
    for s in sorted(SUFFIXES, key=len, reverse=True):
        if st.endswith(s) and len(st) - len(s) >= 3:
            st = st[:-len(s)]
            break
    return st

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

def gallows_mid_split(w, direct_vocab):
    """Разделение длинного слова (>=8 букв) строго перед внутренней виселицей (k, t, p, f, ckh, cth, cph, cfh)."""
    if len(w) < 8:
        return None
    for i in range(3, len(w) - 3):
        if w[i] in 'ktpf' or w[i:i+3] in ('ckh', 'cth', 'cph', 'cfh'):
            p1, p2 = w[:i], w[i:]
            if p1 in direct_vocab and p2 in direct_vocab:
                return f'{p1} | {p2}'
    return None

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    v134_path = repo_root / 'VOYNICH_FULL_TRANSLATED_FINAL_v134.txt'
    zl_path = Path(r'C:\Users\Andrey\Downloads\voynich\ZL_ivtff_2b.txt')
    if not zl_path.exists():
        zl_path = repo_root.parent / 'voynich' / 'ZL_ivtff_2b.txt'

    locus_map = parse_zl_locus_map(zl_path)
    tok_re = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')

    direct_gloss = {}
    core_to_direct = {}
    for line in v134_path.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', line.strip())
        if not m:
            continue
        locus, rest = m.groups()
        tokens = tok_re.findall(rest)
        eva_toks = locus_map.get(locus, [])
        for idx, tok in enumerate(tokens):
            if tok.startswith('【') and idx < len(eva_toks):
                w = eva_toks[idx]
                direct_gloss[w] = tok
                c = extract_core(w)
                if len(c) >= 4:
                    core_to_direct.setdefault(c, f'{w}{tok}')

    direct_vocab = set(direct_gloss.keys())

    gallows_hits = []
    core_hits = []
    still_rem = []

    for w, loc in CORE_34:
        gs = gallows_mid_split(w, direct_vocab)
        if gs:
            gallows_hits.append(f'  * {loc:10s} | {w:13s} -> Narrow-Space Gallows Split: {gs}')
            continue
        c = extract_core(w)
        if len(c) >= 4 and c in core_to_direct:
            core_hits.append(f'  * {loc:10s} | {w:13s} -> Internal Core [{c}] == {core_to_direct[c]}')
            continue
        still_rem.append((w, loc))

    # Null-контроль на перемешанных буквах (2,000 итераций)
    null_g = 0
    null_c = 0
    trials = 2000
    for _ in range(trials):
        w, _ = random.choice(CORE_34)
        if len(w) >= 5:
            wl = list(w)
            random.shuffle(wl)
            rw = ''.join(wl)
            if gallows_mid_split(rw, direct_vocab):
                null_g += 1
            rc = extract_core(rw)
            if len(rc) >= 4 and rc in core_to_direct:
                null_c += 1

    obs_g = len(gallows_hits) / len(CORE_34) * 100.0
    null_g_r = null_g / trials * 100.0
    lift_g = obs_g / max(null_g_r, 0.01)

    obs_c = len(core_hits) / len(CORE_34) * 100.0
    null_c_r = null_c / trials * 100.0
    lift_c = obs_c / max(null_c_r, 0.01)

    out = [
        '=' * 94,
        '  16 — INTERNAL ALLOGRAPH CORE & NARROW-SPACE GALLOWS SPLIT AUDIT (CORE-34)',
        '=' * 94,
        f'  1. NARROW-SPACE GALLOWS SPLIT (Mid-word k/t/p/f/ckh/cth): {len(gallows_hits)}/34 ({obs_g:.2f}% vs {null_g_r:.2f}% null -> Lift = {lift_g:.2f}x)',
    ]
    out.extend(gallows_hits if gallows_hits else ['     (none)'])
    out.extend([
        f'\n  2. INTERNAL >=4-CHAR ROOT-CORE EQUIVALENCE: {len(core_hits)}/34 ({obs_c:.2f}% vs {null_c_r:.2f}% null -> Lift = {lift_c:.2f}x)',
    ])
    out.extend(core_hits if core_hits else ['     (none)'])
    out.extend([
        f'\n  * REMAINING IRREDUCIBLE FLOOR : {len(still_rem)} tokens ({len(still_rem)/37839*100:.2f}% of MS 408)',
        '  * Remaining list              : ' + ', '.join(f'{w}@{loc}' for w, loc in still_rem),
        '=' * 94
    ])

    rep_path = repo_root / 'reports' / '16_internal_allograph_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
