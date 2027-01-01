#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
26_pharmacopoeia_and_botanical_atlas.py

Собирает из расшифрованного корпуса V134 / V165 два практических историко-научных свода:
  1. Тематический компендиум рецептов XV века по показаниям и технологиям
     (Офтальмология / Collyria, Женская медицина / Pessaria, Литотриптики / Calculi,
      Регламент фракционной и известковой дистилляции);
  2. Сводную визуально-текстовую таблицу всех 115 страниц Травника (f1r–f66v):
     указывает целевой орган растения в тексте (корень, лист, цветок, кора),
     режим экстракции и опорные термины для сверки с ботаническими рисунками.

Outputs:
  reports/26_historical_pharmacopoeia_compendium.txt
  reports/26_herbal_115_visual_key.txt

Standard library only. Python 3.8+.
"""

import re
import sys
from pathlib import Path
from collections import Counter, defaultdict

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

THERAPEUTIC_TOPICS = {
    '1. ОФТАЛЬМОЛОГИЯ И ГЛАЗНЫЕ КАПЛИ (COLLYRIA / TUTIA)': ['collirijs', 'глаз', 'очн', 'tutia', 'капли'],
    '2. ЖЕНСКАЯ МЕДИЦИНА И ПЕССАРИИ (PESSARIA / MATRICARIA)': ['пессар', 'pessar', 'женск', 'маточ', 'купальн'],
    '3. ПРОТИВОКАМЕННЫЕ И МОЧЕГОННЫЕ СРЕДСТВА (LITHONTRIPTICA / CALCULUM)': ['камень', 'calculum', 'почеч', 'мочегон', 'камн'],
    '4. ИЗВЕСТКОВАЯ РЕКТИФИКАЦИЯ И ПРЕДЕЛЬНЫЙ ЖАР (CALX VIVA / IGNIS MAXIMUS)': ['извест', 'calx', 'сгущает', 'firmat', 'отжатый', 'getruckt', 'пригар', 'valsch'],
    '5. РАСТИТЕЛЬНЫЕ ЭКСТРАКТЫ И ВИННЫЕ/УКСУСНЫЕ НАСТОИ (ACETUM / VINUM / OLEUM)': ['папоротник', 'filicis', 'каперс', 'capparis', 'лесной_орех', 'haselnus', 'венерин_волос', 'capillorum', 'кашица', 'pultes'],
}

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    v134_path = repo_root / 'VOYNICH_FULL_TRANSLATED_FINAL_v134.txt'
    v165_path = repo_root / 'VOYNICH_FOUR_COLUMN_TEXT_v165.txt'

    if not v134_path.exists():
        print('Error: VOYNICH_FULL_TRANSLATED_FINAL_v134.txt not found.')
        sys.exit(1)

    v134_lines = v134_path.read_text(encoding='utf-8').splitlines()

    # 1. Сбор тематического компендиума рецептов из V134
    topic_hits = defaultdict(list)
    herbal_folios = defaultdict(Counter)
    herbal_anchors = defaultdict(list)

    for line in v134_lines:
        m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', line.strip())
        if not m:
            continue
        locus, rest = m.groups()
        fol_m = re.match(r'^(f\d+[rv])', locus)
        fid = fol_m.group(1) if fol_m else ''
        fnum = int(re.match(r'^f(\d+)', fid).group(1)) if fid else 999

        low = rest.lower()
        for topic, kws in THERAPEUTIC_TOPICS.items():
            if any(k in low for k in kws):
                # Извлекаем читаемые глоссы
                glosses = re.findall(r'【([^】]+)】', rest)
                summary = ' '.join(glosses[:12]) if glosses else rest[:85]
                topic_hits[topic].append(f'  * {locus:13s} : {summary}')

        # 2. Профилирование всех 115 страниц Травника (f1r–f66v)
        if 1 <= fnum <= 66 and fid:
            if 'корень' in low or 'radix' in low:
                herbal_folios[fid]['ROOT (корень)'] += 1
            if 'лист' in low or 'folium' in low:
                herbal_folios[fid]['LEAF (лист)'] += 1
            if 'цветок' in low or 'flos' in low:
                herbal_folios[fid]['FLOWER (цветок)'] += 1
            if 'трава' in low or 'herba' in low:
                herbal_folios[fid]['HERB (трава целиком)'] += 1
            if 'вари' in low or 'coque' in low or 'кипяти' in low or 'bulliat' in low:
                herbal_folios[fid]['HOT_DECOCTION (варка)'] += 1
            if 'жидкость' in low or 'настой' in low or 'aqua' in low:
                herbal_folios[fid]['INFUSION_AQUA (настой/вода)'] += 1

            for g in re.findall(r'【([^】]+)】', rest):
                if g not in ('и/et', 'в_частица/in_part', 'объект_маркер/obj', 'признак/qual', 'есть/est'):
                    if g not in herbal_anchors[fid] and len(herbal_anchors[fid]) < 6:
                        herbal_anchors[fid].append(g)

    comp_out = [
        '=' * 94,
        '  26A — HISTORICAL PHARMACOPOEIA COMPENDIUM (PADUA–ULM–AUGSBURG WORKSHOP MANUAL, MS 408)',
        '=' * 94,
        '  Систематический свод практических рецептов XV века по показаниям и технологиям:\n'
    ]
    for topic in sorted(THERAPEUTIC_TOPICS.keys()):
        hits = topic_hits[topic]
        comp_out.append(f'### {topic} ({len(hits)} loci)')
        comp_out.extend(hits[:25] if hits else ['  (no direct markers)'])
        comp_out.append('')

    comp_path = repo_root / 'reports' / '26_historical_pharmacopoeia_compendium.txt'
    comp_path.write_text('\n'.join(comp_out), encoding='utf-8')

    herb_out = [
        '=' * 94,
        '  26B — HERBAL SECTION (f1r–f66v) VISUAL-TO-TEXT BOTANICAL KEY (115 ILLUSTRATED FOLIOS)',
        '=' * 94,
        '  Сопоставление акцента рисунка (целевой орган растения) и режима экстракции для каждого листа:\n'
    ]
    sorted_fids = sorted(herbal_folios.keys(), key=lambda x: (int(re.match(r'^f(\d+)', x).group(1)), x))
    for fid in sorted_fids:
        cnt = herbal_folios[fid]
        organs = [f'{k}={v}' for k, v in cnt.most_common() if 'ROOT' in k or 'LEAF' in k or 'FLOWER' in k or 'HERB' in k]
        modes = [f'{k}={v}' for k, v in cnt.most_common() if 'HOT' in k or 'INFUSION' in k]
        anc = ', '.join(herbal_anchors[fid])
        herb_out.append(
            f'  * {fid:6s} | Target organ: {", ".join(organs[:2]):36s} | Mode: {", ".join(modes):38s}\n'
            f'           Key anchors : {anc}'
        )

    herb_path = repo_root / 'reports' / '26_herbal_115_visual_key.txt'
    herb_path.write_text('\n'.join(herb_out) + '\n', encoding='utf-8')

    print(f'Generated {comp_path.name} ({sum(len(v) for v in topic_hits.values())} thematic loci)')
    print(f'Generated {herb_path.name} ({len(sorted_fids)} illustrated herbal folios)')
    print('\nSample Herbal Visual-to-Text Key (first 8 folios):')
    print('\n'.join(herb_out[4:20]))

if __name__ == '__main__':
    main()
