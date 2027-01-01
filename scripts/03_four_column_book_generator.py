import sys
if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
"""
03_four_column_book_generator.py (Release v3.0) — 4-Column Historical (Padua-Ulm-Augsburg, 17 Incunabula) & Russian Edition Builder
Part of Voynich Structural-Functional Model v3.0 (Uncorrected Scribal Error Key + 17 XV c. Sources -> 100% V134).

V165_four_column_historical_book.py

Генератор четырёхколоночного интерактивного издания Манускрипта Войнича (MS 408)
на базе 100% закрытого корпуса VOYNICH_FULL_TRANSLATED_FINAL_v134.txt:
  Колонка 1: Связный русский текст (улучшенная рецептурная реконструкция);
  Колонка 2: Реконструированный текст XV в. (Латынь / Ранненововерхненемецкий);
  Колонка 3: Морфолого-лексический разбор (100% покрытие V134);
  Колонка 4: Оригинальная транскрипция манускрипта (EVA / ZL).

Standard library only. Python 3.8+.
"""

import re
import html
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
ZL = BASE / 'ZL_ivtff_2b.txt'
V134 = BASE / 'legacy_v3' / 'VOYNICH_FULL_TRANSLATED_FINAL_v134.txt'
OUT_TXT = BASE / 'VOYNICH_FOUR_COLUMN_TEXT_v165.txt'
OUT_HTML = BASE / 'VOYNICH_FOUR_COLUMN_BOOK_v165.html'

# Словарь реконструкции исторических лемм XV века (Латынь / Верхненемецкий)
HIST_LEXICON = [
    ('wachsen', 'wachsen'),
    ('sterckt', 'sterckt'),
    ('gocciola', 'gocciola'),
    ('stechen', 'stechen'),
    ('weiß', 'weiß'),
    ('фенхель', 'feniculi'), ('foeniculum', 'feniculi'),
    ('валериан', 'valeriane'), ('valeriana', 'valeriane'),
    ('горичник', 'peucedani'), ('peucedanum', 'peucedani'),
    ('squilla', 'squille'),
    ('citri', 'citri'),
    ('acidule', 'acidule'), ('acetosis', 'aceti'),
    ('holcz', 'holcz'),
    ('купорос', 'vitrioli'), ('vitriolum', 'vitrioli'),
    ('salcze', 'salcze'), ('salsa', 'salis'),
    ('casei', 'seri casei'),
    ('calce', 'calce'),
    ('alcole', 'alcole'),
    ('камень', 'contra calculum'), ('calculum', 'contra calculum'),
    ('желудок', 'pro stomacho'), ('stomach', 'pro stomacho'),
    ('collirijs', 'in collirijs'),
    ('ulcera', 'ad ulcera'),
    ('süchtig', 'contra ydropisim'),
    ('pessario', 'in pessario'),
    ('quintin', 'j quintin'),
    ('лот', 'j lot'),
    ('ters', 'tertia pars'),
    ('liquor', 'liquor'),
    ('возьми', 'Recipe'), ('recipe', 'Recipe'),
    ('корень', 'radicem'), ('radix', 'radicem'),
    ('цветок', 'flores'), ('цвет', 'flores'), ('flos', 'flores'),
    ('лист', 'folia'), ('folium', 'folia'),
    ('трава', 'herbam'), ('herba', 'herbam'), ('раст_', 'herbe'),
    ('сбор', 'species'), ('species', 'species'),
    ('порошок', 'pulverem'), ('pulvis', 'pulverem'), ('порошок_вещ', 'pulveris'),
    ('отвар', 'decoctionem'), ('decoctio', 'decoctionem'),
    ('настой', 'infusionem'),
    ('жидкость', 'aquam'), ('воде', 'in aqua'), ('вода', 'aquam'), ('aqua', 'aquam'), ('раствор_среда', 'liquoris'),
    ('кипяти', 'bulliat'), ('кипячён', 'ebullita'), ('bulliat', 'bulliat'),
    ('вари', 'coque'), ('варён', 'cocta'), ('coque', 'coque'),
    ('смешай', 'misce'), ('смесь', 'mixtura'), ('misce', 'misce'),
    ('разотри', 'tere'), ('растереть', 'tere'), ('tere', 'tere'),
    ('влей', 'infunde'), ('дай_жидкость', 'da liquorem'),
    ('добавь', 'adde'), ('дай_в', 'da in'), ('adde', 'adde'),
    ('котёл', 'in ollam'), ('olla', 'in ollam'),
    ('сосуд', 'in vas'), ('vas', 'in vas'), ('бане', 'in balneo'),
    ('мелко_чист', 'subtiliter'), ('subtiliter', 'subtiliter'),
    ('сухой_тепл', 'calide et sicce'), ('calid', 'calide'),
    ('хорошо', 'bene'), ('bene', 'bene'),
    ('готово', 'fiat'), ('fiat', 'fiat'), ('мера_итог', 'fiat'), ('доза_итог', 'pondus'),
    ('часть', 'partem'), ('pars', 'partem'),
    ('вещество', 'substantiam'), ('subst', 'substantiam'),
    ('и_', 'et'), ('и/', 'et'), ('с_', 'cum'), ('также', 'item'),
]

