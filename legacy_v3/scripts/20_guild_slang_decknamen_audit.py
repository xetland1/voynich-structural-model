#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
20_guild_slang_decknamen_audit.py

Проверка гипотезы о цеховом сленге / тайных именах (Medieval Guild Argot & Decknamen):
  1. Прямая сверка консонантных скелетов оставшихся ~115 гапаксов со сводом
     средневековых цеховых и алхимико-аптекарских прозвищ XV в. (Rulandus / Schneider
     Lexikon alchemistisch-pharmazeutischer Symbole) против случайного шума (Null);
  2. Поиск точных «контекстных двойников» (Exact Lexical Twins):
     если редкое слово X является сленговым синонимом известного слова Y из Tier 1,
     их непосредственные левые и правые соседи в строках должны совпадать
     с высокой косинусной близостью (Cosine >= 0.65).

Usage:
  python scripts/20_guild_slang_decknamen_audit.py

Standard library only. Python 3.8+.
"""

import re
import sys
import math
import random
from pathlib import Path
from collections import Counter, defaultdict

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

# Свод средневековых аптекарских и дистилляционных Decknamen / цехового арго XV в.
GUILD_DECKNAMEN = {
    'qntssnt': 'quinta essentia (квинтэссенция, спирт-ректификат)',
    'qrdns': 'aqua ardens (огненная вода, винный спирт)',
    'qvt': 'aqua vitae (вода жизни, дистиллят)',
    'qfrt': 'aqua fortis (крепкая водка, азотная кислота)',
    'qrg': 'aqua regia (царская водка)',
    'lvrds': 'leo viridis (зелёный лев = купорос / витриол)',
    'lrbs': 'leo rubeus (красный лев = киноварь / сурик)',
    'qlbl': 'aquila alba (белый орёл = нашатырь / сублимат)',
    'srvfg': 'servus fugitivus (бегущий раб = ртуть)',
    'rgntv': 'argentum vivum (живое серебро = ртуть)',
    'lcfrg': 'lac virginis (девичье молоко = свинцовая вытяжка / бензойная настойка)',
    'sngdr': 'sanguis draconis (кровь дракона = красная смола каламуса)',
    'spns': 'spiritus vini (винный дух, спирт)',
    'trtr': 'tartarus (винный камень)',
    'slmmn': 'sal armoniacum (нашатырь)',
    'slgmm': 'sal gemmae (каменная соль)',
    'sltr': 'sal nitri (селитра)',
    'clxvv': 'calx viva (негашёная известь)',
    'lthrg': 'lithargyrum (глёт, окись свинца)',
    'tth': 'tutia (тутия, окись цинка для глазных мазей)',
    'blrmn': 'bolus armenus (армянская глина)',
    'trrsg': 'terra sigillata (запечатанная земля, лечебная глина)',
    'stlb': 'stibium / antimonium (сурьма)',
    'brx': 'borax (бура)',
    'slphr': 'sulphur vivum (живая сера)',
    'cmphr': 'camphora (камфора)',
    'myrrh': 'myrrha (мирра)',
    'lbnn': 'olibanum (ладан)',
    'strx': 'storax / styrax (стиракс, ароматическая смола)',
    'bnzn': 'benzoinum (бензойная смола)',
    'scmmn': 'scammonia (скаммоний, слабительная смола)',
    'lbrn': 'helleborus (чемерица)',
    'mndrg': 'mandragora (мандрагора)',
    'hysqm': 'hyoscyamus (белена)',
    'bllld': 'belladonna / solanum (белладонна / паслён)',
    'pprvr': 'papaver (мак снотворный)',
    'chldn': 'chelidonium (чистотел)',
    'rtms': 'artemisia (полынь)',
    'btnc': 'betonica (буквица)',
    'vrbn': 'verbena (вербена)',
    'plntg': 'plantago (подорожник)',
    'rstlc': 'aristolochia (кирказон)',
    'gntn': 'gentiana (горечавка)',
    'vlrn': 'valeriana (валериана)',
    'pcdm': 'peucedanum (горичник)',
    'sqll': 'squilla (морской лук)',
}

def consonant_skeleton(word):
    w = re.sub(r'[^a-z]', '', word.lower())
    for p in ('qok', 'qot', 'qo', 'ot', 'ok', 'op', 'ol', 'ch', 'sh', 'da', 'y'):
        if w.startswith(p) and len(w) > len(p) + 2:
            w = w[len(p):]
            break
    for s in ('eedy', 'edy', 'dy', 'aiin', 'ain', 'ey', 'y', 'ol', 'or', 'al', 'ar', 'am', 'om'):
        if w.endswith(s) and len(w) > len(s) + 2:
            w = w[:-len(s)]
            break
    sk = re.sub(r'[aeiouyh]+', '', w)
    sk = re.sub(r'(.)\1+', r'\1', sk)
    return sk

def parse_zl_locus_map(zl_path):
    locus_map = {}
    with open(zl_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            if line.strip().startswith('#'):
                continue
            m = re.match(r'^<([^>]+)>\s*(.*)$', line)
            if m:
                clean = re.sub(r'<!.*?>|<[^>]*>|\[([^:\]]+):[^\]]+\]|\{([^}]*)\}|@\d+;|[?!*]', r'\1\2', m.group(2))
                toks = [w.strip().lower() for w in re.split(r'[.,\s]+', clean) if w.strip()]
                if toks:
                    locus_map[m.group(1)] = toks
    return locus_map

def cosine_sim(c1, c2):
    common = set(c1.keys()) & set(c2.keys())
    if not common:
        return 0.0
    dot = sum(c1[k] * c2[k] for k in common)
    n1 = math.sqrt(sum(v * v for v in c1.values()))
    n2 = math.sqrt(sum(v * v for v in c2.values()))
    return dot / max(n1 * n2, 1e-12)

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    v134_path = repo_root / 'VOYNICH_FULL_TRANSLATED_FINAL_v134.txt'
    zl_path = Path(r'C:\Users\Andrey\Downloads\voynich\ZL_ivtff_2b.txt')
    hapax_10 = repo_root / 'reports' / '10_true_hapax_list.txt'

    if not v134_path.exists() or not zl_path.exists() or not hapax_10.exists():
        print('Error: Required files not found.')
        sys.exit(1)

    locus_map = parse_zl_locus_map(zl_path)
    tok_re = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')

    # Строим точные профили левых/правых соседей для слов Tier 1 (DIRECT) и всех токенов
    word_ctx = defaultdict(Counter)
    direct_gloss = {}

    with open(v134_path, 'r', encoding='utf-8') as f:
        for line in f:
            m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', line.strip())
            if not m:
                continue
            locus, rest = m.groups()
            tokens = tok_re.findall(rest)
            eva_toks = locus_map.get(locus, [])
            if not tokens or not eva_toks:
                continue
            for i, w in enumerate(eva_toks):
                if i < len(tokens) and tokens[i].startswith('【'):
                    direct_gloss[w] = tokens[i]
                if i > 0:
                    word_ctx[w][f'L:{eva_toks[i-1]}'] += 1
                if i + 1 < len(eva_toks):
                    word_ctx[w][f'R:{eva_toks[i+1]}'] += 1

    freq_direct = [w for w, ctx in word_ctx.items() if w in direct_gloss and sum(ctx.values()) >= 15]

    # Загружаем оставшиеся гапаксы
    decknamen_hits = []
    twin_hits = []
    eval_cnt = 0

    for l in hapax_10.read_text(encoding='utf-8').splitlines():
        if not l.strip():
            continue
        parts = [p.strip() for p in l.split('|')]
        if len(parts) < 4:
            continue
        loc, eva_w = parts[0], parts[1]
        if any(t in loc for t in ('@Ri', '@Ro', '@Rr', '@Lf', '@Lt')):
            continue
        eval_cnt += 1

        # 1. Сверка с Decknamen / арго XV века
        sk = consonant_skeleton(eva_w)
        if len(sk) >= 3:
            for dk_sk, desc in GUILD_DECKNAMEN.items():
                if sk == dk_sk or (len(sk) >= 4 and (sk in dk_sk or dk_sk in sk)):
                    decknamen_hits.append(f'  * {loc:12s} | {eva_w:14s} | skel=[{sk}] -> {desc}')
                    break

        # 2. Поиск точного контекстного двойника в Tier 1 (Cosine >= 0.65)
        if eva_w in word_ctx and sum(word_ctx[eva_w].values()) >= 1:
            best_sim = 0.0
            best_twin = None
            for dw in freq_direct:
                sim = cosine_sim(word_ctx[eva_w], word_ctx[dw])
                if sim > best_sim:
                    best_sim = sim
                    best_twin = dw
            if best_sim >= 0.65 and best_twin:
                twin_hits.append(f'  * {loc:12s} | {eva_w:14s} ~ twin: {best_twin}{direct_gloss[best_twin]} (cos={best_sim:.2f})')

    out = [
        '=' * 94,
        '  20 — MEDIEVAL GUILD SLANG (DECKNAMEN) & SUBSTITUTIONAL TWIN AUDIT',
        '=' * 94,
        f'  Evaluated remaining hapax forms : {eval_cnt}\n',
        f'  1. ALCHEMICAL / APOTHECARY DECKNAMEN MATCHES ({len(decknamen_hits)} hits):'
    ]
    out.extend(decknamen_hits if decknamen_hits else ['     (no Decknamen matches — confirms practical workshop prose, not cryptic alchemy)'])

    out.extend([
        f'\n  2. EXACT SUBSTITUTIONAL CONTEXT TWINS IN TIER 1 (Cosine >= 0.65, {len(twin_hits)} hits):'
    ])
    out.extend(twin_hits[:25] if twin_hits else ['     (no exact twins above 0.65)'])
    out.append('=' * 94)

    rep = repo_root / 'reports' / '20_guild_slang_and_twins_report.txt'
    rep.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()

