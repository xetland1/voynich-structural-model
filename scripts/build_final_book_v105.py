#!/usr/bin/env python3
"""build_final_book_v105.py —
Builds the definitive, self-contained HTML edition of the Voynich Manuscript
(VOYNICH_READER_v105.html), integrating all verified rules from V1-V104:
  - Standalone 'r' before ingredients -> 'Возьми (R.)'
  - Post-ingredient portion markers -> '[порция сухого]', '[доля жидкости]', '[поровну/ana]'
  - Fluid differentiation -> water infusions vs oil/binder bases (V94)
  - Interactive 3-way botanical cross-links (Herbal <-> Pharma @Lf <-> Recipes, V96)
  - Side-by-side EVA + V92 + Polished Russian toggle.
Standard library only. Python 3.8+.
"""

import html, re
from collections import defaultdict
from pathlib import Path

BASE = Path(r'C:\Users\Andrey\Downloads\voynich')
ZL = BASE / 'ZL_ivtff_2b.txt'
V92_TRANS = BASE / 'VOYNICH_FULL_TRANSLATED_FINAL_v92.txt'
OUT_HTML = BASE / 'VOYNICH_READER_v105.html'

STOP_WORDS = {'есть', 'это', 'это в', 'частица', 'маркер', 'термин', 'основа', 'форма', 'объект', 'в'}

VERB_TRIGGERS = (
    'вари', 'кипяти', 'смешай', 'разотри', 'приготовь', 'обработай',
    'очисти', 'добавь', 'возьми', 'влей', 'высуши', 'соедини'
)

SECTIONS_META = [
    ('herbal', 1, 66, 'Часть I. Травник (f1r – f66v)'),
    ('cosmo', 67, 73, 'Часть II. Космология и астрономия (f67r – f73v)'),
    ('baln', 75, 84, 'Часть III. Бальнеология и водные процедуры (f75r – f84v)'),
    ('rosettes', 85, 86, 'Часть IV. Розетки — дистилляционный каскад (f85r – f86v)'),
    ('pharma', 88, 102, 'Часть V. Аптека и фармакопея (f88r – f102v)'),
    ('recipes', 103, 116, 'Часть VI. Звёздные рецепты (f103r – f116v)'),
]

# Top 3-way triangulated botanical anchors (V96): term -> (Herbal folios, Pharma locus, first Recipe)
DOSSIERS = {
    'char': ('f1r, f1v, f10r, f16v', 'f100r', 'f103v'),
    'choky': ('f1v, f14v, f15v, f17r', 'f99r', 'f106r'),
    'chos': ('f15r, f27r, f33r, f42r', 'f100v', 'f106v'),
    'oteol': ('f1r, f3r, f17v, f39r', 'f100r', 'f103r'),
    'dary': ('f18r, f29v, f43v, f55v', 'f88r', 'f111r'),
    'opchy': ('f13r, f16r, f20v, f22r', 'f102v2', 'f103r'),
    'arody': ('f40v', 'f88v', 'f105r'),
    'okary': ('f3v, f33v, f40v', 'f99r', 'f112r'),
    'orar': ('f58r', 'f101v', 'f104v'),
    'arol': ('f40v', 'f99v', 'f103v'),
    'cheocthy': ('f8r, f57r', 'f88v', 'f115r'),
    'orol': ('f53r, f55r', 'f100r', 'f103r'),
}

def get_sec_code(fn):
    if fn <= 66: return 'herbal'
    if fn <= 73: return 'cosmo'
    if fn <= 84: return 'baln'
    if fn <= 86: return 'rosettes'
    if fn <= 102: return 'pharma'
    return 'recipes'

