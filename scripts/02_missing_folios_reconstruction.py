import sys
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
"""
02_missing_folios_reconstruction.py (Release v3.0) — Forensic Reconstruction of Missing Bifolia (f109r-f110v, f59r-f64v)
Part of Voynich Structural-Functional Model v3.0 (Uncorrected Scribal Error Key + 17 XV c. Sources -> 100% V134).

V153_missing_folios_f59_64_and_f109_110_forensics.py

Криминалистическая реконструкция утраченных листов MS 408 на 100% закрытом
корпусе VOYNICH_FULL_TRANSLATED_FINAL_v134.txt:
  1. Разрыв f108v -> [MISSING f109r–f110v] -> f111r в разделе RECIPES:
     - Сравнение температурного, органного и языкового профиля границ f108v и f111r.
     - Поиск «сиротских» ингредиентов и показаний из f1r–f102v (валентность >= 1 в
       ранних разделах, но 0 в сохранившихся 24 листах RECIPES), которые выпадают
       на утраченный ректификационный бифолий f109–f110.
  2. Разрыв f58v -> [MISSING f59r–f64v] -> f65r в финале Травника:
     - Реконструкция пропорции Слоя A / Слоя B, степеней огня и ботанического
       состава утраченной 8-й тетради.

Standard library only. Python 3.8+.
"""

import re
from pathlib import Path
from collections import Counter, defaultdict

BASE = Path(__file__).resolve().parent.parent
V134 = BASE / 'legacy_v3' / 'VOYNICH_FULL_TRANSLATED_FINAL_v134.txt'
OUT_REPORT = BASE / 'reports' / 'V153_missing_folios_reconstruction_report.txt'

ALL_MARKERS = {
    'ФЕНХЕЛЬ(fenchel)':     ['фенхель', 'foeniculum'],
    'ВАЛЕРИАНА(baldrian)':  ['валериан', 'valeriana'],
    'ГОРИЧНИК(peucedanum)': ['горичник', 'peucedanum'],
    'МОРСК_ЛУК(squilla)':   ['squilla'],
    'ЦИТРОН(citri)':        ['citri'],
    'КИСЛОЕ(acetosis)':     ['acidule', 'acetosis'],
    'ДРЕВЕСИНА(holcz)':     ['holcz'],
    'КОЛЮЧИЙ(stechen)':     ['stechen'],
    'БЕЛЫЙ(weiß)':          ['weiß'],
    'КУПОРОС(vitriolum)':   ['купорос', 'vitriolum'],
    'СОЛЬ(salcze/salsa)':   ['salcze', 'salsa'],
    'СЫВОРОТКА(casei)':     ['casei'],
    'ИЗВЕСТЬ(calce)':       ['calce'],
    'СПИРТ_ПОРОШ(alcole)':  ['alcole'],
    'КАМЕНЬ(calculum)':     ['камень', 'calculum'],
    'ЖЕЛУДОК(stomach)':     ['желудок', 'stomach'],
    'КОЛЛИРИЙ(collirijs)':  ['collirijs'],
    'ЯЗВЫ(ulcera)':         ['ulcera'],
    'ВОДЯНКА(süchtig)':     ['süchtig'],
    'ПЕССАРИЙ(pessario)':   ['pessario'],
    'УКРЕПЛЯЕТ(sterckt)':   ['sterckt'],
    'КВИНТИН(quintin)':     ['quintin'],
}

