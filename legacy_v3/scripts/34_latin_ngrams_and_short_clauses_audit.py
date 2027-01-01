#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
34_latin_ngrams_and_short_clauses_audit.py

Двухэтапная валидация реконструированного латинского текста (V173) и микро-клаузул:
  1. Phrase-Level Incunabula Benchmark (186 Books):
     проверяет частоту реальных латинских биграмм и триграмм из V173
     (напр. 'misce herbam', 'coque in vase', 'partem herbae', 'in aqua')
     в 186 книгах XV–XVI вв. против перемешанных пар тех же слов (Null Baseline);
  2. Short Clauses & Paragraph-Ending Micro-Lines Audit (1–3 words):
     каталогизирует все сверхкороткие концовки абзацев и подписи в MS 408
     и сопоставляет их со структурой f16v.13 ([oaorar]) и f1r.6 (Odoris).

Usage:
  python scripts/34_latin_ngrams_and_short_clauses_audit.py

Standard library only. Python 3.8+.
"""

import re
import sys
import math
import random
from pathlib import Path
from collections import Counter

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

CORE_LATIN_WORDS = {
    'recipe', 'misce', 'coque', 'bulliat', 'tere', 'praepara', 'adde', 'da', 'fiat',
    'herbam', 'herbae', 'radicem', 'folium', 'florem', 'flores', 'aquam', 'aqua',
    'decoctionem', 'pulverem', 'partem', 'species', 'substantiam', 'vas', 'vase',
    'ollam', 'olla', 'in', 'et', 'cum', 'purus', 'siccus', 'calidus', 'subtiliter',
    'bene', 'est', 'item', 'odoris', 'utilis', 'succum', 'dilutam', 'pondere'
}

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    lat_path = repo_root / 'VOYNICH_ORIGINAL_LATIN_TREATISE_v173.txt'
    book_root = Path(r'C:\Users\Andrey\Downloads\voynich\book')

    if not lat_path.exists():
        print('Error: VOYNICH_ORIGINAL_LATIN_TREATISE_v173.txt not found.')
        sys.exit(1)

    lines = lat_path.read_text(encoding='utf-8').splitlines()

    # 1. Извлекаем латинские биграммы и короткие клаузулы (1–3 слова) из V173
    bigram_counts = Counter()
    all_lat_tokens = []
    short_clauses = []
    short_vocab = Counter()

    for line in lines:
        if '|' not in line:
            continue
        loc, txt = [x.strip() for x in line.split('|', 1)]
        clean = re.sub(r'[^a-zA-Z\[\]\s]', ' ', txt.lower())
        toks = [w for w in clean.split() if w]
        if 1 <= len(toks) <= 3:
            short_clauses.append((loc, txt))
            for w in toks:
                short_vocab[w] += 1

        lat_only = [w for w in toks if w in CORE_LATIN_WORDS]
        all_lat_tokens.extend(lat_only)
        for i in range(len(lat_only) - 1):
            if lat_only[i] != lat_only[i + 1]:
                bigram_counts[(lat_only[i], lat_only[i + 1])] += 1

    top_bigrams = [bg for bg, cnt in bigram_counts.most_common(25) if cnt >= 5]

    # Строим Null-биграммы из случайных пар тех же латинских слов
    null_bigrams = []
    while len(null_bigrams) < len(top_bigrams):
        w1 = random.choice(all_lat_tokens)
        w2 = random.choice(all_lat_tokens)
        if w1 != w2 and (w1, w2) not in bigram_counts:
            null_bigrams.append((w1, w2))

    # Проверяем реальные биграммы V173 и Null-пары по всем 186 книгам
    real_bg_hits = Counter()
    null_bg_hits = Counter()
    books_scanned = 0

    if book_root.exists():
        for fp in book_root.rglob('*.txt'):
            raw = fp.read_text(encoding='utf-8', errors='ignore').lower()
            if len(raw) < 5000:
                continue
            books_scanned += 1
            norm_txt = ' ' + re.sub(r'[^a-z]+', ' ', raw) + ' '
            for bg in top_bigrams:
                phrase = f' {bg[0]} {bg[1]} '
                if phrase in norm_txt:
                    real_bg_hits[bg] += 1
            for nbg in null_bigrams:
                phrase = f' {nbg[0]} {nbg[1]} '
                if phrase in norm_txt:
                    null_bg_hits[nbg] += 1

    mean_real = sum(real_bg_hits[bg] for bg in top_bigrams) / max(len(top_bigrams), 1)
    mean_null = sum(null_bg_hits[nbg] for nbg in null_bigrams) / max(len(null_bigrams), 1)
    lift = mean_real / max(mean_null, 0.01)

    sd_null = math.sqrt(sum((null_bg_hits[nbg] - mean_null) ** 2 for nbg in null_bigrams) / max(len(null_bigrams), 1))
    z_phrase = (mean_real - mean_null) / max(sd_null / math.sqrt(len(top_bigrams)), 0.1)

    out = [
        '=' * 94,
        f'  34 — LATIN PHRASE BENCHMARK ({books_scanned} BOOKS) & SHORT-CLAUSE AUDIT (V173)',
        '=' * 94,
        '  1. PHRASE-LEVEL COLLOCATION BENCHMARK IN 15th–16th C. INCUNABULA:',
        f'     * Reconstructed V173 Latin Bigrams (N={len(top_bigrams)}) : Mean attestation = {mean_real:.2f} books / phrase',
        f'     * Shuffled Same-Lexicon Null Pairs (N={len(null_bigrams)}) : Mean attestation = {mean_null:.2f} books / phrase',
        f'     * Phrase Syntax Lift = {lift:.2f}x | Z-score vs Random Word Order = {z_phrase:+.2f}\n',
        '     Top-12 Reconstructed Latin Phrases Verified in Historical Incunabula:'
    ]
    for bg in sorted(top_bigrams, key=lambda x: -real_bg_hits[x])[:12]:
        out.append(f'       - "{bg[0]} {bg[1]}"{" "*(24-len(bg[0])-len(bg[1]))} : V173 freq={bigram_counts[bg]:3d}x | Attested in {real_bg_hits[bg]:3d} / {books_scanned} historical books')

    out.extend([
        f'\n  2. ULTRA-SHORT PARAGRAPH ENDINGS & MARGINAL CLAUSES (1–3 WORDS, N={len(short_clauses)} lines):',
        '     * Most Frequent Words in 1–3 Word Clauses : ' + ', '.join(f'{w}({c})' for w, c in short_vocab.most_common(12)),
        '     * Sample 1–3 Word Clauses (including f16v.13 [oaorar] & f1r.6 Odoris):'
    ])
    sample_shorts = [x for x in short_clauses if any(k in x[0] for k in ('f1r.6', 'f16v.13', 'f1r.10', 'f6v.17', 'f67v2.13', 'f85r2.6'))][:10]
    for loc, txt in sample_shorts:
        out.append(f'       - {loc:14s} | {txt}')
    out.append('=' * 94)

    rep_path = repo_root / 'reports' / '34_latin_ngrams_and_short_clauses_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()

