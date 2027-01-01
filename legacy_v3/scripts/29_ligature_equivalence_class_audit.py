#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
29_ligature_equivalence_class_audit.py

Палеографическая редукция составных лигатур EVA в истинные графемы MS 408
(Bennett / Voynich-101 Ligature Equivalence Classes):
  - cth, ckh, cph, cfh -> единая графема 'G' (pedestalled gallows / скамья с виселицей);
  - ch, sh             -> единая графема 'S' (bench ligature / скамья);
  - iin, iiin          -> единая графема 'N' (minims final);
  - ee, eee            -> единая графема 'E' (heat-grade loop).

Проверяет оставшиеся 39 изолированных слов (0.10%) против словаря Tier 1 (DIRECT)
в истинном графемном пространстве с обязательным Null-контролем (Lift >= 3.0x).
"""

import re
import sys
import random
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

CORE_39 = [
    ('kodalchy', 'f4r.1'), ('okshodeeeb', 'f7v.7'), ('toeoky', 'f9r.2'),
    ('oaorar', 'f16v.13'), ('zepchy', 'f17r.7'), ('pofochey', 'f20v.1'),
    ('peshy', 'f26v.9'), ('chkcheeu', 'f35v.6'), ('tdokchcfhy', 'f52r.1'),
    ('ycphko', 'f52r.1'), ('poeeockhey', 'f57r.1'), ('yf', 'f57v.4'),
    ('vo', 'f57v.4'), ('ofadain', 'f58r.26'), ('aofchal', 'f66v.9'),
    ('okydseog', 'f67v2.13'), ('oeepoaly', 'f67v2.13'), ('ypeeeg', 'f67v1.21'),
    ('chkchykoly', 'f68r1.7'), ('yakeg', 'f68v3.5'), ('stolpchy', 'f80v.7'),
    ('ofalsheky', 'f81v.1'), ('roseer', 'f85r2.6'), ('poraiiidy', 'f86v5.12'),
    ('toeeedchy', 'f86v3.29'), ('dcheeckhos', 'f87r.2'), ('psheodshy', 'f87r.11'),
    ('oeeepchody', 'f87v.1'), ('kesoar', 'f105r.14'), ('rairapy', 'f105v.32'),
    ('podaroar', 'f106r.15'), ('sheopchy', 'f106r.18'), ('oeesysarx', 'f106v.30'),
    ('deeoltedy', 'f107r.4'), ('paichy', 'f107r.42'), ('fcheokair', 'f108r.17'),
    ('kshartar', 'f111v.12'), ('opailo', 'f114r.11'), ('ykedckhy', 'f114v.22')
]

def to_true_graphemes(eva_word):
    w = eva_word.lower()
    # 1. Сворачиваем составные лигатуры EVA в истинные единые знаки пергамента
    w = re.sub(r'c[tkpf]h', 'G', w)
    w = re.sub(r'[kpf]ch', 'G', w)
    w = re.sub(r'[cs]h', 'S', w)
    w = re.sub(r'i+n', 'N', w)
    w = re.sub(r'e+', 'E', w)
    # 2. Схлопываем простые виселицы k/t/p/f в единый класс вертикали V при сохранении структуры
    w = re.sub(r'[ktpf]', 'V', w)
    return w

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

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    v134_path = repo_root / 'VOYNICH_FULL_TRANSLATED_FINAL_v134.txt'
    zl_path = Path(r'C:\Users\Andrey\Downloads\voynich\ZL_ivtff_2b.txt')

    locus_map = parse_zl_locus_map(zl_path)
    tok_re = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')

    grapheme_to_direct = {}
    with open(v134_path, 'r', encoding='utf-8') as f:
        for line in f:
            m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', line.strip())
            if not m:
                continue
            locus, rest = m.groups()
            tokens = tok_re.findall(rest)
            eva_toks = locus_map.get(locus, [])
            for idx, tok in enumerate(tokens):
                if tok.startswith('【') and idx < len(eva_toks):
                    w = eva_toks[idx]
                    g = to_true_graphemes(w)
                    if len(g) >= 4:
                        grapheme_to_direct.setdefault(g, f'{w}{tok}')

    hits = []
    cands = []
    for w, loc in CORE_39:
        g = to_true_graphemes(w)
        if len(g) >= 4:
            cands.append((w, loc, g))
            if g in grapheme_to_direct:
                hits.append(f'  * {loc:10s} | {w:13s} -> Graph[{g}] == {grapheme_to_direct[g]}')

    null_hits = 0
    trials = 2000
    if cands and grapheme_to_direct:
        for _ in range(trials):
            _, _, g = random.choice(cands)
            gl = list(g)
            random.shuffle(gl)
            if ''.join(gl) in grapheme_to_direct:
                null_hits += 1

    obs_r = len(hits) / max(len(cands), 1) * 100.0
    null_r = null_hits / trials * 100.0
    lift = obs_r / max(null_r, 0.01)

    out = [
        '=' * 94,
        '  29 — TRUE PALEOGRAHIC LIGATURE EQUIVALENCE AUDIT (FINAL 39 CORE TOKENS)',
        '=' * 94,
        f'  Evaluated >=4-grapheme forms     : {len(cands)} (from 39 remaining core words)',
        f'  Ligature-Class Match vs Null     : {len(hits)}/{len(cands)} ({obs_r:.2f}% vs {null_r:.2f}% shuffled -> Lift = {lift:.2f}x | {"ACCEPTED" if lift >= 3.0 else "REJECTED"})\n',
        '  LIGATURE EQUIVALENCE MATCHES:'
    ]
    out.extend(hits if hits else ['  (no matches above strict Lift >= 3.0x threshold)'])
    out.append('=' * 94)

    rep = repo_root / 'reports' / '29_ligature_equivalence_report.txt'
    rep.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
