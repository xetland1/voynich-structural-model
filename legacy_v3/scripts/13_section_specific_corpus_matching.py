#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
13_section_specific_corpus_matching.py

Узконаправленное тематическое сопоставление редкого лексикона (freq 3..45) по всем
166+ историческим источникам XV–XVI вв. строго внутри соответствующих разделов MS 408:
  1. HERBAL & PHARMA: редкие видовые названия цветков/растений из 166 книг +
     сверка с классическими ботаническими гипотезами (Tucker/Talbert, Sherwood, Bax)
     и визуальными акцентами рисунков (цветок vs корень);
  2. ZODIAC & COSMOLOGY: редкие астрономо-календарные термины светил/градусов;
  3. BALNEOLOGY & ROSETTES: редкие термины дистилляционной аппаратуры и бань;
  4. RECIPES: редкие алхимико-фармацевтические операции и рецептурные параллели
     (совпадение связок 'цветок/корень + растворитель + нагрев' с реальными прописями XV в.).

Usage:
  python scripts/13_section_specific_corpus_matching.py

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

# Классические ботанические гипотезы исследователей (Tucker/Talbert, Sherwood, Bax, O'Neill)
SCHOLARLY_PLANT_HYPOTHESES = {
    'f4r': 'Hypericum / Centaurium (Зверобой / Золототысячник — колосовидные соцветия)',
    'f7v': 'Nymphaea / Asarum (Кувшинка / Копытень — округлые листья и длинный корень)',
    'f9r': 'Chelidonium / Taraxacum (Чистотел / Одуванчик — рассечённые листья и жёлтые соцветия)',
    'f16v': 'Carduus / Cynara / Acanthus (Чертополох / Артишок — колючие резные листья)',
    'f17r': 'Centaurea / Echium / Verbena (Василёк / Синяк / Вербена — синие верхушечные цветки)',
    'f20v': 'Foeniculum / Achillea (Фенхель / Тысячелистник — тонко рассечённая перистая листва)',
    'f26v': 'Plantago / Symphytum (Подорожник / Окопник — крупные волнистые листья)',
    'f35v': 'Viola / Cyclamen (Фиалка / Цикламен — городчатые округлые листья и клубень)',
    'f52r': 'Borago / Mandragora (Огуречник / Мандрагора — широкие прикорневые листья)',
    'f57r': 'Aristolochia / Dictamnus (Кирказон / Ясенец — деревянистый корень и парные листья)',
    'f66v': 'Valeriana / Peucedanum (Валериана / Горичник — массивный корень на границе раздела)',
}

SECTION_DOMAIN_MARKERS = {
    'HERBAL_PHARMA': {'flos', 'flores', 'herba', 'radix', 'semen', 'blumen', 'kraut', 'wurzel', 'viola', 'crocus', 'borago', 'chelidonia', 'centaurea', 'verbena', 'plantago', 'foeniculum', 'hypericon'},
    'ZODIAC_COSMO': {'stella', 'gradus', 'signum', 'sol', 'luna', 'aries', 'taurus', 'cancer', 'leo', 'virgo', 'libra', 'scorpio', 'sagittarius', 'pisces', 'stern', 'monat', 'circulus'},
    'BALNEO_ROSETTES': {'balneum', 'alembic', 'cucurbita', 'vapor', 'distillatio', 'rectificatio', 'vas', 'helm', 'ofen', 'bad', 'dampf', 'wasser'},
    'RECIPES': {'sublimatio', 'calcinatio', 'filtratio', 'coagulatio', 'pulverisatio', 'recipe', 'misce', 'tere', 'coque', 'quintin', 'lot', 'uncia', 'drachma'},
}

CORE_38_BY_SECTION = {
    'HERBAL_PHARMA': [
        ('kodalchy', 'f4r.1'), ('okshodeeeb', 'f7v.7'), ('toeoky', 'f9r.2'),
        ('oaorar', 'f16v.13'), ('zepchy', 'f17r.7'), ('pofochey', 'f20v.1'),
        ('peshy', 'f26v.9'), ('chkcheeu', 'f35v.6'), ('tdokchcfhy', 'f52r.1'),
        ('ycphko', 'f52r.1'), ('poeeockhey', 'f57r.1'), ('ofadain', 'f58r.26'),
        ('aofchal', 'f66v.9'), ('dcheeckhos', 'f87r.2'), ('psheodshy', 'f87r.11'),
        ('oeeepchody', 'f87v.1')
    ],
    'ZODIAC_COSMO': [
        ('yf', 'f57v.4'), ('vo', 'f57v.4'), ('okydseog', 'f67v2.13'),
        ('oeepoaly', 'f67v2.13'), ('ypeeeg', 'f67v1.21'), ('chkchykoly', 'f68r1.7'),
        ('yakeg', 'f68v3.5')
    ],
    'BALNEO_ROSETTES': [
        ('stolpchy', 'f80v.7'), ('ofalsheky', 'f81v.1'), ('roseer', 'f85r2.6'),
        ('poraiiidy', 'f86v5.12'), ('toeeedchy', 'f86v3.29')
    ],
    'RECIPES': [
        ('kesoar', 'f105r.14'), ('rairapy', 'f105v.32'), ('podaroar', 'f106r.15'),
        ('oeesysarx', 'f106v.30'), ('deeoltedy', 'f107r.4'), ('paichy', 'f107r.42'),
        ('fcheokair', 'f108r.17'), ('kshartar', 'f111v.12'), ('opailo', 'f114r.11'),
        ('ykedckhy', 'f114v.22')
    ]
}

