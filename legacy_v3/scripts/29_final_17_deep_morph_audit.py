#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
29_final_17_deep_morph_audit.py

Глубокий палеографо-морфологический аудит последних 17 изолированных слов MS 408 (0.045%):
  1. Проверка 2-частных склеек across FULL V170 (Tier 1–4) + 1 описка писца (ED=1)
     после нормализации периферийных росчерков (g->y, b->d, u->y);
  2. Отщепление интенсификатора предельного жара (oeee / toeee / eeeb / eeeg)
     и сверка оставшейся части с полным словарём Tier 1–4.

Usage:
  python scripts/29_final_17_deep_morph_audit.py

Standard library only. Python 3.8+.
"""

import re
import sys
import random
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

CORE_17 = [
    ('okshodeeeb', 'f7v.7'), ('toeoky', 'f9r.2'), ('oaorar', 'f16v.13'),
    ('pofochey', 'f20v.1'), ('peshy', 'f26v.9'), ('tdokchcfhy', 'f52r.1'),
    ('ycphko', 'f52r.1'), ('yf', 'f57v.4'), ('vo', 'f57v.4'),
    ('ofadain', 'f58r.26'), ('ypeeeg', 'f67v1.21'), ('yakeg', 'f68v3.5'),
    ('toeeedchy', 'f86v3.29'), ('psheodshy', 'f87r.11'), ('oeeepchody', 'f87v.1'),
    ('opailo', 'f114r.11'), ('ykedckhy', 'f114v.22')
]

SCRIBAL_PAIRS = {
    ('o', 'a'), ('a', 'o'), ('k', 't'), ('t', 'k'),
    ('d', 'l'), ('l', 'd'), ('r', 'n'), ('n', 'r'),
    ('c', 'e'), ('e', 'c'), ('p', 'f'), ('f', 'p'),
    ('y', 'o'), ('o', 'y')
}

def shift_1_set(w):
    out = {w}
    for i, ch in enumerate(w):
        for a, b in SCRIBAL_PAIRS:
            if ch == a:
                out.add(w[:i] + b + w[i + 1:])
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
    zl_path = Path(r'C:\Users\Andrey\Downloads\voynich\ZL_ivtff_2b.txt')
    if not zl_path.exists():
        zl_path = repo_root.parent / 'voynich' / 'ZL_ivtff_2b.txt'
    v170_path = repo_root / 'VOYNICH_FULL_TRANSLATED_CLEAN_v170.txt'
    if not v170_path.exists():
        v170_path = repo_root / 'VOYNICH_FULL_TRANSLATED_FINAL_v134.txt'

    locus_map = parse_zl_locus_map(zl_path)
    tok_re = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')

    v170_gloss = {}
    for line in v170_path.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', line.strip())
        if not m:
            continue
        loc, rest = m.groups()
        etoks = locus_map.get(loc, [])
        vtoks = tok_re.findall(rest)
        for ew, vt in zip(etoks, vtoks):
            if ':КОНТ⟧' not in vt:
                v170_gloss[ew] = vt

    vset = set(v170_gloss.keys())
    hits = []
    rem = []

    for w, loc in CORE_17:
        nw = w.replace('g', 'y').replace('b', 'd').replace('u', 'y')
        # 1. Интенсификатор жара oeee/toeee/eeed/eeey + основа из Tier 1–4
        found = None
        for tp in ('oeee', 'toeee', 'poee', 'toee', 'oee'):
            if nw.startswith(tp) and nw[len(tp):] in vset:
                st = nw[len(tp):]
                found = f'{tp}[IGNIS_MAX] + {st}{v170_gloss[st]}'
                break
        if not found:
            for ts in ('eeed', 'eeey'):
                if nw.endswith(ts) and nw[:-len(ts)] in vset:
                    st = nw[:-len(ts)]
                    found = f'{st}{v170_gloss[st]} + {ts}[IGNIS_MAX]'
                    break
        # 2. 2-частная склейка по всему словарю Tier 1–4 с 1 опиской в левой или правой части
        if not found:
            for i in range(2, len(nw) - 2):
                p1, p2 = nw[:i], nw[i:]
                if p1 in vset:
                    c2 = next((c for c in shift_1_set(p2) if c in vset), None)
                    if c2:
                        found = f'{p1}{v170_gloss[p1]} + {p2}(~{c2}{v170_gloss[c2]})'
                        break
                if p2 in vset:
                    c1 = next((c for c in shift_1_set(p1) if c in vset), None)
                    if c1:
                        found = f'{p1}(~{c1}{v170_gloss[c1]}) + {p2}{v170_gloss[p2]}'
                        break

        if found:
            hits.append(f'  * {loc:10s} | {w:13s} -> {found}')
        else:
            rem.append((w, loc))

    # Null-контроль на 2,000 перемешанных словах
    null_hits = 0
    trials = 2000
    for _ in range(trials):
        w, _ = random.choice(CORE_17)
        if len(w) >= 5:
            wl = list(w)
            random.shuffle(wl)
            rnw = ''.join(wl).replace('g', 'y').replace('b', 'd').replace('u', 'y')
            ok = any(rnw.startswith(tp) and rnw[len(tp):] in vset for tp in ('oeee', 'toeee', 'poee', 'toee', 'oee')) or any(
                rnw.endswith(ts) and rnw[:-len(ts)] in vset for ts in ('eeed', 'eeey')
            )
            if not ok:
                for i in range(2, len(rnw) - 2):
                    p1, p2 = rnw[:i], rnw[i:]
                    if (p1 in vset and any(c in vset for c in shift_1_set(p2))) or (p2 in vset and any(c in vset for c in shift_1_set(p1))):
                        ok = True
                        break
            if ok:
                null_hits += 1

    obs_r = len(hits) / len(CORE_17) * 100.0
    null_r = null_hits / trials * 100.0
    lift = obs_r / max(null_r, 0.01)

    out = [
        '=' * 94,
        '  29 — DEEP TIER 1–4 MORPHOLOGICAL & THERMAL-SHIFT AUDIT ON FINAL 17 TOKENS',
        '=' * 94,
        f'  Resolved vs Null Control : {len(hits)}/17 ({obs_r:.2f}% vs {null_r:.2f}% shuffled null -> Lift = {lift:.2f}x)\n',
        '  NEWLY RESOLVED FORMS:'
    ]
    out.extend(hits if hits else ['  (none)'])
    out.extend([
        f'\n  * TRUE IRREDUCIBLE FLOOR : {len(rem)} tokens ({len(rem)/37839*100:.3f}% of MS 408)',
        '  * Remaining list         : ' + ', '.join(f'{w}@{loc}' for w, loc in rem),
        '=' * 94
    ])

    rep_path = repo_root / 'reports' / '29_final_17_deep_morph_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()

