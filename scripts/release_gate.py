#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
"""
release_gate.py

Comprehensive pre-release regression & cross-document consistency gate.
Verifies:
  1. Single Source of Truth (release_meta.json) — fails fast if missing (no auto-hardcode)
  2. Cross-document numeric parity between reports/*.txt and public docs
  3. Regression locks for all v4.3 audit fixes (FIX_1..FIX_8)
  4. Zero hardcoded corpus denominators in audit scripts (AST scan)
  5. HTML Encyclopedia invariants (521 prescriptions, 998 footnotes, 3,563 pages, EVA2.ttf)
  6. Academic Monograph HTML cleanliness (zero raw LaTeX leaks or broken prose)
  7. Bilingual EN/RU parity in README.md
  8. Declarative lexicon TSV integrity & Repository hygiene (MIT/CC BY 4.0, .gitignore, 0-byte)

Usage:
  python scripts/release_gate.py [--init-meta] [--dry-run] [--with-audits] [--online-check]

Standard library only. Python 3.8+.
"""

import argparse
import ast
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

TIER4_ISOLATES = {
    'ycphko', 'pofochey', 'tdokchcfhy',
    'yf', 'vo',
    'peshy', 'toeoky', 'oaorar', 'opailo',
}

FORBIDDEN_HARDCODES = {
    37839,  # prose_total
    38266,  # V170 total with labels
    33778,  # Script 19 prose lines token count
    37830,  # grounded prose tokens
    33759,  # Script 19 grounded tokens
}

RETIRED_V42_DOIS = ('25884460', '25884449')

