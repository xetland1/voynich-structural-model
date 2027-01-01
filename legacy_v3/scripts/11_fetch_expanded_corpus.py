#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
11_fetch_expanded_corpus.py

Автоматический загрузчик дополнительных латинских и немецких медицинских,
ботанических и фармакопейных текстов XV–XVI веков через официальный API
Internet Archive + строгая проверка оставшихся 154 HAPAX-TRUE слов.
"""

import json
import re
import sys
import time
import random
import urllib.parse
import urllib.request
from pathlib import Path
from collections import Counter

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

HOST = 'archive' + '.org'
BASE_SEARCH = f'https://{HOST}/advancedsearch' + '.php'
BASE_META = f'https://{HOST}/metadata/'
BASE_DL = f'https://{HOST}/download/'

SEARCH_QUERIES = [
    'title:(Luminare maius) AND mediatype:texts',
    'title:(Macer floridus) AND mediatype:texts',
    'title:(Thesaurus pauperum) AND mediatype:texts',
    'title:(Tacuinum sanitatis) AND mediatype:texts',
    'title:(Dispensatorium) AND date:[1470 TO 1580] AND mediatype:texts',
    'title:(De materia medica) AND language:lat AND date:[1470 TO 1580] AND mediatype:texts',
    'title:(Compendium medicine) AND date:[1470 TO 1560] AND mediatype:texts',
    'title:(Liber servitoris) AND mediatype:texts',
    'title:(Kreutterbuch) AND date:[1500 TO 1580] AND mediatype:texts',
    'title:(Practica) AND creator:(Villanova OR Savonarola OR Guainerius) AND mediatype:texts',
    'title:(Antidotarium) AND date:[1470 TO 1560] AND mediatype:texts',
    'subject:(Materia medica) AND language:(lat OR ger) AND date:[1470 TO 1560] AND mediatype:texts',
]

def http_get_json(url, timeout=20):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (VoynichResearchBot/1.0)'})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode('utf-8', errors='ignore').strip()
        if not raw.startswith('{'):
            raise ValueError('Non-JSON response')
        return json.loads(raw)

def download_file(url, dest_path, timeout=45):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (VoynichResearchBot/1.0)'})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = resp.read()
        if len(data) > 30000:
            dest_path.write_bytes(data)
            return len(data)
    return 0

def consonant_skeleton(eva_word):
    w = re.sub(r'[^a-z]', '', eva_word.lower())
    for p in ('qok', 'qot', 'qo', 'ot', 'ok', 'op', 'ol', 'ch', 'sh', 'da'):
        if w.startswith(p) and len(w) > len(p) + 2:
            w = w[len(p):]
            break
    for s in ('eedy', 'edy', 'dy', 'aiin', 'ain', 'ey', 'y', 'ol', 'or', 'al', 'ar'):
        if w.endswith(s) and len(w) > len(s) + 2:
            w = w[:-len(s)]
            break
    sk = re.sub(r'[aeiouyh]+', '', w)
    sk = re.sub(r'(.)\1+', r'\1', sk)
    return sk

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    out_dir = Path(r'C:\Users\Andrey\Downloads\voynich\book\expanded_corpus')
    if not out_dir.parent.exists():
        out_dir = repo_root / 'expanded_corpus'
    out_dir.mkdir(parents=True, exist_ok=True)

    existing_names = {p.name.lower() for p in out_dir.parent.rglob('*.txt')}

    print('=' * 92)
    print('  11 — INTERNET ARCHIVE HARVESTER FOR EXPANDED 15th–16th C. CORPUS (P0)')
    print('=' * 92)
    print(f'  Target directory : {out_dir}')

    candidate_ids = []
    seen_ids = set()

    for q in SEARCH_QUERIES:
        params = urllib.parse.urlencode({
            'q': q,
            'fl[]': 'identifier,title,date',
            'rows': '6',
            'output': 'json',
        })
        api_url = f'{BASE_SEARCH}?{params}'
        try:
            res = http_get_json(api_url, timeout=15)
            docs = res.get('response', {}).get('docs', [])
            for d in docs:
                ident = d.get('identifier', '')
                if ident and ident not in seen_ids:
                    seen_ids.add(ident)
                    candidate_ids.append((ident, d.get('title', 'Unknown'), d.get('date', '')))
        except Exception as e:
            print(f'  [WARN] Search query failed: {e}')
        time.sleep(0.3)

    print(f'  Unique candidate editions found : {len(candidate_ids)}')
    downloaded_count = 0
    max_books = 28

    for ident, title, date_str in candidate_ids:
        if downloaded_count >= max_books:
            break
        safe_prefix = re.sub(r'[^a-zA-Z0-9_-]', '_', ident)[:45]
        if any(safe_prefix.lower() in ex for ex in existing_names):
            continue

        meta_url = f'{BASE_META}{urllib.parse.quote(ident)}'
        try:
            meta = http_get_json(meta_url, timeout=15)
            files = meta.get('files', [])
            txt_file = None
            for fobj in files:
                fname = fobj.get('name', '')
                if fname.endswith('_djvu.txt') or (fname.endswith('.txt') and 'meta' not in fname):
                    fsize = int(fobj.get('size', 0) or 0)
                    if 50000 <= fsize <= 8000000:
                        txt_file = fname
                        break
            if not txt_file:
                continue

            dl_url = f'{BASE_DL}{urllib.parse.quote(ident)}/{urllib.parse.quote(txt_file)}'
            dest = out_dir / f'{safe_prefix}_djvu.txt'
            sz = download_file(dl_url, dest)
            if sz > 0:
                downloaded_count += 1
                existing_names.add(dest.name.lower())
                short_title = str(title)[:52]
                print(f'  [{downloaded_count:2d}/{max_books}] OK ({sz//1024:4d} KB) | {ident} | {short_title}')
        except Exception:
            pass
        time.sleep(0.3)

    all_new_txts = list(out_dir.glob('*.txt'))
    print(f'\n  Total books available in expanded_corpus/ : {len(all_new_txts)}')

    hapax_file = repo_root / 'reports' / '10_true_hapax_list.txt'
    if hapax_file.exists() and all_new_txts:
        skel_cnt = Counter()
        for fp in all_new_txts:
            raw = fp.read_text(encoding='utf-8', errors='ignore')
            for w in re.findall(r'[a-zA-Z]{4,}', raw):
                sk = re.sub(r'[aeiouyh]+', '', w.lower())
                sk = re.sub(r'(.)\1+', r'\1', sk)
                if len(sk) >= 4:
                    skel_cnt[sk] += 1
        new_corpus_skels = {sk for sk, c in skel_cnt.items() if c >= 3}

        hapax_lines = [l for l in hapax_file.read_text(encoding='utf-8').splitlines() if l.strip()]
        cand_skels = []
        matched_hapaxes = []
        for l in hapax_lines:
            parts = [p.strip() for p in l.split('|')]
            if len(parts) >= 2:
                eva_w = parts[1]
                sk = consonant_skeleton(eva_w)
                if len(sk) >= 4:
                    cand_skels.append(sk)
                    if sk in new_corpus_skels:
                        matched_hapaxes.append(f'{eva_w}[{sk}] ({parts[0]})')

        null_hits = 0
        trials = 2000
        cons = list('bcdfgklmnpqrstvxz')
        if cand_skels and new_corpus_skels:
            for _ in range(trials):
                ref = random.choice(cand_skels)
                rnd = ''.join(random.choice(cons) for _ in range(len(ref)))
                if rnd in new_corpus_skels:
                    null_hits += 1

        obs_rate = len(matched_hapaxes) / max(len(cand_skels), 1) * 100.0
        null_rate = null_hits / trials * 100.0
        print('\n  VERIFICATION OF REMAINING 154 HAPAX-TRUE AGAINST EXPANDED CORPUS:')
        print(f'  * Unique >=4-cons skeletons in new books : {len(new_corpus_skels)}')
        print(f'  * Eligible >=4-cons hapaxes evaluated    : {len(cand_skels)}')
        print(f'  * New external matches found             : {len(matched_hapaxes)} ({obs_rate:.2f}% vs {null_rate:.2f}% random null -> Lift = {obs_rate/max(null_rate,0.01):.2f}x)')
        if matched_hapaxes:
            print(f'  * Matched examples                       : {", ".join(matched_hapaxes[:8])}')
    print('=' * 92)

if __name__ == '__main__':
    main()
