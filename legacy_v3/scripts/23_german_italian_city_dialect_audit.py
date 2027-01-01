#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
23_german_italian_city_dialect_audit.py

Историко-диалектологический аудит по городским говорам XV века
(Ульм / Швабия, Аугсбург / Бавария, Нюрнберг / Франкония, Падуя–Венеция):
  1. Проверяет оставшиеся 28 слов на редкие цеховые термины и диалектизмы
     конкретных ремесленных центров XV в. (напр. kessel = котёл, schmalz = топлёный жир,
     kachel = глиняный горшок, kolben = колба, zuber = чан, lauge = щёлок,
     bozza = реторта, cenere = зола) с жёстким Null-контролем;
  2. Измеряет по всему корпусу MS 408 (37,839 токенов) соотношение региональных
     диалектных признаков (швабское -lo/-li, аугсбургское p-<->b-, венецианское -x/z-).

Usage:
  python scripts/23_german_italian_city_dialect_audit.py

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

CORE_28 = [
    ('kodalchy', 'f4r.1'), ('okshodeeeb', 'f7v.7'), ('toeoky', 'f9r.2'),
    ('oaorar', 'f16v.13'), ('zepchy', 'f17r.7'), ('pofochey', 'f20v.1'),
    ('peshy', 'f26v.9'), ('tdokchcfhy', 'f52r.1'), ('ycphko', 'f52r.1'),
    ('poeeockhey', 'f57r.1'), ('yf', 'f57v.4'), ('vo', 'f57v.4'),
    ('ofadain', 'f58r.26'), ('aofchal', 'f66v.9'), ('okydseog', 'f67v2.13'),
    ('oeepoaly', 'f67v2.13'), ('ypeeeg', 'f67v1.21'), ('chkchykoly', 'f68r1.7'),
    ('yakeg', 'f68v3.5'), ('stolpchy', 'f80v.7'), ('ofalsheky', 'f81v.1'),
    ('toeeedchy', 'f86v3.29'), ('psheodshy', 'f87r.11'), ('oeeepchody', 'f87v.1'),
    ('rairapy', 'f105v.32'), ('fcheokair', 'f108r.17'), ('opailo', 'f114r.11'),
    ('ykedckhy', 'f114v.22')
]

CITY_DIALECT_LEXICON = {
    # Ульм / Швабия (Steinhöwel, швабский говор)
    'kchl': ('ULM / SWABIA', 'kachel (глиняный горшок / изразец печи)'),
    'zbr': ('ULM / SWABIA', 'zuber (деревянный чан / бадья для бани)'),
    'kbl': ('ULM / SWABIA', 'kübel (кадка / ведро)'),
    'hfnr': ('ULM / SWABIA', 'hafner (гончар / печной сосуд)'),
    'pl': ('ULM / SWABIA', 'opailo / -lo/-li (швабский диминутив на -lo/-li)'),
    # Аугсбург / Восточная Швабия – Бавария (Schrick, Ortolff)
    'ksl': ('AUGSBURG / BAVARIA', 'kessel (перегонный котёл)'),
    'klb': ('AUGSBURG / BAVARIA', 'kolben (стеклянная перегонная колба)'),
    'shmlz': ('AUGSBURG / BAVARIA', 'schmalz (топлёный жир / основа мазей)'),
    'lg': ('AUGSBURG / BAVARIA', 'lauge (щёлок / зольный раствор)'),
    'stlp': ('AUGSBURG / BAVARIA', 'stülpe (крышка / колпак перегонного куба)'),
    'flsk': ('AUGSBURG / BAVARIA', 'flasche / fläschlein (склянка / фляга)'),
    # Нюрнберг / Франкония (Megenberg, ремесленный лексикон)
    'tgl': ('NUREMBERG / FRANCONIA', 'tiegel (плавильный тигель / плошка)'),
    'klr': ('NUREMBERG / FRANCONIA', 'kohler / koler (древесный уголь для печи)'),
    'shtc': ('NUREMBERG / FRANCONIA', 'seihtuch (цедильное полотно)'),
    # Падуя / Венеция (Veneto, Circa instans / Antidotarium)
    'bzz': ('PADUA / VENICE', 'bozza / boccia (стеклянная реторта / колба)'),
    'strt': ('PADUA / VENICE', 'storta (кривая реторта)'),
    'cnr': ('PADUA / VENICE', 'cenere (зола / пепел для ректификации)'),
    'fcc': ('PADUA / VENICE', 'feccia (винный камень / осадок)'),
    'spg': ('PADUA / VENICE', 'spugna / spongia (губка для припарок)'),
}

