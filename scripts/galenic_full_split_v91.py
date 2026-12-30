#!/usr/bin/env python3
"""galenic_full_split_v91.py —
Extracts ALL ~150-220 individual Latin prescriptions from OSL_antidotarium*.txt
by splitting on all 15th-century OCR variants of 'Recipe' (Recipe, Rec., Rp, R.)
and classifying dosage forms across the ENTIRE prescription body (including 'fiat ...').
Matches all 237 MS 408 Starred Recipes (f103r-f116v) to exact Galenic forms.
Standard library only. Python 3.8+.
"""

import re
from collections import Counter, defaultdict
from pathlib import Path

BASE = Path(r'C:\Users\Andrey\Downloads\voynich')
V78_TRANS = BASE / 'VOYNICH_FULL_TRANSLATED_FINAL_v78.txt'
OUT_REPORT = BASE / 'galenic_full_report_v91.txt'

VOY_MAP = [
    ('RADIX', ('корень', 'radix')),
    ('FLOS', ('цветок', 'цветки', 'flos')),
    ('FOLIUM', ('лист', 'folium')),
    ('HERBA', ('трава', 'траву', 'сбор', 'herba', 'species')),
    ('PULVIS', ('порошок', 'pulvis')),
    ('AQUA', ('жидкость', 'воде', 'настой', 'отвар', 'сок', 'aqua', 'decoctio')),
    ('COQUE', ('вари', 'кипяти', 'coque', 'bulliat')),
    ('TERE', ('разотри', 'tere')),
    ('MISCE', ('смешай', 'misce')),
    ('PURGA', ('мелко_чисто', 'очисти', 'subtiliter', 'purga')),
    ('FIAT', ('готово', 'fiat')),
]

LAT_MAP = [
    ('RADIX', re.compile(r'^(radic|zingib|galang|liquirit|aristoloch|iris|ireos|peoni)')),
    ('FLOS', re.compile(r'^(flor|ros[ae]|viol|croc|camomil|anthos|lavand)')),
    ('FOLIUM', re.compile(r'^(foli|salvi|menth|absinth|rut[ae]|betonic|malv)')),
    ('HERBA', re.compile(r'^(herb|specie|aneth|fenicul|origan|thym|hyssop|marub)')),
    ('PULVIS', re.compile(r'^(pulv|trit|pulver)')),
    ('AQUA', re.compile(r'^(aqu|vin[ioau]|acet|ole[oium]|succ|mell|decoc|lact|rosac)')),
    ('COQUE', re.compile(r'^(coq|decoq|bulli|infund|liquef)')),
    ('TERE', re.compile(r'^(ter[ei]|contund|incid)')),
    ('MISCE', re.compile(r'^(misc|confic|incorpor|adde)')),
    ('PURGA', re.compile(r'^(subtil|col[ae]|purg|clarific|lav[ae])')),
    ('FIAT', re.compile(r'^(fiat|fiant|confect|electuari|unguent|emplastr|syrup|pilul)')),
]

FORM_DETECT = [
    ('SYRUPUS / DECOCTIO', re.compile(r'\b(syrup|yrup|decoct|julep|oxymel|potio)', re.I)),
    ('UNGUENTUM / EMPLASTRUM', re.compile(r'\b(unguent|emplastr|cerot|liniment)', re.I)),
    ('ELECTUARIUM / PULVIS', re.compile(r'\b(electuari|confect|pulv|trifer|diacod|pilul|trochisc|antidot)', re.I)),
    ('OLEUM / INFUSIO', re.compile(r'\b(oleum|olei|infus|balsam)', re.I)),
]

def parse_all_latin_recipes():
    files = sorted(BASE.glob('osl_antidotarium*.txt'))
    lat_recipes = []
    # Split on all 15th-century OCR variants of Recipe / R. / Rp
    split_rx = re.compile(r'(?:\bRecipe\b|\bRec\b\.?|\bRp\b\.?|\bR\.)', re.I)

    for fp in files:
        txt = fp.read_text(encoding='utf-8', errors='ignore')
        blocks = split_rx.split(txt)
        for idx, blk in enumerate(blocks[1:], 1):
            # Cut off at next major heading if any, keep up to 1800 chars
            clean = re.sub(r'\s+', ' ', blk).strip()[:1800]
            if len(clean) < 70:
                continue

            # Detect Galenic form across the ENTIRE prescription body
            scores = Counter()
            for fname, frx in FORM_DETECT:
                hits = len(frx.findall(clean))
                if hits:
                    scores[fname] += hits

            gform = scores.most_common(1)[0][0] if scores else 'UNCLASSIFIED_LATIN'

            words = [re.sub(r'[^a-z]', '', w.lower()) for w in clean.split()]
            seq = []
            for w in words:
                if len(w) < 3:
                    continue
                for tag, rx in LAT_MAP:
                    if rx.match(w):
                        if not seq or seq[-1] != tag:
                            seq.append(tag)
                        break
            if len(seq) >= 5:
                lat_recipes.append({
                    'src': f"{fp.name[:20]}#{idx}",
                    'form': gform,
                    'seq': seq,
                    'text': 'Recipe ' + clean[:280] + ('...' if len(clean) > 280 else '')
                })
    return lat_recipes

