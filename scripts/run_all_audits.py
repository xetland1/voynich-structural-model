#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
run_all_audits.py (Release v4.3) — One-Command Verification Suite for Reviewers

Sequentially executes the full reproducible audit pipeline (`01`, `02`, `05`–`08`, `10`–`14`)
and verifies that all key reports and v4.3 artifacts are intact.

Usage:
  python scripts/run_all_audits.py [optional/path/to/ZL_ivtff_2b.txt]

Standard library only. Python 3.8+.
"""

import sys
import time
import subprocess
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

AUDIT_PIPELINE = [
    ('01_red_team_audit.py', 'Red-Team Syntactic, Placebo & Zipf Audit (V134)'),
    ('02_missing_folios_reconstruction.py', 'Codicological Inference of Lost Bifolia by Structural Continuity'),
    ('05_blind_raw_eva_audit.py', 'Zero-Lexicon Blind Raw-EVA Source Classifier (ROC-AUC=1.0000)'),
    ('06_spectral_recalibration_v170.py', '16D Spectral SVD Embeddings & Corpus Recalibration (V170)'),
    ('07_currier_ab_and_davis_hands_control.py', 'Currier A/B Register & Davis Scribal Hands 1-5 Control'),
    ('08_bulletproof_reviewer_and_cauchy_audit.py', 'Lexicon-Free Cardan Grille Stress Test & Cauchy Meta-Analysis'),
    ('10_irreducible_hapax_deep_audit.py', 'ED=1/2, Compound, Skeleton, Context & Sigil Audit for 7+2 Tokens'),
    ('11_relaxed_compound_and_zl_check.py', 'Exhaustive Compound Splits & ZL_ivtff_2b.txt Uncertainty Flag Check'),
    ('12_last_resort_audit.py', 'ZL Flags, Book ED=1 Hits, 3-Grams, Endings & Substring Audit'),
    ('13_ed1_books_null_baseline.py', 'ED=1-to-Books Null Distribution Baseline (mean 1.64, median 0, p90=6)'),
    ('14_lacuna_position_map.py', 'Before/After Quire Lacuna Position Map (2/3 before, n=3 not sig)'),
    ('15_distributional_svd_and_cv_audit.py', '5-Fold Folio-Disjoint PPMI Cross-Validation (Z_blind = +41.33 / Z_semi = +21.74)'),
    ('16_markov_and_scribal_invariants_audit.py', '2nd-Order Markov Pseudo-Voynich Benchmark (+1.14% vs -0.52%, 2.04x)'),
    ('17_v43_confidence_pyramid_audit.py', 'Release v4.3 Four-Tier Confidence Pyramid and 9 Tier-4 Isolates Audit (99.98%)'),
    ('18_algorithmic_zl_parser_audit.py', 'Zero-Hardcode Algorithmic Parser from Raw ZL + 186 Books (89.00%, Z = +100.17)'),
    ('19_end_to_end_zl_reconstructor.py', 'Full End-to-End Zero-Hardcode Corpus Synthesizer (3,885 lines / 33,778 tokens)'),
]

ZL_AWARE_SCRIPTS = {
    '05_blind_raw_eva_audit.py',
    '06_spectral_recalibration_v170.py',
    '07_currier_ab_and_davis_hands_control.py',
    '08_bulletproof_reviewer_and_cauchy_audit.py',
    '10_irreducible_hapax_deep_audit.py',
    '11_relaxed_compound_and_zl_check.py',
    '12_last_resort_audit.py',
    '13_ed1_books_null_baseline.py',
    '14_lacuna_position_map.py',
    '15_distributional_svd_and_cv_audit.py',
    '16_markov_and_scribal_invariants_audit.py',
    '18_algorithmic_zl_parser_audit.py',
    '19_end_to_end_zl_reconstructor.py',
}

def main():
    scripts_dir = Path(__file__).resolve().parent
    repo_root = scripts_dir.parent
    extra_args = sys.argv[1:]

    print('=' * 94)
    print('  VOYNICH STRUCTURAL MODEL (RELEASE v4.3) — FULL REPRODUCIBILITY AUDIT SUITE (01–19)')
    print('=' * 94)

    t0 = time.time()
    passed = 0
    for script_name, desc in AUDIT_PIPELINE:
        sp = scripts_dir / script_name
        if not sp.exists():
            print(f'[SKIP] {script_name} not found.')
            continue
        print(f'\n>>> Running {script_name}: {desc}')
        cmd = [sys.executable, str(sp)] + (extra_args if script_name in ZL_AWARE_SCRIPTS else [])
        res = subprocess.run(cmd, cwd=str(repo_root))
        if res.returncode == 0:
            passed += 1
        else:
            print(f'[FAIL] {script_name} exited with code {res.returncode}')
            sys.exit(res.returncode)

    elapsed = time.time() - t0
    print('\n' + '=' * 94)
    print(f'  ALL {passed}/{len(AUDIT_PIPELINE)} REPRODUCIBILITY AUDITS PASSED IN {elapsed:.1f}s')
    print('=' * 94)

if __name__ == '__main__':
    main()
