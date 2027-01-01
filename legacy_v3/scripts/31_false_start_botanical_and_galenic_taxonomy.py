#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
31_false_start_botanical_and_galenic_taxonomy.py

Комплексный аудит трёх макро- и микро-гипотез на базе очищенного корпуса V170:
  1. Scribal False-Start / Pen-Warmup Skew на первых двух словах листа (@P0, pos 0..1);
  2. Точечная ботаническая и рецептурная реконструкция 5 листов Травника
     (f9r, f16v, f20v, f26v, f52r) + f114r.11 по связке 'Рисунок + Рецепт V170 + 186 книг';
  3. Галенова таксономия всех 329 абзацев MS 408 по 5 лекарственным формам XV века.

Usage:
  python scripts/31_false_start_botanical_and_galenic_taxonomy.py

Standard library only. Python 3.8+.
"""

import re
import sys
import math
from pathlib import Path
from collections import Counter, defaultdict

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

TARGET_FOLIOS_INFO = {
    'f9r': ('toeoky@f9r.2', 'Рассечённые зубчатые листья + жёлтые корзинки', ['taraxacum', 'cichorium', 'chelidonium', 'dens leonis', 'schelwurz']),
    'f16v': ('oaorar@f16v.13', 'Колючие резные листья + соцветие-корзинка', ['carduus', 'cynara', 'acanthus', 'distel', 'artischocke']),
    'f20v': ('pofochey@f20v.1', 'Тонко рассечённая перистая листва + зонтики', ['foeniculum', 'achillea', 'anethum', 'fenchel', 'garbe']),
    'f26v': ('peshy@f26v.9', 'Крупные широкие волнистые листья + мощный корень', ['plantago', 'symphytum', 'wegerich', 'beinwell', 'pech']),
    'f52r': ('tdokchcfhy + ycphko@f52r.1', 'Широкие прикорневые листья + ветвистый стебель', ['borago', 'mandragora', 'buglossa', 'burretsch', 'alraun']),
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

def classify_galenic_form(para_text_low, para_eva_words):
    ee_rate = sum(1 for w in para_eva_words if 'ee' in w) / max(len(para_eva_words), 1)
    if any(k in para_text_low for k in ('предельный_жар', 'ignis_max', 'извест', 'calx', 'сгущает', 'firmat', 'отжатый', 'getruckt')):
        return '5. Высокотемпературные ректификаты и соли (Rectificationes & Calx)'
    if any(k in para_text_low for k in ('порошок', 'pulvis', 'collirijs', 'по_весу', 'pondere', 'кварта', 'quartar')):
        return '4. Порошки, коллирии и дозированные сборы (Pulveres & Collyria)'
    if any(k in para_text_low for k in ('уваренный_экстракт', 'extractum', 'кашица', 'pultes', 'смола', 'styrax', 'густое', 'dickes')):
        return '3. Уваренные экстракты, кашицы и смолы (Extracta & Pultes)'
    if any(k in para_text_low for k in ('дистиллят_вода', 'aqua_dest', 'перегонный_куб', 'alembicus')) or ee_rate >= 0.22:
        return '1. Перегонные воды и паровые дистилляты (Aquae destillatae)'
    return '2. Настои, мацерации и отвары (Infusiones & Decoctiones)'

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    zl_path = Path(r'C:\Users\Andrey\Downloads\voynich\ZL_ivtff_2b.txt')
    if not zl_path.exists():
        zl_path = repo_root.parent / 'voynich' / 'ZL_ivtff_2b.txt'
    v170_path = repo_root / 'VOYNICH_FULL_TRANSLATED_CLEAN_v170.txt'
    if not v170_path.exists():
        v170_path = repo_root / 'VOYNICH_FULL_TRANSLATED_FINAL_v134.txt'
    book_root = Path(r'C:\Users\Andrey\Downloads\voynich\book')

    locus_map = parse_zl_locus_map(zl_path)
    tok_re = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')

    # 1. Тест фальстарта пера (@P0 pos 0..1) + сбор данных по абзацам и целевым листам
    word_total_freq = Counter()
    for toks in locus_map.values():
        for w in toks:
            word_total_freq[w] += 1

    p0_init_total = p0_init_hapax = 0
    other_total = other_hapax = 0

    folio_glosses = defaultdict(Counter)
    paragraphs = []
    cur_para_id = None
    cur_sec = None
    cur_text = []
    cur_eva = []

    for line in v170_path.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', line.strip())
        if not m:
            continue
        loc, rest = m.groups()
        etoks = locus_map.get(loc, [])
        vtoks = tok_re.findall(rest)
        if not etoks or not vtoks:
            continue

        is_p0 = '@P0' in loc or '*P0' in loc or '=Pt' in loc
        for i, ew in enumerate(etoks):
            is_hap = 1 if word_total_freq[ew] == 1 else 0
            if is_p0 and i <= 1:
                p0_init_total += 1
                p0_init_hapax += is_hap
            else:
                other_total += 1
                other_hapax += is_hap

        fid = re.match(r'^(f\d+[rv])', loc).group(1) if re.match(r'^(f\d+[rv])', loc) else ''
        if fid in TARGET_FOLIOS_INFO:
            for g in re.findall(r'【([^】]+)】', rest):
                if g not in ('и/et', 'в_частица/in_part', 'объект_маркер/obj', 'признак/qual', 'есть/est'):
                    folio_glosses[fid][g] += 1

        # Группировка по 329 абзацам
        if is_p0 or cur_para_id is None:
            if cur_para_id is not None:
                paragraphs.append((cur_para_id, cur_sec, ' '.join(cur_text).lower(), cur_eva))
            cur_para_id = loc
            cur_sec = folio_section(loc)
            cur_text = [rest]
            cur_eva = list(etoks)
        else:
            cur_text.append(rest)
            cur_eva.extend(etoks)

    if cur_para_id is not None:
        paragraphs.append((cur_para_id, cur_sec, ' '.join(cur_text).lower(), cur_eva))

    p0_rate = p0_init_hapax / max(p0_init_total, 1) * 100.0
    oth_rate = other_hapax / max(other_total, 1) * 100.0
    z_p0 = (p0_rate - oth_rate) / math.sqrt(max(oth_rate * (100.0 - oth_rate) / max(p0_init_total, 1), 1e-6))

    # 2. Сверка кандидатов для 5 листов Травника по 186 книгам
    cand_book_counts = Counter()
    if book_root.exists():
        all_cands = {c for _, _, clist in TARGET_FOLIOS_INFO.values() for c in clist}
        for fp in book_root.rglob('*.txt'):
            txt = fp.read_text(encoding='utf-8', errors='ignore').lower()
            for c in all_cands:
                if c in txt:
                    cand_book_counts[c] += 1

    # 3. Галенова таксономия всех абзацев
    galenic_counts = Counter()
    galenic_by_sec = defaultdict(Counter)
    for pid, sec, ptxt, peva in paragraphs:
        gform = classify_galenic_form(ptxt, peva)
        galenic_counts[gform] += 1
        galenic_by_sec[sec][gform] += 1

    out = [
        '=' * 94,
        '  31 — SCRIBAL FALSE-START SKEW, 5-FOLIO BOTANICAL ID & 329-PARAGRAPH GALENIC TAXONOMY',
        '=' * 94,
        '  1. SCRIBAL PEN-WARMUP / FALSE-START SKEW (@P0 Folio-Opening Tokens pos 0..1):',
        f'     * Folio-Opening Tokens (N={p0_init_total}) : Hapax Rate = {p0_rate:.2f}% vs {oth_rate:.2f}% body baseline -> Lift = {p0_rate/max(oth_rate,0.1):.2f}x | Z = {z_p0:+.2f}\n',
        '  2. BOTANICAL & RECIPE TRIANGULATION FOR THE 5 TARGET HERBAL FOLIOS (V170 + 186 BOOKS):'
    ]
    for fid, (tok_lbl, vis_desc, clist) in TARGET_FOLIOS_INFO.items():
        top_g = ', '.join(f'{g}({c})' for g, c in folio_glosses[fid].most_common(5))
        b_stats = ', '.join(f'{c} [{cand_book_counts[c]} books]' for c in clist if cand_book_counts[c] > 0)
        out.append(
            f'     * {fid:4s} ({tok_lbl:26s}) | Visual: {vis_desc}\n'
            f'            V170 Recipe Profile : {top_g}\n'
            f'            15th-c. Candidates  : {b_stats}'
        )

    out.extend([
        f'\n  3. COMPLETE GALENIC DOSAGE-FORM TAXONOMY ACROSS ALL {len(paragraphs)} PARAGRAPHS (V170):'
    ])
    for gform, cnt in sorted(galenic_counts.items()):
        pct = cnt / max(len(paragraphs), 1) * 100.0
        sec_break = ', '.join(f'{s.split("_")[1]}={galenic_by_sec[s][gform]}' for s in sorted(galenic_by_sec.keys()) if galenic_by_sec[s][gform] > 0)
        out.append(f'     * {gform:66s} : {cnt:3d} ({pct:5.1f}%) [{sec_break}]')
    out.append('=' * 94)

    rep_path = repo_root / 'reports' / '31_galenic_taxonomy_and_botanical_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
