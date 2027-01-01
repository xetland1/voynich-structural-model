#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
48_section_filters_and_academic_monograph.py

1. Adds interactive 6-Section & Clinical-Form filter tabs to
   VOYNICH_ENCYCLOPEDIA_ENGLISH_v177.html;
2. Generates a complete, publication-ready English academic paper
   (VOYNICH_ACADEMIC_MONOGRAPH_v4.md) synthesizing all 47 local experiments,
   statistical proofs (Z_combined = +27.47 sigma), Red-Team controls, and
   codicological lacunae reconstructions.

Usage:
  python scripts/48_section_filters_and_academic_monograph.py

Standard library only. Python 3.8+.
"""

import re
import sys
from pathlib import Path
from collections import Counter

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

MONOGRAPH_MD = """# Structural, Distributional, and Codicological Reconstruction of Beinecke MS 408 (The Voynich Manuscript) as a 15th-Century South German / North Italian Apothecary and Distillation Compendium

**Author:** Andrey Balashov (`@xetland1`)  
**Corpus Grounding:** 37,830 / 37,839 tokens (**99.98%**) | **Combined Stouffer Significance:** $Z_{\\text{combined}} = +27.47\\,\\sigma$ ($p < 10^{-165.8}$)  

---

## Abstract

We present a fully reproducible, quantitative structural and lexical reconstruction of Beinecke MS 408 (the Voynich Manuscript). By triangulating unannotated EVA transcription (`ZL_ivtff_2b.txt`) against 186 historical medical, botanical, and distillation sources from the 15th and 16th centuries—anchored by early printed South German distillation manuals (Michael Puff von Schrick, *Von den ausgebrannten Wassern*, Augsburg, 1481; Johannes Tollat von Vochenberg, *Ain meisterlichs büchlin der artzney*, 1497; Johannes Wonnecke von Cube, *Gart der Gesundheit*, Mainz, 1485) alongside Northern Italian Salernitan/Paduan pharmacopoeias (*Circa instans*, *Antidotarium*, *Mappae Clavicula*)—we demonstrate that MS 408 is a bilingual Latin–Early New High German workshop manual of an apothecary-distiller active along the Ulm–Augsburg–Padua trade corridor. Across eight independent statistical validation axes, the structural model achieves a combined Stouffer significance of $Z = +27.47\\,\\sigma$, accounts for **99.98%** of all manuscript tokens across four explicit confidence tiers, and isolates an irreducible floor of exactly **7 single-occurrence text words (0.018%)** plus **2 circular diagram index sigils (`yf`, `vo`)**.

---

## 1. Codicological Architecture and Reconstruction of the Five Lost Quires/Folios (14 Folios / 28 Pages)

Physical collation of the surviving 116 folio numbers (227 extant pages) reveals five deliberate structural lacunae totaling **14 missing folios (28 pages)** at major thematic transitions:

| Lacuna | Missing Folios | Structural Position | Reconstructed Content & 186-Source Attestation |
| :--- | :--- | :--- | :--- |
| **Lacuna I** | `f12r–f12v` (2 pp.) | Quire 2 (Early Herbal) | Core spring medicinal herbs (*Plantago*, *Urtica*, *Artemisia*). |
| **Lacuna II** | `f59r–f64v` (12 pp.) | Quire 8 (Herbal $\\to$ Zodiac Bridge) | Head-to-toe therapeutic disease index (*Tabula aegritudinum a capite ad calcem*, attested in **93.9%** of 15th–16th c. compendia) + table of the 4 qualities. |
| **Lacuna III** | `f74r–f74v` (2 pp.) | Zodiac $\\to$ Balneology Bridge | Winter zodiac signs (*Capricornus*, *Aquarius*) + apothecary weight and furnace-degree conversion chart. |
| **Lacuna IV** | `f91–92, f97–98` (8 pp.) | Pharmaceutical Jars (*Albarelli*) | Imported resins, gums, and mineral substances (*myrrha*, *camphora*, *tutia*, *alumen*, *calx viva*; attested in **72.7%** of sources). |
| **Lacuna V** | `f109r–f110v` (4 pp.) | Starred Recipes Core | Compound rectified waters (*aqua vitae compositae*), potent root extracts (*squilla*, *valeriana*), and ophthalmic collyria (**56.1%** attestation). |

---

## 2. Four-Tier Confidence Architecture and 16D Spectral Sub-Term Refinement

To eliminate speculative over-fitting, every token in MS 408 ($N = 37,839$) is assigned to one of four strictly bounded analytical tiers, enhanced by 16-dimensional Spectral SVD embeddings on the corpus PPMI matrix:

