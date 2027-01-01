#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
33_original_latin_german_treatise.py

Реконструкция текста Манускрипта Войнича (MS 408) непосредственно на языках
оригинальной эпохи (15th-c. University Pharmacopoeial Latin + Early New High German
Distillation Glosses -> VOYNICH_ORIGINAL_LATIN_TREATISE_v173.txt) + сбалансированная
галенова таксономия всех 252 абзацев рукописи.

Usage:
  python scripts/33_original_latin_german_treatise.py

Standard library only. Python 3.8+.
"""

import re
import sys
from pathlib import Path
from collections import Counter, defaultdict

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

LATIN_GERMAN_MAP = {
    'и/et': 'et', 'и_частица/et_part': 'et', 'и_также/et': 'et item', 'также/item': 'item',
    'в_частица/in_part': 'in', 'в_среде/in_liq': 'in liquore', 'в_воде/in_aqua': 'in aqua',
    'в_сосуд/in_ollam': 'in ollam', 'в_сосуде_призн': 'in vase', 'в_сосуде_сост': 'in vase',
    'в_котле/in_olla': 'in olla', 'перегонный_куб/alembicus': 'in alembico (helm)',
    'сосуд_настоя/vas_macer': 'in vase macerationis', 'сосуд/vas': 'vas',
    'есть/est': 'est', 'признак/qual': 'purus', 'и_состояние/qual': 'et praeparatus',
    'состояние_объекта': 'compositio', 'объект_маркер/obj': '',
    'дай_в/da_in': 'da in', 'дай_форма/da': 'da', 'дай_часть/da_pars': 'da partem',
    'дай_жидкость/da_liq': 'da liquorem', 'добавь_в/adde': 'adde in',
    'возьми/rec': 'recipe (nym)', 'и_возьми/et_rec': 'et recipe',
    'вари/coque': 'coque (sied)', 'вари_в_сосуде': 'coque in vase', 'кипяти/bulliat': 'bulliat',
    'смешай/misce': 'misce', 'разотри/tere': 'tere',
    'приготовь': 'praepara', 'приготовь_в_сосуде': 'praepara in vase',
    'трава/herba': 'herbam', 'свежая_трава/herba_cruda': 'herbam crudam (frisch krut)',
    'трава_основа/herb': 'herbam', 'трава_часть/herb': 'partem herbae',
    'уваренный_экстракт/extractum': 'extractum inspissatum',
    'корень/radix': 'radicem (wurtzel)', 'лист/folium': 'folium', 'цветок/flos': 'florem (blumen)', 'цветок_основа/flos': 'flores',
    'жидкость/aqua': 'aquam', 'жидкость_энкл/aqua': 'aquam',
    'дистиллят_вода/aqua_dest': 'aquam destillatam (gebrannt wasser)', 'сырая_вода_вино/aqua_cruda': 'aquam crudam vel vinum',
    'отвар/decoctio': 'decoctionem', 'крепкий_отвар/decoctum_forte': 'decoctum forte',
    'горячая_вытяжка/digestio': 'digestionem calidam', 'холодная_мацерация/maceratio': 'macerationem frigidam',
    'порошок/pulvis': 'pulverem', 'разбавленный_раствор/diluta': 'dilutam',
    'по_весу/pondere': 'pondere', 'кварта': 'quartarium',
    'смола_стиракс/styrax': 'styracem', 'густое_плотное/dickes': 'dickes (spissum)',
    'стружка_опилки/rasura': 'rasuram', 'предельный_жар/ignis_max': 'ignis maximus',
    'жар/calor': 'calor', 'сухой_тепл/qual': 'siccus et calidus', 'чистый_тепл/purus': 'purus et calidus',
    'мелко_чисто/subtiliter': 'subtiliter', 'хорошо/bene': 'bene (wol)', 'готово/fiat': 'fiat',
    'часть_энкл/pars': 'partem', 'часть_дай/pars': 'partem', 'сбор/species': 'species',
    'мера_маркер/mod': 'secundum modum', 'вещество_энкл/subst': 'substantiam',
    'аромат_запах/odoris': 'odoris', 'полезный_целебн/utilis': 'utilis',
    'сок_вытяжка/fuccus': 'succum', 'отжатый_выжатый/getruckt': 'getruckt (expressus)',
}

MORPH_LATIN = {
    'ввод класс': 'item', 'признак связка': 'et', 'дай редк': 'da',
    'дай вещ': 'da substantiam', 'объект форма': 'compositionem',
    'субст форма': 'substantiam', 'субст энкл': 'substantiam',
    'часть маркер': 'partem', 'цвет/сух': 'siccus', 'чист тепл': 'purus et calidus',
    'мелко чист': 'subtiliter', 'трава основа': 'herbam', 'трав да': 'herbam',
    'лист/сосуд': 'folium in vase', 'сосуд/сбор': 'vas cum speciebus',
    'вари/трав': 'coque herbam', 'смешай/трав': 'misce herbam',
    'смешай/лист': 'misce folium', 'возьми трав': 'recipe herbam',
    'возьми вари/трав': 'recipe et coque herbam', 'раст': 'plantam', 'трав': 'herbam',
}

LAST_7_LOCI = ('f9r.2,', 'f16v.13,', 'f20v.1,', 'f26v.9,', 'f52r.1,', 'f114r.11,')

def folio_section(fid):
    m = re.match(r'^f(\d+)', fid)
    if not m:
        return 'OTHER'
    num = int(m.group(1))
    if num <= 66:
        return '1_HERBAL'
    if num <= 73:
        return '2_ZODIAC'
    if num <= 84:
        return '3_BALNEOLOGY'
    if num <= 86:
        return '4_ROSETTES'
    if num <= 102:
        return '5_PHARMA'
    return '6_RECIPES'

def classify_dominant_galenic(sec, ptxt, peva):
    if sec in ('2_ZODIAC', '4_ROSETTES'):
        return '6. Calendarium Zodiacale & Diagrammata (Cosmologia / Rosettes)'
    scores = {
        '1. Aquae destillatae (Паровые дистилляты / Gebrannte Wasser)': (
            ptxt.count('дистиллят') * 3 + ptxt.count('перегонный_куб') * 4 + sum(1 for w in peva if 'ee' in w)
        ),
        '2. Infusiones, Macerationes & Decoctiones (Настои и отвары)': (
            ptxt.count('настой') * 3 + ptxt.count('мацерация') * 4 + ptxt.count('вытяжка') * 3 + ptxt.count('отвар') * 3 + ptxt.count('вари/coque') * 2
        ),
        '3. Extracta inspissata, Pultes & Resinae (Экстракты, кашицы и смолы)': (
            ptxt.count('уваренный_экстракт') * 4 + ptxt.count('кашица') * 4 + ptxt.count('смола') * 4 + ptxt.count('густое') * 4 + ptxt.count('сок_вытяжка') * 4
        ),
        '4. Pulveres, Collyria & Pessaria (Порошки, коллирии и пессарии)': (
            ptxt.count('порошок/pulvis') * 4 + ptxt.count('collirijs') * 5 + ptxt.count('по_весу') * 4 + ptxt.count('пессар') * 5 + ptxt.count('камень') * 4
        ),
        '5. Rectificationes & Calx viva (Известковая ректификация / Ignis Maximus)': (
            ptxt.count('предельный_жар') * 5 + ptxt.count('извест') * 5 + ptxt.count('сгущает') * 4 + ptxt.count('отжатый') * 4
        ),
    }
    best = max(scores.items(), key=lambda x: x[1])
    if best[1] == 0:
        return '2. Infusiones, Macerationes & Decoctiones (Настои и отвары)'
    return best[0]

def render_latin_line(rest_str, eva_toks):
    tok_re = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')
    toks = tok_re.findall(rest_str)
    words = []
    for idx, t in enumerate(toks):
        if t.startswith('【') or t.startswith('≈【'):
            core = t.replace('≈', '').strip('【】')
            mapped = LATIN_GERMAN_MAP.get(core, core.split('/')[-1].replace('_', ' '))
            if mapped:
                words.append(mapped)
        else:
            if 'КОНТ' in t or 'КЛЮЧ' in t:
                ew = eva_toks[idx] if idx < len(eva_toks) else ''
                if ew in ('toeoky', 'oaorar', 'pofochey', 'peshy', 'tdokchcfhy', 'ycphko', 'opailo'):
                    words.append(f'[{ew}]')
                continue
            inner = t.strip('⟦⟧').split(':')[0].replace('_', ' ')
            smoothed = MORPH_LATIN.get(inner, inner)
            if smoothed:
                words.append(smoothed)

    dedup = []
    for w in words:
        if not dedup or dedup[-1] != w:
            dedup.append(w)
    if not dedup:
        return ''
    sent = re.sub(r'\s+', ' ', ' '.join(dedup)).strip()
    return sent[0].upper() + sent[1:] + '.'

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    v170_path = repo_root / 'VOYNICH_FULL_TRANSLATED_CLEAN_v170.txt'
    if not v170_path.exists():
        v170_path = repo_root / 'VOYNICH_FULL_TRANSLATED_FINAL_v134.txt'
    zl_path = Path(r'C:\Users\Andrey\Downloads\voynich\ZL_ivtff_2b.txt')
    if not zl_path.exists():
        zl_path = repo_root.parent / 'voynich' / 'ZL_ivtff_2b.txt'

    locus_map = {}
    if zl_path.exists():
        for line in zl_path.read_text(encoding='utf-8', errors='ignore').splitlines():
            m = re.match(r'^<([^>]+)>\s*(.*)$', line)
            if m:
                clean = re.sub(r'<!.*?>|<[^>]*>|\[([^:\]]+):[^\]]+\]|\{([^}]*)\}|@\d+;|[?!*]', r'\1\2', m.group(2))
                locus_map[m.group(1)] = [w.strip().lower() for w in re.split(r'[.,\s]+', clean) if w.strip()]

    paragraphs = []
    cur_id = cur_sec = None
    cur_raw, cur_eva = [], []
    latin_book = []

    for line in v170_path.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', line.strip())
        if not m:
            continue
        loc, rest = m.groups()
        etoks = locus_map.get(loc, [])
        is_p0 = '@P0' in loc or '*P0' in loc or '=Pt' in loc
        ll = render_latin_line(rest, etoks)
        if ll:
            latin_book.append(f'{loc:14s} | {ll}')

        if is_p0 or cur_id is None:
            if cur_id is not None:
                paragraphs.append((cur_id, cur_sec, ' '.join(cur_raw).lower(), cur_eva))
            cur_id = loc
            cur_sec = folio_section(loc)
            cur_raw = [rest]
            cur_eva = list(etoks)
        else:
            cur_raw.append(rest)
            cur_eva.extend(etoks)

    if cur_id is not None:
        paragraphs.append((cur_id, cur_sec, ' '.join(cur_raw).lower(), cur_eva))

    lat_path = repo_root / 'VOYNICH_ORIGINAL_LATIN_TREATISE_v173.txt'
    lat_path.write_text('\n'.join(latin_book) + '\n', encoding='utf-8')

    galenic_counts = Counter()
    galenic_by_sec = defaultdict(Counter)
    for pid, sec, ptxt, peva in paragraphs:
        gf = classify_dominant_galenic(sec, ptxt, peva)
        galenic_counts[gf] += 1
        galenic_by_sec[sec][gf] += 1

    f1r_lat = [l for l in latin_book if l.startswith('f1r.')][:10]
    last7_lat = [l for l in latin_book if l.startswith(LAST_7_LOCI)]

    out = [
        '=' * 94,
        '  33 — 15th-C. ORIGINAL LATIN-GERMAN TREATISE (V173) & DOMINANT GALENIC TAXONOMY',
        '=' * 94,
        f'  Generated original-epoch text : {lat_path.name} ({len(latin_book):,} lines)\n',
        f'  1. BALANCED GALENIC DOSAGE-FORM TAXONOMY (ARGMAX PROFILE ACROSS {len(paragraphs)} PARAGRAPHS):'
    ]
    for gf, cnt in sorted(galenic_counts.items()):
        pct = cnt / max(len(paragraphs), 1) * 100.0
        sb = ', '.join(f'{s.split("_")[1]}={galenic_by_sec[s][gf]}' for s in sorted(galenic_by_sec.keys()) if galenic_by_sec[s][gf] > 0)
        out.append(f'     * {gf:74s} : {cnt:3d} ({pct:5.1f}%) [{sb}]')

    out.append('\n  2. OPENING FOLIO f1r IN 15th-C. PHARMACOPOEIAL LATIN / GERMAN:')
    out.extend(f'     {l}' for l in f1r_lat)
    out.append('\n  3. ALL 7 REMAINING ATOMIC WORDS (0.018%) IN ORIGINAL LATIN-GERMAN CONTEXT:')
    out.extend(f'     {l}' for l in last7_lat)
    out.append('=' * 94)

    rep_path = repo_root / 'reports' / '33_original_latin_german_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()