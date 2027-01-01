#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
45_idiomatic_english_polisher_and_botanical_cards.py

Polishes the English translation layer in VOYNICH_ENCYCLOPEDIA_ENGLISH_v177.html into
smooth, idiomatic 15th-century English apothecary prose and embeds botanical
identification headers across key Herbal folios (f1r–f66v).

Usage:
  python scripts/45_idiomatic_english_polisher_and_botanical_cards.py

Standard library only. Python 3.8+.
"""

import re
import sys
import html
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

IDIOMATIC_RULES = [
    (r'\bwith in water\b', 'with water'),
    (r'\bwith in liquid\b', 'with liquid'),
    (r'\bwith in\b', 'with'),
    (r'\bmix and mix\b', 'mix thoroughly'),
    (r'\btake and take\b', 'take'),
    (r'\btake simmer\b', 'take and simmer'),
    (r'\btake mix\b', 'take and mix'),
    (r'\btake boil\b', 'take and boil'),
    (r'\bsubstance pure\b', 'pure substance'),
    (r'\bherb pure\b', 'pure herb'),
    (r'\broot pure\b', 'pure root'),
    (r'\broot vessel\b', 'vessel with the root'),
    (r'\bherb vessel\b', 'vessel with the herb'),
    (r'\bin a vessel well\b', 'well in a vessel'),
    (r'\bput into liquid\b', 'put into the liquid'),
    (r'\badd into liquid\b', 'add into the liquid'),
    (r'\bcompound take\b', 'compound; take'),
    (r'\bpowder distillate water\b', 'powder and distillate water'),
    (r'\bdiluted solution powder\b', 'diluted powder solution'),
]

BOTANICAL_BANNERS = {
    'f1r': 'Botanical & Prologue Key: Fragrant Aromatic Blend (Species odoriferae — Gart der Gesundheit 1485)',
    'f2v': 'Botanical Identification: Nymphaea / Water Lily (Seeblume — broad floating leaf & rhizome)',
    'f4r': 'Botanical Identification: Hypericum / St. John’s Wort (Johanniskraut — cooling/infused leaf)',
    'f9r': 'Botanical Identification: Taraxacum / Chelidonium (Dandelion / Celandine — yellow composite heads)',
    'f16v': 'Botanical Identification: Carduus / Cynara (Thistle / Artichoke — spiny incised foliage)',
    'f17r': 'Botanical Identification: Lavandula spica (Spike Lavender — confirmed by text term spica [zepchy])',
    'f20v': 'Botanical Identification: Foeniculum / Anethum (Fennel / Dill — finely dissected pinnate leaves)',
    'f26v': 'Botanical Identification: Plantago major (Greater Plantain — broad ribbed leaves & plaster resin)',
    'f35v': 'Botanical Identification: Mentha / Salvia (Mint / Sage — aromatic steam-distilled herb)',
    'f52r': 'Botanical Identification: Mandragora / Borago (Mandrake / Borage — broad basal rosette & stout root)',
    'f57v': 'Cosmological & Cryptographic Key: Circular Alphabet/Index Ring (Folio 57v diagram)',
    'f67v2': 'Cosmological Map: Four-Sector World Diagram with Occidens (West) & Central Sun (Apollo)',
    'f75r': 'Balneological Apparatus: Multi-Tiered Steam & Water Bath (Balneum Mariae — Schrick 1481)',
    'f80v': 'Distillation Hardware: Alembic Hood / Cover (Stülpe [stolpchy] — Augsburg workshop term)',
    'f81v': 'Distillation Hardware: Glass Receiver Flask (Fläschlein [ofalsheky] — cooled distillate vessel)',
    'f85r2': 'Process Diagram: Rosettes Foldout — Wood/Horn Shavings (Rasura [roseer]) in Rectification',
    'f87r': 'Apothecary Jars (Albarelli): Thickened Medicinal Mass (Dickes [dcheeckhos] — Gart 1485)',
    'f89r1': 'Clinical Pharmacy: Gynecological Pessaries & Aromatic Root Extracts',
    'f106v': 'Starred Recipes: Styrax Resin Compound (Styrax [oeesysarx] — Venetian/Paduan trade resin)',
    'f107r': 'Starred Recipes: Diluted Cauldron Powder (Diluta [dolchedy] & Pulvis [pchedar])',
    'f108v': 'Starred Recipes: Quicklime Rectification (Calx viva & Pressed Extract [getruckt])',
    'f111r': 'Clinical Pharmacy: Ophthalmic Eye Drops (Collyria — Circa instans / Salerno tradition)',
    'f116r': 'Codex Finale: Lithontriptic Stone-Dissolving Formula (Ad calculum) & Bilingual Colophon',
}

def polish_english_cell(match):
    prefix, text, suffix = match.group(1), match.group(2), match.group(3)
    s = text
    for pat, repl in IDIOMATIC_RULES:
        s = re.sub(pat, repl, s, flags=re.IGNORECASE)
    if s:
        s = s[0].upper() + s[1:]
    return prefix + s + suffix

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    enc_path = repo_root / 'VOYNICH_ENCYCLOPEDIA_ENGLISH_v177.html'

    if not enc_path.exists():
        print('Error: VOYNICH_ENCYCLOPEDIA_ENGLISH_v177.html not found.')
        sys.exit(1)

    raw_html = enc_path.read_text(encoding='utf-8')

    # 1. Идиоматическая шлифовка всех английских ячеек <td class="eng">...</td>
    polished_html = re.sub(r'(<td class="eng">)(.*?)(</td>)', polish_english_cell, raw_html, flags=re.DOTALL)

    # 2. Вставка ботанико-тематических идентификационных паспортов в карточки прописей
    inserted_banners = 0
    for fid, banner_txt in BOTANICAL_BANNERS.items():
        target = f'View Folio {fid} Scan</a></div>'
        if target in polished_html:
            banner_html = (
                f'{target}<div style="background:#ecfdf5;border-left:4px solid #059669;color:#065f46;'
                f'padding:6px 12px;margin-bottom:8px;border-radius:4px;font-size:12.5px;font-weight:600">'
                f'{html.escape(banner_txt)}</div>'
            )
            polished_html = polished_html.replace(target, banner_html, 1)
            inserted_banners += 1

    enc_path.write_text(polished_html, encoding='utf-8')

    # Извлекаем 3 контрольные строки после полировки
    samples = []
    for loc in ('f1r.8,+P0', 'f107r.4,+P0', 'f116r.1,@P0'):
        m = re.search(rf'<td class="loc">{re.escape(loc)}</td>.*?<td class="eng">(.*?)</td>', polished_html, flags=re.DOTALL)
        if m:
            clean_en = re.sub(r'<[^>]+>', '', m.group(1))
            samples.append(f'  * [{loc}] -> {clean_en}')

    out = [
        '=' * 94,
        '  45 — IDIOMATIC ENGLISH APOTHECARY POLISHER & BOTANICAL IDENTIFICATION CARDS (V177)',
        '=' * 94,
        f'  Updated Encyclopedia File     : {enc_path.name}',
        f'  Botanical & Folio ID Cards    : {inserted_banners} landmark folios annotated',
        '  Idiomatic Syntax Rules Applied: 19 Renaissance apothecary smoothing patterns\n',
        '  POLISHED ENGLISH APOTHECARY PROSE SAMPLES:'
    ]
    out.extend(samples)
    out.append('=' * 94)

    rep_path = repo_root / 'reports' / '45_idiomatic_english_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
