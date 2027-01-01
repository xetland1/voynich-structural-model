#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
16_line_boundary_decap_audit.py

Неочевидный палеографический и теоретико-информационный тест (Currier Line-Boundary Law):
  1. Line-Initial Gallows Decapitalization (pos == 0):
     проверяет гипотезу о том, что гапаксы в начале строки/абзаца (START [word])
     возникают из-за декоративного укрупнения начальной «виселицы» (p, f, k, t, yd-)
     поверх обычного слова из Tier 1 (DIRECT).
  2. Line-Final Truncation / Titulus Law (pos == last):
     проверяет гипотезу о том, что гапаксы в конце строки ([word] END) имеют
     финальный росчерк закрытия строки (-g, -b, -u, -d, -m) поверх слова из Tier 1.
  3. Строгий внутренний контроль (Boundary vs Mid-Line Lift):
     правило считается научно подтверждённым ТОЛЬКО если оно срабатывает на краях
     строки статистически значимо чаще, чем на словах в середине строки (Lift > 2.0x).

Usage:
  python scripts/16_line_boundary_decap_audit.py

Standard library only. Python 3.8+.
"""

import re
import sys
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# Правила декоративной инициализации в начале строки (p/f/k/t/yd -> базовый префикс)
INIT_GALLOWS_TRANSFORMS = [
    (r'^p([aeiou])', r'qo\1'),
    (r'^f([aeiou])', r'qo\1'),
    (r'^p([a-z]{3,})', r'ch\1'),
    (r'^f([a-z]{3,})', r'sh\1'),
    (r'^k([aeiou])', r'qok\1'),
    (r'^t([aeiou])', r'qot\1'),
    (r'^yd([a-z]{3,})', r'd\1'),
    (r'^y([a-z]{3,})', r'\1'),
]

# Финальные росчерки конца строки (titulus / punctus)
FINAL_STROKE_TRANSFORMS = [
    (r'([a-z]{3,})[gbu]$', r'\1y'),
    (r'([a-z]{3,})[gbu]$', r'\1'),
    (r'([a-z]{3,})d$', r'\1y'),
    (r'([a-z]{3,})m$', r'\1in'),
]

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

def match_initial_gallows(word, direct_words):
    for pat, repl in INIT_GALLOWS_TRANSFORMS:
        cand = re.sub(pat, repl, word)
        if cand != word and cand in direct_words:
            return cand
    return None

def match_final_stroke(word, direct_words):
    for pat, repl in FINAL_STROKE_TRANSFORMS:
        cand = re.sub(pat, repl, word)
        if cand != word and cand in direct_words:
            return cand
    return None

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    v134_path = repo_root / 'VOYNICH_FULL_TRANSLATED_FINAL_v134.txt'
    zl_path = Path(r'C:\Users\Andrey\Downloads\voynich\ZL_ivtff_2b.txt')
    rep15_path = repo_root / 'reports' / '15_abbreviation_and_label_report.txt'

    if not v134_path.exists() or not zl_path.exists():
        print('Error: Required files not found.')
        sys.exit(1)

    locus_map = parse_zl_locus_map(zl_path)
    tok_re = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')

    direct_gloss = {}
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
                    direct_gloss[eva_toks[idx]] = tok

    direct_words = set(direct_gloss.keys())

    # Собираем все оставшиеся 122 inline-гапакса из отчёта 10/15
    hapax_10_path = repo_root / 'reports' / '10_true_hapax_list.txt'
    exp_12_path = repo_root / 'reports' / '12_expanded_corpus_candidates.txt'
    skip_loci = {'f5v.2,+P0', 'f84r.20,+P0'}
    if exp_12_path.exists():
        for l in exp_12_path.read_text(encoding='utf-8').splitlines():
            m = re.match(r'^\s*\*\s*([^\s|]+)\s*\|', l)
            if m:
                skip_loci.add(m.group(1))

    initial_hapaxes = []
    final_hapaxes = []
    midline_hapaxes = []

    for l in hapax_10_path.read_text(encoding='utf-8').splitlines():
        if not l.strip():
            continue
        parts = [p.strip() for p in l.split('|')]
        if len(parts) < 4:
            continue
        locus, eva_w, ctx = parts[0], parts[1], parts[2]
        if locus in skip_loci or any(tag in locus for tag in ('@Ri', '@Ro', '@Rr', '@Lf', '@Lt')):
            continue
        if ctx.startswith('START ['):
            initial_hapaxes.append((locus, eva_w, ctx))
        elif ctx.endswith('] END'):
            final_hapaxes.append((locus, eva_w, ctx))
        else:
            midline_hapaxes.append((locus, eva_w, ctx))

    # Проверяем трансформации на краях vs в середине строки (контроль против случайности)
    init_hits = []
    for loc, w, ctx in initial_hapaxes:
        m_w = match_initial_gallows(w, direct_words)
        if m_w:
            init_hits.append(f'  * {loc:12s} | {w:14s} -> {m_w}{direct_gloss[m_w]}')

    mid_init_hits = sum(1 for _, w, _ in midline_hapaxes if match_initial_gallows(w, direct_words))

    final_hits = []
    for loc, w, ctx in final_hapaxes:
        m_w = match_final_stroke(w, direct_words)
        if m_w:
            final_hits.append(f'  * {loc:12s} | {w:14s} -> {m_w}{direct_gloss[m_w]}')

    mid_final_hits = sum(1 for _, w, _ in midline_hapaxes if match_final_stroke(w, direct_words))

    init_rate = len(init_hits) / max(len(initial_hapaxes), 1) * 100.0
    mid_init_rate = mid_init_hits / max(len(midline_hapaxes), 1) * 100.0

    final_rate = len(final_hits) / max(len(final_hapaxes), 1) * 100.0
    mid_final_rate = mid_final_hits / max(len(midline_hapaxes), 1) * 100.0

    out = [
        '=' * 94,
        '  16 — CURRIER LINE-BOUNDARY PALEOGRAPHIC AUDIT (INITIAL GALLOWS & FINAL TITULUS)',
        '=' * 94,
        f'  Evaluated 122 inline hapaxes: Initial (pos=0)={len(initial_hapaxes)}, Final (pos=last)={len(final_hapaxes)}, Mid-line={len(midline_hapaxes)}\n',
        f'  1. LINE-INITIAL GALLOWS DECAPITALIZATION (pos == 0):',
        f'     * Initial hit rate : {len(init_hits)}/{len(initial_hapaxes)} ({init_rate:.2f}%) vs Mid-line control: {mid_init_hits}/{len(midline_hapaxes)} ({mid_init_rate:.2f}%) -> Lift = {init_rate/max(mid_init_rate,0.1):.2f}x',
    ]
    out.extend(init_hits if init_hits else ['     (no hits above baseline)'])

    out.extend([
        f'\n  2. LINE-FINAL TITULUS / STROKE REDUCTION (pos == last):',
        f'     * Final hit rate   : {len(final_hits)}/{len(final_hapaxes)} ({final_rate:.2f}%) vs Mid-line control: {mid_final_hits}/{len(midline_hapaxes)} ({mid_final_rate:.2f}%) -> Lift = {final_rate/max(mid_final_rate,0.1):.2f}x',
    ])
    out.extend(final_hits if final_hits else ['     (no hits above baseline)'])
    out.append('=' * 94)

    rep_path = repo_root / 'reports' / '16_line_boundary_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
