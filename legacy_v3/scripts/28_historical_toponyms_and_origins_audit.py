#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
28_historical_toponyms_and_origins_audit.py

Проверка последних 39 изолированных уникумов (0.10%) на исторические топонимы,
термальные купальни (Balneology) и географические маркеры происхождения сырья XV века
(Южная Германия / Швабия / Бавария / Альпы / Северная Италия / Средиземноморье)
на латыни, ранненововерхненемецком и итальянском с обязательным Null-контролем.

Usage:
  python scripts/28_historical_toponyms_and_origins_audit.py

Standard library only. Python 3.8+.
"""

import re
import sys
import random
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

# Исторические топонимы, термальные источники и торговые центры фармакопеи XV в.
HISTORICAL_TOPONYMS = {
    # Северная Италия и Альпы
    'padua': 'Padua / Patavium (Падуя)',
    'patavium': 'Patavium (Падуя)',
    'venetia': 'Venetia / Venedig (Венеция)',
    'venedig': 'Venedig (Венеция)',
    'verona': 'Verona / Bern (Верона)',
    'brixia': 'Brixia / Brescia (Брешиа)',
    'cremona': 'Cremona (Кремона)',
    'mediolanum': 'Mediolanum / Mailand (Милан)',
    'mantua': 'Mantua (Мантуя)',
    'ferraria': 'Ferraria (Феррара)',
    'bononia': 'Bononia / Bologna (Болонья)',
    'tridentum': 'Tridentum / Trient (Тренто, Тироль)',
    'brixen': 'Brixen / Bressanone (Бриксен, Южный Тироль)',
    'meran': 'Meran / Merano (Мерано, курортные воды)',
    'abano': 'Abano / Aponus (Абано-Терме — знаменитые горячие бани под Падуей!)',
    'aponus': 'Aponus (Абано-Терме под Падуей)',
    'porretta': 'Porretta (термальные источники Порретта)',
    'bormio': 'Bormio (термальные ванны Бормио)',
    'lombardia': 'Lombardia (Ломбардия)',
    'pedemontium': 'Pedemontium (Пьемонт)',
    'istria': 'Istria (Истрия)',
    # Южная Германия, Швабия, Бавария, Швейцария
    'ulma': 'Ulma / Ulm (Ульм)',
    'augusta': 'Augusta Vindelicorum / Augsburg (Аугсбург)',
    'augsburg': 'Augsburg (Аугсбург)',
    'norimberga': 'Norimberga / Nürnberg (Нюрнберг)',
    'monachium': 'Monachium / München (Мюнхен)',
    'ratisbona': 'Ratisbona / Regensburg (Регенсбург)',
    'constantia': 'Constantia / Konstanz (Констанц)',
    'basilea': 'Basilea / Basel (Базель)',
    'argentina': 'Argentina / Straßburg (Страсбург)',
    'herbipo': 'Herbipolis / Würzburg (Вюрцбург)',
    'bamberga': 'Bamberga / Bamberg (Бамберг)',
    'suevia': 'Suevia / Schwaben (Швабия)',
    'bavaria': 'Bavaria / Bayern (Бавария)',
    'franconia': 'Franconia / Franken (Франкония)',
    'rhenus': 'Rhenus / Rhein (Рейн)',
    'danubius': 'Danubius / Donau (Дунай)',
    'baden': 'Baden / Thermen (Баден, минеральные купальни)',
    'wildbad': 'Wildbad (Вильдбад в Шварцвальде, термальные ванны)',
    'gastein': 'Gastein (Гаштайн, альпийские термы)',
    'hall': 'Hall / Hala (Халль, соляные копи)',
    # Средиземноморье и Восток (фармакопейные маркеры происхождения)
    'alexandria': 'Alexandria (Александрия — импортные пряности/смолы)',
    'damascus': 'Damascus (Дамаск — дамасская роза/слива)',
    'creta': 'Creta / Candia (Крит — критский диктамн/мальвазия)',
    'cyprus': 'Cyprus (Кипр — кипрская тутия/купорос)',
    'armenia': 'Armenia (Армения — bolus Armenus)',
    'arabia': 'Arabia (Аравия — gummi Arabicum)',
    'india': 'India (Индия — spica Indica)',
    'romana': 'Romana (Рим — spica Romana / absinthium Romanum)',
    'hispania': 'Hispania (Испания)',
    'graecia': 'Graecia (Греция)',
}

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

def toponym_skeleton(w):
    s = re.sub(r'[^a-z]', '', w.lower())
    s = re.sub(r'[aeiouyh]+', '', s)
    s = re.sub(r'(.)\1+', r'\1', s)
    return s

def eva_stem_skel(eva_w):
    w = re.sub(r'[^a-z]', '', eva_w.lower())
    for p in ('qok', 'qot', 'qo', 'ot', 'ok', 'op', 'ol', 'ch', 'sh', 'da', 'y'):
        if w.startswith(p) and len(w) > len(p) + 2:
            w = w[len(p):]
            break
    for s in ('eedy', 'edy', 'dy', 'aiin', 'ain', 'ey', 'y', 'ol', 'or', 'al', 'ar', 'am', 'om'):
        if w.endswith(s) and len(w) > len(s) + 2:
            w = w[:-len(s)]
            break
    return toponym_skeleton(w)

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent

    topo_map = {}
    for name, desc in HISTORICAL_TOPONYMS.items():
        sk = toponym_skeleton(name)
        if len(sk) >= 3:
            topo_map.setdefault(sk, []).append(desc)

    hits = []
    cands = []
    for w, loc in CORE_39:
        sk = eva_stem_skel(w)
        if len(sk) >= 3:
            cands.append((w, loc, sk))
            if sk in topo_map:
                hits.append(f'  * {loc:10s} | EVA: {w:13s} | skel=[{sk}] -> {" / ".join(topo_map[sk])}')

    null_hits = 0
    trials = 2000
    cons = list('bcdfgklmnpqrstvxz')
    if cands and topo_map:
        for _ in range(trials):
            _, _, sk = random.choice(cands)
            rnd = ''.join(random.choice(cons) for _ in range(len(sk)))
            if rnd in topo_map:
                null_hits += 1

    obs_r = len(hits) / max(len(cands), 1) * 100.0
    null_r = null_hits / trials * 100.0
    lift = obs_r / max(null_r, 0.01)

    out = [
        '=' * 94,
        '  28 — HISTORICAL TOPONYMS & ORIGIN MARKERS AUDIT (SOUTH GERMANY / N. ITALY / LEVANT)',
        '=' * 94,
        f'  Indexed historical toponym skeletons (>=3 cons) : {len(topo_map)}',
        f'  Evaluated >=3-cons remaining hapaxes            : {len(cands)} (from 39 core tokens)',
        f'  Toponym Hit vs Random Null Baseline             : {len(hits)}/{len(cands)} ({obs_r:.2f}% vs {null_r:.2f}% random -> Lift = {lift:.2f}x)\n',
        '  TOPONYM MATCHES:'
    ]
    out.extend(hits if hits else ['  (no matches above strict >=3-consonant threshold)'])
    out.append('=' * 94)

    rep = repo_root / 'reports' / '28_historical_toponyms_report.txt'
    rep.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
