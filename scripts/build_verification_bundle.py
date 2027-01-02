#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
"""
build_verification_bundle.py

Assembles a single, self-contained, reviewer-ready verification bundle
(../VOYNICH_PROJECT_VERIFICATION_BUNDLE.txt) containing:
  1. Live directory & file manifest with sizes and line counts
  2. Master Handoff Passport, README.md, and Academic Monograph (.md)
  3. All verification scripts (scripts/*.py)
  4. All statistical & audit reports (reports/*.txt, excluding bulk corpus dumps)

Usage:
  python scripts/build_verification_bundle.py [optional/output/path.txt]

Standard library only. Python 3.8+.
"""

import hashlib
import sys
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

EXCLUDE_BULK = {
    '19_end_to_end_reconstructed_corpus.txt',
}

def main():
    repo = Path(__file__).resolve().parent.parent
    out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else (repo.parent / 'VOYNICH_PROJECT_VERIFICATION_BUNDLE.txt')

    candidates = []
    handoff = repo.parent / 'HANDOFF_MASTER_v43.md'
    if handoff.exists():
        candidates.append(('HANDOFF_MASTER_v43.md', handoff))

    for doc_name in ['README.md', 'VOYNICH_ACADEMIC_MONOGRAPH_v4.md']:
        p = repo / doc_name
        if p.exists():
            candidates.append((doc_name, p))

    for p in sorted((repo / 'scripts').glob('*.py')):
        if p.is_file():
            candidates.append((f'scripts/{p.name}', p))

    for p in sorted((repo / 'reports').iterdir()):
        if p.is_file() and p.name not in EXCLUDE_BULK and p.stat().st_size <= 250 * 1024:
            candidates.append((f'reports/{p.name}', p))

    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    manifest = [
        '=' * 94,
        '  VOYNICH MS 408 — UNIFIED PROJECT VERIFICATION BUNDLE',
        f'  Generated: {ts} | Included files: {len(candidates)}',
        '=' * 94,
        '  TABLE OF CONTENTS:',
    ]
    sections = []
    for idx, (rel_name, fp) in enumerate(candidates, 1):
        raw = fp.read_text('utf-8', errors='ignore')
        kb = fp.stat().st_size / 1024.0
        n_lines = len(raw.splitlines())
        sha = hashlib.sha256(raw.encode('utf-8')).hexdigest()[:12]
        manifest.append(f'  {idx:02d}. {rel_name:<52} | {kb:6.1f} KB | {n_lines:5d} lines | sha256:{sha}')
        sections.append(f'{"=" * 94}\n=== [{idx:02d}/{len(candidates):02d}] FILE: {rel_name} ({kb:.1f} KB, {n_lines} lines) ===\n{"=" * 94}\n{raw.rstrip()}\n')

    en_part, ru_part = (repo / "README.md").read_text("utf-8").split("# Структурно-дистрибутивный", 1)
    en_body = en_part.split("Русская версия описания ниже", 1)[1]
    ru_body = ru_part.split("## Author", 1)[0]
    cyr_in_en = sum(1 for ch in en_body if "\u0400" <= ch <= "\u04ff")
    long_en_in_ru = [m for m in __import__("re").findall(r"[a-zA-Z]{4,}(?:\s+[a-zA-Z]{4,}){7,}", ru_body) if "Zenodo" not in m and "Beinecke" not in m and "Table" not in m]
    manifest.append(f"  AUTO-AUDIT: Cyrillic chars in EN README = {cyr_in_en} | Long EN runs in RU README = {len(long_en_in_ru)}")
    manifest.append("=" * 94)
    bundle_text = '\n'.join(manifest) + '\n\n' + '\n'.join(sections)
    out_path.write_text(bundle_text, encoding='utf-8')
    hm = Path(__file__).resolve().parent.parent.parent / "HANDOFF_MASTER_v43.md"
    if hm.exists() and "HANDOFF_MASTER_v43.md" not in out_path.read_text("utf-8"):
        out_path.write_text(out_path.read_text("utf-8") + nl + "=" * 94 + nl + "FILE: ../HANDOFF_MASTER_v43.md" + nl + "=" * 94 + nl + hm.read_text("utf-8"), "utf-8")
    print(f'VERIFICATION BUNDLE BUILT: {out_path} ({out_path.stat().st_size / 1024.0:.1f} KB | {len(candidates)} files)')

if __name__ == '__main__':
    main()
