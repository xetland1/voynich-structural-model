#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
15_cascade_stroke_split_and_venetian_audit.py

Проверка последних 36 изолированных слов MS 408 двумя неиспользованными ранее
комбинированными методами:
  1. Каскад «Нормализация периферийного росчерка (g->y, b->d, u->y, z->s, x->s)
     + 2-частное разбиение (W1 + W2 из DIRECT+)» с Null-контролем на шаффлах;
  2. Североитальянский / венецианский фармакопейный лексикон XV века
     (слова с z- и -x: zedoaria, zinziber, zaffaranus, styrax, borax, radix, cortex, pix).

Usage:
  python scripts/15_cascade_stroke_split_and_venetian_audit.py

Standard library only. Python 3.8+.
"""

import re
import sys
import random
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

CORE_36 = [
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
    ('oeesysarx', 'f106v.30'), ('paichy', 'f107r.42'), ('fcheokair', 'f108r.17'),
    ('kshartar', 'f111v.12'), ('opailo', 'f114r.11'), ('ykedckhy', 'f114v.22')
]

VENETIAN_ITALIAN_TERMS = {
    'zdr': 'zedoaria (цедоария / куркума — пряный корень в венецианской аптеке)',
    'zns': 'zinziber / zenzero (имбирь)',
    'zfr': 'zaffaranus / zafferano (шафран)',
    'zcc': 'zuccarum / zucchero (сахар для сиропов и электуариев)',
    'strx': 'styrax / storax (стиракс, ароматическая смола)',
    'brx': 'borax (бура)',
    'crtx': 'cortex (кора)',
    'slx': 'salix / silex (ива / кремень)',
    'srx': 'sorex / serix / styrax (смола / трава)',
}

SCRIBAL_PAIRS = {
    ('o', 'a'), ('a', 'o'), ('k', 't'), ('t', 'k'),
    ('d', 'l'), ('l', 'd'), ('r', 'n'), ('n', 'r'),
    ('c', 'e'), ('e', 'c'), ('p', 'f'), ('f', 'p'),
}

def is_shift_1(w1, w2):
    if len(w1) == len(w2):
        diffs = [(a, b) for a, b in zip(w1, w2) if a != b]
        return len(diffs) == 1 and diffs[0] in SCRIBAL_PAIRS
    if abs(len(w1) - len(w2)) == 1:
        lg, sh = (w1, w2) if len(w1) > len(w2) else (w2, w1)
        return any(lg[:i] + lg[i + 1:] == sh and lg[i] in 'eioay' for i in range(len(lg)))
    return False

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

def norm_peripheral(w):
    return (
        w.replace('g', 'y')
         .replace('b', 'd')
         .replace('u', 'y')
         .replace('z', 's')
         .replace('x', 's')
    )

def split_2_direct(w, direct_plus):
    for i in range(2, len(w) - 1):
        p1, p2 = w[:i], w[i:]
        if p1 in direct_plus and p2 in direct_plus:
            return f'{p1} + {p2}'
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

    direct_words = set()
    all_eva = set()
    for line in v134_path.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', line.strip())
        if not m:
            continue
        locus, rest = m.groups()
        tokens = tok_re.findall(rest)
        eva_toks = locus_map.get(locus, [])
        for idx, tok in enumerate(tokens):
            if idx < len(eva_toks):
                w = eva_toks[idx]
                all_eva.add(w)
                if tok.startswith('【') or tok.startswith('≈【'):
                    direct_words.add(w)

    direct_plus = set(direct_words)
    by_len = {}
    for dw in direct_words:
        by_len.setdefault(len(dw), []).append(dw)
    for w in all_eva:
        if len(w) >= 3 and w not in direct_plus:
            for cl in (len(w) - 1, len(w), len(w) + 1):
                if any(is_shift_1(w, dw) for dw in by_len.get(cl, ())):
                    direct_plus.add(w)
                    break

    cascade_hits = []
    venetian_hits = []
    rem_final = []

    for w, loc in CORE_36:
        nw = norm_peripheral(w)
        sp = split_2_direct(nw, direct_plus) if nw != w else None
        if sp:
            cascade_hits.append(f'  * {loc:10s} | {w:13s} -> norm({nw}) = {sp}')
            continue

        # Венецианско-итальянские согласные каркасы (с сохранением z и x)
        sk = re.sub(r'[aeiouyh]+', '', w)
        sk = re.sub(r'(.)\1+', r'\1', sk)
        v_match = next((desc for vsk, desc in VENETIAN_ITALIAN_TERMS.items() if vsk in sk), None)
        if v_match:
            venetian_hits.append(f'  * {loc:10s} | {w:13s} | skel=[{sk}] -> {v_match}')
            continue

        rem_final.append((w, loc))

    # Null-контроль на перемешанных буквах
    null_hits = 0
    trials = 2000
    for _ in range(trials):
        w, _ = random.choice(CORE_36)
        if len(w) >= 5:
            wl = list(w)
            random.shuffle(wl)
            rw = ''.join(wl)
            nrw = norm_peripheral(rw)
            if nrw != rw and split_2_direct(nrw, direct_plus):
                null_hits += 1

    obs_r = len(cascade_hits) / len(CORE_36) * 100.0
    null_r = null_hits / trials * 100.0
    lift = obs_r / max(null_r, 0.01)

    out = [
        '=' * 94,
        '  15 — CASCADE (PERIPHERAL STROKE + 2-PART SPLIT) & VENETIAN ORTHOGRAPHY AUDIT (CORE-36)',
        '=' * 94,
        f'  1. CASCADE (g/b/u/z/x -> y/d/s + 2-Part DIRECT+ Split): {len(cascade_hits)}/36 ({obs_r:.2f}% vs {null_r:.2f}% null -> Lift = {lift:.2f}x)',
    ]
    out.extend(cascade_hits if cascade_hits else ['     (none)'])
    out.extend([
        f'\n  2. VENETIAN / NORTH ITALIAN ORTHOGRAPHIC MARKERS (z / x): {len(venetian_hits)}/36',
    ])
    out.extend(venetian_hits if venetian_hits else ['     (none)'])
    out.extend([
        f'\n  * FINAL IRREDUCIBLE FLOOR : {len(rem_final)} tokens ({len(rem_final)/37839*100:.2f}% of MS 408)',
        '  * Remaining list          : ' + ', '.join(f'{w}@{loc}' for w, loc in rem_final),
        '=' * 94
    ])

    rep_path = repo_root / 'reports' / '15_cascade_and_venetian_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
