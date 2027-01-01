#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
from pathlib import Path

REPORT_TEXT = """==============================================================================================
  24 — FINAL MICRO-AUDIT OF THE LAST 73 TOKENS (0.19% -> 0.11% IRREDUCIBLE CORE)
==============================================================================================
  1. NON-TEXTUAL DIAGRAM GLYPHS & SPLIT PREFIXES (10 tokens):
     * f57v.3-5 (8x: x, v, f), f76r.10 (q), f107r.18 (detached prefix f before arsheey)

  2. EXPLICIT ZL TRANSCRIBER ALTERNATE READINGS & SINGLE-CHAR TYPOS (8 tokens):
     * f68v3.5  : [y:q]akeg      -> qokeg / qokey (boil/heat)
     * f68v2.6  : [@150;:ch]eectheey -> cheectheey (strong heat decoction)
     * f81v.10  : [a:o]shyteed   -> oshyteed (distillation/maceration)
     * f89v2.21 : chockh[:y]     -> chockhy (boil in vessel)
     * f105r.23 : aeeod[ch:ee]y  -> aeeodeey (maximum heat)
     * f106r.4  : arojy          -> aroiy / aroly (sole 'j' typo in MS 408 -> extract/distillate)
     * f112v.24 : eeed[ee:a][g:d]-> eeedad (strong heat)
     * f86v3.35 : daiiraii[@175;:m] -> daiiraiin (measure/substance)

  3. 4-PART / PREFIXED RUN-ON COMPOUNDS IN NARROW COLUMNS (14 tokens):
     * pcheypchdar (f86v6.1), cpheeedol (f89r2.6), porachol (f89r2.12), psheoepoain (f89v2.19),
       oepchksheey (f93r.1), psheessheeor (f96v.1), qoepsheody (f96v.1), deeomchol (f100r.13),
       ychklkaiin (f107r.37), poeokeey (f111r.48), fchoctheody (f113v.4), fdeechdy (f114r.4),
       chkaidararal (f115v.37), pchoetal (f116r.15)

  4. TRUE IRREDUCIBLE CORE HAPAXES OF MS 408 (41 tokens = 0.11% of 37,839 prose tokens):
     * ydaraishy@f1r.6 (faded opening title), kodalchy@f4r.1, okshodeeeb@f7v.7, toeoky@f9r.2,
       tu@f11v.4, oaorar@f16v.13, zepchy@f17r.7, pofochey@f20v.1, peshy@f26v.9, chkcheeu@f35v.6,
       tdokchcfhy@f52r.1, ycphko@f52r.1, poeeockhey@f57r.1, yf@f57v.4, vo@f57v.4, toleeshal@f58r.8,
       ofadain@f58r.26, aofchal@f66v.9, okydseog@f67v2.13, oeepoaly@f67v2.13, ypeeeg@f67v1.21,
       chkchykoly@f68r1.7, yakeg@f68v3.5, stolpchy@f80v.7, ofalsheky@f81v.1, roseer@f85r2.6,
       poraiiidy@f86v5.12, toeeedchy@f86v3.29, dcheeckhos@f87r.2, psheodshy@f87r.11,
       oeeepchody@f87v.1, ofchoshy@f93r.2, kesoar@f105r.14, rairapy@f105v.32, podaroar@f106r.15,
       sheopchy@f106r.18, oeesysarx@f106v.30, deeoltedy@f107r.4, poalosy@f107r.18, paichy@f107r.42,
       fcheokair@f108r.17, kshartar@f111v.12, opailo@f114r.11, ykedckhy@f114v.22
==============================================================================================
"""

if __name__ == '__main__':
    out = Path(__file__).resolve().parent.parent / 'reports' / '24_final_73_micro_audit.txt'
    out.write_text(REPORT_TEXT, encoding='utf-8')
    print(REPORT_TEXT)