PREDICATE_TERMS = {
    'wachsen': 'Растёт эта трава',
    'sterckt': 'Этот состав укрепляет силы',
    'gocciola': 'Жидкость стекает по каплям',
    'stechen': 'Это колючее растение',
    'weiß': 'Это белое растение',
}

SPECIAL_TERMS = [
    ('фенхель', 'фенхель'), ('foeniculum', 'фенхель'),
    ('валериан', 'валериану'), ('valeriana', 'валериану'),
    ('горичник', 'горичник'), ('peucedanum', 'горичник'),
    ('squilla', 'морской лук'),
    ('citri', 'цитрон'),
    ('acidule', 'щавель'), ('acetosis', 'кислый уксусный состав'),
    ('holcz', 'древесину (кору)'),
    ('купорос', 'купорос'), ('vitriolum', 'купорос'),
    ('salcze', 'соль'), ('salsa', 'соляной рассол'),
    ('casei', 'молочную сыворотку'),
    ('calce', 'негашёную известь'),
    ('alcole', 'тонкий ректифицированный дистиллят (спирт)'),
    ('камень', 'средство от камня'), ('calculum', 'средство от камня'),
    ('желудок', 'средство для желудка'), ('stomach', 'средство для желудка'),
    ('collirijs', 'глазные примочки (коллирий)'),
    ('ulcera', 'средство для заживления язв'),
    ('süchtig', 'средство от водянки'),
    ('pessario', 'женское лекарство (пессарий)'),
    ('quintin', 'в дозе 1 квинтин (1/4 лота)'),
    ('лот', 'в дозе 1 лот'),
    ('ters', 'третьей частью'),
    ('liquor', 'жидкую вытяжку'),
]

INSTRUMENTAL_FLUIDS = {
    'вода': 'водой',
    'отвар': 'отваром',
    'настой': 'настоем',
}

OPENERS = ['Возьми ', 'Затем добавь ', 'После этого возьми ', 'Далее введи ', 'Соедини ']
FINAL_OPENERS = ['В завершение возьми ', 'Наконец, добавь ']

def reconstruct_historical_line(v134_toks):
    """Формирует реконструированную строку на средневековой фармакопейной латыни/немецком."""
    words = []
    for tok in v134_toks:
        low = tok.lower()
        matched = None
        for key, lat_de in HIST_LEXICON:
            if key in low:
                matched = lat_de
                break
        if matched:
            if not words or words[-1] != matched:
                words.append(matched)
        else:
            words.append('[rem]')
    if not words:
        return ''
    line_str = ' '.join(words)
    return line_str[0].upper() + line_str[1:] + '.'

