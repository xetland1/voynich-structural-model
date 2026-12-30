[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25799673.svg)](https://doi.org/10.5281/zenodo.25799673)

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
   * The remaining **4.1%** (`1,511` unique terms) represent pure content anchors (plants, roots, vessels, and targets). *(Note: `95.9%` is the V1 Levenshtein $d \le 2$ corpus-collapse metric; `94.92%` in Finding #5 is the V92 structural slot-coverage metric—different definitions on the same corpus).*

2. **Internal Grammar & Line Mechanics:**
   * **Single-Gallows Rule (`98.99%` raw prose in V8; `95.32%` post-degluing in V74):** Words almost strictly contain at most one gallows character (`k, t, p, f`) as their structural core.
   * **Bench-Shifting (`-dy` $\rightarrow$ `-y`, V1 exploratory metric):** Adding a bench ligature (`ckh, cth, cph, cfh`) shifts words from procedural/verbal (`-dy`) to stative/qualitative (`-y` in `71.0%` of cases).
   * **Adjacent Word Repetition Tested (V23):** The early hypothesis that repetition encodes exact numerals was tested in V23 and **not confirmed** (`run=2`: 276 pairs, `run=3`: 9 pairs, `run=4`: 1 pair; `chol ×2` occurs 20 times, 18/20 in Herbal rather than Recipes), indicating emphasis/duration rather than counting.
   * **Horizontal Micro-Cycle (1,705 long lines, V1 exploratory metric):** Lines act as a directional process from left to right: *Input/Mixing (`qo-`, `daiin`)* $\rightarrow$ *Heating/Reaction (`-edy`)* $\rightarrow$ *Output to Receiver & End (`ot-`, `-am`)*.

3. **Graph Matching & Blind Humoral Atlas:**
   * Distributive graph matching (Engine B, supervised classification into 10 predefined archetypes, aggregated per page) separates **descriptive plant catalogs** (`0.0%` action verbs, e.g., `f15v`, `f14v`) from **distillation procedures** (`f75r–f84v`, `f103r–f116r`).
   * A blind **Humoral Atlas** (`voynich_herbal_atlas.txt`) sorted all 118 herbal pages into 5 pharmacological profiles that matched actual drawings on the scans (root-heavy `f1v`, `f39r`, `f43r`; bitter/toxic `f16v`, `f17r`; aquatic `f2v`).

4. **Codicological & Visual Parallels (`BSB Clm 28531` & `f116v`):**
   * Layout and botanical motifs align closely with the 15th-century North Italian herbal **BSB Clm 28531** (Munich), including *Nenufar* (`f2v`), *Aristolochia* with a dragon (`f25v`), and balsam trees in walled fortresses.
   * Cross-section triangulation mapped **284 raw token overlaps**, refined in v2.0 into **35 specific Pharma-to-Recipe links** and **22 filtered 3-way botanical dossiers** (terms co-occurring across Herbal folios, Pharma `@Lf` labels, and Starred Recipes) connecting Herbal illustrations, Pharma jar/root labels (`f88r–f102v`), and Starred Recipes (`f103r–f116r`), supported by the Early New High German distillation note on `f116v` (*valsch vbren so nim...*).

5. **Full Corpus Structural & Functional-Semantic Coverage (`94.92%` / `84.00%`, Model-Based):**
   * Across all **38,266 tokens** (`ZL_ivtff_2b.txt`), **36,323 tokens (94.92%)** are resolved into exact grammatical/functional frames and **32,142 tokens (84.00%)** receive model-based functional-semantic glosses via compositional rules and scribal-drift recovery (`VOYNICH_FULL_TRANSLATED_FINAL_v92.txt` & `VOYNICH_LITERARY_RUSSIAN_v106.txt`).
   * Section-by-section functional-semantic coverage: **90.85%** in Balneology (`f75r–f84v`), **86.29%** in Rosettes (`f85r–f86v`), **85.19%** in Starred Recipes (`f103r–f116v`), **82.48%** in Herbal (`f1r–f66v`), and **81.48%** in Pharma (`f88r–f102v`).

6. **Grammatical Invariance Consistent with a Single Author (`cos_sim = 0.9677`):**
   * Positional syntax (`START / MID / END`) across "Currier A" and "Currier B" shows **0.9677** cosine similarity, indicating a shared grammatical system consistent with a single author consolidating drafts (`chody` 93% in A -> `chedy/shedy` 95% in B; `-aiin` -> `-ain` increasing 5x).
   * Collapsing multi-stroke EVA clusters into single scribal graphemes yields a mean word length of **3.77 graphemes/word** ($H_2 = 2.522$ bits), consistent with compact slot-based shorthand or a constrained combinatorial lexicon.

7. **Paragraph Rubricators (`Z > +6.0`), 3-Way Botanical Dossiers & "Rosettes" Profile:**
   * Cross-section triangulation narrows **284** raw overlaps down to **22 filtered 3-way botanical dossiers** (terms present in all three sections: `Herbal <-> Pharma @Lf <-> Recipes`). (Note: global sequence alignment against *Antidotarium Nicolai* showed that while individual recipes share procedural motifs, mean corpus-wide LCS does not exceed null baseline, $Z = +1.31$).
   * **Paragraph & Dosage Syntax:** `p`-gallows prefixes (`cphol`, `opchy`, `pchor`) act as strong paragraph-initial rubricators (`Z = +5.80` to `+6.15` on 200-shuffle null controls), supported by post-ingredient portion markers (`ain/ar` vs. `al/ol/or`) and a modest enrichment of standalone `r` before ingredients (`1.18x` lift). The **Rosettes foldout (`f85r–f86v`)** exhibits a distinct procedural distillation profile (`18.7%` heating/boiling verbs, `18.7%` fluids, `7.0%` vessels).


---

## Files in This Repository

* `VOYNICH_READER_v105.html` — Offline interactive browser edition (84.00% functional-semantic / 94.92% structural coverage) with search, dosage annotations, 3-way botanical dossiers, and side-by-side `EVA + V92 + Russian` toggle.
* `VOYNICH_FULL_TRANSLATED_FINAL_v92.txt` — Primary token-by-token structural & functional-semantic glossing table of MS 408 (94.92% structural / 84.00% functional-semantic).
* `VOYNICH_LITERARY_RUSSIAN_v106.txt` — Downstream model-based connected Russian prose rendering derived from `v92`.
* `/legacy_v1` — Archived v1.0 prototypes.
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
   * Оставшиеся **4.1%** (`1 511` уникальных слов) образуют чистые предметные якоря. *(Примечание: `95.9%` — метрика сжатия корпуса $d \le 2$ этапа V1; `94.92%` в пункте 5 — метрика структурного покрытия слотов этапа V92: разные определения на одном корпусе).*

2. **Внутренняя грамматика и механика строки:**
   * **Закон «одной виселицы» (`98.99%` в исходной прозе V8; `95.32%` после расклейки биграмм в V74):** в одном слове встречается не более одного высокого символа (`k, t, p, f`) в роли структурного ядра.
   * **Переключение «скамеечкой» (`-dy` $\rightarrow$ `-y`, ранняя метрика V1):** добавление лигатуры-«скамеечки» (`ckh, cth, cph, cfh`) переводит слово из глагольного класса (`-dy`) в качественный (`-y` в `71.0%` случаев).
   * **Проверка гипотезы «повтор слова = числительное» (V23):** ранняя гипотеза о том, что редупликация кодирует точные числа, была проверена в V23 и **не подтвердилась** (`run=2`: 276 пар, `run=3`: 9 пар, `run=4`: 1 пара; `chol ×2` встречается 20 раз, из них 18/20 в Травнике, а не в Рецептах), что указывает на эмфазу или длительность действия.
   * **Горизонтальный микро-цикл (1 705 длинных строк, ранняя метрика V1):** строки работают как направленный технологический вектор слева направо: *Ввод/Смесь (`qo-`, `daiin`)* $\rightarrow$ *Нагрев/Реакция (`-edy`)* $\rightarrow$ *Отвод в приёмник и финал (`ot-`, `-am`)*.

3. **Графовый словарь и слепой Гуморальный атлас:**
   * Выравнивание графов переходов (Движок Б, классификация с учителем по 10 заданным архетипам с агрегацией по страницам) разделяет **описательные страницы-каталоги** (`0.0%` глаголов действия: `f15v`, `f14v`) от **процедурных циклов дистилляции** (`f75r–f84v`, `f103r–f116r`).
   * Слепой **Гуморальный атлас** (`voynich_herbal_atlas.txt`) разделил все 118 листов Травника на 5 фармацевтических групп, точно совпавших с рисунками на сканах (корневые `f1v`, `f39r`, `f43r`; горькие/ядовитые `f16v`, `f17r`; водные `f2v`).

4. **Кодикологические параллели (`BSB Clm 28531` и лист `f116v`):**
   * Выявлена прямая художественная и композиционная связь с североитальянским травником XV века **BSB Clm 28531** (Мюнхен): кувшинка *Nenufar* (`f2v`), аристолохия с драконом (`f25v`), бальзамные сады в крепостях.
   * Перекрёстная триангуляция выявила **284 общих пересечения**, очищенных в v2.0 до **35 специфических связей Аптека–Рецепты** и **22 отфильтрованных 3-сторонних досье** (термины, одновременно присутствующие в Травнике, ярлыках `@Lf` Аптеки и Звёздных рецептах) между Травником, Аптекой (`f88r–f102v`) и Рецептами (`f103r–f116r`), подтверждённых ранненововерхненемецкой глоссой о перегонке на `f116v` (*valsch vbren so nim...*).

5. **Сплошное структурное и функционально-семантическое покрытие (`94.92%` / `84.00%`, на базе модели):**
   * Из **38 266 токенов** (`ZL_ivtff_2b.txt`) **36 323 токена (94.92%)** распределены по точным грамматическим ролям, а **32 142 токена (84.00%)** получили функционально-семантические глоссы через композиционные правила и восстановление описок (`VOYNICH_FULL_TRANSLATED_FINAL_v92.txt` и связное переложение `VOYNICH_LITERARY_RUSSIAN_v106.txt`).
   * Функционально-семантическое покрытие по разделам: **90.85%** в Бальнеологии (`f75r–f84v`), **86.29%** в «Розетках» (`f85r–f86v`), **85.19%** в Звёздных рецептах (`f103r–f116v`), **82.48%** в Травнике (`f1r–f66v`) и **81.48%** в Аптеке (`f88r–f102v`).

6. **Грамматическая инвариантность, согласующаяся с одним автором (`cos_sim = 0.9677`):**
   * Позиционные профили грамматики (`START / MID / END`) между «языком A» и «языком B» совпадают с косинусным сходством **0.9677**, что указывает на единую грамматическую систему и согласуется с гипотезой одного автора (`chody` 93% в A -> `chedy/shedy` 95% в B; сокращение `-aiin` -> `-ain` выросло в 5 раз).
   * Сжатие многоштриховых кластеров EVA в единичные графемы пера даёт среднюю длину слова **3.77 знака** ($H_2 = 2.522$ бита), что согласуется с компактной слотовой стенографией или ограниченным комбинаторным словарём.

7. **Рубрикаторы абзацев (`Z > +6.0`), 3-сторонние досье и профиль «Розеток»:**
   * Сквозная триангуляция сузила **284** общих пересечения до **22 отфильтрованных 3-сторонних досье растений** (`Травник <-> Аптека @Lf <-> Рецепты`). (Примечание: проверка глобального выравнивания с *Antidotarium Nicolai* показала, что при наличии локальных технологических параллелей среднее сходство по всему корпусу не превышает случайный фон, $Z = +1.31$).
   * **Синтаксис абзацев и порций:** слова с виселицей `p` (`cphol`, `opchy`, `pchor`) статистически привязаны к началу абзацев (`Z = +5.80 .. +6.15` на 200 шаффлах), постпозитивные маркеры (`ain/ar` против `al/ol/or`) разделяют порции сухого сырья и жидкостей, а одиночное `r` даёт умеренный сдвиг перед ингредиентами (`lift 1.18x`). Разворот **«Розетки» (`f85r–f86v`)** демонстрирует выраженный дистилляционно-процедурный профиль (`18.7%` операций нагрева/варки, `18.7%` жидкостей, `7.0%` сосудов).


---

## Состав репозитория

* `VOYNICH_READER_v105.html` — Интерактивная офлайн HTML-книга (84.00% функционально-семантического / 94.92% структурного покрытия) с поиском, разметкой порций, 3-сторонними досье растений и переключателем `EVA + V92 + Русский`.
* `VOYNICH_FULL_TRANSLATED_FINAL_v92.txt` — Базовая таблица пословного структурного и функционально-семантического глоссирования корпуса MS 408 (94.92% структурного / 84.00% функционально-семантического покрытия).
* `VOYNICH_LITERARY_RUSSIAN_v106.txt` — Производное связное русское переложение, сформированное на базе таблицы `v92`.
* `/legacy_v1` — Архив черновых прототипов v1.0.
* `/scripts` — Python-скрипты для очистки корпуса, графового анализа, триангуляции и перевода.

*Примечание: исходный файл транскрипции (`ZL_ivtff_2b.txt`) в репозитории не размещается; актуальную версию можно скачать на сайте Рене Цандбергена [voynich.nu](https://voynich.nu).*

Author: Andrey Balashov (@xetland1), 2026
