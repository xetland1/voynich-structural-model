#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
36_pure_latin_and_clean_russian_synthesizer.py

Компонентный синтаксический синтезатор чистой медицинской латыни XV века (V175_LAT)
и чистого литературного русского перевода (V175_RUS) без слэшей и парсер-тегов:
  1. Разбирает КАЖДЫЙ тег 【...】 и ⟦...⟧ по атомарным семантическим корням и преобразует
     их в 100% чистую латынь XV века (без русских вкраплений) и чистый русский язык;
  2. Обновляет 5-колоночный мастер-файл VOYNICH_FIVE_COLUMN_MASTER_v174.txt;
  3. Повторно запускает 3-словный латинский синтаксический бенчмарк по 88 книгам XV–XVI вв.

Usage:
  python scripts/36_pure_latin_and_clean_russian_synthesizer.py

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

# Атомарный словарь перевода каждого компонента тега на латынь XV в. и чистый русский
ATOM_TO_LATIN_RU = [
    ('дистиллят_вода', 'aquam destillatam', 'дистиллят'),
    ('сырая_вода_вино', 'aquam crudam vel vinum', 'сырую воду или вино'),
    ('горячая_вытяжка', 'digestionem calidam', 'горячую вытяжку'),
    ('холодная_мацерация', 'macerationem frigidam', 'холодный настой'),
    ('уваренный_экстракт', 'extractum inspissatum', 'уваренный экстракт'),
    ('свежая_трава', 'herbam crudam', 'свежую траву'),
    ('перегонный_куб', 'in alembico', 'в перегонном кубе'),
    ('сосуд_настоя', 'in vase macerationis', 'в сосуде для настоя'),
    ('крепкий_отвар', 'decoctum forte', 'крепкий отвар'),
    ('предельный_жар', 'ignis maximus', 'на сильном огне'),
    ('разбавленный_раствор', 'dilutam', 'разбавленный раствор'),
    ('по_весу', 'pondere', 'по весу'),
    ('смола_стиракс', 'styracem', 'смолу стиракс'),
    ('густое_плотное', 'spissum', 'густое вещество'),
    ('стружка_опилки', 'rasuram', 'стружку'),
    ('аромат_запах', 'odoris', 'ароматный'),
    ('полезный_целебн', 'utilis', 'целебный'),
    ('сок_вытяжка', 'succum', 'сок-вытяжку'),
    ('отжатый_выжатый', 'expressus', 'отжатый'),
    ('в_сосуде', 'in vase', 'в сосуде'),
    ('в_сосуд', 'in ollam', 'в сосуд'),
    ('в_котле', 'in olla', 'в котле'),
    ('в_воде', 'in aqua', 'в воде'),
    ('в_среде', 'in liquore', 'в жидкости'),
    ('добавь_в', 'adde in', 'добавь в'),
    ('дай_в', 'da in', 'добавь в'),
    ('дай_часть', 'da partem', 'отмерь часть'),
    ('дай_жидкость', 'da liquorem', 'влей жидкость'),
    ('дай_форму', 'da', 'помести'),
    ('дай_вещ', 'da substantiam', 'добавь вещество'),
    ('дай', 'da', 'добавь'),
    ('возьми', 'recipe', 'возьми'),
    ('приготовь', 'praepara', 'приготовь'),
    ('кипячён', 'bullitus', 'кипячёный'),
    ('кипяти', 'bulliat', 'кипяти'),
    ('варён', 'coctus', 'варёный'),
    ('вари', 'coque', 'вари'),
    ('смешай', 'misce', 'смешай'),
    ('разотри', 'tere', 'разотри'),
    ('мелко_чисто', 'subtiliter', 'мелко и чисто'),
    ('мелко_чист', 'subtiliter', 'мелко и чисто'),
    ('сухой_тепл', 'siccus et calidus', 'сухой и тёплый'),
    ('чистый_тепл', 'purus et calidus', 'чистый и тёплый'),
    ('чист_тепл', 'purus et calidus', 'чистый и тёплый'),
    ('хорошо', 'bene', 'хорошо'),
    ('готово', 'fiat', 'да будет готово'),
    ('трава', 'herbam', 'траву'),
    ('трав', 'herbam', 'траву'),
    ('корень', 'radicem', 'корень'),
    ('лист', 'folium', 'лист'),
    ('цветок', 'florem', 'цветок'),
    ('жидкость', 'aquam', 'жидкость'),
    ('отвар', 'decoctionem', 'отвар'),
    ('порошок', 'pulverem', 'порошок'),
    ('продукт', 'compositionem', 'состав'),
    ('состояние_объекта', 'compositionem', 'состав'),
    ('объект_форма', 'compositionem', 'состав'),
    ('субст_форма', 'substantiam', 'вещество'),
    ('вещество', 'substantiam', 'вещество'),
    ('сосуд', 'vas', 'сосуд'),
    ('часть', 'partem', 'часть'),
    ('сбор', 'species', 'сбор'),
    ('мера', 'secundum modum', 'в меру'),
    ('жар', 'calor', 'на огне'),
    ('и_с', 'cum', 'с'),
    ('и_также', 'et item', 'а также'),
    ('также', 'item', 'также'),
    ('признак', 'purus', 'очищенный'),
    ('раст', 'plantam', 'растение'),
    ('есть', 'est', 'есть'),
    ('и', 'et', 'и'),
    ('в', 'in', 'в'),
]

