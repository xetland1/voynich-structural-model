#!/usr/bin/env python3
"""literary_russian_v106.py —
Transforms the literal V92/V105 glosses into fluent, grammatically coherent Russian:
  1) Decomposes remaining multi-morpheme clusters (odaiiin, tsheed, cheod, dl, etc.)
  2) Reconstructs Russian prepositions between adjacent bare nouns ('лист жидкость' -> 'лист в жидкости')
  3) Collapses stacked auxiliary verbs ('дай смешай' -> 'добавь и смешай', 'возьми вари' -> 'возьми и свари')
  4) Fixes Russian gender/case agreements ('жидкость свежий' -> 'свежую жидкость')
Saves the complete fluent Russian text to VOYNICH_LITERARY_RUSSIAN_v106.txt.
Standard library only. Python 3.8+.
"""

import re
from pathlib import Path

BASE = Path(r'C:\Users\Andrey\Downloads\voynich')
V92_TRANS = BASE / 'VOYNICH_FULL_TRANSLATED_FINAL_v92.txt'
OUT_TXT = BASE / 'VOYNICH_LITERARY_RUSSIAN_v106.txt'

STOP_WORDS = {'есть', 'это', 'это в', 'частица', 'маркер', 'термин', 'основа', 'форма', 'объект', 'в'}

EXTRA_MORPHEMES = {
    'odaiiin': 'отвара', 'odaiin': 'отвара', 'cheod': 'прогретый',
    'tsheed': 'смешай и прогрей', 'dl': 'дай долю', 'ldo': 'в сосуд',
    'kos': 'в котёл', 'shod': 'смешай', 'ror': 'порошок', 'lr': 'жидкости',
    'ot': 'в сосуде', 'lo': 'в сосуд', 'da': 'дай', 'ry': 'возьми',
}

VERB_TRIGGERS = (
    'вари', 'свари', 'кипяти', 'смешай', 'разотри', 'приготовь', 'обработай',
    'очисти', 'добавь', 'возьми', 'влей', 'высуши', 'соедини', 'прогрей'
)

def resolve_comp(core, role):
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

def decode_subtoken(sp):
    raw_clean = sp.strip('()≈')
    if raw_clean.lower() in EXTRA_MORPHEMES:
        return EXTRA_MORPHEMES[raw_clean.lower()]

    clean_sp = sp.lstrip('≈')
    if clean_sp.startswith('【') and clean_sp.endswith('】'):
        t = clean_sp[1:-1].split('/')[0]
    elif clean_sp.startswith('⟦') and clean_sp.endswith('⟧'):
        parts = clean_sp[1:-1].split(':')
        t = resolve_comp(parts[0], parts[1] if len(parts) > 1 else 'STEM')
    elif clean_sp.startswith('⟨') and clean_sp.endswith('⟩'):
        parts = clean_sp[1:-1].split(':')
        pref = parts[0].replace('редк', '').replace('_', ' ').strip()
        r_map = {'SUBST': 'компонент', 'PROC': 'обработай', 'FLUID': 'жидкость', 'QUAL': 'очищенный', 'FIAT': 'готово'}
        t = f"{pref} {r_map.get(parts[1] if len(parts) > 1 else '', '')}".strip()
    else:
        return sp if len(sp) > 1 else ''

    t = re.sub(r'_(энкл|основа|форма|преф|маркер|частица)', '', t).replace('_', ' ').strip()
    rep = {
        'признак': 'свежий', 'призн': 'свежий', 'состояние объекта': 'нужного качества',
        'сухой тепл': 'сухой и тёплый', 'чистый тепл': 'чистый и тёплый', 'мелко чисто': 'мелко и чисто',
        'дай в': 'добавь в', 'дай часть': 'добавь часть', 'дай жидкость': 'влей жидкость',
        'дай вещ': 'добавь компонент', 'дай готово': 'готово', 'трав да': 'добавь траву',
        'раст': 'растение', 'вещ': 'вещество', 'цвет/сух': 'сухие цветки', 'и с': 'с',
        'в сосуде сост': 'в сосуде', 'в сосуде призн': 'в сосуде', 'в сосуде хорошо': 'хорошо в сосуде',
    }
    return rep.get(t, t)

