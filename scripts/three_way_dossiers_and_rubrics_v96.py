#!/usr/bin/env python3
"""three_way_dossiers_and_rubrics_v96.py —
1) Builds 3-way botanical dossiers linking specific Pharma plant/root labels (@Lf, f88r-f102v)
   simultaneously to Herbal folios (f1r-f66v) and Starred Recipes (f103r-f116v).
2) Runs a 200-shuffle permutation null-test (|Z| >= 2.5) on paragraph-initial lines (@P0)
   to uncover hidden recipe rubricators / section headers.
Standard library only. Python 3.8+.
"""

import re, math, random
from collections import Counter, defaultdict
from pathlib import Path

BASE = Path(r'C:\Users\Andrey\Downloads\voynich')
ZL = BASE / 'ZL_ivtff_2b.txt'
V92_TRANS = BASE / 'VOYNICH_FULL_TRANSLATED_FINAL_v92.txt'
OUT_REPORT = BASE / 'three_way_dossiers_v96.txt'

def section(fn):
    if fn <= 66: return 'herbal'
    if fn <= 73: return 'cosmo'
    if fn <= 84: return 'baln'
    if fn <= 86: return 'rosettes'
    if fn <= 102: return 'pharma'
    return 'recipes'

def parse_zl():
    lines = []
    with open(ZL, 'r', encoding='utf-8', errors='ignore') as f:
        for ln in f:
            if ln.strip().startswith('#'): continue
            m = re.match(r'^<([^>]+)>\s*(.*)$', ln)
            if not m: continue
            locus, rest = m.groups()
            if '.' not in locus: continue
            fm = re.match(r'^f(\d+)([rv]\d?)?', locus)
            if not fm: continue
            fn = int(fm.group(1))
            folio = fm.group(0)
            is_label = ('@L' in locus or '&L' in locus or '@R' in locus)
            is_para_start = ('@P' in locus or '*P' in locus)
            rest = re.sub(r'<!.*?>|<[^>]*>|@\d+;', ' ', rest)
            rest = re.sub(r'\[([^:\]]+):[^\]]+\]|\{([^}]*)\}', lambda x: x.group(1) or x.group(2) or '', rest)
            rest = rest.replace('?', '').replace('!', '')
            toks = [w.strip() for w in re.split(r'[.,\s]+', rest) if w.strip() and len(w.strip()) >= 2]
            if toks:
                lines.append({
                    'fn': fn, 'folio': folio, 'locus': locus, 'toks': toks,
                    'sec': section(fn), 'is_label': is_label, 'is_p0': is_para_start,
                    'is_plant_lbl': ('@Lf' in locus or '&Lf' in locus)
                })
    return lines