def main():
    rep = []
    def log(s=''):
        print(s)
        rep.append(s)

    log('=' * 90)
    log('  V153 — FORENSIC RECONSTRUCTION OF MISSING BIFOLIA (f59–f64 & f109–f110)')
    log('=' * 90)

    lines = V134.read_text(encoding='utf-8', errors='ignore').splitlines()

    fol_stats = defaultdict(lambda: {
        'fnum': 0, 'lines': 0, 'tokens': 0, 'boil': 0, 'simmer': 0,
        'layer_a': 0, 'layer_b': 0, 'organs': Counter(), 'markers': Counter()
    })

    for line in lines:
        m = re.match(r'^(f(\d+)[rv]\d*)\.\S+\s+(?:\[([^\]]+)\]:\s*)?(.*)$', line.rstrip())
        if not m: continue
        fol, fnum_s, tag, content = m.groups()
        fnum = int(fnum_s)
        d = fol_stats[fol]
        d['fnum'] = fnum
        d['lines'] += 1
        toks = content.split()
        d['tokens'] += len(toks)
        low = content.lower()

        d['boil'] += low.count('кипяти') + low.count('кипячён') + low.count('bulliat')
        d['simmer'] += low.count('вари') + low.count('coque')
        d['layer_b'] += low.count('приготовь') + low.count('кипяти') + low.count('разотри')
        d['layer_a'] += low.count('трава') + low.count('корень') + low.count('herba') + low.count('radix')

        if 'корень' in low or 'radix' in low: d['organs']['Корень'] += 1
        if 'лист' in low or 'folium' in low: d['organs']['Лист'] += 1
        if 'цветок' in low or 'цвет' in low or 'flos' in low: d['organs']['Цветок'] += 1
        if 'порошок' in low or 'pulvis' in low: d['organs']['Порошок'] += 1
        if 'настой' in low or 'отвар' in low or 'decoctio' in low: d['organs']['Отвар/Настой'] += 1

        for mname, kws in ALL_MARKERS.items():
            if any(k in low for k in kws):
                d['markers'][mname] += 1

    # -------------------------------------------------------------------------
    # ЧАСТЬ 1: Реконструкция утраченного бифолия f109r–f110v (между f108v и f111r)
    # -------------------------------------------------------------------------
    log('\n' + '=' * 90)
    log('1. RECONSTRUCTION OF MISSING BIFOLIUM f109r–f110v (INSIDE RECIPES RECTIFICATION PEAK)')
    log('=' * 90)

    boundary_rec = ['f107v', 'f108r', 'f108v', 'f111r', 'f111v', 'f112r']
    log('   Boundary folios surrounding the gap [f109r–f110v]:')
    for bf in boundary_rec:
        d = fol_stats[bf]
        boil_pct = 100.0 * d['boil'] / max(d['lines'], 1)
        sim_pct = 100.0 * d['simmer'] / max(d['lines'], 1)
        top_o = ', '.join(f'{k}:{v}' for k, v in d['organs'].most_common(3))
        mks = ', '.join(d['markers'].keys()) if d['markers'] else '—'
        log(f'     * {bf:6s} ({d["lines"]:2d} ln) | Boil(-eee-)={boil_pct:5.0f}% | Simmer={sim_pct:4.0f}% | {top_o:32s} | {mks}')

    # Ищем «сиротские» маркеры из f1r–f102v, отсутствующие в сохранившихся листах RECIPES (f103r–f116r)
    early_markers = Counter()
    early_fols = defaultdict(list)
    rec_markers = Counter()

    for fol, d in sorted(fol_stats.items(), key=lambda x: (x[1]['fnum'], x[0])):
        for mk, cnt in d['markers'].items():
            if d['fnum'] <= 102:
                early_markers[mk] += cnt
                early_fols[mk].append(fol)
            else:
                rec_markers[mk] += cnt

    orphans = [mk for mk in early_markers if rec_markers[mk] == 0]
    log('\n   "Orphan" ingredients/indications present in f1r–f102v but MISSING from surviving RECIPES')
    log('   (Prime candidates for the missing rectification bifolium f109r–f110v):')
    for mk in orphans:
        log(f'     -> {mk:24s} (appeared {early_markers[mk]}x in {", ".join(early_fols[mk])})')

    # -------------------------------------------------------------------------
    # ЧАСТЬ 2: Реконструкция утраченной тетради f59r–f64v (между f58v и f65r)
    # -------------------------------------------------------------------------
    log('\n' + '=' * 90)
    log('2. RECONSTRUCTION OF MISSING QUIRE f59r–f64v (HERBAL LAYER A -> LAYER B TRANSITION)')
    log('=' * 90)

    boundary_herb = ['f57r', 'f57v', 'f58r', 'f58v', 'f65r', 'f65v', 'f66r', 'f66v']
    for bf in boundary_herb:
        d = fol_stats[bf]
        if d['lines'] == 0: continue
        b_share = 100.0 * d['layer_b'] / max(d['layer_a'] + d['layer_b'], 1)
        boil_pct = 100.0 * d['boil'] / max(d['lines'], 1)
        top_o = ', '.join(f'{k}:{v}' for k, v in d['organs'].most_common(3))
        log(f'     * {bf:6s} ({d["lines"]:2d} ln) | Layer_B_share={b_share:5.1f}% | Boil={boil_pct:4.0f}% | {top_o}')

    OUT_REPORT.write_text('\n'.join(rep), encoding='utf-8')
    log(f'\nSaved missing folios forensic report: {OUT_REPORT}')

if __name__ == '__main__':
    main()

