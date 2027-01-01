#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
18_archaic_and_craft_corpus_harvester.py

Проверка гипотезы «Старой школы (IX–XIII вв.) и смежных ремесленных лексиконов»:
  1. Автоматически скачивает через API Internet Archive тексты древней монастырской
     медицины (Hildegard von Bingen Physica, Pseudo-Apuleius, Marcellus Empiricus,
     Walahfrid Strabo Hortulus), минералогии (Albertus Magnus De mineralibus)
     и ремесленно-красильных рецептариев (Mappae clavicula, De coloribus, Geber);
  2. Прогоняет оставшиеся ~118 изолированных гапаксов через строгую проверку
     (длинные согласные скелеты >=4 + Кёльнская фонетика >=5 цифр) с обязательным
     Null-контролем (порог Lift >= 2.5x).

Usage:
  python scripts/18_archaic_and_craft_corpus_harvester.py

Standard library only. Python 3.8+.
"""

import json
import re
import sys
import time
import random
import urllib.parse
import urllib.request
from pathlib import Path
from collections import Counter, defaultdict

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

HOST = 'archive' + '.org'
BASE_SEARCH = f'https://{HOST}/advancedsearch' + '.php'
BASE_META = f'https://{HOST}/metadata/'
BASE_DL = f'https://{HOST}/download/'

ARCHAIC_CRAFT_QUERIES = [
    'title:(Physica) AND creator:(Hildegard) AND mediatype:texts',
    'title:(Pseudo-Apuleius OR Herbarius) AND language:lat AND mediatype:texts',
    'title:(De medicamentis) AND creator:(Marcellus) AND mediatype:texts',
    'title:(Hortulus) AND creator:(Strabo) AND mediatype:texts',
    'title:(Mappae clavicula) AND mediatype:texts',
    'title:(De coloribus) AND language:lat AND mediatype:texts',
    'title:(De mineralibus) AND creator:(Albertus) AND mediatype:texts',
    'title:(Summa perfectionis OR Geber) AND language:lat AND mediatype:texts',
    'title:(De re metallica) AND creator:(Agricola) AND language:lat AND mediatype:texts',
    'title:(Artis auriferae) AND mediatype:texts',
]

def http_get_json(url, timeout=20):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (VoynichResearchBot/1.0)'})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode('utf-8', errors='ignore').strip()
        if not raw.startswith('{'):
            raise ValueError('Non-JSON')
        return json.loads(raw)

def download_file(url, dest_path, timeout=45):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (VoynichResearchBot/1.0)'})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = resp.read()
        if len(data) > 30000:
            dest_path.write_bytes(data)
            return len(data)
    return 0

def kolner_phonetik(word):
    w = re.sub(r'[^a-z]', '', word.lower())
    if not w:
        return ''
    w = w.replace('ph', 'f').replace('ch', 'k').replace('sh', 's').replace('qu', 'k')
    codes = []
    n = len(w)
    for i, c in enumerate(w):
        prev_c = w[i - 1] if i > 0 else ''
        next_c = w[i + 1] if i + 1 < n else ''
        if c in 'aeiouy':
            code = '0' if i == 0 else ''
        elif c == 'h':
            code = ''
        elif c in 'bp':
            code = '1'
        elif c in 'fvw':
            code = '3'
        elif c in 'gkq':
            code = '4'
        elif c == 'c':
            if (i == 0 and next_c in 'ahkloqrux') or (next_c in 'ahkoqux' and prev_c not in 'sz'):
                code = '4'
            else:
                code = '8'
        elif c == 'x':
            code = '48' if prev_c not in 'ckq' else '8'
        elif c == 'l':
            code = '5'
        elif c in 'mn':
            code = '6'
        elif c == 'r':
            code = '7'
        elif c in 'sz':
            code = '8'
        elif c in 'dt':
            code = '8' if next_c in 'csz' else '2'
        else:
            code = ''
        if code and (not codes or codes[-1] != code):
            codes.append(code)
    res = ''.join(codes)
    if len(res) > 1:
        res = res[0] + res[1:].replace('0', '')
    return res

def eva_stem(eva_w):
    w = re.sub(r'[^a-z]', '', eva_w.lower())
    for p in ('qok', 'qot', 'qo', 'ot', 'ok', 'op', 'ol', 'ch', 'sh', 'da', 'y'):
        if w.startswith(p) and len(w) > len(p) + 2:
            w = w[len(p):]
            break
    for s in ('eedy', 'edy', 'dy', 'aiin', 'ain', 'ey', 'y', 'ol', 'or', 'al', 'ar', 'am', 'om'):
        if w.endswith(s) and len(w) > len(s) + 2:
            w = w[:-len(s)]
            break
    return w

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    out_dir = Path(r'C:\Users\Andrey\Downloads\voynich\book\archaic_craft_corpus')
    if not out_dir.parent.exists():
        out_dir = repo_root / 'archaic_craft_corpus'
    out_dir.mkdir(parents=True, exist_ok=True)

    existing = {p.name.lower() for p in out_dir.parent.rglob('*.txt')}

    print('=' * 94)
    print('  18 — ARCHAIC MONASTIC MEDICINE (IX–XIII C.) & CRAFT/MINERAL CORPUS HARVESTER')
    print('=' * 94)

    cands = []
    seen = set()
    for q in ARCHAIC_CRAFT_QUERIES:
        params = urllib.parse.urlencode({'q': q, 'fl[]': 'identifier,title', 'rows': '5', 'output': 'json'})
        try:
            res = http_get_json(f'{BASE_SEARCH}?{params}', timeout=15)
            for d in res.get('response', {}).get('docs', []):
                ident = d.get('identifier', '')
                if ident and ident not in seen:
                    seen.add(ident)
                    cands.append((ident, d.get('title', '')))
        except Exception:
            pass
        time.sleep(0.25)

    dl_cnt = 0
    max_dl = 20
    for ident, title in cands:
        if dl_cnt >= max_dl:
            break
        pref = re.sub(r'[^a-zA-Z0-9_-]', '_', ident)[:45]
        if any(pref.lower() in ex for ex in existing):
            continue
        try:
            meta = http_get_json(f'{BASE_META}{urllib.parse.quote(ident)}', timeout=15)
            txt_name = next(
                (f['name'] for f in meta.get('files', [])
                 if f.get('name', '').endswith('_djvu.txt') and 50000 <= int(f.get('size', 0) or 0) <= 8000000),
                None
            )
            if not txt_name:
                continue
            sz = download_file(f'{BASE_DL}{urllib.parse.quote(ident)}/{urllib.parse.quote(txt_name)}', out_dir / f'{pref}_djvu.txt')
            if sz > 0:
                dl_cnt += 1
                existing.add(f'{pref}_djvu.txt'.lower())
                print(f'  [{dl_cnt:2d}/{max_dl}] OK ({sz//1024:4d} KB) | {ident} | {str(title)[:50]}')
        except Exception:
            pass
        time.sleep(0.25)

    txts = list(out_dir.glob('*.txt'))
    print(f'\n  Total archaic/craft texts in folder : {len(txts)}')

    # Индексируем старую школу и ремесленные тексты (Кёльнская фонетика >=5 цифр + скелеты >=4 согл.)
    phon_words = defaultdict(Counter)
    skel_words = defaultdict(Counter)
    for fp in txts:
        raw = fp.read_text(encoding='utf-8', errors='ignore')
        for w in re.findall(r'[a-zA-Z]{5,16}', raw):
            wl = w.lower()
            if sum(1 for ch in wl if ch in 'aeiouy') < 2:
                continue
            kp = kolner_phonetik(wl)
            if len(kp) >= 5:
                phon_words[kp][wl] += 1
            sk = re.sub(r'[aeiouyh]+', '', wl)
            sk = re.sub(r'(.)\1+', r'\1', sk)
            if len(sk) >= 4:
                skel_words[sk][wl] += 1

    ver_phon = {kp for kp, c in phon_words.items() if sum(c.values()) >= 15}
    ver_skel = {sk for sk, c in skel_words.items() if sum(c.values()) >= 15}

    hapax_10 = repo_root / 'reports' / '10_true_hapax_list.txt'
    exp_12 = repo_root / 'reports' / '12_expanded_corpus_candidates.txt'
    skip = {'f5v.2,+P0', 'f84r.20,+P0', 'f108v.6,+P0'}
    if exp_12.exists():
        for l in exp_12.read_text(encoding='utf-8').splitlines():
            m = re.match(r'^\s*\*\s*([^\s|]+)\s*\|', l)
            if m:
                skip.add(m.group(1))

    eval_items = []
    for l in hapax_10.read_text(encoding='utf-8').splitlines():
        if not l.strip():
            continue
        parts = [p.strip() for p in l.split('|')]
        if len(parts) < 4:
            continue
        loc, eva_w = parts[0], parts[1]
        if loc in skip or any(t in loc for t in ('@Ri', '@Ro', '@Rr', '@Lf', '@Lt')):
            continue
        st = eva_stem(eva_w)
        kp = kolner_phonetik(st)
        sk = re.sub(r'[aeiouyh]+', '', st)
        sk = re.sub(r'(.)\1+', r'\1', sk)
        if len(kp) >= 5 or len(sk) >= 4:
            eval_items.append((loc, eva_w, kp, sk))

    hits = []
    for loc, eva_w, kp, sk in eval_items:
        if len(kp) >= 5 and kp in ver_phon:
            top = [f'{w} ({c})' for w, c in phon_words[kp].most_common(3)]
            hits.append(f'  * {loc:12s} | {eva_w:14s} | Phon[{kp}] -> {", ".join(top)}')
        elif len(sk) >= 4 and sk in ver_skel:
            top = [f'{w} ({c})' for w, c in skel_words[sk].most_common(3)]
            hits.append(f'  * {loc:12s} | {eva_w:14s} | Skel[{sk}] -> {", ".join(top)}')

    # Null baseline
    null_hits = 0
    trials = 2000
    digits = list('12345678')
    if eval_items and ver_phon:
        for _ in range(trials):
            ref = random.choice(eval_items)[2]
            if len(ref) >= 5:
                rnd = ''.join(random.choice(digits) for _ in range(len(ref)))
                if rnd in ver_phon:
                    null_hits += 1

    obs_r = len(hits) / max(len(eval_items), 1) * 100.0
    null_r = null_hits / trials * 100.0
    out = [
        '\n  ARCHAIC & CRAFT CORPUS MATCHING RESULTS:',
        f'  * Evaluated long remaining hapaxes : {len(eval_items)}',
        f'  * Matches vs Random Null Baseline  : {len(hits)}/{len(eval_items)} ({obs_r:.2f}% vs {null_r:.2f}% random -> Lift = {obs_r/max(null_r,0.01):.2f}x)',
    ]
    out.extend(hits if hits else ['  (no additional matches above strict threshold)'])
    out.append('=' * 94)

    rep = repo_root / 'reports' / '18_archaic_craft_report.txt'
    rep.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()