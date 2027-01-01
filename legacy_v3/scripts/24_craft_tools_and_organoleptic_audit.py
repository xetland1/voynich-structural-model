#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
24_craft_tools_and_organoleptic_audit.py

Локальный аудит последних 26 изолированных слов MS 408 (0.068%) по двум пластам
цехового словаря XV века (Ульм / Аугсбург / Падуя) с обязательным Null-контролем:
  1. Цеховая утварь, фильтры и герметики (pech = смола/вар, becher = чаша,
     wachs = воск, sieb = сито, mörser = ступка, dampf = пар, glut = угли);
  2. Органолептические тесты готовности рецепта (lauter/klar = прозрачный,
     sauer = кислый, bitter = горький, lind = мягкий, zäh = вязкий).

Usage:
  python scripts/24_craft_tools_and_organoleptic_audit.py

Standard library only. Python 3.8+.
"""

import re
import sys
import random
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

CORE_26 = [
    ('kodalchy', 'f4r.1'), ('okshodeeeb', 'f7v.7'), ('toeoky', 'f9r.2'),
    ('oaorar', 'f16v.13'), ('zepchy', 'f17r.7'), ('pofochey', 'f20v.1'),
    ('peshy', 'f26v.9'), ('tdokchcfhy', 'f52r.1'), ('ycphko', 'f52r.1'),
    ('poeeockhey', 'f57r.1'), ('yf', 'f57v.4'), ('vo', 'f57v.4'),
    ('ofadain', 'f58r.26'), ('aofchal', 'f66v.9'), ('okydseog', 'f67v2.13'),
    ('oeepoaly', 'f67v2.13'), ('ypeeeg', 'f67v1.21'), ('chkchykoly', 'f68r1.7'),
    ('yakeg', 'f68v3.5'), ('toeeedchy', 'f86v3.29'), ('psheodshy', 'f87r.11'),
    ('oeeepchody', 'f87v.1'), ('rairapy', 'f105v.32'), ('fcheokair', 'f108r.17'),
    ('opailo', 'f114r.11'), ('ykedckhy', 'f114v.22')
]

CRAFT_AND_SENSORY_LEXICON = {
    # Цеховая утварь, фильтры, герметики
    'bchr': 'becher / pecher (мерный стакан / чаша)',
    'pfnn': 'pfanne (выпаривательная сковорода / чаша)',
    'pch': 'pech / pix (смола / вар для герметизации)',
    'wchs': 'wachs / cera (воск для уплотнения / мазей)',
    'mrsr': 'mörser / mortarium (ступка)',
    'dmpf': 'dampf / vapor (пар при перегонке)',
    'glt': 'glut / prunae (жар / раскалённые угли)',
    'rch': 'rauch / fumus (дым / возгонка)',
    'gls': 'glas / vitrum (стеклянный сосуд)',
    # Органолептические тесты готовности
    'ltr': 'lauter / clarus (прозрачный / очищенный)',
    'klr': 'klar / clarus (светлый / чистый)',
    'trb': 'trüb / turbidus (мутный / с осадком)',
    'bttr': 'bitter / amarus (горький на вкус)',
    'sr': 'sauer / acidus (кислый)',
    'lnd': 'lind / mollis (мягкий / нежный)',
    'kdl': 'kühl / frigidus (прохладный / остуженный)',
}

def cons_skel(w):
    s = re.sub(r'[^a-z]', '', w.lower())
    s = s.replace('sh', 'ch').replace('ph', 'f')
    s = re.sub(r'[aeiouyh]+', '', s)
    s = re.sub(r'(.)\1+', r'\1', s)
    return s

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent

    hits = []
    rem = []
    for w, loc in CORE_26:
        sk = cons_skel(w)
        matched = next((desc for ksk, desc in CRAFT_AND_SENSORY_LEXICON.items() if len(ksk) >= 3 and ksk in sk), None)
        if matched:
            hits.append(f'  * {loc:10s} | {w:12s} | skel=[{sk}] -> {matched}')
        else:
            rem.append((w, loc))

    # Null-контроль на 2,000 перемешанных словах
    null_hits = 0
    trials = 2000
    for _ in range(trials):
        w, _ = random.choice(CORE_26)
        if len(w) >= 5:
            wl = list(w)
            random.shuffle(wl)
            rsk = cons_skel(''.join(wl))
            if any(len(ksk) >= 3 and ksk in rsk for ksk in CRAFT_AND_SENSORY_LEXICON):
                null_hits += 1

    obs_r = len(hits) / len(CORE_26) * 100.0
    null_r = null_hits / trials * 100.0
    lift = obs_r / max(null_r, 0.01)

    out = [
        '=' * 94,
        '  24 — WORKSHOP UTENSILS, SEALANTS & ORGANOLEPTIC QUALITY AUDIT (CORE-26)',
        '=' * 94,
        f'  Matches vs Null Control : {len(hits)}/26 ({obs_r:.2f}% vs {null_r:.2f}% shuffled null -> Lift = {lift:.2f}x)\n',
        '  MATCHED CRAFT / SENSORY TERMS:'
    ]
    out.extend(hits if hits else ['  (none above >=3-consonant threshold)'])
    out.extend([
        f'\n  * REMAINING ISOLATED TOKENS : {len(rem)} ({len(rem)/37839*100:.3f}% of MS 408)',
        '  * Remaining list            : ' + ', '.join(f'{w}@{loc}' for w, loc in rem),
        '=' * 94
    ])

    rep_path = repo_root / 'reports' / '24_craft_and_sensory_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
