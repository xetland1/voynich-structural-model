#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
21_hapax_visual_atlas.py

Кодикологическая и визуальная карта оставшихся неразгаданных гапаксов:
  1. Распределяет оставшиеся гапаксы по 6 разделам рукописи и конкретным фолио;
  2. Указывает тип иллюстрации и кодикологический контекст каждого листа
     (Травник: растение/корень/цветок; Зодиак/Космология: круговая диаграмма/нимфы/звёзды;
      Бальнеология: ванны/трубы; Аптека: банки/корни; Рецепты: плотный текст со звёздами на полях);
  3. Генерирует интерактивный HTML-атлас (reports/21_hapax_visual_atlas.html)
     со сканами Йельской библиотеки (scans/) для визуального мозгового штурма.

Usage:
  python scripts/21_hapax_visual_atlas.py

Standard library only. Python 3.8+.
"""

import html
import re
import sys
from pathlib import Path
from collections import Counter, defaultdict

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

ZODIAC_FOLIOS = {
    'f67r1': 'Космология: 12-секторная диаграмма светил и лучей',
    'f67r2': 'Космология: круговая схема ветров/сезонов с подписями по кольцу',
    'f67v1': 'Космология: 4-секторная карта сторон света и сфер',
    'f67v2': 'Космология: центральное солнце/луна и 8 лучей с подписями',
    'f68r1': 'Астрономия: звёздная карта с подписями светил',
    'f68r2': 'Астрономия: плеяды/созвездия с радиальными подписями',
    'f68r3': 'Астрономия: лунные фазы / 8 секторов с подписями',
    'f68v1': 'Космология: 12-лучевая звезда/светило с круговыми подписями',
    'f68v2': 'Космология: схема движения светил',
    'f68v3': 'Космология: спиральная/круговая диаграмма с нимфами',
    'f69r': 'Космология: 24-лучевое колесо времени/градусов',
    'f69v': 'Космология: 12-лепестковая роза сезонов',
    'f70r1': 'Зодиак: Овен/Рыбы (нимфы в бочках, первая декада)',
    'f70r2': 'Зодиак: Овен (Aries — ранний весенний сбор)',
    'f70v1': 'Зодиак: Рыбы (Pisces — водные среды)',
    'f70v2': 'Зодиак: Овен (Aries — продолжение)',
    'f71r': 'Зодиак: Овен (Aries — 30 градусов)',
    'f71v': 'Зодиак: Телец (Taurus — майский сбор)',
    'f72r1': 'Зодиак: Телец (Taurus — вторая декада)',
    'f72r2': 'Зодиак: Близнецы (Gemini — летние цветы)',
    'f72r3': 'Зодиак: Рак (Cancer — солнцестояние)',
    'f72v1': 'Зодиак: Весы (Libra — осенние корни)',
    'f72v2': 'Зодиак: Дева (Virgo — сбор семян)',
    'f72v3': 'Зодиак: Лев (Leo — жаркая перегонка)',
    'f73r': 'Зодиак: Скорпион (Scorpio — поздние корни)',
    'f73v': 'Зодиак: Стрелец (Sagittarius — зимняя заготовка)',
}

def describe_folio_illustration(fid):
    if fid in ZODIAC_FOLIOS:
        return '2_ZODIAC_COSMO', ZODIAC_FOLIOS[fid]
    m = re.match(r'^f(\d+)', fid)
    if not m:
        return 'OTHER', 'Неизвестный лист'
    num = int(m.group(1))
    if num <= 66:
        return '1_HERBAL', f'Травник (лист {fid}): крупный ботанический рисунок растения (корень, стебель, листья, цветок) + рецепт экстракции'
    if num <= 84:
        return '3_BALNEOLOGY', f'Бальнеология (лист {fid}): купальни, водяные бани (balneum Mariae), зелёные/синие потоки и перегонные трубы'
    if num <= 86:
        return '4_ROSETTES', f'Розетки (лист {fid}): 9-камерная технологическая схема фракционной ректификации'
    if num <= 102:
        return '5_PHARMA', f'Аптека (лист {fid}): аптекарские сосуды/банки с сигнатурами и ряды мелких корней/листьев'
    return '6_RECIPES', f'Сводные рецепты (лист {fid}): сплошной цеховой текст без рисунков со звёздами-маркерами рецептов на левом поле'

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    hapax_10 = repo_root / 'reports' / '10_true_hapax_list.txt'
    exp_12 = repo_root / 'reports' / '12_expanded_corpus_candidates.txt'
    scans_dir = repo_root / 'scans'

    if not hapax_10.exists():
        print('Error: reports/10_true_hapax_list.txt not found.')
        sys.exit(1)

    # Исключаем уже раскрытые 25 слов из шагов 12, 15, 17
    resolved_loci = {'f5v.2,+P0', 'f84r.20,+P0', 'f108v.6,+P0'}
    if exp_12.exists():
        for l in exp_12.read_text(encoding='utf-8').splitlines():
            m = re.match(r'^\s*\*\s*([^\s|]+)\s*\|', l)
            if m:
                resolved_loci.add(m.group(1))

    by_section = defaultdict(list)
    by_folio = defaultdict(list)

    for l in hapax_10.read_text(encoding='utf-8').splitlines():
        if not l.strip():
            continue
        parts = [p.strip() for p in l.split('|')]
        if len(parts) < 4:
            continue
        locus, eva_w, ctx, gloss = parts[0], parts[1], parts[2], parts[3]
        if locus in resolved_loci:
            continue
        fol_m = re.match(r'^(f\d+[rv]\d*)', locus)
        fid = fol_m.group(1) if fol_m else 'unknown'
        sec, ill_desc = describe_folio_illustration(fid)
        by_section[sec].append((fid, locus, eva_w, ctx, ill_desc))
        by_folio[fid].append((locus, eva_w, ctx, ill_desc))

    total_rem = sum(len(v) for v in by_section.values())

    out = [
        '=' * 94,
        '  21 — VISUAL & CODICOLOGICAL ATLAS OF REMAINING UNRESOLVED HAPAXES',
        '=' * 94,
        f'  Total remaining unresolved tokens : {total_rem} (across {len(by_folio)} folios)\n',
        '  1. BREAKDOWN BY MANUSCRIPT SECTION & ILLUSTRATION TYPE:'
    ]
    for sec in sorted(by_section.keys()):
        items = by_section[sec]
        out.append(f'     * {sec:18s} : {len(items):3d} tokens ({len(items)/max(total_rem,1)*100:5.1f}%)')

    out.append('\n  2. FOLIOS WITH MULTIPLE UNRESOLVED HAPAXES (HOTSPOTS + ILLUSTRATIONS):')
    hotspots = sorted(by_folio.items(), key=lambda x: (-len(x[1]), x[0]))
    for fid, items in hotspots:
        if len(items) >= 2:
            words_str = ', '.join(f'{w} ({loc})' for loc, w, _, _ in items)
            out.append(f'     * {fid:7s} [{len(items)} words] -> {items[0][3]}')
            out.append(f'       Words: {words_str}')

    out.append('\n  3. SAMPLE SINGLE-HAPAX FOLIOS BY SECTION:')
    for sec in sorted(by_section.keys()):
        sample_str = ', '.join(f'{w}@{fid}' for fid, _, w, _, _ in by_section[sec][:8])
        out.append(f'     * {sec:18s} : {sample_str}')
    out.append('=' * 94)

    rep_txt = repo_root / 'reports' / '21_hapax_visual_atlas_report.txt'
    rep_txt.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

    # Генерируем HTML-атлас со сканами Йеля
    cards = []
    for fid, items in hotspots:
        img_html = '<span style="color:#888">Скан не загружен локально</span>'
        if scans_dir.exists():
            matches = list(scans_dir.glob(f'{fid}*.jpg')) + list(scans_dir.glob(f'{fid}*.png'))
            if matches:
                rel = f'../scans/{matches[0].name}'
                img_html = f'<a href="{rel}" target="_blank"><img src="{rel}" style="max-width:260px;border:1px solid #bbb;border-radius:4px;"></a>'
        rows = ''.join(
            f'<li><b>{html.escape(loc)}</b>: <code style="color:#8b2e1d;font-size:15px">{html.escape(w)}</code> — <code>{html.escape(ctx)}</code></li>'
            for loc, w, ctx, _ in items
        )
        cards.append(
            f'<div style="display:flex;gap:18px;background:#fff;border:1px solid #ddd;padding:14px;margin-bottom:14px;border-radius:6px;">'
            f'<div>{img_html}</div>'
            f'<div><h3 style="margin:0 0 6px 0;color:#5c1f14">{html.escape(fid)} ({len(items)} слов)</h3>'
            f'<p style="margin:0 0 8px 0;color:#444"><i>{html.escape(items[0][3])}</i></p>'
            f'<ul style="margin:0;padding-left:18px">{rows}</ul></div></div>'
        )

    html_doc = f"""<!DOCTYPE html>
<html lang="ru">
<head><meta charset="utf-8"><title>Визуальный атлас оставшихся гапаксов MS 408</title></head>
<body style="font-family:system-ui,sans-serif;background:#f7f5f0;margin:24px;color:#222">
<h1 style="color:#5c1f14">Визуальный атлас оставшихся {total_rem} слов по листам и рисункам MS 408</h1>
<p>Каждый лист показан рядом со сканом Йельской библиотеки (нажмите на скан для увеличения).</p>
{''.join(cards)}
</body></html>"""
    (repo_root / 'reports' / '21_hapax_visual_atlas.html').write_text(html_doc, encoding='utf-8')

if __name__ == '__main__':
    main()