def skel_3(w):
    s = re.sub(r'[^a-z]', '', w.lower())
    s = re.sub(r'[aeiouyh]+', '', s)
    s = re.sub(r'(.)\1+', r'\1', s)
    return s

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    zl_path = Path(r'C:\Users\Andrey\Downloads\voynich\ZL_ivtff_2b.txt')
    if not zl_path.exists():
        zl_path = repo_root.parent / 'voynich' / 'ZL_ivtff_2b.txt'

    hits = []
    for w, loc in CORE_28:
        sk = skel_3(w)
        for dsk, (city, desc) in CITY_DIALECT_LEXICON.items():
            if len(dsk) >= 3 and dsk in sk:
                hits.append(f'  * {loc:10s} | {w:12s} | skel=[{sk}] -> [{city}] {desc}')

    # Null-контроль на 2,000 перемешанных словах
    null_hits = 0
    trials = 2000
    for _ in range(trials):
        w, _ = random.choice(CORE_28)
        if len(w) >= 5:
            wl = list(w)
            random.shuffle(wl)
            rsk = skel_3(''.join(wl))
            if any(len(dsk) >= 3 and dsk in rsk for dsk in CITY_DIALECT_LEXICON):
                null_hits += 1

    obs_r = len(hits) / len(CORE_28) * 100.0
    null_r = null_hits / trials * 100.0
    lift = obs_r / max(null_r, 0.01)

    # Покорпусный замер 4 городских диалектных маркеров по всему ZL_ivtff_2b.txt
    city_corpus_counts = Counter()
    if zl_path.exists():
        for line in zl_path.read_text(encoding='utf-8', errors='ignore').splitlines():
            if line.strip().startswith('#') or not line.startswith('<'):
                continue
            m = re.match(r'^<[^>]+>\s*(.*)$', line)
            if m:
                clean = re.sub(r'<!.*?>|<[^>]*>|\[([^:\]]+):[^\]]+\]|\{([^}]*)\}|@\d+;|[?!*]', r'\1\2', m.group(1))
                for w in re.split(r'[.,\s]+', clean.lower()):
                    if not w:
                        continue
                    if w.endswith(('lo', 'li', 'le')) and len(w) >= 4:
                        city_corpus_counts['1. ULM / SWABIA (diminutive -lo/-li/-le)'] += 1
                    if w.startswith(('p', 'f')) and len(w) >= 4:
                        city_corpus_counts['2. AUGSBURG / BAVARIA (initial p-/f- hardening)'] += 1
                    if 'x' in w or 'z' in w:
                        city_corpus_counts['3. PADUA / VENICE (x / z orthography)'] += 1
                    if w.endswith(('er', 'en')) and len(w) >= 4:
                        city_corpus_counts['4. NUREMBERG / FRANCONIA (-er / -en endings)'] += 1

    out = [
        '=' * 94,
        '  23 — REGIONAL DIALECT & CRAFT-CITY LEXICON AUDIT (ULM / AUGSBURG / NUREMBERG / VENICE)',
        '=' * 94,
        f'  1. REMAINING CORE-28 DIALECT & WORKSHOP-VESSEL MATCHES: {len(hits)}/28 ({obs_r:.2f}% vs {null_r:.2f}% null -> Lift = {lift:.2f}x)',
    ]
    out.extend(hits if hits else ['     (none above >=3-consonant threshold)'])
    out.extend([
        '\n  2. FULL-CORPUS REGIONAL ORTHOGRAPHIC SIGNATURE DISTRIBUTION (MS 408):'
    ])
    for label, cnt in city_corpus_counts.most_common():
        out.append(f'     * {label:54s} : {cnt:5,d} tokens')
    out.append('=' * 94)

    rep_path = repo_root / 'reports' / '23_city_dialect_audit_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()

