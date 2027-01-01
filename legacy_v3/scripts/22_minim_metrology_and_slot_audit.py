#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
22_minim_metrology_and_slot_audit.py

Проверка трёх новых гипотез на последних 30 изолированных словах MS 408:
  1. Medieval Apothecary Metrology & Fractional Measures:
     поиск редких названий мер веса и объёма XV века (quartarium, sextarius,
     manipulus, pugillus, granum, cyathus, libra, gutta) с Null-контролем;
  2. Bastarda Minim-Chain & Ascender Confusion (iii <-> ii, in <-> m, ir <-> n, l <-> b):
     нормализация серий вертикальных штрихов (миним) и сверка со словарём V170;
  3. Full Inspection of f105v.32 comma boundary + Markov Context-Slot Imputation
     (предсказание синтаксической роли каждого оставшегося слова по его соседям).

Usage:
  python scripts/22_minim_metrology_and_slot_audit.py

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

CORE_30 = [
    ('kodalchy', 'f4r.1'), ('okshodeeeb', 'f7v.7'), ('toeoky', 'f9r.2'),
    ('oaorar', 'f16v.13'), ('zepchy', 'f17r.7'), ('pofochey', 'f20v.1'),
    ('peshy', 'f26v.9'), ('tdokchcfhy', 'f52r.1'), ('ycphko', 'f52r.1'),
    ('poeeockhey', 'f57r.1'), ('yf', 'f57v.4'), ('vo', 'f57v.4'),
    ('ofadain', 'f58r.26'), ('aofchal', 'f66v.9'), ('okydseog', 'f67v2.13'),
    ('oeepoaly', 'f67v2.13'), ('ypeeeg', 'f67v1.21'), ('chkchykoly', 'f68r1.7'),
    ('yakeg', 'f68v3.5'), ('stolpchy', 'f80v.7'), ('ofalsheky', 'f81v.1'),
    ('toeeedchy', 'f86v3.29'), ('psheodshy', 'f87r.11'), ('oeeepchody', 'f87v.1'),
    ('kesoar', 'f105r.14'), ('rairapy', 'f105v.32'), ('fcheokair', 'f108r.17'),
    ('kshartar', 'f111v.12'), ('opailo', 'f114r.11'), ('ykedckhy', 'f114v.22')
]

METROLOGY_TERMS = {
    'krtr': 'quartarium / quartar (кварта — мера объёма/веса 1/4)',
    'sxtr': 'sextarius (секстарий — мера жидкости)',
    'mnpl': 'manipulus (горсть — аптекарская мера трав)',
    'pgls': 'pugillus (щепоть — мера цветков/семян)',
    'grn': 'granum (гран — минимальная аптекарская мера)',
    'cths': 'cyathus (киаф — мерная чаша)',
    'lbr': 'libra / pfund (фунт)',
    'gtt': 'gutta (капля)',
    'pl': 'ampulla / fiola / phiala (склянка / фиал)',
    'ksr': 'caesura / cassia / kesar (мера отсечения / кассия)',
}

def minim_skeleton(w):
    """Схлопывает последовательности штрихов-миним (i, n, m, u, r) в единый класс M."""
    s = w.lower()
    s = re.sub(r'[inmur]+', 'M', s)
    s = re.sub(r'e+', 'E', s)
    return s