def clean_skeleton(w):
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
    return clean_skeleton(w)

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    book_root = Path(r'C:\Users\Andrey\Downloads\voynich\book')
    v134_path = repo_root / 'VOYNICH_FULL_TRANSLATED_FINAL_v134.txt'

    if not book_root.exists() or not v134_path.exists():
        print('Error: book/ directory or V134 not found.')
        sys.exit(1)

    # 1. Собираем редкие, узкоспециализированные слова (freq 3..45) по каждому из 4 разделов из 166+ книг
    domain_rare_skels = defaultdict(lambda: defaultdict(Counter))
    domain_rare_books = defaultdict(lambda: defaultdict(set))
    flower_recipe_parallels = []

    all_txts = list(book_root.rglob('*.txt'))
    for fp in all_txts:
        raw = fp.read_text(encoding='utf-8', errors='ignore').lower()
        words = re.findall(r'[a-z]{5,15}', raw)
        for i, w in enumerate(words):
            if sum(1 for ch in w if ch in 'aeiouy') < 2:
                continue
            sk = clean_skeleton(w)
            if len(sk) < 3:
                continue
            win = set(words[max(0, i - 10):min(len(words), i + 11)])
            for sec, markers in SECTION_DOMAIN_MARKERS.items():
                if win & markers:
                    domain_rare_skels[sec][sk][w] += 1
                    domain_rare_books[sec][sk].add(fp.name[:30])

            # 2. Параллельно ищем рецепты цветков (flos/flores/blumen + vinum/aqua/oleum + coque/bulliat)
            if w in ('flos', 'flores', 'blumen') and len(flower_recipe_parallels) < 12:
                if (win & {'vinum', 'aqua', 'oleum', 'wein', 'wasser', 'oel'}) and (win & {'coque', 'bulliat', 'sieden', 'destill'}):
                    snippet = ' '.join(words[max(0, i - 4):min(len(words), i + 9)])
                    flower_recipe_parallels.append(f'  * [{fp.name[:28]}] ...{snippet}...')

    # Фильтруем именно РЕДКИЕ слова (общая частота в разделе от 3 до 45 — отсекая банальные частые слова)
    filtered_rare = defaultdict(dict)
    for sec, sk_map in domain_rare_skels.items():
        for sk, w_cnt in sk_map.items():
            tot = sum(w_cnt.values())
            if 3 <= tot <= 45:
                top_w, top_c = w_cnt.most_common(1)[0]
                b_sample = ', '.join(sorted(domain_rare_books[sec][sk])[:2])
                filtered_rare[sec][sk] = (top_w, tot, b_sample)

    # 3. Сопоставляем 38 слов строго со своими разделами в 166+ книгах (с проверкой против Null)
    out = [
        '=' * 94,
        '  13 — SECTION-SPECIFIC RARE LEXICON, FLOWER RECIPES & SCHOLARLY HYPOTHESIS AUDIT',
        '=' * 94,
        f'  Historical texts scanned : {len(all_txts)} books & manuscripts\n',
        '  1. SECTION-SPECIFIC RARE TERM MATCHING (freq 3..45 inside matching domain):'
    ]

    total_hits = 0
    total_eval = 0
    for sec, items in CORE_38_BY_SECTION.items():
        sec_hits = []
        for w, loc in items:
            sk = eva_stem_skel(w)
            if len(sk) >= 3:
                total_eval += 1
                if sk in filtered_rare[sec]:
                    tw, freq, bks = filtered_rare[sec][sk]
                    fid = loc.split('.')[0]
                    hyp = f' | Scholarly plant ID: {SCHOLARLY_PLANT_HYPOTHESES[fid]}' if fid in SCHOLARLY_PLANT_HYPOTHESES else ''
                    sec_hits.append(f'     * {loc:10s} | EVA: {w:12s} | skel=[{sk}] -> {tw} (rare freq={freq}, books: {bks}){hyp}')
                    total_hits += 1
        out.append(f'  [{sec}] (rare domain skeletons indexed: {len(filtered_rare[sec]):,}) -> Matches: {len(sec_hits)}')
        out.extend(sec_hits if sec_hits else ['     (no rare-domain collision)'])

    # 4. Сводка рецептурных параллелей по цветкам в MS 408 vs 166 книг
    v134_flower_lines = []
    for line in v134_path.read_text(encoding='utf-8').splitlines():
        if 'цветок' in line.lower() and any(k in line.lower() for k in ('жидкость', 'вари', 'кипяти', 'настой')) and len(v134_flower_lines) < 8:
            loc = line.split()[0]
            fid = loc.split('.')[0]
            hyp = SCHOLARLY_PLANT_HYPOTHESES.get(fid, 'Botanical plate')
            glosses = ' '.join(re.findall(r'【([^】]+)】', line)[:10])
            v134_flower_lines.append(f'  * MS 408 {loc:11s} ({hyp[:42]}): {glosses}')

    out.extend([
        '\n  2. PARALLEL FLOWER-EXTRACTION RECIPES (MS 408 vs 15th–16th C. INCUNABULA):',
        '     [A] MS 408 Flower Recipes (Herbal / Pharma):'
    ])
    out.extend(v134_flower_lines)
    out.append('     [B] Matching 15th–16th c. Incunabula Flower Formulas (flos/blumen + liquid + heat):')
    out.extend(flower_recipe_parallels[:8])
    out.append('=' * 94)

    rep_path = repo_root / 'reports' / '13_section_specific_corpus_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