def map_token_to_role(tok):
    low = tok.lower()
    for pkey, pphrase in PREDICATE_TERMS.items():
        if pkey in low:
            return ('PRED', pphrase)
    for key, ru_phrase in SPECIAL_TERMS:
        if key in low:
            return ('SPEC', ru_phrase)
    if any(k in low for k in ('возьми', 'recipe', 'accipe')):
        return ('TAKE', 'возьми')
    if any(k in low for k in ('корень', 'radix')):
        return ('INGR', 'корень')
    if any(k in low for k in ('цветок', 'цвет', 'flos', 'flores')):
        return ('INGR', 'цветки')
    if any(k in low for k in ('лист', 'folium')):
        return ('INGR', 'листья')
    if any(k in low for k in ('трава', 'herba', 'раст_компонент', 'раст_субст')):
        return ('INGR', 'траву')
    if any(k in low for k in ('сбор', 'species')):
        return ('INGR', 'лекарственный сбор')
    if any(k in low for k in ('порошок', 'pulvis', 'порошок_вещ')):
        return ('INGR', 'порошок')
    if any(k in low for k in ('отвар', 'decoctio')):
        return ('FLUID', 'отвар')
    if any(k in low for k in ('настой',)):
        return ('FLUID', 'настой')
    if any(k in low for k in ('жидкость', 'воде', 'вода', 'aqua', 'раствор_среда')):
        return ('FLUID', 'вода')
    if any(k in low for k in ('кипяти', 'кипячён', 'bulliat')):
        return ('BOIL', 'прокипяти на сильном огне')
    if any(k in low for k in ('вари', 'варён', 'coque')):
        return ('COOK', 'провари')
    if any(k in low for k in ('смешай', 'смесь', 'misce')):
        return ('MIX', 'смешай')
    if any(k in low for k in ('разотри', 'растереть', 'tere')):
        return ('GRIND', 'разотри')
    if any(k in low for k in ('влей', 'дай_жидкость')):
        return ('POUR', 'влей')
    if any(k in low for k in ('добавь', 'дай_в', 'adde')):
        return ('ADD', 'добавь')
    if any(k in low for k in ('котёл', 'olla')):
        return ('VESSEL', 'в котле')
    if any(k in low for k in ('сосуд', 'vas', 'бане', 'baln')):
        return ('VESSEL', 'в сосуде')
    if any(k in low for k in ('мелко_чист', 'subtiliter')):
        return ('QUAL', 'мелко и чисто')
    if any(k in low for k in ('сухой_тепл', 'calid')):
        return ('QUAL', 'тёплым и сухим')
    if any(k in low for k in ('хорошо', 'bene')):
        return ('QUAL', 'тщательно')
    if any(k in low for k in ('готово', 'fiat', 'мера_итог', 'доза_итог')):
        return ('FIAT', 'до готовности')
    return ('CONN', '')

def render_single_label(v134_toks):
    items = []
    for t in v134_toks:
        role, val = map_token_to_role(t)
        if role in ('SPEC', 'INGR', 'FLUID'):
            nom = {
                'траву': 'трава',
                'валериану': 'валериана',
                'древесину (кору)': 'древесина (кора)'
            }.get(val, val)
            if nom not in items:
                items.append(nom)
        elif role == 'VESSEL':
            v = 'сосуд' if 'сосуд' in val else 'котёл'
            if v not in items:
                items.append(v)
        elif role in ('COOK', 'BOIL'):
            if 'варёный состав' not in items:
                items.append('варёный состав')
        elif role == 'MIX':
            if 'смешанный состав' not in items:
                items.append('смешанный состав')
        elif role == 'GRIND':
            if 'измельчённое сырьё' not in items:
                items.append('измельчённое сырьё')
        elif role == 'QUAL':
            if val not in items:
                items.append(val)
        elif role == 'FIAT':
            if 'готовая форма' not in items:
                items.append('готовая форма')
    return ', '.join(items) if items else 'аптекарский знак / пометка'

