#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
30_midline_15_transposition_and_dossier.py

Детальное досье по всем 15 оставшимся внутристрочным (MID) словам MS 408
и проверка гипотезы о метатезе / перестановке соседних знаков писцом (Damerau transposition:
ab <-> ba) с жёстким Null-контролем (Lift >= 3.0x).
"""

import re
import sys
import random
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

MID_15 = [
    ('toeoky', 'f9r.2'),
    ('zepchy', 'f17r.7'),
    ('pofochey', 'f20v.1'),
    ('peshy', 'f26v.9'),
    ('chkcheeu', 'f35v.6'),
    ('ycphko', 'f52r.1'),
    ('yf', 'f57v.4'),
    ('vo', 'f57v.4'),
    ('ofadain', 'f58r.26'),
    ('aofchal', 'f66v.9'),
    ('ypeeeg', 'f67v1.21'),
    ('yakeg', 'f68v3.5'),
    ('oeeepchody', 'f87v.1'),
    ('oeesysarx', 'f106v.30'),
    ('deeoltedy', 'f107r.4'),
    ('paichy', 'f107r.42'),
]

def transpositions_1(word):
    out = set()
    for i in range(len(word) - 1):
        if word[i] != word[i + 1]:
            out.add(word[:i] + word[i + 1] + word[i] + word[i + 2:])
    return out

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

    direct_gloss = {}
    line_tokens = {}
    with open(v134_path, 'r', encoding='utf-8') as f:
        for line in f:
            m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', line.strip())
            if not m:
                continue
            locus, rest = m.groups()
            tokens = tok_re.findall(rest)
            eva_toks = locus_map.get(locus, [])
            line_tokens[locus] = (eva_toks, tokens)
            for idx, tok in enumerate(tokens):
                if (tok.startswith('【') or tok.startswith('≈【')) and idx < len(eva_toks):
                    direct_gloss[eva_toks[idx]] = tok

    direct_vocab = set(direct_gloss.keys())

    trans_hits = []
    dossier_lines = []

    for idx, (w, loc_prefix) in enumerate(MID_15, 1):
        # Ищем полную строку в V134
        full_loc = next((k for k in line_tokens if k.startswith(loc_prefix + ',')), '')
        eva_row, v_row = line_tokens.get(full_loc, ([], []))
        pos = eva_row.index(w) if w in eva_row else -1

        left_ctx = f'{eva_row[pos-1]}{v_row[pos-1]}' if pos > 0 and pos - 1 < len(v_row) else 'START'
        right_ctx = f'{eva_row[pos+1]}{v_row[pos+1]}' if pos >= 0 and pos + 1 < len(v_row) else 'END'

        t_match = next((cand for cand in transpositions_1(w) if cand in direct_vocab), None)
        if t_match:
            trans_hits.append(f'  * {full_loc:12s} | {w:12s} <-> {t_match}{direct_gloss[t_match]}')

        dossier_lines.append(
            f'  {idx:2d}. {full_loc:13s} | EVA: {w:12s} | {("TRANSPOSITION -> " + t_match + direct_gloss[t_match]) if t_match else "ISOLATED UNIQUE"}\n'
            f'      Context: {left_ctx}  --->  [{w}]  --->  {right_ctx}'
        )

    # Null-контроль на случайных перестановках
    null_t = 0
    trials = 2000
    for _ in range(trials):
        w, _ = random.choice(MID_15)
        wl = list(w)
        random.shuffle(wl)
        rw = ''.join(wl)
        if any(c in direct_vocab for c in transpositions_1(rw)):
            null_t += 1

    obs_r = len(trans_hits) / len(MID_15) * 100.0
    null_r = null_t / trials * 100.0
    lift = obs_r / max(null_r, 0.01)

    out = [
        '=' * 94,
        '  30 — COMPLETE DOSSIER OF THE 16 MID-LINE CORE HAPAXES & TRANSPOSITION TEST',
        '=' * 94,
        f'  Damerau Transposition (ab <-> ba) vs Null : {len(trans_hits)}/{len(MID_15)} ({obs_r:.2f}% vs {null_r:.2f}% -> Lift = {lift:.2f}x)\n',
        '  DETAILED LINE-BY-LINE CONTEXT DOSSIER:'
    ] + dossier_lines + ['=' * 94]

    rep = repo_root / 'reports' / '30_midline_16_dossier.txt'
    rep.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