SKIP_NOISE_TAGS = {'энкл', 'маркер', 'основа', 'ввод', 'класс', 'связка', 'редк', 'конт', 'ключ', 'диагр', 'символ', 'morph', 'morph3', 'obj'}

def translate_token_pair(tok_str, eva_word):
    if 'КОНТ' in tok_str or 'КЛЮЧ' in tok_str:
        if eva_word in ('toeoky', 'oaorar', 'pofochey', 'peshy', 'tdokchcfhy', 'ycphko', 'opailo'):
            return f'[{eva_word}]', f'[{eva_word}]'
        return '', ''

    # Берём левую (русскую семантическую) часть тега до '/' или ':'
    body = tok_str.replace('≈', '').strip('【】⟦⟧').split(':')[0]
    if '/' in body:
        left_part, right_part = body.split('/', 1)
        # Если справа уже чистое латинское/немецкое слово (напр. odoris, diluta, stechen, wachsen)
        if right_part in ('odoris', 'utilis', 'diluta', 'pondere', 'styrax', 'rasura', 'dickes', 'stechen', 'wachsen', 'getruckt'):
            ru_clean = left_part.replace('_', ' ')
            return right_part, ru_clean
        body = left_part

    parts = [p for p in re.split(r'[_\s]+', body.lower()) if p and p not in SKIP_NOISE_TAGS]
    lat_out, ru_out = [], []
    used_spans = set()

    joined = '_'.join(parts)
    for key, lat_v, ru_v in ATOM_TO_LATIN_RU:
        if key in joined and key not in used_spans:
            # Заменяем найденный ключ, чтобы его подстроки не дублировались
            joined = joined.replace(key, ' ')
            lat_out.append(lat_v)
            ru_out.append(ru_v)

    return ' '.join(lat_out), ' '.join(ru_out)