def parse_zl(zl_path):
    raw_lines = {}
    clean_lines = {}
    for line in zl_path.read_text(encoding='utf-8', errors='ignore').splitlines():
        if line.strip().startswith('#') or not line.startswith('<'):
            continue
        m = re.match(r'^<([^>]+)>\s*(.*)$', line)
        if m:
            loc, rest = m.group(1), m.group(2).strip()
            raw_lines[loc] = rest
            clean = re.sub(r'<!.*?>|<[^>]*>|\[([^:\]]+):[^\]]+\]|\{([^}]*)\}|@\d+;|[?!*]', r'\1\2', rest)
            toks = [w.strip().lower() for w in re.split(r'[.,\s]+', clean) if w.strip()]
            if toks:
                clean_lines[loc] = toks
    return raw_lines, clean_lines

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    zl_path = Path(r'C:\Users\Andrey\Downloads\voynich\ZL_ivtff_2b.txt')
    if not zl_path.exists():
        zl_path = repo_root.parent / 'voynich' / 'ZL_ivtff_2b.txt'
    v170_path = repo_root / 'VOYNICH_FULL_TRANSLATED_CLEAN_v170.txt'
    if not v170_path.exists():
        v170_path = repo_root / 'VOYNICH_FULL_TRANSLATED_FINAL_v134.txt'

    raw_zl, clean_zl = parse_zl(zl_path)
    tok_re = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')

    known_gloss = {}
    minim_to_known = {}
    ctx_transitions = defaultdict(Counter)

    for line in v170_path.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', line.strip())
        if not m:
            continue
        loc, rest = m.groups()
        etoks = clean_zl.get(loc, [])
        vtoks = tok_re.findall(rest)
        if not etoks or not vtoks:
            continue
        for i, (ew, vt) in enumerate(zip(etoks, vtoks)):
            if vt.startswith('【') or vt.startswith('≈【'):
                known_gloss[ew] = vt
                ms = minim_skeleton(ew)
                if len(ms) >= 4:
                    minim_to_known.setdefault(ms, f'{ew}{vt}')
                left_t = vtoks[i - 1] if i > 0 else 'START'
                right_t = vtoks[i + 1] if i + 1 < len(vtoks) else 'END'
                # Обобщённый класс роли
                role = 'PROCESS' if any(k in vt for k in ('вари', 'смешай', 'кипяти', 'разотри', 'влей', 'вытяжка', 'мацерация')) else (
                       'SUBSTANCE' if any(k in vt for k in ('трава', 'корень', 'лист', 'цветок', 'жидкость', 'дистиллят', 'порошок', 'экстракт', 'смола')) else (
                       'VESSEL_DOSE' if any(k in vt for k in ('сосуд', 'куб', 'часть', 'мера', 'весу', 'готово')) else 'QUAL_MOD'))
                ctx_transitions[(left_t, right_t)][role] += 1
                ctx_transitions[('ANY', right_t)][role] += 1
                ctx_transitions[(left_t, 'ANY')][role] += 1

    metro_hits = []
    minim_hits = []
    slot_predictions = []

    for w, loc_pref in CORE_30:
        full_loc = next((k for k in clean_zl if k.startswith(loc_pref + ',')), '')
        # 1. Метрология XV века
        sk = re.sub(r'(.)\1+', r'\1', re.sub(r'[aeiouyh]+', '', w.replace('sh', '')))
        for msk, desc in METROLOGY_TERMS.items():
            if len(msk) >= 3 and msk in sk:
                metro_hits.append(f'  * {full_loc:13s} | {w:12s} | skel=[{sk}] -> {desc}')

        # 2. Minim-скелет (ошибка подсчёта вертикальных штрихов в Bastarda)
        ms = minim_skeleton(w)
        if len(ms) >= 4 and ms in minim_to_known and minim_to_known[ms].split('【')[0].replace('≈', '') != w:
            minim_hits.append(f'  * {full_loc:13s} | {w:12s} -> Minim[{ms}] == {minim_to_known[ms]}')

        # 3. Предсказание синтаксической роли по соседям
        v_line = next((l for l in v170_path.read_text(encoding='utf-8').splitlines() if l.startswith(full_loc + ' ')), '')
        vtoks = tok_re.findall(v_line)
        etoks = clean_zl.get(full_loc, [])
        if w in etoks and len(vtoks) == len(etoks):
            idx = etoks.index(w)
            lt = vtoks[idx - 1] if idx > 0 else 'START'
            rt = vtoks[idx + 1] if idx + 1 < len(vtoks) else 'END'
            dist = ctx_transitions[(lt, rt)] or (ctx_transitions[(lt, 'ANY')] + ctx_transitions[('ANY', rt)])
            top_role = dist.most_common(1)[0][0] if dist else 'DIAGRAM_SIGIL'
            slot_predictions.append(f'  * {full_loc:13s} | {w:12s} -> Predicted Slot: {top_role:13s} (L={lt} | R={rt})')

    # Null-контроль для Minim-скелета
    null_m = 0
    trials = 2000
    for _ in range(trials):
        w, _ = random.choice(CORE_30)
        if len(w) >= 5:
            wl = list(w)
            random.shuffle(wl)
            rms = minim_skeleton(''.join(wl))
            if len(rms) >= 4 and rms in minim_to_known:
                null_m += 1

    obs_m = len(minim_hits) / len(CORE_30) * 100.0
    null_m_r = null_m / trials * 100.0

    out = [
        '=' * 94,
        '  22 — APOTHECARY METROLOGY, BASTARDA MINIM-CONFUSION & CONTEXT-SLOT AUDIT (CORE-30)',
        '=' * 94,
        f'  1. FULL RAW LINE AT f105v.32 (COMMA BOUNDARY CHECK):',
        f'     * {raw_zl.get("f105v.32,+P0", "")}\n',
        f'  2. MEDIEVAL APOTHECARY METROLOGY & MEASURES: {len(metro_hits)}/30 tokens',
    ]
    out.extend(metro_hits if metro_hits else ['     (none)'])
    out.extend([
        f'\n  3. BASTARDA MINIM-CHAIN CONFUSION (iii/ii/n/m/u/r -> M): {len(minim_hits)}/30 ({obs_m:.2f}% vs {null_m_r:.2f}% shuffled null -> Lift = {obs_m/max(null_m_r,0.01):.2f}x)',
    ])
    out.extend(minim_hits if minim_hits else ['     (none)'])
    out.extend([
        '\n  4. MARKOV CONTEXT-SLOT IMPUTATION FOR REMAINING ISOLATED TOKENS:'
    ])
    out.extend(slot_predictions)
    out.append('=' * 94)

    rep_path = repo_root / 'reports' / '22_metrology_minim_and_slot_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