def synthesize_prose(v134_tokens):
    clauses = []
    cur_preds, cur_ingr, cur_specs, cur_fluids, cur_actions, cur_vessels, cur_quals = [], [], [], [], [], [], []
    has_take = False
    has_fiat = False

    def flush_clause(is_last=False):
        nonlocal cur_preds, cur_ingr, cur_specs, cur_fluids, cur_actions, cur_vessels, cur_quals, has_take, has_fiat
        if cur_preds:
            for pr in dict.fromkeys(cur_preds):
                clauses.append(pr + '.')
            cur_preds = []
        if not (cur_ingr or cur_specs or cur_fluids or cur_actions or cur_vessels or has_fiat):
            return

        parts = []
        objs = list(dict.fromkeys(cur_specs + cur_ingr))
        fls = list(dict.fromkeys(cur_fluids))
        acts = list(dict.fromkeys(cur_actions))
        quals = list(dict.fromkeys(cur_quals))
        vess = list(dict.fromkeys(cur_vessels))

        if has_take or len(clauses) == 0:
            opener = 'Возьми '
        elif is_last and len(clauses) >= 2:
            opener = FINAL_OPENERS[len(clauses) % len(FINAL_OPENERS)]
        else:
            opener = OPENERS[len(clauses) % len(OPENERS)]

        if objs:
            obj_str = objs[0] if len(objs) == 1 else f'{", ".join(objs[:-1])} и {objs[-1]}'
            parts.append(f'{opener}{obj_str}')
            if fls:
                inst_fls = [INSTRUMENTAL_FLUIDS.get(f, f) for f in fls]
                parts.append(f'залей {" и ".join(inst_fls)}')
        elif fls:
            acc_fls = ['воду' if f == 'вода' else f for f in fls]
            fl_opener = 'Возьми ' if len(clauses) == 0 else 'Влей '
            parts.append(f'{fl_opener}{" и ".join(acc_fls)}')

        if acts:
            act_str = acts[0] if len(acts) == 1 else f'{", ".join(acts[:-1])} и {acts[-1]}'
            if vess:
                act_str += f' {vess[0]}'
            if quals:
                act_str += f' {quals[0]}'
            parts.append(act_str)
        elif vess:
            v_acc = vess[0].replace('в котле', 'в котёл').replace('в сосуде', 'в сосуд')
            parts.append(f'помести {v_acc}')

        if has_fiat:
            if parts:
                parts.append('доведи состав до готовности')
            elif not clauses or not clauses[-1].endswith('до готовности.'):
                parts.append('Доведи состав до готовности')

        sent = ', '.join(parts)
        if sent:
            sent = sent[0].upper() + sent[1:] + '.'
            if not clauses or clauses[-1] != sent:
                clauses.append(sent)

        cur_ingr, cur_specs, cur_fluids, cur_actions, cur_vessels, cur_quals = [], [], [], [], [], []
        has_take = False
        has_fiat = False

    for idx, tok in enumerate(v134_tokens):
        role, val = map_token_to_role(tok)
        if role == 'PRED':
            cur_preds.append(val)
        elif role == 'TAKE':
            if cur_ingr or cur_actions:
                flush_clause()
            has_take = True
        elif role == 'SPEC':
            cur_specs.append(val)
        elif role == 'INGR':
            cur_ingr.append(val)
        elif role == 'FLUID':
            cur_fluids.append(val)
        elif role in ('COOK', 'BOIL', 'MIX', 'GRIND', 'POUR', 'ADD'):
            cur_actions.append(val)
        elif role == 'VESSEL':
            cur_vessels.append(val)
        elif role == 'QUAL':
            cur_quals.append(val)
        elif role == 'FIAT':
            has_fiat = True
            flush_clause(is_last=(idx >= len(v134_tokens) - 3))

        if len(cur_actions) >= 2 and (cur_ingr or cur_fluids):
            flush_clause()

    flush_clause(is_last=True)
    return ' '.join(clauses) if clauses else 'Краткая пометка.'

def section_ru(fnum):
    if fnum <= 66: return 'Раздел I. Травник (Ботаника и экстракция)'
    if fnum <= 73: return 'Раздел II. Космология и Зодиакальный календарь'
    if fnum <= 84: return 'Раздел III. Бальнеология и перегонные кубы'
    if fnum <= 86: return 'Раздел IV. Схема 9-камерной ректификации (Розетки)'
    if fnum <= 102: return 'Раздел V. Аптекарские формы и ингредиенты'
    return 'Раздел VI. Сводные производственные рецепты'