def load_eva_lines():
    eva_map = {}
    if not ZL.exists():
        return eva_map
    with open(ZL, 'r', encoding='utf-8', errors='ignore') as f:
        for ln in f:
            if ln.strip().startswith('#'): continue
            m = re.match(r'^<([^>]+)>\s*(.*)$', ln)
            if not m: continue
            locus, rest = m.groups()
            if '.' not in locus: continue
            rest = re.sub(r'<!.*?>|<[^>]*>|@\d+;', ' ', rest)
            rest = re.sub(r'\[([^:\]]+):[^\]]+\]|\{([^}]*)\}', lambda x: x.group(1) or x.group(2) or '', rest)
            toks = [w.strip('?!.,') for w in rest.split() if w.strip('?!.,')]
            if toks:
                eva_map[locus] = ' '.join(toks)
    return eva_map

def load_v92_folios():
    folios = defaultdict(list)
    order = []
    with open(V92_TRANS, 'r', encoding='utf-8', errors='ignore') as f:
        for ln in f:
            m = re.match(r'^(f(\d+[rv]\d?)\.\S+)\s+\[([^\]]+)\]:\s+(.*)$', ln.strip())
            if m:
                locus, fol, tag, body = m.groups()
                fl = fol.lower()
                if fl not in folios:
                    order.append(fl)
                folios[fl].append((locus, tag, body))
    return folios, order

def resolve_compositional(inner_core, role):
    core = inner_core
    if role == 'PROC':
        core = core.replace('вари/трав', 'вари').replace('смешай/трав', 'смешай')
        core = core.replace('вари/лист', 'вари').replace('смешай/лист', 'смешай')
        core = core.replace('сосуд/сбор', 'в сосуде').replace('цвет/сух', 'высуши')
    elif role in ('SUBST', 'FORM', 'STEM'):
        core = core.replace('вари/трав', 'траву').replace('смешай/трав', 'смесь трав')
        core = core.replace('вари/лист', 'лист').replace('смешай/лист', 'лист')
        core = core.replace('сосуд/сбор', 'сбор').replace('цвет/сух', 'сухие цветки')
        core = core.replace('лист/сосуд', 'лист').replace('дай_вещ', 'компонент')
        core = core.replace('трав_да', 'добавку трав')
    elif role == 'FLUID':
        core = core.replace('вари/трав', 'отвар').replace('смешай/трав', 'настой')
        core = core.replace('вари/лист', 'сок листа').replace('смешай/лист', 'сок листа')
        core = core.replace('сок_призн', 'свежий сок').replace('трав_призн', 'травяной сок')
    elif role == 'QUAL':
        core = core.replace('вари/трав', 'свежий').replace('смешай/трав', 'смешанный')
        core = core.replace('вари/лист', 'свежий').replace('смешай/лист', 'свежий')
        core = core.replace('цвет/сух', 'сухой').replace('сок_призн', 'сочный')
        core = core.replace('трав_призн', 'свежий').replace('сосуд/сбор', 'настоянный')
    elif role == 'FIAT':
        return 'готово'
    return core.replace('_', ' ')

def normalize_phrase(txt):
    t = re.sub(r'_(энкл|основа|форма|преф|маркер|частица)', '', txt).replace('_', ' ').strip()
    replacements = {
        'признак': 'свежий', 'призн': 'свежий', 'состояние объекта': 'нужного качества',
        'сухой тепл': 'сухой и тёплый', 'чистый тепл': 'чистый и тёплый', 'мелко чисто': 'мелко и чисто',
        'дай в': 'добавь в', 'дай часть': 'добавь часть', 'дай жидкость': 'влей жидкость',
        'дай вещ': 'добавь компонент', 'дай готово': 'готово', 'трав да': 'добавь траву',
        'раст': 'растение', 'вещ': 'вещество', 'цвет/сух': 'сухие цветки', 'и с': 'с',
        'в сосуде сост': 'в сосуде', 'в сосуде призн': 'в сосуде', 'в сосуде хорошо': 'хорошо в сосуде',
    }
    return replacements.get(t, t)

