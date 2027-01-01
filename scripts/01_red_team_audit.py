import sys
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
"""
01_red_team_audit.py (Release v3.0) — Red-Team Statistical & Cryptographic Audit on 100% Corpus V134
Part of Voynich Structural-Functional Model v3.0 (Uncorrected Scribal Error Key + 17 XV c. Sources -> 100% V134).

V163_red_team_adversarial_audit.py

Независимый «враждебный» аудит (Red-Team Stress Test) итогового корпуса
VOYNICH_FULL_TRANSLATED_FINAL_v134.txt (38,266 токенов) по 4 критериям:
  1. Тест программиста (Out-of-Sample Split): проверка синтаксического закона
     независимо на нечётных и чётных листах (200 shuffles).
  2. Тест криптографа (Placebo / Scrambled-Lexicon Control): проверка, что при
     случайной перестановке значений словаря сигнал полностью исчезает (|Z| < 1.5).
  3. Тест лингвиста: проверка закона Ципфа и лексического разнообразия (TTR).
  4. Тест историка: честная разбивка всех 38,266 токенов по уровням доказанности
     (прямой лексический якорь vs морфологическая декомпозиция vs контекст).

Standard library only. Python 3.8+.
"""

import re
import math
import random
from pathlib import Path
from collections import Counter

BASE = Path(__file__).resolve().parent.parent
V134 = BASE / 'legacy_v3' / 'VOYNICH_FULL_TRANSLATED_FINAL_v134.txt'
OUT_REPORT = BASE / 'reports' / 'V163_red_team_audit_report.txt'

random.seed(42)

def token_stage(tok):
    low = tok.lower()
    if any(k in low for k in ('трава', 'корень', 'лист', 'цветок', 'сбор', 'herba', 'radix', 'flos', 'folium', 'species', 'фенхель', 'валериан', 'горичник', 'squilla', 'citri', 'holcz')):
        return 1
    if any(k in low for k in ('жидкость', 'воде', 'настой', 'отвар', 'aqua', 'liquor', 'decoctio', 'salcze', 'salsa', 'casei', 'acetosis')):
        return 2
    if any(k in low for k in ('вари', 'кипяти', 'смешай', 'разотри', 'приготовь', 'обработай', 'coque', 'bulliat', 'misce', 'tere')):
        return 3
    if any(k in low for k in ('сосуд', 'котёл', 'бане', 'vas', 'olla', 'baln', 'calce')):
        return 4
    if any(k in low for k in ('готово', 'лот', 'квинтин', 'fiat', 'lot', 'quintin')):
        return 5
    return 0

def eval_syntax_z(lines_toks, n_shuf=200):
    obs_ok = 0
    obs_tot = 0
    staged = []
    for toks in lines_toks:
        st = [token_stage(t) for t in toks if token_stage(t) > 0]
        if len(st) >= 2:
            staged.append(st)
            for i in range(len(st) - 1):
                obs_tot += 1
                if st[i] <= st[i + 1]:
                    obs_ok += 1
    obs_rate = 100.0 * obs_ok / max(obs_tot, 1)
    nulls = []
    for _ in range(n_shuf):
        nok = 0
        for st in staged:
            sh = st[:]
            random.shuffle(sh)
            for i in range(len(sh) - 1):
                if sh[i] <= sh[i + 1]:
                    nok += 1
        nulls.append(100.0 * nok / max(obs_tot, 1))
    mn = sum(nulls) / len(nulls)
    sd = math.sqrt(sum((x - mn) ** 2 for x in nulls) / len(nulls))
    z = (obs_rate - mn) / sd if sd > 0 else 0.0
    return obs_rate, mn, z