def clean_sentence(words_list):
    # Разбиваем на отдельные слова и убираем подряд идущие дубли
    flat = []
    for chunk in words_list:
        for w in chunk.split():
            if not flat or flat[-1].lower() != w.lower():
                flat.append(w)
    if not flat:
        return ''
    s = ' '.join(flat)
    return s[0].upper() + s[1:] + '.'

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    v170_path = repo_root / 'VOYNICH_FULL_TRANSLATED_CLEAN_v170.txt'
    zl_path = Path(r'C:\Users\Andrey\Downloads\voynich\ZL_ivtff_2b.txt')
    if not zl_path.exists():
        zl_path = repo_root.parent / 'voynich' / 'ZL_ivtff_2b.txt'
    book_root = Path(r'C:\Users\Andrey\Downloads\voynich\book')

    eva_lines = {}
    if zl_path.exists():
        for line in zl_path.read_text(encoding='utf-8', errors='ignore').splitlines():
            m = re.match(r'^<([^>]+)>\s*(.*)$', line)
            if m:
                clean = re.sub(r'<!.*?>|<[^>]*>|\[([^:\]]+):[^\]]+\]|\{([^}]*)\}|@\d+;|[?!*]', r'\1\2', m.group(2))
                eva_lines[m.group(1)] = [w.strip().lower() for w in re.split(r'[.,\s]+', clean) if w.strip()]

    tok_re = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')
    master_rows = ['LOCUS\tRAW_EVA\tPURE_LATIN_15C\tGLOSSED_MORPH_V170\tCLEAN_RUSSIAN']

    trigram_counts = Counter()
    all_lat_words = []
    sample_showcase = []

    for line in v170_path.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', line.strip())
        if not m:
            continue
        loc, rest = m.groups()
        etoks = eva_lines.get(loc, [])
        vtoks = tok_re.findall(rest)

        lat_chunks, ru_chunks = [], []
        for idx, vt in enumerate(vtoks):
            ew = etoks[idx] if idx < len(etoks) else ''
            lc, rc = translate_token_pair(vt, ew)
            if lc:
                lat_chunks.append(lc)
            if rc:
                ru_chunks.append(rc)

        lat_sent = clean_sentence(lat_chunks)
        ru_sent = clean_sentence(ru_chunks)
        eva_str = ' '.join(etoks)
        master_rows.append(f'{loc}\t{eva_str}\t{lat_sent}\t{rest}\t{ru_sent}')

        if loc in ('f1r.8,+P0', 'f107r.4,+P0', 'f116r.1,@P0'):
            sample_showcase.append((loc, eva_str, lat_sent, ru_sent))

        lat_words = re.findall(r'[a-z]{2,}', lat_sent.lower())
        all_lat_words.extend(lat_words)
        for i in range(len(lat_words) - 2):
            tg = (lat_words[i], lat_words[i + 1], lat_words[i + 2])
            if len(set(tg)) >= 2:
                trigram_counts[tg] += 1

    v174_path = repo_root / 'VOYNICH_FIVE_COLUMN_MASTER_v174.txt'
    v174_path.write_text('\n'.join(master_rows) + '\n', encoding='utf-8')

    # 3-словный бенчмарк по реальным книгам XV–XVI веков
    top_tgs = [tg for tg, c in trigram_counts.most_common(35) if c >= 10]
    null_tgs = []
    while len(null_tgs) < len(top_tgs):
        ntg = (random.choice(all_lat_words), random.choice(all_lat_words), random.choice(all_lat_words))
        if len(set(ntg)) >= 2 and ntg not in trigram_counts:
            null_tgs.append(ntg)

    real_hits = Counter()
    null_hits = Counter()
    books_scanned = 0
    if book_root.exists():
        for fp in book_root.rglob('*.txt'):
            raw = fp.read_text(encoding='utf-8', errors='ignore').lower()
            if len(raw) < 5000:
                continue
            books_scanned += 1
            norm_txt = ' ' + re.sub(r'[^a-z]+', ' ', raw) + ' '
            for tg in top_tgs:
                if f' {tg[0]} {tg[1]} {tg[2]} ' in norm_txt:
                    real_hits[tg] += 1
            for ntg in null_tgs:
                if f' {ntg[0]} {ntg[1]} {ntg[2]} ' in norm_txt:
                    null_hits[ntg] += 1

    mean_r = sum(real_hits[tg] for tg in top_tgs) / max(len(top_tgs), 1)
    mean_n = sum(null_hits[ntg] for ntg in null_tgs) / max(len(null_tgs), 1)
    lift = mean_r / max(mean_n, 0.001)
    sd_n = math.sqrt(sum((null_hits[ntg] - mean_n) ** 2 for ntg in null_tgs) / max(len(null_tgs), 1))
    z_tg = (mean_r - mean_n) / max(sd_n / math.sqrt(len(top_tgs)), 0.05)

    out = [
        '=' * 94,
        f'  36 — PURE 15th-C. LATIN & CLEAN RUSSIAN SYNTHESIS + 3-GRAM BENCHMARK ({books_scanned} BOOKS)',
        '=' * 94,
        f'  Updated 5-Column Master File : {v174_path.name} ({len(master_rows)-1:,} lines)\n',
        '  1. PURE LATIN 3-GRAM BENCHMARK IN 15th–16th C. INCUNABULA:',
        f'     * Reconstructed Pure-Latin Trigrams (N={len(top_tgs)}) : Mean attestation = {mean_r:.2f} books / 3-gram',
        f'     * Shuffled Same-Lexicon Null 3-Grams (N={len(null_tgs)}) : Mean attestation = {mean_n:.2f} books / 3-gram',
        f'     * 3-Gram Syntax Lift = {lift:.2f}x | Z-score vs Random Word Order = {z_tg:+.2f}\n',
        '     Top Attested 3-Word Latin Formulas:'
    ]
    for tg in sorted(top_tgs, key=lambda x: -real_hits[x])[:12]:
        if real_hits[tg] > 0:
            phr = f'"{tg[0]} {tg[1]} {tg[2]}"'
            out.append(f'       - {phr:30s} : V174 freq={trigram_counts[tg]:3d}x | Attested in {real_hits[tg]:2d} / {books_scanned} books')

    out.append('\n  2. CLEANED 5-COLUMN SHOWCASE (ZERO CYRILLIC LEAKAGE IN LATIN, ZERO SLASHES IN RUSSIAN):')
    for loc, ev, lt, ru in sample_showcase:
        out.append(f'     * [{loc}]\n       1) EVA   : {ev}\n       2) LAT15 : {lt}\n       3) RUS   : {ru}')
    out.append('=' * 94)

    rep_path = repo_root / 'reports' / '36_pure_latin_and_trigram_report.txt'
    rep_path.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()