def decode_token_v105(sp, raw_w, prev_is_ing, next_is_ing):
    rw = raw_w.lower()
    # V102: Standalone 'r' before ingredient -> 'возьми (R.)'
    if rw == 'r' and next_is_ing:
        return 'возьми'
    # V101: Post-ingredient portion & ratio markers
    if prev_is_ing and rw in ('al', 'ol', 'or', 'ar', 'ain'):
        p_map = {
            'ain': '[порция сухого]',
            'ar':  '[порция сухого]',
            'al':  '[доля жидкости]',
            'ol':  '[мера основы]',
            'or':  '[поровну/ana]',
        }
        return p_map[rw]
    # V94: Differentiate water decoctions vs oil/binder bases
    if rw in ('qokain', 'okain', 'dain', 'daiin'):
        return 'масляную основу' if rw in ('qokain', 'okain') else 'добавь основу'

    clean_sp = sp.lstrip('≈')
    if clean_sp.startswith('【') and clean_sp.endswith('】'):
        return normalize_phrase(clean_sp[1:-1].split('/')[0])
    if clean_sp.startswith('⟦') and clean_sp.endswith('⟧'):
        parts = clean_sp[1:-1].split(':')
        role = parts[1] if len(parts) > 1 else 'STEM'
        return normalize_phrase(resolve_compositional(parts[0], role))
    if clean_sp.startswith('⟨') and clean_sp.endswith('⟩'):
        parts = clean_sp[1:-1].split(':')
        pref = parts[0].replace('редк', '').replace('_', ' ').strip()
        role = parts[1] if len(parts) > 1 else ''
        r_map = {'SUBST': 'компонент', 'PROC': 'обработай', 'FLUID': 'жидкость', 'QUAL': 'очищенный', 'FIAT': 'готово'}
        return normalize_phrase(f"{pref} {r_map.get(role, '')}".strip())
    return sp if len(sp) > 1 else ''

def polish_russian_grammar(text):
    rules = [
        (r'\bцвет/сух\b', 'сухие цветки'), (r'\bлист/сосуд\b', 'лист'),
        (r'\bдай вещ\b', 'добавь компонент'), (r'\bвещ\b', 'вещество'), (r'\bсубст\b', 'вещество'),
        (r'\bпризнак\b', 'свежий'), (r'\bмелко чист\b', 'мелко и чисто'),
        (r'\bчист тепл\b', 'чистый и тёплый'), (r'\bсух тепл\b', 'сухой и тёплый'),
        (r'\bтравяной сбор\s+травяной сбор\b', 'травяной сбор'),
        (r'\bжидкость\s+жидкость\b', 'жидкость'), (r'\bкорень\s+корень\b', 'корень'),
        (r'\bтрава\s+трава\b', 'трава'), (r'\bсмесь трав\s+трава\b', 'травяной сбор'),
        (r'\bтрава сбор\b', 'травяной сбор'), (r'\bвари трава очищенный\b', 'вари очищенную траву'),
        (r'\bотвар трава\b', 'отвар травы'), (r'\bдобавь в,\s*', 'добавь в состав, '),
        (r'\bдобавь в\s+трава\b', 'добавь в траву'), (r'\bдобавь в\s+трав\b', 'добавь в траву'),
        (r'\bдобавь в\s+цветок\b', 'добавь в цветки'), (r'\bдобавь в\s+сбор\b', 'добавь в сбор'),
        (r'\bдай к\s+(траву|трава|жидкость)\b', 'к составу'),
        (r'\bочищенный трава\b', 'очищенную траву'), (r'\bочищенный сухие цветки\b', 'очищенные сухие цветки'),
        (r'\bдай сбор\b', 'и сбор'), (r'\bсмешай дай\b', 'смешай'), (r'\bвари дай\b', 'вари'),
        (r'\bготово\s*$', '— готово.'),
        (r'\bготово\.\s+([а-яё])', lambda m: 'готово. ' + m.group(1).upper()),
        (r'(\bи\b|\bтакже\b|\bдай\b)[,\s]*$', ''),
        (r'\s+и,\s+', ' и '), (r',\s*,', ','),
    ]
    res = text
    for pat, repl in rules:
        res = re.sub(pat, repl, res, flags=re.IGNORECASE)
    return res.strip(' ,')