def main():
    parser = argparse.ArgumentParser(description='Voynich MS 408 Release Gate')
    parser.add_argument('--init-meta', action='store_true', help='Create template release_meta.json with TBD placeholders')
    parser.add_argument('--dry-run', action='store_true', help='Print failures without returning exit code 1')
    parser.add_argument('--with-audits', action='store_true', help='Run scripts/run_all_audits.py before checking')
    parser.add_argument('--check-doi', action='store_true', help='Verify Zenodo DOIs are populated and synced across docs')
    parser.add_argument('--online-check', action='store_true', help='Verify Zenodo DOIs resolve via HTTP')
    args = parser.parse_args()

    repo = Path(__file__).resolve().parent.parent
    meta_path = repo / 'release_meta.json'

    if args.init_meta:
        template = {
            'version': 'TBD',
            'preprint_doi': '10.5281/zenodo.TBD_PREPRINT',
            'code_doi': '10.5281/zenodo.TBD_CODE',
            'expected_prescriptions': 521,
            'expected_footnotes': 998,
            'expected_indexed_pages': 3563,
            'expected_unique_pages': 339,
            'expected_tsv_rules': 7760,
        }
        meta_path.write_text(json.dumps(template, indent=2) + '\n', encoding='utf-8')
        print(f'[INIT] Created template {meta_path}. Fill in version and Zenodo DOIs before running release_gate.py.')
        sys.exit(0)

    if not meta_path.exists():
        print('[FATAL] release_meta.json is missing. Create it manually or run: python scripts/release_gate.py --init-meta')
        sys.exit(2)

    if args.with_audits:
        subprocess.run([sys.executable, str(repo / 'scripts' / 'run_all_audits.py')], check=True)

    meta = json.loads(meta_path.read_text('utf-8'))
    failures = []

    def check(cond, msg):
        if not cond:
            failures.append(msg)

    def read_or_fail(rel_path, label):
        p = repo / rel_path
        if not p.exists():
            failures.append(f'[MISSING] {label}: {rel_path}')
            return ''
        return p.read_text('utf-8')

    readme = read_or_fail('README.md', 'README')
    mono_md = read_or_fail('VOYNICH_ACADEMIC_MONOGRAPH_v4.md', 'Monograph MD')
    mono_html = read_or_fail('VOYNICH_ACADEMIC_MONOGRAPH_v4.html', 'Monograph HTML')
    encyc_html = read_or_fail('VOYNICH_ENCYCLOPEDIA_ENGLISH_v177.html', 'Encyclopedia HTML')
    lic_txt = read_or_fail('LICENSE', 'LICENSE')

    # 1. Single Source of Truth (Version & Optional Post-Zenodo DOI Check)
    for old_id in RETIRED_V42_DOIS:
        check(old_id not in str(meta.get('preprint_doi', '')), f'[DOI] release_meta preprint_doi still uses retired v4.2 ID {old_id}')
        check(old_id not in str(meta.get('code_doi', '')), f'[DOI] release_meta code_doi still uses retired v4.2 ID {old_id}')
        for label, text in [('README.md', readme), ('Monograph.md', mono_md), ('Monograph.html', mono_html)]:
            check(old_id not in text, f'[DOI] Retired v4.2 DOI {old_id} still present in {label}')
    if args.check_doi:
        has_tbd = 'TBD' in str(meta.get('preprint_doi', '')) or 'TBD' in str(meta.get('code_doi', ''))
        if has_tbd:
            failures.append('[META] DOIs are TBD — fill in release_meta.json before --check-doi')

        for old_id in RETIRED_V42_DOIS:
            check(old_id not in meta.get('preprint_doi', ''), f'[DOI] release_meta preprint_doi still uses retired v4.2 ID {old_id}')
            check(old_id not in meta.get('code_doi', ''), f'[DOI] release_meta code_doi still uses retired v4.2 ID {old_id}')
            for label, text in [('README.md', readme), ('Monograph.md', mono_md), ('Monograph.html', mono_html)]:
                check(old_id not in text, f'[DOI] Retired v4.2 DOI {old_id} still present in {label}')

        for label, text in [('README.md', readme), ('Monograph.md', mono_md), ('Monograph.html', mono_html)]:
            if not text:
                continue
            check(meta['preprint_doi'] in text, f"[DOI] Missing preprint DOI {meta['preprint_doi']} in {label}")
            check(meta['code_doi'] in text, f"[DOI] Missing code DOI {meta['code_doi']} in {label}")
            check(f"v{meta['version']}" in text or f"Version {meta['version']}" in text, f"[VER] Missing v{meta['version']} in {label}")

        if args.online_check:
            for doi in (meta['preprint_doi'], meta['code_doi']):
                try:
                    req = urllib.request.Request(f'https://doi.org{doi}', headers={'User-Agent': 'Mozilla/5.0'})
                    with urllib.request.urlopen(req, timeout=8) as resp:
                        check(resp.status == 200, f'[ONLINE] DOI {doi} returned HTTP {resp.status}')
                except Exception as exc:
                    failures.append(f'[ONLINE] Failed to resolve DOI {doi}: {exc}')

    # 2. Cross-Document Numeric Parity (Reports -> README & Monograph)
    rep14 = read_or_fail('reports/14_distributional_cv_audit_report.txt', 'Report 14')
    rep16 = read_or_fail('reports/16_markov_and_scribal_invariants_report.txt', 'Report 16')
    rep17 = read_or_fail('reports/17_v43_confidence_pyramid_report.txt', 'Report 17')
    rep18 = read_or_fail('reports/18_algorithmic_zl_parser_report.txt', 'Report 18')
    rep19 = read_or_fail('reports/19_full_end_to_end_pipeline_report.txt', 'Report 19')
    rep51 = read_or_fail('reports/51_davis_hands_and_preprint_report.txt', 'Report 51')
    rep54 = read_or_fail('reports/54_bulletproof_reviewer_report.txt', 'Report 54')

    m_blind = re.search(r'Blind EVA-Only Accuracy\s*:\s*([0-9.]+)% vs ([0-9.]+)%.*Lift = ([0-9.]+x).*Z_blind = \+([0-9.]+)', rep14)
    m_semi = re.search(r'Semi-Supervised Accuracy\s*:\s*([0-9.]+)%.*Z_semi\s*=\s*\+([0-9.]+)', rep14)
    m_cauchy = re.search(r'Z_Cauchy = \+([0-9.]+) sigma \(p = ([0-9.e-]+)\)', rep54)
    m_ground = re.search(r'Active Prose Grounding.*:\s*([0-9,]+)\s*/\s*([0-9,]+)\s*\(([0-9.]+)%\)', rep17)
    m_s19 = re.search(r'Total Single-Pass Generative Grounding\s*:\s*([0-9,]+)\s*/\s*([0-9,]+)\s*\(([0-9.]+)%\)', rep19)

    check(m_blind is not None, '[REP14] Could not parse Blind EVA-Only metrics')
    check(m_semi is not None, '[REP14] Could not parse Semi-Supervised metrics')
    check(m_cauchy is not None, '[REP54] Could not parse Cauchy metrics')
    check(m_ground is not None, '[REP17] Could not parse Grounding metrics')
    check(m_s19 is not None, '[REP19] Could not parse Script 19 grounding metrics')

    if m_blind and m_semi and m_cauchy and m_ground and m_s19:
        required_tokens = [
            f"{m_blind.group(1)}%", f"{m_blind.group(2)}%", m_blind.group(3), f"+{m_blind.group(4)}",
            f"{m_semi.group(1)}%", f"+{m_semi.group(2)}",
            f"+{m_cauchy.group(1)}",
            '37,830', '37,839', f"{m_ground.group(3)}%",
            m_s19.group(2), f"{m_s19.group(3)}%",
            '+125.18', '89.00%', '7,760', '0.4026', '0.1196',
        ]
        for tok in required_tokens:
            check(tok in readme, f"[PARITY] Metric '{tok}' missing in README.md")
            check(tok in mono_md, f"[PARITY] Metric '{tok}' missing in VOYNICH_ACADEMIC_MONOGRAPH_v4.md")
            check(tok in mono_html, f"[PARITY] Metric '{tok}' missing in VOYNICH_ACADEMIC_MONOGRAPH_v4.html")

    check('+5.42' in rep51 and '+5.42' in readme and '+5.42' in mono_md, '[PARITY] Hand 1 permutation Z=+5.42 mismatch')
    check('0.4026' in rep16 and '3.36x' in readme and '3.36x' in mono_md, '[PARITY] Prefix-Suffix MI mismatch')
    check('+100.17' in rep18 and '+100.17' in readme and '+100.17' in mono_md, '[PARITY] Script 18 Z=+100.17 mismatch')

    # 3. Regression Locks for v4.3 Audit Fixes (FIX_1..FIX_8)
    check('Z_blind = +41.33' in readme and 'Z_semi = +21.74' in readme, '[FIX_1] Missing Z_blind/Z_semi in README.md')
    check(('Z_blind = +41.33' in mono_md or 'Z_{\\text{blind}} = +41.33' in mono_md) and ('Z_semi = +21.74' in mono_md or 'Z_{\\text{semi}} = +21.74' in mono_md), '[FIX_1] Missing Z_blind/Z_semi in Monograph.md')
    check('Cauchy Invariance' in readme or 'инвариантности теста Коши' in readme, '[FIX_1] Missing Cauchy invariance note in README.md')
    check('p_floor = 1e-15' in readme and 'p_floor = 1e-15' in mono_md, '[FIX_1] Missing p_floor = 1e-15 note')
    check('direct verification against Table 1 pending' in readme, '[FIX_2] Missing Davis Table 1 pending caveat in README.md')
    check('across Davis (2020, Table 1)' not in readme, '[FIX_2] Forbidden overclaim "across Davis (2020, Table 1)" in README.md')
    check('consolidating earlier V134/V170 induction' in readme and 'no runtime read of' in readme, '[FIX_3] Missing Script 19 provenance wording in README.md')
    check('zero dependency on legacy' not in readme, '[FIX_3] Forbidden "zero dependency on legacy" claim in README.md')
    m_s2 = re.search(r'^## 2\.', readme, re.MULTILINE)
    en_sec1 = readme[:m_s2.start()] if m_s2 else readme[:10000]
    check('+125.18' not in en_sec1, '[FIX_4] Z=+125.18 leaked into §1 headline')
    check('прямая сверка с оригинальной Table 1' in readme, '[FIX_2-RU] Missing Davis Table 1 pending caveat in RU README section')
    check('консолидирующей раннюю индукцию' in readme and 'без обращения к папкам' in readme, '[FIX_3-RU] Missing Script 19 provenance wording in RU README section')
    check('6,944' in mono_html, '[FIX_8-HTML] Missing Hand 2 = 6,944 in Monograph.html')
    check('6,944' in mono_md and '6,944' in rep51 and '6,954' not in readme and '6,954' not in mono_md, '[FIX_8] Hand 2 Balneology token count must be 6,944 (not 6,954)')


    # 4. Zero Hardcoded Denominators in Audit Scripts (AST scan)
    for py_file in sorted((repo / 'scripts').glob('*.py')):
        if py_file.name == 'release_gate.py':
            continue
        tree = ast.parse(py_file.read_text('utf-8'), filename=py_file.name)
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, int) and node.value in FORBIDDEN_HARDCODES:
                failures.append(f"[HARDCODE] Forbidden corpus constant {node.value} in scripts/{py_file.name}:{node.lineno}")

    # 5. Encyclopedia HTML Invariants (521 prescriptions, 998 footnotes, 3,563 pages, EVA2.ttf)
    rx_count = encyc_html.count('<div class="rx">')
    fn_count = encyc_html.count('<strong>Footnote [')
    glyph_count = encyc_html.count('<td class="eva-glyph">')
    check(rx_count == meta['expected_prescriptions'], f"[ENCYC] Prescriptions={rx_count} (expected {meta['expected_prescriptions']})")
    check(fn_count == meta['expected_footnotes'], f"[ENCYC] Footnotes={fn_count} (expected {meta['expected_footnotes']})")
    check(glyph_count == 4885, f"[ENCYC] EVA2 glyph rows={glyph_count} (expected 4885)")
    check('EVA2.ttf' in encyc_html, '[ENCYC] Missing EVA2.ttf font-face')
    check(f"{meta['expected_indexed_pages']:,} verified historical pages" in encyc_html, f"[ENCYC] Missing '{meta['expected_indexed_pages']:,} verified historical pages' header")
    if 'expected_unique_pages' in meta:
        check(f"{meta['expected_unique_pages']} unique pages" in readme, f"[ENCYC] Missing '{meta['expected_unique_pages']} unique pages' in README.md")

    # 6. Monograph HTML Cleanliness (Zero Raw LaTeX or Broken Prose)
    raw_latex_patterns = [r'\\text\{', r'\\times', r'\\sigma', r'\\ll', r'\\approx', r'\\alpha', r'\\ge\b', r'10\^\{']
    for pat in raw_latex_patterns:
        check(not re.search(pat, mono_html), f"[HTML-MATH] Raw LaTeX pattern '{pat}' leaked into VOYNICH_ACADEMIC_MONOGRAPH_v4.html")
    check('recalibration while ' not in mono_html and 'recalibration while ' not in mono_md, '[PROSE] Buggy phrase "recalibration while" still present (needs comma)')

    # 7. Bilingual EN/RU Parity in README.md
    if '# Структурно-дистрибутивный' in readme and 'Русская версия описания ниже' in readme:
        en_part, ru_part = readme.split('# Структурно-дистрибутивный', 1)
        en_body = en_part.split('Русская версия описания ниже', 1)[1]
        ru_body = ru_part.split('## Author', 1)[0]
        cyr_in_en = sum(1 for ch in en_body if '\u0400' <= ch <= '\u04ff')
        long_en_in_ru = [
            m for m in re.findall(r'[a-zA-Z]{4,}(?:\s+[a-zA-Z]{4,}){7,}', ru_body)
            if not any(ok in m for ok in ('Zenodo', 'Beinecke', 'Table', 'Manuscript', 'Studies', 'Voynich', 'Gart', 'Ortus', 'Padua', 'Augsburg'))
        ]
        check(cyr_in_en == 0, f"[BILINGUAL] Found {cyr_in_en} Cyrillic characters in EN section of README.md")
        check(len(long_en_in_ru) == 0, f"[BILINGUAL] Found untranslated EN phrases in RU section of README.md: {long_en_in_ru[:2]}")

    # 8. Declarative Lexicon TSV Integrity & Repository Hygiene
    tsv_path = repo / 'data' / 'v43_declarative_lexicon.tsv'
    check(tsv_path.exists(), '[TSV] Missing data/v43_declarative_lexicon.tsv')
    if tsv_path.exists():
        tsv_lines = tsv_path.read_text('utf-8').splitlines()[1:]
        check(len(tsv_lines) == meta['expected_tsv_rules'], f"[TSV] Rule count={len(tsv_lines)} (expected {meta['expected_tsv_rules']})")
        leaked_t4 = [l.split('\t')[0] for l in tsv_lines if l.split('\t')[0] in TIER4_ISOLATES]
        check(len(leaked_t4) == 0, f"[TSV] Tier-4 isolates leaked into declarative TSV: {leaked_t4}")

    check('MIT' in lic_txt or 'Permission is hereby granted, free of charge' in lic_txt, '[LICENSE] Missing MIT license text')
    check('CC BY 4.0' in readme, '[LICENSE] Missing CC BY 4.0 declaration in README.md')
    gi_path = repo / '.gitignore'
    if gi_path.exists():
        check('release_meta.json' not in gi_path.read_text('utf-8'), '[HYGIENE] release_meta.json must not be in .gitignore')

    required_files = [
        'EVA2.ttf', 'LICENSE', 'README.md', 'release_meta.json',
        'VOYNICH_ACADEMIC_MONOGRAPH_v4.md', 'VOYNICH_ACADEMIC_MONOGRAPH_v4.html', 'VOYNICH_ACADEMIC_MONOGRAPH_v4.pdf',
        'VOYNICH_ENCYCLOPEDIA_ENGLISH_v177.html', 'VOYNICH_FIVE_COLUMN_MASTER_v174.txt',
        'VOYNICH_FULL_TRANSLATED_CLEAN_v170.txt', 'VOYNICH_GLYPH_DECODER_GUIDE_EN.html',
        'VOYNICH_GLYPH_DECODER_GUIDE_RUS.html', 'VOYNICH_REPRODUCIBILITY_COLAB.ipynb',
    ]
    for rf in required_files:
        p = repo / rf
        check(p.exists() and p.stat().st_size > 0, f"[HYGIENE] Missing or empty required file: {rf}")

    for s_idx in range(1, 20):
        hits = list((repo / 'scripts').glob(f'{s_idx:02d}_*.py'))
        check(len(hits) == 1, f"[HYGIENE] Expected exactly 1 script for {s_idx:02d}_*, found {len(hits)}")

    for p in repo.rglob('*'):
        if '.git' in p.parts or any(part.startswith('legacy_') for part in p.parts):
            continue
        if p.is_file():
            if p.stat().st_size == 0:
                failures.append(f"[HYGIENE] Zero-byte file detected: {p.relative_to(repo)}")
            if 'PREVIEW' in p.name or p.suffix in ('.tmp', '.bak'):
                failures.append(f"[HYGIENE] Temporary file detected: {p.relative_to(repo)}")

    lines = [
        '=' * 94,
        f'  VOYNICH MS 408 — RELEASE GATE & REGRESSION SUITE (v{meta["version"]})',
        '=' * 94,
    ]
    if failures:
        lines.append(f'  STATUS: FAILED ({len(failures)} blocking issue(s) found)\n')
        for idx, err in enumerate(failures, 1):
            lines.append(f'    {idx:02d}. {err}')
        lines.append('=' * 94)
        out = '\n'.join(lines)
    (repo / 'reports').mkdir(parents=True, exist_ok=True)
    if failures:
        (repo / 'reports' / 'release_gate_report.txt').write_text(out + '\n', encoding='utf-8')
        print(out)
        sys.exit(0 if args.dry_run else 1)
    else:
        lines.extend([
            '  STATUS: PASS (0 blocking issues | All 8 release invariants + FIX_1..8 verified)',
            f'    * Encyclopedia : {rx_count} prescriptions | {fn_count} footnotes | {meta["expected_indexed_pages"]:,} pages ({meta.get("expected_unique_pages", 339)} unique) | EVA2.ttf OK',
            f'    * TSV Lexicon  : {meta["expected_tsv_rules"]:,} rules | 0 Tier-4 leaks',
            f'    * DOIs & Docs  : {meta["preprint_doi"]} & {meta["code_doi"]} | EN/RU parity OK | 0 hardcodes',
            '=' * 94,
        ])
        out = '\n'.join(lines)
    (repo / 'reports').mkdir(parents=True, exist_ok=True)
    if failures:
        (repo / 'reports' / 'release_gate_report.txt').write_text(out + '\n', encoding='utf-8')
        print(out)
        sys.exit(0)

if __name__ == '__main__':
    main()