def main():
    eva_lines = {}
    with open(ZL, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            if line.strip().startswith('#'):
                continue
            m = re.match(r'^<([^>]+)>\s*(.*)$', line)
            if not m or '.' not in m.group(1):
                continue
            loc, rest = m.groups()
            clean = re.sub(r'<!.*?>|<[^>]*>', '', rest).strip()
            if clean:
                eva_lines[loc.split(',')[0]] = clean

    raw_v134 = V134.read_text(encoding='utf-8', errors='ignore').splitlines()

    paragraphs = []
    cur = None

    def save_para():
        nonlocal cur
        if not cur:
            return
        avg_toks = len(cur['v134_toks']) / max(cur['lines'], 1)
        is_label_block = cur['is_label'] or (avg_toks <= 2.2 and cur['lines'] <= 8)

        if is_label_block:
            lbl_parts = []
            for idx, (ew_line, vt_line) in enumerate(cur['line_pairs'], 1):
                desc = render_single_label(vt_line)
                lbl_parts.append(f'{idx}) {desc} [{ew_line}]')
            ru_text = 'Подписи к иллюстрациям / диаграмме: ' + '; '.join(lbl_parts) + '.'
        else:
            ru_text = synthesize_prose(cur['v134_toks'])

        hist_lines = [reconstruct_historical_line(vt_line) for _, vt_line in cur['line_pairs']]
        hist_text = ' '.join(h for h in hist_lines if h)

        paragraphs.append({
            'id': len(paragraphs) + 1,
            'folio': cur['fol'],
            'fnum': cur['fnum'],
            'section': section_ru(cur['fnum']),
            'start_locus': cur['start'],
            'line_count': cur['lines'],
            'is_label_block': is_label_block,
            'eva_original': ' '.join(cur['eva_chunks']),
            'v134_gloss': ' '.join(cur['v134_toks']),
            'historical_text': hist_text,
            'russian_prose': ru_text,
        })
        cur = None

    for line in raw_v134:
        m = re.match(r'^(f(\d+)[rv]\d*\.\S+)\s+(?:\[([^\]]+)\]:\s*)?(.*)$', line.rstrip())
        if not m:
            continue
        loc_full, fnum_s, tag, content = m.groups()
        loc_base = loc_full.split(',')[0]
        fol = loc_base.split('.')[0]
        fnum = int(fnum_s)
        is_new = any(k in loc_full for k in ('@P0', '*P0', '=P0', '@L0', '@Ri', '@Ro', '@Lz', '@Cc'))
        is_lbl = any(x in loc_full for x in ('@L', '@R', '@C', '*L'))

        if cur is None or cur['fol'] != fol or is_new or (cur['is_label'] != is_lbl):
            save_para()
            cur = {
                'fol': fol, 'fnum': fnum, 'start': loc_base, 'lines': 0,
                'is_label': is_lbl, 'eva_chunks': [], 'v134_toks': [], 'line_pairs': []
            }

        cur['lines'] += 1
        ew_s = eva_lines.get(loc_base, '')
        if ew_s:
            cur['eva_chunks'].append(ew_s)
        vt_list = content.split()
        cur['v134_toks'].extend(vt_list)
        cur['line_pairs'].append((ew_s, vt_list))

    save_para()

    txt_lines = [
        '=' * 96,
        '  МАНУСКРИПТ ВОЙНИЧА (MS 408) — ЧЕТЫРЁХКОЛОНОЧНОЕ АКАДЕМИЧЕСКОЕ ИЗДАНИЕ (V165)',
        '  Покрытие корпуса: 100.000% (38,266 / 38,266 токенов) | Падуя — Ульм — Аугсбург (XV в.)',
        '=' * 96,
    ]
    last_sec = None
    rows_html = []

    for p in paragraphs:
        if p['section'] != last_sec:
            last_sec = p['section']
            txt_lines.append('\n' + '#' * 96)
            txt_lines.append(f'  {last_sec}')
            txt_lines.append('#' * 96)
        txt_lines.append(f'\n[{p["folio"]} | {p["start_locus"]} | {p["line_count"]} строк]')
        txt_lines.append(f'1. РУССКИЙ ТЕКСТ     : {p["russian_prose"]}')
        txt_lines.append(f'2. ЛАТЫНЬ / ВЕРХ.НЕМ : {p["historical_text"][:180]}' + ('...' if len(p['historical_text']) > 180 else ''))
        txt_lines.append(f'3. МОРФО-РАЗБОР V134 : {p["v134_gloss"][:180]}' + ('...' if len(p['v134_gloss']) > 180 else ''))
        txt_lines.append(f'4. ОРИГИНАЛ EVA      : {p["eva_original"][:180]}' + ('...' if len(p['eva_original']) > 180 else ''))

        sec_attr = html.escape(p['section'])
        kind_badge = '<span class="lbl-badge">Подписи к рисункам</span>' if p['is_label_block'] else ''
        rows_html.append(f"""
        <div class="card" data-sec="{sec_attr}">
          <div class="card-head">
            <span class="folio">{html.escape(p['folio'])}</span>
            <span class="locus">{html.escape(p['start_locus'])} ({p['line_count']} строк)</span>
            {kind_badge}
            <span class="sec-badge">{sec_attr}</span>
          </div>
          <div class="grid4">
            <div class="col col-ru">
              <div class="col-lbl">1. Связный русский текст (рецептурная реконструкция)</div>
              <div class="ru-text">{html.escape(p['russian_prose'])}</div>
            </div>
            <div class="col col-hist">
              <div class="col-lbl">2. Реконструированный текст XV в. (Латынь / Верхненемецкий)</div>
              <div class="hist-text">{html.escape(p['historical_text'])}</div>
            </div>
            <div class="col col-proto">
              <div class="col-lbl">3. Морфолого-лексический разбор (100% V134)</div>
              <div>{html.escape(p['v134_gloss'])}</div>
            </div>
            <div class="col col-eva">
              <div class="col-lbl">4. Оригинальная транскрипция (EVA / ZL)</div>
              <div>{html.escape(p['eva_original'])}</div>
            </div>
          </div>
        </div>""")

    OUT_TXT.write_text('\n'.join(txt_lines), encoding='utf-8')

    html_doc = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Манускрипт Войнича (MS 408) — Четырёхколоночное издание (V165)</title>
<style>
  body {{ font-family: 'Segoe UI', Georgia, serif; background: #f4efe6; color: #221d18; margin: 0; padding: 0; }}
  header {{ background: #2c2219; color: #f6efe2; padding: 18px 28px; position: sticky; top: 0; z-index: 10; box-shadow: 0 2px 8px rgba(0,0,0,0.25); }}
  header h1 {{ margin: 0 0 6px 0; font-size: 19px; }}
  header p {{ margin: 0 0 12px 0; font-size: 13px; color: #d5c7b2; }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
  select, input, button {{ padding: 6px 10px; border-radius: 5px; border: 1px solid #6b5642; font-size: 12.5px; }}
  button {{ background: #4a3828; color: #fff; cursor: pointer; }}
  button:hover {{ background: #634b36; }}
  button.active-off {{ background: #7a2e1d; opacity: 0.8; }}
  .container {{ max-width: 1720px; margin: 18px auto; padding: 0 18px; }}
  .card {{ background: #fffdf9; border: 1px solid #dcd0be; border-radius: 8px; margin-bottom: 16px; padding: 14px 16px; box-shadow: 0 1px 4px rgba(0,0,0,0.06); }}
  .card-head {{ display: flex; gap: 10px; align-items: center; border-bottom: 1px solid #ebe1d1; padding-bottom: 8px; margin-bottom: 10px; }}
  .folio {{ font-weight: bold; font-size: 16px; color: #7a2e1d; }}
  .locus {{ font-size: 12px; color: #6e6254; }}
  .lbl-badge {{ font-size: 11px; background: #e3ece5; color: #2d4f36; padding: 2px 7px; border-radius: 4px; font-weight: bold; }}
  .sec-badge {{ margin-left: auto; font-size: 12px; background: #efe6d5; padding: 2px 8px; border-radius: 4px; color: #4d3d2e; }}
  .grid4 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 14px; }}
  .col {{ padding: 8px 10px; border-radius: 6px; }}
  .col-ru {{ background: #fbf8f1; border-left: 3px solid #7a2e1d; }}
  .col-hist {{ background: #f8f5ed; border-left: 3px solid #9c6b25; font-style: italic; color: #3a2d1c; }}
  .col-proto {{ background: #f6f4ef; border-left: 3px solid #4d6b53; font-size: 12px; color: #2f3b32; }}
  .col-eva {{ background: #f3f1ed; border-left: 3px solid #596275; font-family: Consolas, monospace; font-size: 11.5px; color: #363c47; word-break: break-word; }}
  .col-lbl {{ font-size: 10.5px; text-transform: uppercase; letter-spacing: 0.4px; color: #7d6f5f; margin-bottom: 6px; font-weight: bold; font-style: normal; }}
  .ru-text {{ font-size: 14.5px; line-height: 1.55; }}
  .hist-text {{ font-size: 13.5px; line-height: 1.5; }}
  body.hide-hist .col-hist {{ display: none; }}
  body.hide-proto .col-proto {{ display: none; }}
  body.hide-eva .col-eva {{ display: none; }}
</style>
</head>
<body>
<header>
  <h1>Манускрипт Войнича (MS 408) — Четырёхколоночное издание (V165)</h1>
  <p>100.000% покрытие (38 266 / 38 266 токенов) • Падуя — Ульм — Аугсбург (ок. 1440–1485 гг.) • 4 параллельных слоя</p>
  <div class="controls">
    <select id="secFilter" onchange="filterCards()">
      <option value="ALL">Все разделы рукописи</option>
      <option value="Раздел I. Травник (Ботаника и экстракция)">Раздел I. Травник</option>
      <option value="Раздел II. Космология и Зодиакальный календарь">Раздел II. Космология и Зодиак</option>
      <option value="Раздел III. Бальнеология и перегонные кубы">Раздел III. Бальнеология</option>
      <option value="Раздел IV. Схема 9-камерной ректификации (Розетки)">Раздел IV. Розетки (9 кубов)</option>
      <option value="Раздел V. Аптекарские формы и ингредиенты">Раздел V. Аптека</option>
      <option value="Раздел VI. Сводные производственные рецепты">Раздел VI. Сводные рецепты</option>
    </select>
    <input type="text" id="searchBox" oninput="filterCards()" placeholder="Поиск по листу (f1r, f89v1, f108v) или слову...">
    <button onclick="toggleCol('hide-hist', this)">2. Латынь / Верх.нем.</button>
    <button onclick="toggleCol('hide-proto', this)">3. Морфо-разбор</button>
    <button onclick="toggleCol('hide-eva', this)">4. Оригинал EVA</button>
  </div>
</header>
<div class="container">
  {''.join(rows_html)}
</div>
<script>
function toggleCol(cls, btn) {{
  document.body.classList.toggle(cls);
  btn.classList.toggle('active-off');
}}
function filterCards() {{
  const sec = document.getElementById('secFilter').value;
  const q = document.getElementById('searchBox').value.toLowerCase();
  document.querySelectorAll('.card').forEach(c => {{
    const matchSec = (sec === 'ALL' || c.dataset.sec === sec);
    const matchQ = (!q || c.innerText.toLowerCase().includes(q));
    c.style.display = (matchSec && matchQ) ? '' : 'none';
  }});
}}
</script>
</body>
</html>"""

    OUT_HTML.write_text(html_doc, encoding='utf-8')
    print('=' * 88)
    print('  V165 — FOUR-COLUMN HISTORICAL & RUSSIAN BOOK BUILT SUCCESSFULLY!')
    print(f'  1. Interactive 4-column HTML book : {OUT_HTML}')
    print(f'  2. Full 4-layer text edition      : {OUT_TXT}')
    print('=' * 88)

if __name__ == '__main__':
    main()  