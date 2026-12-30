import re

RAW_FILE = "ZL_ivtff_2b.txt"
OUT_FILE = "voynich_pharma_catalog_decoded.txt"

# Расширенный трёхъязычный словарь аптечных корней, смол, трав и сосудов XV века
PHARMA_TRILINGUAL = {
    # Корни и клубни (Radices)
    "radix": ("ЛАТ", "корень (базовый термин)"),
    "radices": ("ЛАТ", "корни"),
    "wurtz": ("НЕМ", "корень (Wurz)"),
    "arum": ("ЛАТ", "аронник (стреловидные листья)"),
    "aron": ("ИТАЛ", "аронник"),
    "acoron": ("ЛАТ", "аир / касатик болотный"),
    "acorus": ("ЛАТ", "аир болотный"),
    "kalmus": ("НЕМ", "аир (Kalmus)"),
    "asarum": ("ЛАТ", "копытень"),
    "haselwurz": ("НЕМ", "копытень (Haselwurz)"),
    "bryonia": ("ЛАТ", "переступень / бриония"),
    "stickwurz": ("НЕМ", "переступень (Stickwurz)"),
    "cichorium": ("ЛАТ", "цикорий"),
    "wegwarte": ("НЕМ", "цикорий (Wegwarte)"),
    "cyclamen": ("ЛАТ", "цикламен / дряква"),
    "dictamnus": ("ЛАТ", "ясенец / бадьян"),
    "diptam": ("НЕМ", "ясенец (Diptam)"),
    "elleborus": ("ЛАТ", "чемерица / морозник"),
    "nieswurz": ("НЕМ", "морозник (Nieswurz)"),
    "enula": ("ЛАТ", "девясил"),
    "alant": ("НЕМ", "девясил (Alant)"),
    "galanga": ("ЛАТ", "калган / галангал"),
    "galgant": ("НЕМ", "калган (Galgant)"),
    "gentiana": ("ЛАТ", "горечавка"),
    "enzian": ("НЕМ", "горечавка (Enzian)"),
    "glycyrrhiza": ("ЛАТ", "солодка / лакрица"),
    "liquiritia": ("ЛАТ", "лакрица"),
    "suessholz": ("НЕМ", "солодка (Süßholz)"),
    "iris": ("ЛАТ", "ирис / касатик"),
    "ireos": ("ЛАТ", "корень ириса"),
    "schwertel": ("НЕМ", "ирис (Schwertel)"),
    "mandragora": ("ЛАТ", "мандрагора"),
    "alraun": ("НЕМ", "мандрагора (Alraun)"),
    "paeonia": ("ЛАТ", "пион"),
    "pfingstrose": ("НЕМ", "пион (Pfingstrose)"),
    "pastinaca": ("ЛАТ", "пастернак"),
    "petroselinum": ("ЛАТ", "петрушка"),
    "petersilie": ("НЕМ", "петрушка (Petersilie)"),
    "polypodium": ("ЛАТ", "многоножка / папоротник"),
    "engelsuess": ("НЕМ", "многоножка (Engelsüß)"),
    "pyrethrum": ("ЛАТ", "пиретрум / слюногон"),
    "bertram": ("НЕМ", "пиретрум (Bertram)"),
    "rhabarbarum": ("ЛАТ", "ревень"),
    "rheum": ("ЛАТ", "ревень (кратк.)"),
    "rhabarber": ("НЕМ", "ревень (Rhabarber)"),
    "rubia": ("ЛАТ", "марена красильная"),
    "roete": ("НЕМ", "марена (Röte)"),
    "scilla": ("ЛАТ", "морской лук"),
    "squilla": ("ЛАТ", "морской лук (вар.)"),
    "meerzwiebel": ("НЕМ", "морской лук (Meerzwiebel)"),
    "symphytum": ("ЛАТ", "окопник"),
    "consolida": ("ЛАТ", "окопник (Consolida)"),
    "beinwell": ("НЕМ", "окопник (Beinwell)"),
    "tormentilla": ("ЛАТ", "калган / лапчатка"),
    "valeriana": ("ЛАТ", "валериана"),
    "baldrian": ("НЕМ", "валериана (Baldrian)"),
    "zedoaria": ("ЛАТ", "цитварный корень"),
    "zitwer": ("НЕМ", "цитварный корень (Zitwer)"),
    "zingiber": ("ЛАТ", "имбирь"),
    "ingwer": ("НЕМ", "имбирь (Ingwer)"),

    # Травы, смолы и аптекарские заготовки
    "aloe": ("ЛАТ", "алоэ / сабур"),
    "balsamum": ("ЛАТ", "бальзам"),
    "camphora": ("ЛАТ", "камфора"),
    "gummi": ("ЛАТ", "камедь / смола"),
    "harz": ("НЕМ", "смола (Harz)"),
    "mel": ("ЛАТ", "мёд"),
    "honig": ("НЕМ", "мёд (Honig)"),
    "myrrha": ("ЛАТ", "мирра"),
    "oleum": ("ЛАТ", "масло"),
    "oel": ("НЕМ", "масло (Öl)"),
    "opium": ("ЛАТ", "опий / маковый сок"),
    "oxymel": ("ЛАТ", "уксусомёд (оксимель)"),
    "pix": ("ЛАТ", "смола / вар"),
    "pech": ("НЕМ", "смола (Pech)"),
    "polei": ("НЕМ", "мята болотная (Polei)"),
    "pulegium": ("ЛАТ", "пулегий / мята болотная"),
    "resina": ("ЛАТ", "живица / смола"),
    "sal": ("ЛАТ", "соль"),
    "salz": ("НЕМ", "соль (Salz)"),
    "salvia": ("ЛАТ", "шалфей"),
    "salbei": ("НЕМ", "шалфей (Salbei)"),
    "succus": ("ЛАТ", "сок"),
    "saft": ("НЕМ", "сок (Saft)"),
    "syrupus": ("ЛАТ", "сироп"),
    "sirup": ("НЕМ", "сироп (Sirup)"),
    "thus": ("ЛАТ", "ладан"),
    "weihrauch": ("НЕМ", "ладан (Weihrauch)")
}

