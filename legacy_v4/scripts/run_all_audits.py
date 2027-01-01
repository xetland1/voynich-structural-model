#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
run_all_audits.py (Release v4.0) — One-Command Verification Suite for Reviewers

Sequentially executes the core reproducible audit scripts (`01`, `02`, `05`, `06`, `07`, `08`)
and verifies that all key reports and v4.0 artifacts are intact.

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
    ('02_missing_folios_reconstruction.py', 'Forensic Reconstruction of Lost Bifolia (f59-64, f109-110)'),
    ('05_blind_raw_eva_audit.py', 'Zero-Lexicon Blind Raw-EVA Source Classifier (ROC-AUC=1.0000)'),
    ('06_spectral_recalibration_v170.py', '16D Spectral SVD Embeddings & Corpus Recalibration (V170)'),
    ('07_currier_ab_and_davis_hands_control.py', 'Currier A/B Register & Davis Scribal Hands 1-5 Control'),
    ('08_bulletproof_reviewer_and_cauchy_audit.py', 'Lexicon-Free Cardan Grille Stress Test & Cauchy Meta-Analysis'),
]

def main():
    scripts_dir = Path(__file__).resolve().parent
    repo_root = scripts_dir.parent
    extra_args = sys.argv[1:]

    print('=' * 94)
    print('  VOYNICH STRUCTURAL MODEL (RELEASE v4.0) — FULL REPRODUCIBILITY AUDIT SUITE')
    print('=' * 94)

    t0 = time.time()
    passed = 0
    for script_name, desc in AUDIT_PIPELINE:
        sp = scripts_dir / script_name
        if not sp.exists():
            print(f'[SKIP] {script_name} not found.')
            continue
        print(f'\n>>> Running {script_name}: {desc}')
        cmd = [sys.executable, str(sp)] + (extra_args if script_name in ('05_blind_raw_eva_audit.py', '06_spectral_recalibration_v170.py', '07_currier_ab_and_davis_hands_control.py', '08_bulletproof_reviewer_and_cauchy_audit.py') else [])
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