def main():
    print("=" * 84)
    print("  V96 — 3-WAY PLANT DOSSIERS (HERBAL <-> PHARMA <-> RECIPES) & @P0 RUBRICATORS")
    print("=" * 84)

    lines = parse_zl()
    v92_map = {}
    generic_t1 = set()

    if V92_TRANS.exists():
        raw_by_loc = {l['locus']: l['toks'] for l in lines}
        for ln in V92_TRANS.read_text(encoding='utf-8', errors='ignore').splitlines():
            m = re.match(r'^(\S+)\s+\[([^\]]+)\]:\s+(.*)$', ln.strip())
            if m:
                loc, _, body = m.groups()
                v92_map[loc] = body
                gt = body.split()
                rt = raw_by_loc.get(loc, [])
                if len(gt) == len(rt):
                    for r_w, g_w in zip(rt, gt):
                        if g_w.startswith('【') and '+' not in g_w:
                            generic_t1.add(r_w)

    # --- PART 1: 3-WAY TRIANGULATION (HERBAL <-> PHARMA @Lf <-> RECIPES) ---
    pharma_terms = defaultdict(list)
    herbal_index = defaultdict(list)
    recipe_index = defaultdict(list)

    for l in lines:
        if l['sec'] == 'pharma' and l['is_plant_lbl']:
            for t in l['toks']:
                if t not in generic_t1 and len(t) >= 4:
                    pharma_terms[t].append(l['locus'])
        elif l['sec'] == 'herbal':
            for t in set(l['toks']):
                if len(t) >= 4:
                    herbal_index[t].append(l['folio'])
        elif l['sec'] == 'recipes' and not l['is_label']:
            for t in set(l['toks']):
                if len(t) >= 4:
                    recipe_index[t].append(l['locus'])

    triangulated = []
    for t, plocs in pharma_terms.items():
        h_fols = sorted(set(herbal_index.get(t, [])))
        r_locs = recipe_index.get(t, [])
        if h_fols and r_locs:
            triangulated.append((len(h_fols) + len(r_locs), t, plocs, h_fols, r_locs))

    triangulated.sort(key=lambda x: (-x[0], x[1]))
    report = ["=== V96 3-WAY BOTANICAL DOSSIERS & @P0 RUBRICATORS ==="]
    print(f"\n  1. COMPLETE 3-WAY PLANT DOSSIERS (HERBAL + PHARMA @Lf + RECIPES): {len(triangulated)} found\n")

    for idx, (_, t, plocs, h_fols, r_locs) in enumerate(triangulated[:15], 1):
        hdr = (f"  #{idx:02d} PLANT TERM '{t}'\n"
               f"      * Herbal drawing(s) : {', '.join(h_fols[:6])}\n"
               f"      * Pharma root/jar   : {', '.join(plocs[:4])}\n"
               f"      * Starred Recipes   : {len(r_locs)}x (e.g. {', '.join(r_locs[:4])})")
        print(hdr)
        report.append(hdr)
        sample_r = r_locs[0]
        if sample_r in v92_map:
            r_line = f"      * Recipe sample     : [{sample_r}] {v92_map[sample_r]}"
            print(r_line)
            report.append(r_line)

    # --- PART 2: @P0 PARAGRAPH RUBRICATORS NULL-TEST (200 SHUFFLES, |Z| >= 2.5) ---
    print("\n" + "=" * 84)
    print("  2. @P0 PARAGRAPH-INITIAL RUBRICATORS (200 SHUFFLES, |Z| >= 2.5)")
    print("=" * 84)

    prose = [l for l in lines if not l['is_label']]
    p0_lines = [l for l in prose if l['is_p0']]
    p0_ratio = len(p0_lines) / max(len(prose), 1)

    obs_p0 = Counter()
    tot_word = Counter()
    p0_first_word = Counter()

    for l in prose:
        for i, t in enumerate(l['toks']):
            tot_word[t] += 1
            if l['is_p0']:
                obs_p0[t] += 1
                if i == 0:
                    p0_first_word[t] += 1

    cands = [w for w, c in tot_word.items() if c >= 12 and obs_p0[w] >= 4]
    random.seed(42)
    null_p0 = defaultdict(list)
    indices = list(range(len(prose)))
    n_p0 = len(p0_lines)

    for _ in range(200):
        chosen = set(random.sample(indices, n_p0))
        c_sh = Counter()
        for idx_l in chosen:
            for t in prose[idx_l]['toks']:
                if t in cands:
                    c_sh[t] += 1
        for w in cands:
            null_p0[w].append(c_sh[w])

    rubrics = []
    for w in cands:
        obs = obs_p0[w]
        arr = null_p0[w]
        m = sum(arr) / len(arr)
        sd = math.sqrt(sum((x - m)**2 for x in arr) / len(arr))
        z = (obs - m) / sd if sd > 0 else 0.0
        if z >= 2.5:
            rubrics.append((z, obs, tot_word[w], p0_first_word[w], w))

    rubrics.sort(key=lambda x: (-x[0], -x[1]))
    print(f"  Total prose lines: {len(prose)} | Paragraph starts (@P0): {n_p0} ({100*p0_ratio:.1f}%)\n")
    for z, obs, tot, fw, w in rubrics[:18]:
        gls = ''
        for loc, body in v92_map.items():
            # quick lookup if available
            pass
        line = f"    [RUBRIC Z={z:+5.2f}] {w:12s} | in @P0: {obs:2d}/{tot:3d} ({100*obs/tot:4.1f}%) | 1st word of @P0: {fw:2d}x"
        print(line)
        report.append(line)

    OUT_REPORT.write_text('\n'.join(report), encoding='utf-8')
    print(f"\nSaved full V96 report: {OUT_REPORT}")

if __name__ == '__main__':
    main()