def voynich_to_consonants_full(word, strip_prefix=False):
    w = word.lower()
    if strip_prefix:
        for p in ("qok", "qot", "qop", "qol", "qo", "ot", "ok", "op", "ol", "or", "al", "ar", "y", "d", "s", "l"):
            if w.startswith(p) and len(w) - len(p) >= 3:
                w = w[len(p):]
                break
    # Снимаем только чисто гласные хвосты (не трогаем конечные согласные -g, -m, -s, -r, -l, -d!)
    for s in ("aiin", "oiin", "eey", "ey", "y"):
        if w.endswith(s) and len(w) - len(s) >= 2:
            w = w[:-len(s)]
            break
    w = w.replace("ch", "F").replace("sh", "S").replace("ckh", "C").replace("cth", "T").replace("cph", "P").replace("cfh", "F")
    w = w.replace("k", "C").replace("q", "C").replace("p", "P").replace("f", "F").replace("t", "T").replace("d", "D")
    w = w.replace("l", "L").replace("r", "R").replace("s", "S").replace("m", "M").replace("n", "N").replace("z", "C").replace("g", "C")
    skel = "".join(c for c in w if c.isupper())
    return re.sub(r"(.)\1+", r"\1", skel)

def word_to_consonants_full(word):
    w = word.upper()
    w = w.replace("SCH", "S").replace("PH", "F").replace("TH", "T").replace("CH", "C").replace("QU", "C").replace("X", "CC")
    w = w.replace("G", "C").replace("Q", "C").replace("K", "C").replace("Z", "C")
    w = w.replace("B", "P").replace("V", "F").replace("W", "F")
    skel = "".join(c for c in w if c in "FSCTPDLRMN")
    return re.sub(r"(.)\1+", r"\1", skel)

lex_index = {}
for term, (lang, rus) in PHARMA_TRILINGUAL.items():
    sk = word_to_consonants_full(term)
    if len(sk) >= 2:
        lex_index.setdefault(sk, []).append((term, lang, rus))

labels = []
with open(RAW_FILE, "r", encoding="utf-8", errors="ignore") as f:
    for raw in f:
        raw = raw.strip()
        if not raw or raw.startswith("#"): continue
        m = re.match(r"^<f(\d+)([rv]\d*)\.(\d+)([^>]*)>\s*(.+)$", raw)
        if not m: continue
        f_num = int(m.group(1))
        if 88 <= f_num <= 102:
            folio = f"f{f_num}{m.group(2)}"
            l_num = int(m.group(3))
            locus = m.group(4)
            text = re.sub(r"\{[^}]*\}|<[^>]*>|[!?*'\[\]:]", "", m.group(5))
            toks = [w for w in re.split(r"[.,\s]+", text) if w and w.isalpha()]
            if "@L" in locus or (1 <= len(toks) <= 2):
                labels.append((folio, l_num, locus, toks))

print(f"Извлечено ярлыков у корней и банок по всем 16 листам Аптеки (f88r-f102v): {len(labels)}\n")
print("=== ТРЁХЪЯЗЫЧНЫЙ КАТАЛОГ ОПОЗНАННЫХ АПТЕКАРСКИХ ЯРЛЫКОВ (БЕЗ ОБРЕЗКИ КОНЦОВ) ===\n")

hits_total = 0
with open(OUT_FILE, "w", encoding="utf-8") as out:
    out.write("=== ПОЛНЫЙ КАТАЛОГ АПТЕКАРСКИХ ЯРЛЫКОВ (f88r - f102v) ===\n\n")
    for folio, l_num, locus, toks in labels:
        line_hits = []
        for w in toks:
            if len(w) < 3: continue
            sk1 = voynich_to_consonants_full(w, False)
            sk2 = voynich_to_consonants_full(w, True)
            for sk in {sk1, sk2}:
                if sk in lex_index:
                    for term, lang, rus in lex_index[sk]:
                        line_hits.append(f"{w} -> [{lang}] {term} ({rus}) [{sk}]")
        if line_hits:
            hits_total += 1
            res = " | ".join(set(line_hits))
            print(f"  {folio:7s}.{l_num:<2d} | {res}")
            out.write(f"  {folio:7s}.{l_num:<2d} | {res}\n")
        else:
            out.write(f"  {folio:7s}.{l_num:<2d} | {' '.join(toks)} (нет в базовом словаре)\n")

print(f"\nНайдено прямых совпадений по ярлыкам Аптеки: {hits_total}")
print(f"Полный каталог сохранён в файл: {OUT_FILE}")
