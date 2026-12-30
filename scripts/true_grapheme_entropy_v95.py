#!/usr/bin/env python3
"""true_grapheme_entropy_v95.py —
Converts artificial EVA character sequences into true scribal stroke-graphemes
(collapsing multi-minims i/ii/iii, bench-ligatures ch/sh/cth/ckh/cph/cfh, and e/ee/eee),
computes true conditional character entropy (H1, H2) and word-length distribution,
and benchmarks against Medieval Latin Antidotarium Nicolai (full vs vowel-stripped).
Standard library only. Python 3.8+.
"""

import re, math
from collections import Counter
from pathlib import Path

BASE = Path(r'C:\Users\Andrey\Downloads\voynich')
ZL = BASE / 'ZL_ivtff_2b.txt'
OUT_REPORT = BASE / 'grapheme_entropy_v95.txt'

# Map multi-character EVA stroke clusters into single true scribal graphemes (1-char tokens)
EVA_TO_TRUE = [
    ('cth', 'Θ'), ('ckh', 'Φ'), ('cph', 'Ψ'), ('cfh', 'Ω'),
    ('ch',  'Ç'), ('sh',  'Ş'),
    ('iiin', 'Ñ'), ('iin', 'Ń'), ('in', 'N'),
    ('iiir', 'Ŕ'), ('iir', 'Ř'), ('ir', 'R'),
    ('iiil', 'Ĺ'), ('iil', 'Ľ'), ('il', 'L'),
    ('eeed', 'Đ'), ('eed', 'Ď'), ('ed', 'D'),
    ('eee',  'Ē'), ('ee',  'E'),
    ('qo',   'Q'),
]

def to_true_graphemes(word):
    w = word.lower()
    for src, dst in EVA_TO_TRUE:
        w = w.replace(src, dst)
    return w

def parse_zl_words():
    words = []
    with open(ZL, 'r', encoding='utf-8', errors='ignore') as f:
        for ln in f:
            if ln.strip().startswith('#'): continue
            m = re.match(r'^<([^>]+)>\s*(.*)$', ln)
            if not m: continue
            locus, rest = m.groups()
            if '.' not in locus: continue
            rest = re.sub(r'<!.*?>|<[^>]*>|@\d+;', ' ', rest)
            rest = re.sub(r'\[([^:\]]+):[^\]]+\]|\{([^}]*)\}', lambda x: x.group(1) or x.group(2) or '', rest)
            for w in re.split(r'[.,\s]+', rest):
                w = w.strip('?!')
                if w and w.isalpha():
                    words.append(w.lower())
    return words

def calc_entropy(words):
    unigrams = Counter()
    bigrams = Counter()
    for w in words:
        padded = '^' + w + '$'
        for i in range(len(padded)):
            unigrams[padded[i]] += 1
            if i < len(padded) - 1:
                bigrams[(padded[i], padded[i+1])] += 1

    tot_u = sum(unigrams.values())
    h1 = -sum((c / tot_u) * math.log2(c / tot_u) for c in unigrams.values())

    tot_b = sum(bigrams.values())
    h2_cond = 0.0
    for (a, b), c_ab in bigrams.items():
        p_ab = c_ab / tot_b
        p_b_given_a = c_ab / unigrams[a]
        h2_cond -= p_ab * math.log2(p_b_given_a)

    avg_len = sum(len(w) for w in words) / max(len(words), 1)
    return len(unigrams) - 2, avg_len, h1, h2_cond

def load_latin_words():
    files = sorted(BASE.glob('osl_antidotarium*.txt'))
    words = []
    for fp in files:
        txt = fp.read_text(encoding='utf-8', errors='ignore')
        for w in re.findall(r'[a-zA-Z]{2,}', txt):
            words.append(w.lower())
    return words

def main():
    print("=" * 84)
    print("  V95 — TRUE SCRIBAL GRAPHEME ALPHABET & CONDITIONAL ENTROPY BENCHMARK")
    print("=" * 84)

    eva_words = parse_zl_words()
    true_words = [to_true_graphemes(w) for w in eva_words]
    lat_words = load_latin_words()
    lat_novowels = [re.sub(r'[aeiouy]', '', w) for w in lat_words if len(re.sub(r'[aeiouy]', '', w)) >= 2]

    datasets = [
        ('1. Voynich Raw EVA (artificial ASCII)', eva_words),
        ('2. Voynich TRUE Graphemes (stroke-collapsed)', true_words),
        ('3. Medieval Latin Antidotarium (full)', lat_words),
        ('4. Medieval Latin (consonant skeleton / abjad)', lat_novowels),
    ]

    report = ["=== V95 TRUE GRAPHEME ENTROPY REPORT ==="]
    hdr = f"  {'CORPUS':46s} | {'ALPH':4s} | {'LEN':5s} | {'H1 (bits)':9s} | {'H2_cond':8s}"
    print(hdr); print("  " + "-" * 82); report.append(hdr)

    for name, wlist in datasets:
        alph, alen, h1, h2 = calc_entropy(wlist)
        row = f"  {name:46s} | {alph:4d} | {alen:5.2f} | {h1:9.3f} | {h2:8.3f}"
        print(row); report.append(row)

    # Show top-20 true graphemes in Voynich
    g_cnt = Counter(ch for w in true_words for ch in w)
    tot_g = sum(g_cnt.values())
    print("\n  TOP-20 TRUE SCRIBAL GRAPHEMES IN MS 408:")
    top20 = [f"{ch}({100*c/tot_g:.1f}%)" for ch, c in g_cnt.most_common(20)]
    print("    " + ", ".join(top20))
    report.append("TOP GRAPHEMES: " + ", ".join(top20))

    OUT_REPORT.write_text('\n'.join(report), encoding='utf-8')
    print(f"\nSaved report: {OUT_REPORT}")

if __name__ == '__main__':
    main()
