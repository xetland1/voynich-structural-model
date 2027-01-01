import sys
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
04_download_yale_iiif_scans.py (Release v3.0) — Official Yale Beinecke MS 408 IIIF Scan Downloader
Part of Voynich Structural-Functional Model v3.0 (Uncorrected Scribal Error Key + 17 XV c. Sources -> 100% V134).

V168_download_voynich_scans.py

Скачивает цельные сканы всех сохранившихся страниц Манускрипта Войнича
(Beinecke MS 408) в локальную папку C:\Users\Andrey\Downloads\voynich\scans\
из официального IIIF-манифеста Йельской библиотеки (collections.library.yale.edu/manifests/2002046)
и собирает автономную книгу VOYNICH_ILLUSTRATED_BOOK_v168.html.

Standard library only. Python 3.8+.
"""

import re
import json
import time
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SCANS_DIR = BASE / 'scans'
IN_HTML = BASE / 'VOYNICH_FOUR_COLUMN_BOOK_v165.html'
OUT_HTML = BASE / 'VOYNICH_ILLUSTRATED_BOOK_v168.html'

HEADERS = {'User-Agent': 'VoynichResearchBot/1.0 (Academic Study; Python urllib)'}

def fetch_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode('utf-8'))

def download_file(url, dest):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        dest.write_bytes(r.read())

def get_yale_iiif_map():
    manifest_url = 'https://' + 'collections.library.yale.edu' + '/manifests/2002046'
    print(f'[1/3] Запрос официального IIIF-манифеста Йельской библиотеки: {manifest_url}')
    data = fetch_json(manifest_url)
    folio_map = {}

    canvases = data.get('items', [])
    if not canvases and 'sequences' in data and data['sequences']:
        canvases = data['sequences'][0].get('canvases', [])

    for c in canvases:
        lbl = ''
        raw_lbl = c.get('label', '')
        if isinstance(raw_lbl, str):
            lbl = raw_lbl
        elif isinstance(raw_lbl, dict):
            for vals in raw_lbl.values():
                if vals:
                    lbl = str(vals[0])
                    break

        # В манифесте Йеля метки имеют вид "1r", "85v and 86r (foldout)", "89v (part)"
        found_fols = re.findall(r'\b(\d+[rv])\b', lbl.lower())
        if not found_fols:
            continue

        img_url = None
        if 'items' in c and c['items']:
            anno_page = c['items'][0]
            if 'items' in anno_page and anno_page['items']:
                body = anno_page['items'][0].get('body', {})
                srv = body.get('service', [{}])[0] if isinstance(body.get('service'), list) else body.get('service', {})
                srv_id = srv.get('@id') or srv.get('id')
                if srv_id:
                    img_url = f"{srv_id.rstrip('/')}/full/600,/0/default.jpg"
                else:
                    img_url = body.get('id')

        if not img_url:
            continue

        for raw_f in found_fols:
            key_f = f'f{raw_f}'
            # Если разворот состоит из нескольких частей (part), берём самую крупную или первую
            if key_f not in folio_map or 'foldout' in lbl.lower():
                folio_map[key_f] = img_url

    return folio_map

def main():
    SCANS_DIR.mkdir(parents=True, exist_ok=True)
    if not IN_HTML.exists():
        print(f'Ошибка: не найден базовый файл {IN_HTML}. Сначала запустите V165_four_column_historical_book.py')
        return

    src_html = IN_HTML.read_text(encoding='utf-8')
    needed_folios = sorted(set(re.findall(r'<span class="folio">([^<]+)</span>', src_html)))
    print(f'Найдено уникальных разворотов в книге: {len(needed_folios)}')

    folio_map = {}
    try:
        folio_map = get_yale_iiif_map()
        print(f'Сопоставлено цельных сканов из Йельского IIIF-манифеста: {len(folio_map)}')
    except Exception as e:
        print(f'Ошибка при чтении IIIF-манифеста Йеля: {e}')

    print('\n[2/3] Скачивание цельных страниц в папку scans/...')
    downloaded = 0
    skipped = 0
    for fol in needed_folios:
        clean_f = fol.strip().lower()
        dest = SCANS_DIR / f'{clean_f}.jpg'
        if dest.exists() and dest.stat().st_size > 5000:
            skipped += 1
            continue

        base_f = re.sub(r'^([f]\d+[rv])\d*$', r'\1', clean_f)
        url = folio_map.get(clean_f) or folio_map.get(base_f)
        if not url:
            continue

        try:
            download_file(url, dest)
            downloaded += 1
            if downloaded % 20 == 0:
                print(f'   Скачано {downloaded} страниц (последняя: {clean_f}.jpg)...')
            time.sleep(0.12)
        except Exception as e:
            print(f'   Ошибка при скачивании {clean_f}: {e}')

    print(f'Готово: скачано новых = {downloaded}, уже было на диске = {skipped} (всего в scans/: {downloaded + skipped})')

    print('\n[3/3] Сборка автономной офлайн-книги VOYNICH_ILLUSTRATED_BOOK_v168.html...')
    extra_css = """
  .card-body { display: grid; grid-template-columns: 245px 1fr; gap: 16px; align-items: start; }
  .folio-img-box { background: #efe8da; border: 1px solid #d4c6b0; border-radius: 6px; padding: 8px; text-align: center; }
  .folio-img-box img { width: 100%; height: auto; border-radius: 4px; display: block; cursor: zoom-in; background: #e5dccb; }
  .folio-img-cap { font-size: 11px; color: #6b5d4d; margin-top: 6px; }
  .folio-img-cap a { color: #7a2e1d; text-decoration: none; font-weight: bold; }
  body.hide-img .card-body { grid-template-columns: 1fr; }
  body.hide-img .folio-img-box { display: none; }
  @media (max-width: 900px) { .card-body { grid-template-columns: 1fr; } }
</style>"""

    out = src_html.replace('</style>', extra_css, 1)
    out = out.replace(
        '<title>Манускрипт Войнича (MS 408) — Четырёхколоночное издание (V165)</title>',
        '<title>Манускрипт Войнича (MS 408) — Иллюстрированное издание с локальными сканами (V168)</title>',
        1
    )
    out = out.replace(
        '<h1>Манускрипт Войнича (MS 408) — Четырёхколоночное издание (V165)</h1>',
        '<h1>Манускрипт Войнича (MS 408) — Иллюстрированное издание (V168)</h1>',
        1
    )
    out = out.replace(
        '<button onclick="toggleCol(\'hide-hist\', this)">2. Латынь / Верх.нем.</button>',
        '<button onclick="toggleCol(\'hide-img\', this)">0. Сканы страниц</button>\n    <button onclick="toggleCol(\'hide-hist\', this)">2. Латынь / Верх.нем.</button>',
        1
    )

    card_pattern = re.compile(
        r'(<div class="card-head">\s*<span class="folio">([^<]+)</span>.*?</div>\s*)(<div class="grid4">.*?</div>\s*</div>)',
        re.DOTALL
    )

    def inject_local_image(m):
        head_html, folio_name, grid_html = m.groups()
        clean_f = folio_name.strip().lower()
        rel_path = f'scans/{clean_f}.jpg'
        img_block = f"""<div class="card-body">
            <div class="folio-img-box">
              <a href="{rel_path}" target="_blank" title="Открыть скан листа {folio_name} в новой вкладке">
                <img src="{rel_path}" alt="Скан листа {folio_name}" loading="lazy" onerror="this.parentElement.parentElement.style.display='none';">
              </a>
              <div class="folio-img-cap">Лист <b>{folio_name}</b> • <a href="{rel_path}" target="_blank">Увеличить ↗</a></div>
            </div>
            {grid_html}
          </div>"""
        return head_html + img_block

    out = card_pattern.sub(inject_local_image, out)
    OUT_HTML.write_text(out, encoding='utf-8')
    print('=' * 88)
    print(f'  V168 — OFFLINE ILLUSTRATED BOOK BUILT: {OUT_HTML}')
    print('=' * 88)

if __name__ == '__main__':
    main()