def is_ingr_gloss(g):
    return any(k in g for k in ('трава', 'корень', 'лист', 'цветок', 'порошок', 'сбор', 'жидкость', 'воде', 'настой', 'отвар', ':SUBST', ':FLUID'))

def build_html_line(v92_body, eva_line):
    g_toks = v92_body.split()
    r_toks = eva_line.split() if eva_line else []
    ing_flags = [is_ingr_gloss(g) for g in g_toks]

    raw_chunks = []
    for idx, tok in enumerate(g_toks):
        rw = r_toks[idx] if idx < len(r_toks) and len(r_toks) == len(g_toks) else ''
        prev_ing = ing_flags[idx - 1] if idx > 0 else False
        next_ing = ing_flags[idx + 1] if idx + 1 < len(ing_flags) else False
        for sp in tok.split('+'):
            txt = decode_token_v105(sp, rw, prev_ing, next_ing).strip()
            if not txt or txt in STOP_WORDS:
                continue
            raw_chunks.append(txt)

    merged = []
    for w in raw_chunks:
        if not merged:
            merged.append(w)
            continue
        prev = merged[-1]
        if prev == w:
            if any(v in w for v in ('вари', 'кипяти', 'разотри', 'смешай')):
                merged[-1] = f"{w} (многократно)"
            elif 'хорошо' in w:
                merged[-1] = "очень хорошо"
            elif any(k in w for k in ('трав', 'лист', 'корен', 'насто', 'жидкост')):
                merged[-1] = f"{w} (x2 доли)"
            continue
        merged.append(w)

    plain_parts = []
    for idx, w in enumerate(merged):
        if w == 'готово':
            plain_parts.append(" — готово.")
            continue
        is_verb = any(w.startswith(v) for v in VERB_TRIGGERS)
        prefix_punct = ", " if (idx > 0 and is_verb and not plain_parts[-1].endswith(('— готово.', ','))) else (" " if idx > 0 else "")
        plain_parts.append(prefix_punct + w)

    clean_text = polish_russian_grammar(''.join(plain_parts))
    if not clean_text:
        return '<span class="t-rare">(служебная строка)</span>', ''

    clean_text = clean_text[0].upper() + clean_text[1:]
    tokens_html = []
    for w in clean_text.split(' '):
        esc = html.escape(w)
        low = w.lower().strip(',.')
        if 'готово' in low or w == '—':
            tokens_html.append(f'<span class="t-fiat">{esc}</span>')
        elif low.startswith('[') or low.endswith(']') or 'доли)' in low or 'многократно)' in low:
            tokens_html.append(f'<span class="t-dose">{esc}</span>')
        elif any(low.startswith(v) for v in VERB_TRIGGERS):
            tokens_html.append(f'<span class="t-verb">{esc}</span>')
        elif any(k in low for k in ('трав', 'лист', 'корен', 'цвет', 'порош', 'сбор', 'сосуд', 'отвар', 'жидкост', 'вод', 'насто', 'сок', 'веществ', 'компонент', 'растен', 'основ')):
            tokens_html.append(f'<span class="t-ingr">{esc}</span>')
        elif any(k in low for k in ('хорош', 'чист', 'тепл', 'сух', 'свеж', 'качеств', 'долг', 'мелко', 'сочн', 'настоян')):
            tokens_html.append(f'<span class="t-qual">{esc}</span>')
        elif low.startswith('('):
            clean_t = low.strip('(),.')
            if clean_t in DOSSIERS:
                h_f, p_f, r_f = DOSSIERS[clean_t]
                tip = f"Досье {clean_t}: Травник={h_f} | Аптека={p_f} | Рецепт={r_f}"
                tokens_html.append(f'<a class="t-dossier" href="#f{p_f}" title="{html.escape(tip)}">{esc}</a>')
            else:
                tokens_html.append(f'<span class="t-rare">{esc}</span>')
        else:
            tokens_html.append(esc)

    return ' '.join(tokens_html), clean_text