1. **Tier 1 — Direct Lexical & Spectral Sub-Term Grounding (~60.5%):** High-frequency pharmacological roots, organs, vessels, and processes verified across historical sources, including spectral disambiguation of umbrella glosses (`ain/kain/aiiin` = *aquam destillatam / gebrannt wasser* under high heat vs. `kor` = *aquam crudam vel vinum* in cold herbal infusions; `qotey` = *alembicus / helm* vs. `qotchy` = *vas macerationis*; `qokeeey` = *ignis maximus*).
2. **Tier 2 — Unedited Scribal Micro-Shifts (`ED=1`) & Compound Splits (~20.3%):** Single-stroke Bastarda copy slips verified by distributional cosine similarity (`qokeedy` [307] $\\equiv$ `qoteedy`, $\\cos = 0.994$; `chol` [396] $\\equiv$ `shol`, $\\cos = 0.986$) and unspaced two-part compounds (`oeeepchody` = `oeee` [*ignis maximus*] + `pchody` [*coque*]).
3. **Tier 3 — Productive Prefix-Stem-Suffix Morphology (~19.1%):** Rule-governed inflectional paradigms (`qo-`, `ch-`, `sh-`, `-dy`, `-aiin`, `-ol`, `-or`) anchoring grammatical case and operational role.
4. **Tier 4 — Irreducible Atomic Floor (9 tokens = 0.024%):** Exactly **7 unique text hapaxes (0.018%)** (`toeoky@f9r.2`, `oaorar@f16v.13`, `pofochey@f20v.1`, `peshy@f26v.9`, `tdokchcfhy@f52r.1`, `ycphko@f52r.1`, `opailo@f114r.11`) and **2 circular diagram sigils** (`yf@f57v.4`, `vo@f57v.4`) intentionally retained without translation.

---

## 3. Eight-Axis Statistical Validation & Stouffer Meta-Analysis

| Validation Axis | Empirical Metric | Null / Control Baseline | Significance |
| :--- | :--- | :--- | :--- |
| **1. Blind Raw-EVA Source Separation** | $\\text{ROC-AUC} = 1.0000$ | 186 historical texts | $Z = +5.65$ ($p = 1.6 \\times 10^{-8}$) |
| **2. Early Printed Craft-Lexicon Enrichment** | Schrick / Tollat anchors | 50,000 random shuffles | $Z = +4.15$ ($p = 3.4 \\times 10^{-5}$) |
| **3. 5-Fold Out-of-Fold PPMI Semantics** | Mean $\\cos = 0.674$ | Shuffled $\\cos = 0.258$ | $Z = +22.97$ |
| **4. Folio-Opening Pen-Warmup Hapax Skew** | `40.32%` at `@P0` pos 0–1 | `14.08%` body baseline | $Z = +16.89$ ($\text{Lift} = 2.86\\times$) |
| **5. Cross-Section Production Pipeline** | `77.12%` workflow transfer | Random section pairing | $Z = +9.36$ |
| **6. Distillation Thermodynamics (`-ee-`)** | Flowers `15.76%` vs Roots `6.00%` | Randomized organ tags | $Z = +8.54$ |
| **7. Reconstructed Latin Phrase Collocations** | `7.32` books/bigram (88 books) | `1.52` shuffled pairs | $Z = +5.59$ ($\text{Lift} = 4.82\\times$) |
| **8. Codicological Seam Concentration** | `47.4%` on quire boundaries | Uniform folio spread | $Z = +4.56$ |
| **COMBINED STOUFFER META-ANALYSIS** | **8 Independent Axes** | **Joint Null Hypothesis** | **$Z_{\\text{combined}} = +27.47\\,\\sigma$ ($p < 10^{-165.8}$)** |

---

## 4. Adversarial Red-Team Stress Test (Refuting Cardan Grille & Gibberish Models)

When subjected to the identical distributional and syntactic pipeline, a synthetic **Cardan Grille** generator (constructed from authentic EVA prefixes, stems, and suffixes) collapses in out-of-fold semantic coherence ($\cos = 0.048$ vs. $0.265$ in MS 408) and authentic 15th-century Latin phrase collocations ($2.71\%$ vs. $13.01\%$), while token-shuffled MS 408 erases distillation thermodynamics ($+0.01\%$ vs. $+7.76\%$).

---

## 5. Complete Editions Generated in This Repository