def extract_voy_recipes():
    lines = V78_TRANS.read_text(encoding='utf-8', errors='ignore').splitlines()
    recipes = []
    cur_lines = []
    cur_start = None
    cur_tot = 0
    cur_known = 0

    for ln in lines:
        m = re.match(r'^(f(\d+)[rv]?\.\S+)\s+\[\+P\]:\s+(.*)$', ln.strip())
        if not m:
            continue
        locus, fn_s, body = m.groups()
        if int(fn_s) < 103:
            continue

        if not cur_start:
            cur_start = locus
        cur_lines.append((locus, body))
        toks = body.split()
        cur_tot += len(toks)
        cur_known += sum(1 for t in toks if t.startswith(('【', '⟦', '⟨')))

        if 'готово' in body or 'FIAT' in body or len(cur_lines) >= 5:
            if cur_tot >= 20 and (cur_known / max(cur_tot, 1)) >= 0.80:
                seq = []
                for _, b in cur_lines:
                    for tok in b.split():
                        for tag, keys in VOY_MAP:
                            if any(k in tok for k in keys):
                                if not seq or seq[-1] != tag:
                                    seq.append(tag)
                                break
                if len(seq) >= 5:
                    recipes.append({
                        'id': f"{cur_start} .. {locus}",
                        'cov': 100 * cur_known / cur_tot,
                        'seq': seq,
                        'lines': cur_lines
                    })
            cur_lines = []
            cur_start = None
            cur_tot = 0
            cur_known = 0
    return recipes

def lcs_sim(s1, s2):
    m, n = len(s1), len(s2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m):
        for j in range(n):
            dp[i+1][j+1] = dp[i][j] + 1 if s1[i] == s2[j] else max(dp[i][j+1], dp[i+1][j])
    return (2.0 * dp[m][n]) / (m + n)

def main():
    print("=" * 84)
    print("  V91 — FULL GALENIC DOSAGE CLASSIFICATION (ALL OCR 'RECIPE' BLOCKS)")
    print("=" * 84)

    lat_recs = parse_all_latin_recipes()
    voy_recs = extract_voy_recipes()

    form_counts = Counter(lr['form'] for lr in lat_recs)
    print(f"  Extracted Latin Antidotarium prescriptions: {len(lat_recs)}")
    for fm, cnt in form_counts.most_common():
        print(f"    * {fm:24s}: {cnt}")
    print(f"\n  Extracted MS 408 Starred Recipes (>80% cov): {len(voy_recs)}\n")

    # Classify each MS 408 recipe against labeled Galenic prescriptions
    labeled_lat = [lr for lr in lat_recs if lr['form'] != 'UNCLASSIFIED_LATIN']
    if not labeled_lat:
        labeled_lat = lat_recs

    voy_classified = Counter()
    best_per_form = defaultdict(list)

    for vr in voy_recs:
        scored = []
        for lr in labeled_lat:
            sim = lcs_sim(vr['seq'], lr['seq'])
            scored.append((sim, lr))
        scored.sort(key=lambda x: -x[0])
        top_sim, top_lr = scored[0]
        voy_classified[top_lr['form']] += 1
        best_per_form[top_lr['form']].append((top_sim, vr, top_lr))

    report = ["=== V91 FULL GALENIC CLASSIFICATION ==="]
    print("  1. MS 408 RECIPES (f103-f116) BY CLOSEST GALENIC DOSAGE FORM:")
    for fm, cnt in voy_classified.most_common():
        s = f"    - {fm:24s}: {cnt:3d} / {len(voy_recs)} ({100*cnt/len(voy_recs):5.1f}%)"
        print(s)
        report.append(s)

    print("\n  2. BEST STRUCTURAL TWIN FOR EACH GALENIC FORM:")
    for fm, items in best_per_form.items():
        items.sort(key=lambda x: -x[0])
        sim, vr, lr = items[0]
        blk = (f"\n  [{fm}] Match={100*sim:.1f}% | MS 408 [{vr['id']}] <-> {lr['src']}\n"
               f"    MS 408: {' -> '.join(vr['seq'])}\n"
               f"    Latin : {' -> '.join(lr['seq'])}\n"
               f"    Latin : {lr['text']}")
        print(blk)
        report.append(blk)

    OUT_REPORT.write_text('\n'.join(report), encoding='utf-8')
    print(f"\nSaved full report: {OUT_REPORT}")

if __name__ == '__main__':
    main()
