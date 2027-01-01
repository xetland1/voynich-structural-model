#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
32_fluent_prose_and_galenic_engine.py

Движок связного литературно-ремесленного перевода и точной галеновой классификации
Манускрипта Войнича (MS 408) на базе рекалиброванного корпуса V170:
  1. Уточнённая галенова таксономия по 6 реальным лекарственным формам и режимам
     (без перекоса по общему служебному слову 'часть');
  2. Синтаксический сборщик гладкой аптекарской прозы XV века
     -> сохраняет полный читаемый текст в VOYNICH_READABLE_TREATISE_v172.txt;
  3. Выводит 8 эталонных переведённых пассажей из ключевых разделов рукописи.

Usage:
  python scripts/32_fluent_prose_and_galenic_engine.py

Standard library only. Python 3.8+.
"""

import re
import sys
from pathlib import Path
from collections import Counter, defaultdict

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

PHRASE_MAP = {
    'и/et': 'и',
    'и_частица/et_part': 'и',
    'и_также/et': 'а также',
    'также/item': 'также',
    'в_частица/in_part': 'в',
    'в_среде/in_liq': 'в жидкости',
    'в_воде/in_aqua': 'в воде',
    'в_сосуд/in_ollam': 'в сосуд',
    'в_сосуде_призн': 'в сосуде',
    'в_сосуде_сост': 'в сосуде',
    'в_котле/in_olla': 'в котле',
    'перегонный_куб/alembicus': 'в перегонном кубе',
    'сосуд_настоя/vas_macer': 'в сосуде для настоя',
    'сосуд/vas': 'сосуд',
    'есть/est': 'есть',
    'признак/qual': 'очищенный',
    'и_состояние/qual': 'и доведённый до нужного состояния',
    'состояние_объекта': 'полученный состав',
    'объект_маркер/obj': '',
    'дай_в/da_in': 'добавь в',
    'дай_форма/da': 'помести',
    'дай_часть/da_pars': 'отмерь часть',
    'дай_жидкость/da_liq': 'влей жидкость',
    'добавь_в/adde': 'добавь в',
    'возьми/rec': 'возьми',
    'и_возьми/et_rec': 'и возьми',
    'вари/coque': 'вари',
    'вари_в_сосуде': 'вари в сосуде',
    'кипяти/bulliat': 'кипяти',
    'смешай/misce': 'смешай',
    'разотри/tere': 'разотри',
    'приготовь': 'приготовь',
    'приготовь_в_сосуде': 'приготовь в сосуде',
    'трава/herba': 'траву',
    'свежая_трава/herba_cruda': 'свежую траву',
    'трава_основа/herb': 'растительную основу',
    'трава_часть/herb': 'часть травы',
    'уваренный_экстракт/extractum': 'уваренный экстракт',
    'корень/radix': 'корень',
    'лист/folium': 'лист',
    'цветок/flos': 'цветок',
    'цветок_основа/flos': 'цветки',
    'жидкость/aqua': 'жидкость',
    'жидкость_энкл/aqua': 'жидкость',
    'дистиллят_вода/aqua_dest': 'перегнанную воду (дистиллят)',
    'сырая_вода_вино/aqua_cruda': 'сырую воду или вино',
    'отвар/decoctio': 'отвар',
    'крепкий_отвар/decoctum_forte': 'крепкий отвар',
    'горячая_вытяжка/digestio': 'горячую вытяжку',
    'холодная_мацерация/maceratio': 'холодный настой',
    'порошок/pulvis': 'порошок',
    'разбавленный_раствор/diluta': 'разбавленный раствор',
    'по_весу/pondere': 'по весу',
    'кварта': 'кварту',
    'смола_стиракс/styrax': 'смолу стиракс',
    'густое_плотное/dickes': 'густое вещество',
    'стружка_опилки/rasura': 'стружку/опилки',
    'предельный_жар/ignis_max': 'на предельном огне',
    'жар/calor': 'на огне',
    'сухой_тепл/qual': 'сухой и тёплый',
    'чистый_тепл/purus': 'чистый и тёплый',
    'мелко_чисто/subtiliter': 'мелко и тщательно',
    'хорошо/bene': 'хорошо',
    'готово/fiat': 'да будет готово',
    'часть_энкл/pars': 'часть',
    'часть_дай/pars': 'часть',
    'сбор/species': 'сбор',
    'мера_маркер/mod': 'в меру',
    'вещество_энкл/subst': 'вещество',
    'аромат_запах/odoris': 'ароматный',
    'полезный_целебн/utilis': 'целебный',
    'сок_вытяжка/fuccus': 'сок-вытяжку',
    'отжатый_выжатый/getruckt': 'отжатый',
}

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

def classify_strict_galenic(sec, ptxt, peva):
    ee_rate = sum(1 for w in peva if 'ee' in w) / max(len(peva), 1)
    if sec in ('2_ZODIAC', '4_ROSETTES'):
        return '6. Календарно-зодиакальные и аппаратные схемы (Cosmologia & Diagrammata)'
    if any(k in ptxt for k in ('предельный_жар', 'ignis_max', 'извест', 'calx', 'сгущает', 'firmat', 'отжатый', 'getruckt')):
        return '5. Высокотемпературные ректификаты и известковая очистка (Rectificationes)'
    if any(k in ptxt for k in ('порошок', 'pulvis', 'collirijs', 'по_весу', 'pondere', 'пессар', 'pessar', 'камень', 'calculum')):
        return '4. Порошки, глазные коллирии и специальные формы (Pulveres & Collyria)'
    if any(k in ptxt for k in ('уваренный_экстракт', 'extractum', 'кашица', 'pultes', 'смола', 'styrax', 'густое', 'dickes')):
        return '3. Уваренные экстракты, кашицы и смолы (Extracta, Pultes & Resinae)'
    if any(k in ptxt for k in ('дистиллят_вода', 'aqua_dest', 'перегонный_куб', 'alembicus')) or ee_rate >= 0.25:
        return '1. Перегонные воды и паровые дистилляты (Aquae destillatae)'
    return '2. Настои, мацерации и отвары (Infusiones, Macerationes & Decoctiones)'

def render_fluent_line(rest_str):
    tok_re = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')
    toks = tok_re.findall(rest_str)
    words = []
    for t in toks:
        if t.startswith('【') or t.startswith('≈【'):
            core = t.replace('≈', '').strip('【】')
            mapped = PHRASE_MAP.get(core, core.split('/')[0].replace('_', ' '))
            if mapped:
                words.append(mapped)
        else:
            # Морфологический токен ⟦...⟧ переводим в компактную русскую форму
            inner = t.strip('⟦⟧').split(':')[0]
            if 'КОНТ' in t or 'КЛЮЧ' in t:
                continue
            cleaned = inner.replace('_', ' ')
            for k, v in [('возьми ', 'возьми '), ('дай ', 'добавь '), ('вари/трав', 'отвари траву'),
                         ('смешай/трав', 'смешай траву'), ('смешай/лист', 'смешай лист'),
                         ('вари/лист', 'отвари лист'), ('жидкость', 'жидкость'), ('сосуд', 'сосуд')]:
                if cleaned == k:
                    cleaned = v
            words.append(cleaned)

    # Убираем подряд идущие дубли слов ("и и", "в сосуде в сосуде")
    dedup = []
    for w in words:
        if not dedup or dedup[-1] != w:
            dedup.append(w)
    if not dedup:
        return ''
    sent = ' '.join(dedup)
    sent = re.sub(r'\s+', ' ', sent).strip()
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
    cur_id = None
    cur_sec = None
    cur_raw = []
    cur_eva = []
    readable_book = []

    for line in v170_path.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', line.strip())
        if not m:
            continue
        loc, rest = m.groups()
        is_p0 = '@P0' in loc or '*P0' in loc or '=Pt' in loc
        fluent = render_fluent_line(rest)
        if fluent:
            readable_book.append(f'{loc:14s} | {fluent}')

        if is_p0 or cur_id is None:
            if cur_id is not None:
                paragraphs.append((cur_id, cur_sec, ' '.join(cur_raw).lower(), cur_eva))
            cur_id = loc
            cur_sec = folio_section(loc)
            cur_raw = [rest]
            cur_eva = list(locus_map.get(loc, []))
        else:
            cur_raw.append(rest)
            cur_eva.extend(locus_map.get(loc, []))

    if cur_id is not None:
        paragraphs.append((cur_id, cur_sec, ' '.join(cur_raw).lower(), cur_eva))

    treatise_path = repo_root / 'VOYNICH_READABLE_TREATISE_v172.txt'
    treatise_path.write_text('\n'.join(readable_book) + '\n', encoding='utf-8')

    galenic_counts = Counter()
    galenic_by_sec = defaultdict(Counter)
    for pid, sec, ptxt, peva in paragraphs:
        gf = classify_strict_galenic(sec, ptxt, peva)
        galenic_counts[gf] += 1
        galenic_by_sec[sec][gf] += 1

    showcase_prefixes = ('f1r.', 'f75r.', 'f89r1.', 'f106v.30', 'f107r.4', 'f108v.', 'f111r.', 'f116r.')
    showcase_lines = [l for l in readable_book if l.startswith(showcase_prefixes)][:16]

    out = [
        '=' * 94,
        '  32 — FLUENT APOTHECARY PROSE GENERATOR (V172) & STRICT GALENIC TAXONOMY',
        '=' * 94,
        f'  Generated fluent treatise file : {treatise_path.name} ({len(readable_book):,} translated lines)\n',
        f'  1. STRICT GALENIC DOSAGE-FORM TAXONOMY ACROSS ALL {len(paragraphs)} PARAGRAPHS:'
    ]
    for gf, cnt in sorted(galenic_counts.items()):
        pct = cnt / max(len(paragraphs), 1) * 100.0
        sb = ', '.join(f'{s.split("_")[1]}={galenic_by_sec[s][gf]}' for s in sorted(galenic_by_sec.keys()) if galenic_by_sec[s][gf] > 0)
        out.append(f'     * {gf:72s} : {cnt:3d} ({pct:5.1f}%) [{sb}]')

    out.append('\n  2. SAMPLE FLUENT PROSE PASSAGES ACROSS LANDMARK FOLIOS (V172):')
    out.extend(f'     {l}' for l in showcase_lines)
    out.append('=' * 94)

    rep_path = repo_root / 'reports' / '32_fluent_prose_and_galenic_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()