def make_literary_russian(v92_body):
    chunks = []
    for tok in v92_body.split():
        for sp in tok.split('+'):
            txt = decode_subtoken(sp).strip()
            if txt and txt not in STOP_WORDS:
                chunks.append(txt)

    merged = []
    for w in chunks:
        if merged and merged[-1] == w:
            if any(v in w for v in ('вари', 'кипяти', 'разотри', 'смешай')):
                merged[-1] = f"{w} (многократно)"
            elif 'хорошо' in w:
                merged[-1] = "очень хорошо"
            continue
        merged.append(w)

    parts = []
    for idx, w in enumerate(merged):
        if w == 'готово':
            parts.append(" — готово.")
            continue
        is_verb = any(w.startswith(v) for v in VERB_TRIGGERS)
        punct = ", " if (idx > 0 and is_verb and not parts[-1].endswith(('— готово.', ','))) else (" " if idx > 0 else "")
        parts.append(punct + w)

    s = ''.join(parts).strip(' ,')
    if not s:
        return "(служебная строка)"

    # Syntactic & grammatical fluency rules for Russian pharmaceutical prose
    fluency_rules = [
        # 1. Collapse stacked auxiliary imperatives
        (r'\bлист/сосуд\b', 'лист'),
        (r'\bвещ жидкость\b', 'вещество с жидкостью'),
        (r'\bчист тепл\b', 'чистую и тёплую'),
        (r'\bдобавь и смешай,\s*смешай\b', 'добавь и тщательно смешай'),
        (r'\bсвари добавь и смешай\b', 'свари, добавь и смешай'),
        (r'\bкипяти обработай\b', 'кипяти и обработай'),
        (r'\bобработай дай\b', 'обработай в'),
        (r'\bдай сбор\b', 'добавь сбор'),
        (r'\bдай долю трава лист\b', 'дай долю травы и листа'),
        (r'\bхорошо траву с жидкостью лист\b', 'хорошо соедини траву и лист с жидкостью'),
        (r'\bдай смешай\b', 'добавь и смешай'),
        (r'\bдай вари\b', 'добавь и свари'),
        (r'\bдай обработай\b', 'обработай'),
        (r'\bвозьми вари смешай\b', 'возьми, свари и смешай'),
        (r'\bвозьми вари\b', 'возьми и свари'),
        (r'\bвозьми смешай\b', 'возьми и смешай'),
        (r'\bочисти свари\b', 'очисти и свари'),
        (r'\bсмешай в сосуде вари\b', 'смешай и провари в сосуде'),
        (r'\bразотри и вари\b', 'разотри и свари'),
        # 2. Reconstruct implicit prepositions between adjacent nouns
        (r'\bвещество жидкость\b', 'вещество в жидкости'),
        (r'\bлист жидкость\b', 'лист в жидкости'),
        (r'\bсбор жидкость\b', 'сбор с жидкостью'),
        (r'\bтрава жидкость\b', 'траву с жидкостью'),
        (r'\bкорень сосуд\b', 'корень в сосуде'),
        (r'\bлист сосуд\b', 'лист в сосуде'),
        (r'\bнастой в котле порошок\b', 'настой и порошок в котле'),
        (r'\bпорошок жидкость\b', 'порошок с жидкостью'),
        (r'\bотвар жидкость\b', 'отвар с жидкостью'),
        # 3. Fix gender, case & dangling prepositions
        (r'\bочищенный жидкость\b', 'очищенной жидкости'),
        (r'\bжидкость свежий\b', 'свежую жидкость'),
        (r'\bжидкость очищенный\b', 'очищенную жидкость'),
        (r'\bс свежий хорошо корень\b', 'со свежим корнем хорошо'),
        (r'\bс свежий\b', 'со свежим составом'),
        (r'\bк часть\b', 'к этой части'),
        (r'\bдай к порошок\b', 'добавь к порошку'),
        (r'\bдай это порошок\b', 'добавь этот порошок'),
        (r'\bв сосуд жидкость\b', 'в сосуд с жидкостью'),
        (r'\bв сосуде сухой часть жидкость\b', 'в сосуде сухую часть с жидкостью'),
        (r'\bв сосуде жидкость и жидкость сосуд сбор\b', 'в сосуде с жидкостью травяной сбор'),
        (r'\bдобавь в нужного качества\b', 'доведи до нужного качества'),
        (r'\bсмешай с,\s*', 'смешай, '),
        (r'\bдобавь компонент с$', 'добавь компонент'),
        (r'\bдобавь в,\s*', 'добавь в состав, '),
        (r'\bготово\s*$', '— готово.'),
        (r'\bготово\.\s+([а-яё])', lambda m: 'готово. ' + m.group(1).upper()),
        (r'(\bи\b|\bтакже\b|\bдай\b|\bс\b)[,\s]*$', ''),
        (r',\s*,', ','),
    ]
    for pat, repl in fluency_rules:
        s = re.sub(pat, repl, s, flags=re.IGNORECASE)

    s = s.strip(' ,')
    return (s[0].upper() + s[1:]) if s else "(служебная строка)"

def main():
    if not V92_TRANS.exists():
        print(f"[!] Файл {V92_TRANS} не найден.")
        return

    lines = V92_TRANS.read_text(encoding='utf-8', errors='ignore').splitlines()
    out = [
        "МАНУСКРИПТ ВОЙНИЧА (MS 408) — СВЯЗНЫЙ ЛИТЕРАТУРНО-ФАРМАКОПЕЙНЫЙ ПЕРЕВОД (V106)",
        "=" * 84, ""
    ]

    preview_f85 = []
    for ln in lines:
        m = re.match(r'^(f(\d+[rv]\d?)\.\S+)\s+\[([^\]]+)\]:\s+(.*)$', ln.strip())
        if not m:
            if ln.startswith(('ЧАСТЬ ', '=== ')):
                out.append("\n" + ln)
            continue
        locus, fol, tag, body = m.groups()
        fluent = make_literary_russian(body)
        lbl = "[ярлык] " if tag == '@L' else ""
        res_line = f"{locus:13s} | {lbl}{fluent}"
        out.append(res_line)
        if fol == '85r1' and len(preview_f85) < 17:
            preview_f85.append(res_line)

    OUT_TXT.write_text('\n'.join(out), encoding='utf-8')
    print("=" * 84)
    print("  V106 — FLUENT RUSSIAN ADAPTATION PREVIEW (FOLIO f85r1.1 - 17)")
    print("=" * 84)
    for p in preview_f85:
        print("  " + p)
    print("=" * 84)
    print(f"Полный связный текст всей книги сохранён: {OUT_TXT}")

if __name__ == '__main__':
    main()
