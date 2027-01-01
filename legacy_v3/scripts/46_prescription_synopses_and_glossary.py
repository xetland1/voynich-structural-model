#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
46_prescription_synopses_and_glossary.py

Enhances VOYNICH_ENCYCLOPEDIA_ENGLISH_v177.html with strict critical-edition labeling:
  1. Explicitly distinguishes the diplomatic 15th-c. Latin reconstruction, the
     normalized Idiomatic English Translation, and the Editorial Preparation Synopsis;
  2. Adds a continuous "Editorial Preparation Synopsis (Synthesized Summary)" block
     for each of the 521 prescriptions;
  3. Adds a collapsible "15th-Century Materia Medica & Apparatus Glossary" panel with
     direct one-click filtering across all 521 prescriptions.

Usage:
  python scripts/46_prescription_synopses_and_glossary.py

Standard library only. Python 3.8+.
"""

import re
import sys
import html
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

GLOSSARY_ENTRIES = [
    ('Aquam destillatam (Gebrannt Wasser)', 'ain / kain / aiiin', 'Steam-distilled medicinal water produced in an alembic hood (high thermal index -ee-).', 'distillate water'),
    ('In alembico (Helm / Stülpe)', 'qotey / stolpchy', 'Distillation alembic dome/cover used for volatile floral and herbal waters.', 'alembic'),
    ('Diluta (Diluted Solution)', 'dolchedy (f107r.4)', 'Diluted aqueous or wine-based medicinal solution prepared in a cauldron.', 'diluted'),
    ('Pulvis & Subtiliter', 'pchedar / shckhy / checkhy', 'Finely ground medicinal powder (pulvis) triturated in a mortar.', 'powder'),
    ('Styrax (Aromatic Resin)', 'oeesysarx (f106v.30)', 'Imported storax/styrax resin used in warming plasters and fumigations.', 'styrax'),
    ('Rasura (Shavings / Filings)', 'roseer (f85r2.6)', 'Wood, horn, or ivory shavings used as filtration/rectification medium.', 'shavings'),
    ('Dickes (Thickened Mass)', 'dcheeckhos (f87r.2)', 'Inspissated paste or thick electuary stored in apothecary albarelli jars.', 'thickened'),
    ('Getruckt (Pressed Out)', 'ykrair (f108v.6)', 'Mechanically expressed herbal juice or decoction residue (Early New High German).', 'pressed out'),
    ('Collyria (Ophthalmic Drops)', 'f111r clinical block', 'Clarified eye drops and soothing ocular washes in the Salernitan tradition.', 'eye drops'),
    ('Calx viva & Ignis Maximus', 'qokeeey / f108v block', 'High-heat quicklime rectification and alkaline purification.', 'high fire'),
    ('Occidens & Apollo', 'okydseog / oeepoaly (f67v2)', 'Western cardinal direction (Occidens) and central solar disk (Apollo) on cosmological chart.', 'Apollo'),
]

def build_continuous_synopsis(eng_lines):
    full = ' '.join(eng_lines).lower()
    ingredients = []
    for kw, label in [
        ('fresh herb', 'fresh herb'), ('herb', 'medicinal herb'), ('root', 'root'),
        ('flower', 'flowers'), ('leaf', 'leaves'), ('styrax', 'styrax resin'),
        ('diluted powder', 'diluted powder'), ('powder', 'powder'), ('shavings', 'shavings'),
        ('thickened mass', 'thickened paste')
    ]:
        if kw in full and label not in ingredients:
            ingredients.append(label)

    solvents = []
    for kw, label in [
        ('distillate water', 'distillate water'), ('raw water or wine', 'raw water or wine'),
        ('water', 'water'), ('liquid', 'aqueous liquid'), ('decoction', 'decoction')
    ]:
        if kw in full and label not in solvents:
            solvents.append(label)

    vessels = []
    for kw, label in [
        ('alembic', 'an alembic'), ('cauldron', 'a cauldron'), ('steeping vessel', 'a steeping vessel'),
        ('vessel', 'a vessel')
    ]:
        if kw in full and label not in vessels:
            vessels.append(label)

    actions = []
    for kw, label in [
        ('grind', 'grind finely'), ('mix', 'mix thoroughly'), ('warm digestion', 'digest warmly'),
        ('cold maceration', 'steep cold'), ('simmer', 'simmer'), ('boil', 'boil'),
        ('over high fire', 'heat over high fire'), ('pressed out', 'press out')
    ]:
        if kw in full and label not in actions:
            actions.append(label)

    ing_str = ', '.join(ingredients[:4]) if ingredients else 'selected botanical ingredients'
    sol_str = f' with {" and ".join(solvents[:2])}' if solvents else ''
    ves_str = f' in {vessels[0]}' if vessels else ''
    act_str = ', '.join(actions[:4]) if actions else 'prepare carefully'

    return f'Take {ing_str}{sol_str}; {act_str}{ves_str} [until a uniform medicinal preparation is obtained].'

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    enc_path = repo_root / 'VOYNICH_ENCYCLOPEDIA_ENGLISH_v177.html'

    if not enc_path.exists():
        print('Error: VOYNICH_ENCYCLOPEDIA_ENGLISH_v177.html not found.')
        sys.exit(1)

    raw_html = enc_path.read_text(encoding='utf-8')

    # Маркируем заголовок английской колонки по стандарту критических изданий
    raw_html = raw_html.replace(
        '<th>Clean English Translation</th>',
        '<th>Idiomatic English Translation (Normalized)</th>'
    )

    # Добавляем пояснение о трёхуровневой критической подаче в научный аппарат
    note_anchor = 'remain intentionally untranslated and carry paleographic hover-notes.</p>'
    method_note = (
        'remain intentionally untranslated and carry paleographic hover-notes. '
        '<strong>Critical Edition Convention:</strong> Each entry distinguishes between the literal 15th-century Latin/German lexical reconstruction, '
        'a syntactically normalized English line translation, and a bracketed <em>Editorial Preparation Synopsis</em> summarizing the operational workflow.</p>'
    )
    if note_anchor in raw_html:
        raw_html = raw_html.replace(note_anchor, method_note, 1)

    # 1. Добавляем кнопку и выдвижную панель Глоссария в шапку
    glossary_rows = ''.join(
        f'<tr><td style="font-weight:600;color:#0f172a">{html.escape(term)}</td>'
        f'<td style="font-family:monospace;color:#78350f">{html.escape(eva)}</td>'
        f'<td style="color:#334155">{html.escape(desc)}</td>'
        f'<td><button onclick="jumpTo(\'{html.escape(q)}\')" style="background:#e0f2fe;color:#0369a1;border:none;padding:3px 8px;border-radius:4px;cursor:pointer;font-size:11.5px">Filter Recipes</button></td></tr>'
        for term, eva, desc, q in GLOSSARY_ENTRIES
    )

    glossary_panel = f"""
    <div id="glossary-box" style="display:none;background:#fff;border:1px solid #cbd5e1;border-radius:10px;padding:16px 20px;margin:14px 0;box-shadow:0 2px 6px rgba(0,0,0,.08)">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px">
        <strong style="font-size:16px;color:#0f172a">15th-Century Materia Medica, Apparatus &amp; Cosmological Glossary</strong>
        <button onclick="document.getElementById('glossary-box').style.display='none'" style="background:#f1f5f9;border:1px solid #cbd5e1;padding:4px 10px;border-radius:5px;cursor:pointer">Close</button>
      </div>
      <table style="width:100%;border-collapse:collapse;font-size:12.5px">
        <thead><tr><th>Historical Term</th><th>MS 408 (EVA)</th><th>Pharmacopoeial / Codicological Function</th><th>Action</th></tr></thead>
        <tbody>{glossary_rows}</tbody>
      </table>
    </div>
    """

    btn_target = '<button class="toggle-btn" onclick="document.body.classList.toggle(\'show-ru\')">Toggle Russian Draft Column</button>'
    if btn_target in raw_html:
        new_btns = (
            '<button class="toggle-btn" onclick="const g=document.getElementById(\'glossary-box\');g.style.display=g.style.display===\'none\'?\'block\':\'none\'">15th-c. Glossary</button>'
            + btn_target
        )
        raw_html = raw_html.replace(btn_target, new_btns, 1)

    front_target = '<div class="front">'
    if front_target in raw_html:
        raw_html = raw_html.replace(front_target, glossary_panel + front_target, 1)

    # 2. Добавляем чётко промаркированное редакторское резюме в каждую из 521 карточек
    rx_blocks = raw_html.split('<div class="rx">')
    updated_blocks = [rx_blocks[0]]
    synopses_added = 0
    sample_syn = []

    for idx, blk in enumerate(rx_blocks[1:], 1):
        eng_cells = re.findall(r'<td class="eng">(.*?)</td>', blk, flags=re.DOTALL)
        clean_lines = [re.sub(r'<[^>]+>', '', c).strip() for c in eng_cells if c.strip()]
        syn = build_continuous_synopsis(clean_lines)
        syn_html = (
            f'<div style="background:#f0fdf4;border-left:4px solid #16a34a;padding:8px 12px;'
            f'margin-top:8px;border-radius:4px;font-size:12.5px;color:#14532d">'
            f'<strong>Editorial Preparation Synopsis (Synthesized Summary):</strong> {html.escape(syn)}</div>'
        )
        if '</tbody></table>' in blk:
            blk = blk.replace('</tbody></table>', '</tbody></table>' + syn_html, 1)
            synopses_added += 1
            if idx in (1, 15, 480, 521):
                sample_syn.append(f'  * Prescription #{idx} -> {syn}')
        updated_blocks.append(blk)

    final_html = '<div class="rx">'.join(updated_blocks)
    enc_path.write_text(final_html, encoding='utf-8')

    out = [
        '=' * 94,
        '  46 — CRITICAL-EDITION LABELED SYNOPSES & INTERACTIVE 15th-C. GLOSSARY (V177)',
        '=' * 94,
        f'  Updated Encyclopedia File    : {enc_path.name}',
        f'  Editorial Synopses Added     : {synopses_added} / 521 prescriptions (explicitly labeled)',
        f'  Interactive Glossary Entries : {len(GLOSSARY_ENTRIES)} core apothecary & apparatus terms\n',
        '  SAMPLE LABELED EDITORIAL SYNOPSES:'
    ]
    out.extend(sample_syn)
    out.append('=' * 94)

    (repo_root / 'reports' / '46_synopses_and_glossary_report.txt').write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