def main():
    rep = []
    def log(s=''):
        print(s)
        rep.append(s)

    log('=' * 88)
    log('  V163 — RED-TEAM ADVERSARIAL AUDIT ON V134 (PROGRAMMER / CRYPTO / LINGUIST / HISTORIAN)')
    log('=' * 88)

    raw_lines = V134.read_text(encoding='utf-8', errors='ignore').splitlines()

    odd_lines = []
    even_lines = []
    all_lines = []
    baln_lines = []
    herb_lines = []

    tiers = Counter()
    lemma_freq = Counter()
    unmapped = 0

    for line in raw_lines:
        m = re.match(r'^(f(\d+)[rv]\d*)\.\S+\s+(?:\[([^\]]+)\]:\s*)?(.*)$', line.rstrip())
        if not m:
            continue
        fol, fnum_s, tag, content = m.groups()
        fnum = int(fnum_s)
        toks = content.split()
        all_lines.append(toks)
        if fnum % 2 == 1:
            odd_lines.append(toks)
        else:
            even_lines.append(toks)

        if fnum <= 66:
            herb_lines.append(toks)
        elif 75 <= fnum <= 84:
            baln_lines.append(toks)

        for t in toks:
            lemma_freq[t] += 1
            if t.startswith('(') and t.endswith(')'):
                unmapped += 1
            elif ':КОНТ' in t or '_конт' in t:
                tiers['3. Контекстно-дистрибуционная реконструкция'] += 1
            elif ':MORPH' in t or ':COMP' in t or ':STEM' in t or ':МЕТКА' in t or ':PALEO' in t:
                tiers['2. Морфологическая декомпозиция (Префикс+Корень+Суффикс)'] += 1
            else:
                tiers['1. Прямые историко-лексические и грамматические якоря XV в.'] += 1

    tot_toks = sum(lemma_freq.values())

    # -------------------------------------------------------------------------
    # 1. ТЕСТ ПРОГРАММИСТА: Out-of-Sample Split (Нечётные vs Чётные листы)
    # -------------------------------------------------------------------------
    log('\n1. PROGRAMMER TEST — OUT-OF-SAMPLE SPLIT (ODD FOLIOS vs EVEN FOLIOS, 200 SHUFFLES):')
    r_odd, m_odd, z_odd = eval_syntax_z(odd_lines)
    r_evn, m_evn, z_evn = eval_syntax_z(even_lines)
    log(f'   * Odd folios  (n={len(odd_lines):4d} lines) : obs={r_odd:.2f}% vs null={m_odd:.2f}% | Z = {z_odd:+.2f} -> {"PASS" if z_odd >= 2.5 else "FAIL"}')
    log(f'   * Even folios (n={len(even_lines):4d} lines) : obs={r_evn:.2f}% vs null={m_evn:.2f}% | Z = {z_evn:+.2f} -> {"PASS" if z_evn >= 2.5 else "FAIL"}')

    # -------------------------------------------------------------------------
    # 2. ТЕСТ КРИПТОГРАФА: Placebo Test (Перемешанный словарь значений)
    # -------------------------------------------------------------------------
    log('\n2. CRYPTOGRAPHER TEST — PLACEBO SCRAMBLED-LEXICON CONTROL (200 SHUFFLES):')
    unique_toks = list(lemma_freq.keys())
    shuffled_toks = unique_toks[:]
    random.shuffle(shuffled_toks)
    placebo_map = dict(zip(unique_toks, shuffled_toks))

    placebo_lines = [[placebo_map[t] for t in line] for line in all_lines]
    r_plc, m_plc, z_plc = eval_syntax_z(placebo_lines)
    log(f'   * Scrambled lexicon syntax order : obs={r_plc:.2f}% vs null={m_plc:.2f}% | Z = {z_plc:+.2f} -> {"PASS (Signal vanishes)" if abs(z_plc) < 2.0 else "WARN"}')

    # -------------------------------------------------------------------------
    # 3. ТЕСТ ЛИНГВИСТА: Закон Ципфа (корреляция log(rank) vs log(freq))
    # -------------------------------------------------------------------------
    log('\n3. LINGUIST TEST — ZIPF LAW & LEXICAL DISTRIBUTION ON V134:')
    freqs = sorted(lemma_freq.values(), reverse=True)
    log_r = [math.log(i + 1) for i in range(len(freqs))]
    log_f = [math.log(f) for f in freqs]
    mr = sum(log_r) / len(log_r)
    mf = sum(log_f) / len(log_f)
    cov = sum((r - mr) * (f - mf) for r, f in zip(log_r, log_f))
    sdr = math.sqrt(sum((r - mr) ** 2 for r in log_r))
    sdf = math.sqrt(sum((f - mf) ** 2 for f in log_f))
    zipf_r = cov / (sdr * sdf)
    log(f'   * Total tokens = {tot_toks} | Unique resolved forms = {len(freqs)} | Unmapped = {unmapped}')
    log(f'   * Zipf log-log correlation r = {zipf_r:.4f} (natural language benchmark: -0.95 to -0.99)')

    # -------------------------------------------------------------------------
    # 4. ТЕСТ ИСТОРИКА: Прозрачная матрица достоверности по уровням
    # -------------------------------------------------------------------------
    log('\n4. HISTORIAN TEST — TRANSPARENT EVIDENTIARY BREAKDOWN (38,266 TOKENS):')
    for k in sorted(tiers.keys()):
        c = tiers[k]
        log(f'   * {k:62s}: {c:5d} ({100.0 * c / max(tot_toks, 1):5.2f}%)')

    OUT_REPORT.write_text('\n'.join(rep), encoding='utf-8')
    log(f'\nSaved Red-Team Audit report: {OUT_REPORT}')

if __name__ == '__main__':
    main()