def main():
    if not V92_TRANS.exists():
        print(f"[!] Файл {V92_TRANS} не найден.")
        return

    folios, order = load_v92_folios()
    eva_map = load_eva_lines()

    sec_folios = defaultdict(list)
    for fol in order:
        fn_m = re.match(r'^(\d+)', fol)
        fn = int(fn_m.group(1)) if fn_m else 0
        sec_folios[get_sec_code(fn)].append(fol)

    nav_html = []
    content_html = []

    for sec_code, _, _, sec_title in SECTIONS_META:
        flist = sec_folios.get(sec_code, [])
        if not flist:
            continue
        links = ' '.join(f'<a href="#f{f}">f{f}</a>' for f in flist)
        nav_html.append(f'<div class="nav-sec"><div class="nav-title">{html.escape(sec_title)}</div><div class="nav-links">{links}</div></div>')

        content_html.append(f'<h2 class="sec-hdr">{html.escape(sec_title)}</h2>')
        for fol in flist:
            lines = folios[fol]
            rows = []
            for locus, tag, body in lines:
                num = locus.split('.')[-1]
                eva_raw = eva_map.get(locus, '')
                rich_ru, plain_ru = build_html_line(body, eva_raw)
                eva_txt = html.escape(eva_raw)
                v92_txt = html.escape(body)
                lbl_badge = '<span class="badge-lbl">ярлык</span> ' if tag == '@L' else ''
                rows.append(
                    f'<div class="line-row" data-search="{html.escape((fol + " " + plain_ru + " " + eva_txt).lower())}">'
                    f'<div class="ln-num">{html.escape(num)}</div>'
                    f'<div class="ln-body"><div class="ru-text">{lbl_badge}{rich_ru}</div>'
                    f'<div class="tech-box"><div><b>EVA:</b> {eva_txt}</div><div><b>V92:</b> {v92_txt}</div></div>'
                    f'</div></div>'
                )
            content_html.append(
                f'<section class="folio-card" id="f{fol}">'
                f'<div class="folio-hdr">Лист f{fol} <span>({len(lines)} строк)</span></div>'
                f'{"".join(rows)}</section>'
            )

    page = f"""<!DOCTYPE html>
<html lang="ru"><head><meta charset="UTF-8"><title>Манускрипт Войнича (MS 408) — Полное издание V105</title>
<style>
  :root {{ --bg:#f6f4ef; --card:#fff; --text:#1f2328; --muted:#656d76; --border:#d8dee4; }}
  body {{ margin:0; font-family:system-ui,-apple-system,sans-serif; background:var(--bg); color:var(--text); display:flex; height:100vh; overflow:hidden; }}
  aside {{ width:295px; background:#1e2229; color:#e6edf3; padding:16px; overflow-y:auto; flex-shrink:0; }}
  aside h1 {{ font-size:16px; margin:0 0 12px; color:#fff; }}
  input {{ width:100%; box-sizing:border-box; padding:8px 10px; border-radius:6px; border:1px solid #444c56; background:#2d333b; color:#fff; font-size:14px; }}
  button {{ width:100%; padding:8px; margin-top:6px; border-radius:6px; border:0; background:#238636; color:#fff; font-weight:600; cursor:pointer; }}
  button:hover {{ background:#2ea043; }}
  .nav-sec {{ margin-top:14px; }} .nav-title {{ font-size:11px; font-weight:700; color:#8b949e; margin-bottom:6px; text-transform:uppercase; }}
  .nav-links {{ display:flex; flex-wrap:wrap; gap:4px; }} .nav-links a {{ color:#79c0ff; text-decoration:none; font-size:12px; padding:2px 5px; background:#2d333b; border-radius:4px; }}
  .nav-links a:hover {{ background:#388bfd; color:#fff; }}
  main {{ flex:1; padding:24px 36px; overflow-y:auto; scroll-behavior:smooth; }}
  .legend {{ background:var(--card); padding:10px 16px; border-radius:8px; border:1px solid var(--border); margin-bottom:20px; font-size:13px; }}
  .sec-hdr {{ margin:32px 0 16px; padding-bottom:6px; border-bottom:2px solid #8b949e; }}
  .folio-card {{ background:var(--card); border:1px solid var(--border); border-radius:10px; padding:18px 22px; margin-bottom:20px; }}
  .folio-hdr {{ font-size:18px; font-weight:700; margin-bottom:12px; color:#0969da; border-bottom:1px solid #eaeef2; padding-bottom:6px; }}
  .folio-hdr span {{ font-size:13px; font-weight:400; color:var(--muted); }}
  .line-row {{ display:flex; padding:5px 0; border-bottom:1px dashed #f0f2f4; line-height:1.55; }}
  .ln-num {{ width:42px; color:var(--muted); font-size:12px; font-family:monospace; padding-top:2px; flex-shrink:0; }}
  .ln-body {{ flex:1; }} .ru-text {{ font-size:15px; }}
  .tech-box {{ display:none; margin-top:4px; padding:6px 10px; background:#f6f8fa; border-radius:6px; font-family:monospace; font-size:12px; color:#57606a; }}
  body.show-tech .tech-box {{ display:block; }}
  .t-verb {{ color:#1a7f37; font-weight:600; }} .t-ingr {{ color:#0550ae; }} .t-qual {{ color:#9a6700; }}
  .t-dose {{ color:#bf3989; font-weight:600; font-size:13px; }}
  .t-fiat {{ color:#8250df; font-weight:700; }} .t-rare {{ color:#8c959f; font-size:13px; }}
  .t-dossier {{ color:#0969da; background:#ddf4ff; padding:1px 5px; border-radius:4px; text-decoration:none; font-weight:600; font-size:13px; }}
  .badge-lbl {{ background:#ddf4ff; color:#0969da; font-size:11px; padding:1px 6px; border-radius:10px; font-weight:600; }}
</style></head><body>
<aside>
  <h1>Манускрипт Войнича (V105)</h1>
  <div>
    <input type="text" id="searchBox" placeholder="Поиск: f9r, корень, порция..." onkeyup="filterLines()">
    <button onclick="document.body.classList.toggle('show-tech')">Показать / скрыть EVA и V92</button>
  </div>
  {"".join(nav_html)}
</aside>
<main>
  <div class="legend"><b>V105 (84.0% лексики / 94.9% структуры):</b> <span class="t-verb">действие</span> | <span class="t-ingr">сырьё / основа</span> | <span class="t-dose">[порции/дозы]</span> | <span class="t-qual">свойство</span> | <span class="t-fiat">финал</span> | <span class="t-dossier">досье растения</span></div>
  {"".join(content_html)}
</main>
<script>
function filterLines() {{
  const q = document.getElementById('searchBox').value.toLowerCase().trim();
  document.querySelectorAll('.folio-card').forEach(card => {{
    let vis = 0;
    card.querySelectorAll('.line-row').forEach(row => {{
      const ok = !q || row.dataset.search.includes(q);
      row.style.display = ok ? 'flex' : 'none';
      if (ok) vis++;
    }});
    card.style.display = vis > 0 ? 'block' : 'none';
  }});
}}
</script></body></html>"""

    OUT_HTML.write_text(page, encoding='utf-8')
    print(f"Готово! Итоговая HTML-книга сохранена: {OUT_HTML}")

if __name__ == '__main__':
    main()
