[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25755275.svg)](https://doi.org/10.5281/zenodo.25755275)

# Structural-Functional Model of the Voynich Manuscript (MS 408)

> **[Русская версия описания ниже / Russian version below](#структурно-функциональная-модель-манускрипта-войнича-ms-408)**

## Honest Note on Methodology & Human–AI Collaboration

This project is the result of a **human–AI research collaboration**:
* **Human contribution:** Original hypotheses (specifically the *"uncorrected scribal typo on expensive vellum"* hypothesis), historical and codicological framing, visual comparison with 15th-century herbals (**BSB Clm 28531**), and manual verification of manuscript scans (`f1v`, `f2v`, `f17r`, `f23v`, `f33v`, `f39r`, `f89r`, `f99r`, `f101v`).
* **AI contribution:** Rapid prototyping of >100 Python scripts (V1–V106) for Levenshtein denoising, morphological parsing, distributive graph matching, statistical validation, and data compilation based on the *Zandbergen-Landini (ZL)* IVTFF transliteration.

Rather than claiming a sensational "phonetic decryption" (which our own cryptographic tests proved to be untenable via simple monoalphabetic substitution), this repository offers a **cleaned corpus, reproducible Python scripts, and a working structural-pharmacopoeial model** of the text.

---

## Key Findings

1. **The "Uncorrected Scribal Error" Key (95.9% Corpus Decomposition):**
  *  **Null-Model Control (`scripts/null_model_test.py`):** Running the same $d \le 2$ reduction toward the top 200 tokens on a character-shuffled baseline (preserving exact word lengths and glyph frequencies) collapses only **42.10%** of tokens versus **92.99%** in real MS 408 (**+50.89%** structural signal).

   ![Null Model Comparison](null_model_chart.png)

   * Because MS 408 has almost no strikethroughs or erasures, all **8,058 unique EVA forms** were traditionally treated as separate words.
   * Assuming the scribe wrote cleanly on expensive vellum without fixing minor slips ($d \le 2$), vowel fluctuations (`o/e`, `i/ii`), and missing spaces, **95.9% of all 38,266 tokens** collapse into **200 base operators (54.0%)**, scribal variations with strong page-level motor inertia (**38.8%**), and fused word pairs (**3.1%**).
   * The remaining **4.1%** (`1,511` unique terms) represent pure content anchors (plants, roots, vessels, and targets).

2. **Internal Grammar & Line Mechanics:**
   * **Single-Gallows Rule (`95.32%` post-degluing):** Words almost strictly contain at most one gallows character (`k, t, p, f`) as their structural core.
   * **Bench-Shifting (`-dy` $\rightarrow$ `-y`):** Adding a bench ligature (`ckh, cth, cph, cfh`) shifts words from procedural/verbal (`-dy`) to stative/qualitative (`-y` in `71.0%` of cases).
   * **Word Repetition as Numbers:** With no digits in the script, quantities ($\times 2, \times 3$) are written via direct repetition (`chol chol` — 47 times; `chol chol chol` — 5 times).
   * **Horizontal Micro-Cycle (1,705 long lines):** Every line acts as a directional process from left to right: *Input/Mixing (`qo-`, `daiin`)* $\rightarrow$ *Heating/Reaction (`-edy`)* $\rightarrow$ *Output to Receiver & End (`ot-`, `-am`)*.

3. **Graph Matching & Blind Humoral Atlas:**
   * Distributive graph matching (Engine B) grouped the Top-200 core into 10 functional roles, automatically separating **descriptive plant catalogs** (`0.0%` action verbs, e.g., `f15v`, `f14v`) from **distillation procedures** (`f75r–f84v`, `f103r–f116r`).
   * A blind **Humoral Atlas** (`voynich_herbal_atlas.txt`) sorted all 118 herbal pages into 5 pharmacological profiles that matched actual drawings on the scans (root-heavy `f1v`, `f39r`, `f43r`; bitter/toxic `f16v`, `f17r`; aquatic `f2v`).

4. **Codicological & Visual Parallels (`BSB Clm 28531` & `f116v`):**
   * Layout and botanical motifs align closely with the 15th-century North Italian herbal **BSB Clm 28531** (Munich), including *Nenufar* (`f2v`), *Aristolochia* with a dragon (`f25v`), and balsam trees in walled fortresses.
   * Cross-section triangulation mapped **284 raw token overlaps**, refined in v2.0 into **35 specific Pharma-to-Recipe links** and **22 verified 3-way botanical dossiers** connecting Herbal illustrations, Pharma jar/root labels (`f88r–f102v`), and Starred Recipes (`f103r–f116r`), supported by the Early New High German distillation note on `f116v` (*valsch vbren so nim...*).

5. **Full Corpus Structural & Lexical Translation (`94.92%` / `84.00%`):**
   * Across all **38,266 tokens** (`ZL_ivtff_2b.txt`), **36,323 tokens (94.92%)** are resolved into exact grammatical/functional frames and **32,142 tokens (84.00%)** receive direct or compositional translation (`VOYNICH_FULL_TRANSLATED_FINAL_v92.txt` & `VOYNICH_LITERARY_RUSSIAN_v106.txt`).
   * Section-by-section lexical coverage: **90.85%** in Balneology (`f75r–f84v`), **86.29%** in Rosettes (`f85r–f86v`), **85.19%** in Starred Recipes (`f103r–f116v`), **82.48%** in Herbal (`f1r–f66v`), and **81.48%** in Pharma (`f88r–f102v`).

6. **Proof of a Single Author Consolidating Multiple Drafts (`cos_sim = 0.9677`):**
   * Positional syntax (`START / MID / END`) across "Currier A" (early drafts) and "Currier B" (later drafts) shows **0.9677** cosine similarity, proving a single author and grammatical mind. Differences stem from systematic scribal evolution (`chody` 93% in A -> `chedy/shedy` 95% in B; `-aiin` -> `-ain` increasing 5x).
   * Collapsing multi-stroke EVA clusters into true scribal graphemes reveals a compact word length of **3.77 graphemes/word** ($H_2 = 2.522$ bits), confirming slot-based morphological shorthand.

7. **Galenic Classification (237 Recipes) & "Rosettes" Distillation Apparatus:**
   * Sequence alignment against *Antidotarium Nicolai* (1471) classifies **237 complete MS 408 recipes** (`cov > 80%`) into **64.1% Oils & Infusions**, **24.9% Powders & Electuaries**, and **11.0% Boiled Syrups** (step similarity up to **76.9%**), and narrows **284** candidate bridges down to **22 verified 3-way botanical dossiers** (`Herbal <-> Pharma @Lf <-> Recipes`).
   * **Rosettes (`f85r–f86v`):** Proven to be a **multi-stage distillation and extraction cascade** (`18.7%` boiling/heating verbs, `18.7%` fluids, `7.0%` vessels), complemented by `p`-gallows paragraph rubricators (`Z` up to `+5.80`), standalone `r` = *Recipe* (`Z = +3.67`), and post-ingredient portion markers (`ain/ar` dry vs. `al/ol/or` liquid).


---

## Files in This Repository

* `VOYNICH_READER_v105.html` — Offline interactive browser edition (84.00% lexical / 94.92% structural coverage) with search, dosage annotations, 3-way botanical dossiers, and side-by-side `EVA + V92 + Russian` toggle.
* `VOYNICH_LITERARY_RUSSIAN_v106.txt` — Fluent Russian pharmacopoeial edition of the entire manuscript.
* `VOYNICH_FULL_TRANSLATED_FINAL_v92.txt` — Token-by-token structural & lexical translation of MS 408 (94.92% structured / 84.00% lexical).
* `voynich_healed.txt` — Denoised EVA corpus with scribal slips (`d=1, 2`) and fused bigrams resolved (`95.9%` coverage).
* `voynich_top200_graph_dict.txt` — 10-class functional dictionary built via topological graph matching.
* `voynich_herbal_atlas.txt` — Blind humoral classification of all 118 herbal folios (`f1r–f66v`).
* `voynich_true_roots.txt` & `voynich_atoms_classified.txt` — Stripped root families and syntactic roles for rare anchors.
* `voynich_pharma_catalog_decoded.txt` — Trilingual (Latin / North Italian / Early New High German) consonant-skeleton catalog of pharmaceutical labels (`f88r–f102v`).
* `/scripts` — Python scripts for corpus denoising, graph matching, triangulation, and translation.

### Reproducibility & Zero Dependencies
All analysis scripts in `/scripts` use the **Python 3.8+ standard library only** (`re`, `collections`, `random`, `math`)—no external packages are required. Download `ZL_ivtff_2b.txt` from [voynich.nu](https://voynich.nu "voynich.nu transliteration"), place it in the repository root, and run:
```bash
python scripts/null_model_test.py
```

*Note: Raw transliteration data (`ZL_ivtff_2b.txt`) is not redistributed here; please obtain the latest version directly from René Zandbergen's [voynich.nu](https://voynich.nu).*

---
---

# Структурно-функциональная модель Манускрипта Войнича (MS 408)

## Честное примечание о методологии и работе в тандеме с ИИ

Этот проект выполнен в формате **совместного исследования человека и ИИ**:
* **Вклад человека:** постановка исходных гипотез (включая ключевую гипотезу о *«неотредактированных описках писца на дорогом пергаменте»*), историко-кодикологический поиск, визуальное сопоставление с травниками XV века (**BSB Clm 28531**) и ручная проверка сканов рукописи (`f1v`, `f2v`, `f17r`, `f23v`, `f33v`, `f39r`, `f89r`, `f99r`, `f101v`).
* **Вклад ИИ:** написание >100 исследовательских скриптов (этапы V1–V106) на Python для очистки корпуса по расстоянию Левенштейна, морфологического разбора, графового выравнивания (Graph Matching), статистической проверки гипотез и сборки итоговых таблиц на базе транскрипции *Zandbergen-Landini (ZL)*.

Мы не претендуем на сенсационную «фонетическую расшифровку» (наши же криптографические тесты показали невозможность простой моноалфавитной подстановки). Вместо этого проект предлагает **очищенный от шума корпус, воспроизводимые скрипты и логически непротиворечивую структурно-фармакопейную модель** текста.

---

## Основные результаты

1. **Ключ «неотредактированных описок писца» (декомпозиция 95.9% текста):**
   * **Контрольный тест на нулевой модели (`scripts/null_model_test.py`):** прогон того же сжатия ($d \le 2$ к Топ-200 слов) на случайно перемешанном тексте с сохранением длин слов и частот символов сжимает лишь **42.10%** токенов против **92.99%** в реальном MS 408 (**+50.89%** чистого структурного сигнала).
   * Из-за отсутствия зачёркиваний на дорогом пергаменте все **8 058 уникальных словоформ EVA** традиционно считались отдельными словами.
   * Учёт неисправленных описок ($d \le 2$), колебаний гласных (`o/e`, `i/ii`) и слитных пар слов сжимает **95.9% всех 38 266 токенов** до ядра из **200 базовых операторов (54.0%)**, скрибальных вариаций с эффектом моторной инерции (**38.8%**) и слитных биграмм (**3.1%**).
   * Оставшиеся **4.1%** (`1 511` уникальных слов) образуют чистые предметные якоря.

2. **Внутренняя грамматика и механика строки:**
   * **Закон «одной виселицы» (`95.32%` после расклейки биграмм):** в одном слове встречается не более одного высокого символа (`k, t, p, f`) в роли структурного ядра.
   * **Переключение «скамеечкой» (`-dy` $\rightarrow$ `-y`):** добавление лигатуры-«скамеечки» (`ckh, cth, cph, cfh`) переводит слово из глагольного класса (`-dy`) в качественный (`-y` в `71.0%` случаев).
   * **Повтор слова вместо цифр:** при отсутствии цифр кратность ($\times 2, \times 3$) передаётся прямым повтором слова (`chol chol` — 47 раз, `chol chol chol` — 5 раз).
   * **Горизонтальный микро-цикл (1 705 длинных строк):** каждая строка работает как направленный технологический вектор слева направо: *Ввод/Смесь (`qo-`, `daiin`)* $\rightarrow$ *Нагрев/Реакция (`-edy`)* $\rightarrow$ *Отвод в приёмник и финал (`ot-`, `-am`)*.

3. **Графовый словарь и слепой Гуморальный атлас:**
   * Выравнивание графов переходов (Движок Б) распределило Топ-200 слов по 10 функциональным ролям, автоматически отделив **описательные страницы-каталоги** (`0.0%` глаголов действия: `f15v`, `f14v`) от **процедурных циклов дистилляции** (`f75r–f84v`, `f103r–f116r`).
   * Слепой **Гуморальный атлас** (`voynich_herbal_atlas.txt`) разделил все 118 листов Травника на 5 фармацевтических групп, точно совпавших с рисунками на сканах (корневые `f1v`, `f39r`, `f43r`; горькие/ядовитые `f16v`, `f17r`; водные `f2v`).

4. **Кодикологические параллели (`BSB Clm 28531` и лист `f116v`):**
   * Выявлена прямая художественная и композиционная связь с североитальянским травником XV века **BSB Clm 28531** (Мюнхен): кувшинка *Nenufar* (`f2v`), аристолохия с драконом (`f25v`), бальзамные сады в крепостях.
   * Перекрёстная триангуляция выявила **284 общих пересечения**, очищенных в v2.0 до **35 специфических связей Аптека–Рецепты** и **22 строгих 3-сторонних досье** между Травником, Аптекой (`f88r–f102v`) и Рецептами (`f103r–f116r`), подтверждённых ранненововерхненемецкой глоссой о перегонке на `f116v` (*valsch vbren so nim...*).

5. **Сплошной структурный и лексический перевод всего манускрипта (`94.92%` / `84.00%`):**
   * Из **38 266 токенов** (`ZL_ivtff_2b.txt`) **36 323 токена (94.92%)** распределены по точным грамматическим ролям, а **32 142 токена (84.00%)** получили прямой или композиционный перевод (`VOYNICH_FULL_TRANSLATED_FINAL_v92.txt` и связный русский текст `VOYNICH_LITERARY_RUSSIAN_v106.txt`).
   * Лексическое покрытие по разделам: **90.85%** в Бальнеологии (`f75r–f84v`), **86.29%** в «Розетках» (`f85r–f86v`), **85.19%** в Звёздных рецептах (`f103r–f116v`), **82.48%** в Травнике (`f1r–f66v`) и **81.48%** в Аптеке (`f88r–f102v`).

6. **Доказательство единства автора и эволюции его черновиков (`cos_sim = 0.9677`):**
   * Позиционные профили грамматики (`START / MID / END`) между «языком A» (ранние черновики) и «языком B» (поздние тетради) совпадают с косинусным сходством **0.9677**, доказывая работу одного автора. Расхождения объясняются эволюцией орфографии одного человека (`chody` 93% в A -> `chedy/shedy` 95% в B; сокращение `-aiin` -> `-ain` выросло в 5 раз).
   * Перевод EVA в истинные графемы пера даёт среднюю длину слова **3.77 знака** ($H_2 = 2.522$ бита), доказывая слотово-морфологическую стенографию.

7. **Галеновская классификация (237 рецептов) и расшифровка «Розеток»:**
   * Выравнивание с *Antidotarium Nicolai* (1471) разделило **237 плотных рецептов MS 408** на **64.1% масел и настоев**, **24.9% порошков и электуариев** и **11.0% уваренных сиропов** (сходство маршрутов до **76.9%**), а из **284** предварительных связей выделены **22 строгих 3-сторонних досье растений** (`Травник <-> Аптека @Lf <-> Рецепты`).
   * **«Розетки» (`f85r–f86v`):** расшифрованы как **схема многоступенчатого перегонного и экстракционного аппарата** (`18.7%` операций варки/нагрева, `18.7%` жидкостей, `7.0%` сосудов); вскрыт синтаксис рубрикаторов `p-` (`Z` до `+5.80`), вводного `r` = *Recipe* (`Z = +3.67`) и постпозитивных порций (`ain/ar` сухое сырьё vs `al/ol/or` жидкости).


---

## Состав репозитория

* `VOYNICH_READER_v105.html` — Интерактивная офлайн HTML-книга (84.00% лексики / 94.92% структуры) с поиском, разметкой порций, 3-сторонними досье растений и переключателем `EVA + V92 + Русский`.
* `VOYNICH_LITERARY_RUSSIAN_v106.txt` — Связный литературно-фармакопейный перевод всего манускрипта на русском языке.
* `VOYNICH_FULL_TRANSLATED_FINAL_v92.txt` — Пословный структурно-лексический перевод всего корпуса MS 408 (94.92% разметки / 84.00% лексики).
* `voynich_healed.txt` — Очищенный корпус с исправленными описками писца (`d=1, 2`) и расклеенными биграммами (`95.9%` покрытия).
* `voynich_top200_graph_dict.txt` — 10-классовый функциональный словарь ядра (результат выравнивания графов).
* `voynich_herbal_atlas.txt` — Слепой гуморальный атлас всех 118 страниц Травника (`f1r–f66v`).
* `voynich_true_roots.txt` и `voynich_atoms_classified.txt` — Реестр неразложимых корней и синтаксическая классификация редких якорей.
* `voynich_pharma_catalog_decoded.txt` — Трёхъязычный (латынь / североитальянский / средневерхненемецкий) каталог ярлыков Аптеки (`f88r–f102v`).
* `/scripts` — Python-скрипты для очистки корпуса, графового анализа, триангуляции и перевода.

*Примечание: исходный файл транскрипции (`ZL_ivtff_2b.txt`) в репозитории не размещается; актуальную версию можно скачать на сайте Рене Цандбергена [voynich.nu](https://voynich.nu).*

Author: Andrey Balashov (@xetland1), 2026