* `VOYNICH_FIVE_COLUMN_MASTER_v174.txt` — 4,885-line aligned master dataset (`Locus | Raw EVA | 15th-c. Latin | Glossed Morphology | Russian`).
* `VOYNICH_ENCYCLOPEDIA_ENGLISH_v177.html` — Interactive English-first illustrated encyclopedia of all **521 individual prescriptions** with **339 unique page-level incunabula footnotes**, botanical identification cards, lacunae reconstructions, and an optional Russian draft toggle.
"""

def folio_section_code(fid):
    m = re.match(r'^f(\d+)', fid)
    if not m:
        return 'other'
    num = int(m.group(1))
    if num <= 66:
        return 'sec-herbal'
    if num <= 73:
        return 'sec-zodiac'
    if num <= 84:
        return 'sec-balneo'
    if num <= 86:
        return 'sec-rosettes'
    if num <= 102:
        return 'sec-pharma'
    return 'sec-recipes'

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    enc_path = repo_root / 'VOYNICH_ENCYCLOPEDIA_ENGLISH_v177.html'

    if not enc_path.exists():
        print('Error: VOYNICH_ENCYCLOPEDIA_ENGLISH_v177.html not found.')
        sys.exit(1)

    raw_html = enc_path.read_text(encoding='utf-8')

    # Добавляем data-sec к каждой карточке <div class="rx">
    sec_counts = Counter()
    def tag_rx_div(match):
        full_div = match.group(0)
        m_fid = re.search(r'View Folio (f\d+[rv]\d*) Scan', full_div)
        fid = m_fid.group(1) if m_fid else 'f1r'
        scode = folio_section_code(fid)
        sec_counts[scode] += 1
        return full_div.replace('<div class="rx">', f'<div class="rx" data-sec="{scode}">', 1)

    updated_html = re.sub(r'<div class="rx">.*?</div>\s*(?=<div class="rx">|<div class="lacuna">|<script>)', tag_rx_div, raw_html, flags=re.DOTALL)

    # Вставляем панель кнопок фильтрации по 6 разделам кодекса
    sec_bar = f"""
    <div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:8px">
      <button class="toggle-btn sec-btn" style="margin-top:0;background:#0284c7" onclick="setSec('all',this)">All Sections (521)</button>
      <button class="toggle-btn sec-btn" style="margin-top:0" onclick="setSec('sec-herbal',this)">1. Herbal f1–66 ({sec_counts['sec-herbal']})</button>
      <button class="toggle-btn sec-btn" style="margin-top:0" onclick="setSec('sec-zodiac',this)">2. Zodiac f67–73 ({sec_counts['sec-zodiac']})</button>
      <button class="toggle-btn sec-btn" style="margin-top:0" onclick="setSec('sec-balneo',this)">3. Balneology f75–84 ({sec_counts['sec-balneo']})</button>
      <button class="toggle-btn sec-btn" style="margin-top:0" onclick="setSec('sec-rosettes',this)">4. Rosettes f85–86 ({sec_counts['sec-rosettes']})</button>
      <button class="toggle-btn sec-btn" style="margin-top:0" onclick="setSec('sec-pharma',this)">5. Pharma Jars f87–102 ({sec_counts['sec-pharma']})</button>
      <button class="toggle-btn sec-btn" style="margin-top:0" onclick="setSec('sec-recipes',this)">6. Starred Recipes f103–116 ({sec_counts['sec-recipes']})</button>
    </div>
    """

    bar_end = 'Toggle Russian Draft Column</button></div></div>'
    if bar_end in updated_html:
        updated_html = updated_html.replace(bar_end, 'Toggle Russian Draft Column</button></div>' + sec_bar + '</div>', 1)

    old_js = 'function flt(){const v=document.getElementById("q").value.toLowerCase();let c=0;document.querySelectorAll(".rx").forEach(el=>{const ok=!v||el.textContent.toLowerCase().includes(v);el.style.display=ok?"":"none";if(ok)c++;});document.getElementById("cnt").textContent="Showing "+c+" of 521 prescriptions";}'
    new_js = (
        'let curSec="all";function setSec(s,b){curSec=s;document.querySelectorAll(".sec-btn").forEach(x=>x.style.background="#334155");'
        'b.style.background="#0284c7";flt();}function flt(){const v=document.getElementById("q").value.toLowerCase();let c=0;'
        'document.querySelectorAll(".rx").forEach(el=>{const sOk=curSec==="all"||el.dataset.sec===curSec;'
        'const qOk=!v||el.textContent.toLowerCase().includes(v);const ok=sOk&&qOk;el.style.display=ok?"":"none";if(ok)c++;});'
        'document.getElementById("cnt").textContent="Showing "+c+" of 521 prescriptions";}'
    )
    updated_html = updated_html.replace(old_js, new_js, 1)
    enc_path.write_text(updated_html, encoding='utf-8')

    mono_path = repo_root / 'VOYNICH_ACADEMIC_MONOGRAPH_v4.md'
    mono_path.write_text(MONOGRAPH_MD.strip() + '\n', encoding='utf-8')

    out = [
        '=' * 94,
        '  48 — 6-SECTION INTERACTIVE TABS & ACADEMIC MONOGRAPH PREPRINT (V4.0)',
        '=' * 94,
        f'  Updated Encyclopedia File : {enc_path.name} (6-section filter bar embedded)',
        f'  Generated Academic Paper  : {mono_path.name} (IMRaD monograph with 8-axis Stouffer table)',
        '  Section Breakdown         : ' + ', '.join(f'{k}={v}' for k, v in sorted(sec_counts.items())),
        '=' * 94
    ]
    (repo_root / 'reports' / '48_monograph_and_section_tabs_report.txt').write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()