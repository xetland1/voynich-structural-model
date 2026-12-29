[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25755275.svg)](https://doi.org/10.5281/zenodo.25755275)

# Structural-Functional Model of the Voynich Manuscript (MS 408)

> **[Русская версия описания ниже / Russian version below](#структурно-функциональная-модель-манускрипта-войнича-ms-408)**

## Honest Note on Methodology & Human–AI Collaboration

This project is the result of a **human–AI research collaboration**:
* **Human contribution:** Original hypotheses (specifically the *"uncorrected scribal typo on expensive vellum"* hypothesis), historical and codicological framing, visual comparison with 15th-century herbals (**BSB Clm 28531**), and manual verification of manuscript scans (`f1v`, `f2v`, `f17r`, `f23v`, `f33v`, `f39r`, `f89r`, `f99r`, `f101v`).
* **AI contribution:** Rapid prototyping of ~50 Python scripts for Levenshtein denoising, morphological parsing, distributive graph matching, statistical validation, and data compilation based on the *Zandbergen-Landini (ZL)* IVTFF transliteration.

Rather than claiming a sensational "phonetic decryption" (which our own cryptographic tests proved to be untenable via simple monoalphabetic substitution), this repository offers a **cleaned corpus, reproducible Python scripts, and a working structural-pharmacopoeial model** of the text.

---

## Key Findings

1. **The "Uncorrected Scribal Error" Key (95.9% Corpus Decomposition):**
  *  **Null-Model Control (`scripts/null_model_test.py`):** Running the same $d \le 2$ reduction toward the top 200 tokens on a character-shuffled baseline (preserving exact word lengths and glyph frequencies) collapses only **42.10%** of tokens versus **92.99%** in real MS 408 (**+50.89%** structural signal).

   ![Null Model Comparison](null_model_chart.png)

   * Because MS 408 has almost no strikethroughs or erasures, all **8,058 unique EVA forms** were traditionally treated as separate words.
   * Assuming the scribe wrote cleanly on expensive vellum without fixing minor slips ($d \le 2$), vowel fluctuations (`o/e`, `i/ii`), and missing spaces, **95.9% of all 38,350 tokens** collapse into **200 base operators (54.0%)**, scribal variations with strong page-level motor inertia (**38.8%**), and fused word pairs (**3.1%**).
   * The remaining **4.1%** (`1,511` unique terms) represent pure content anchors (plants, roots, vessels, and targets).

2. **Internal Grammar & Line Mechanics:**
   * **Single-Gallows Rule (`97.65%`):** Words almost strictly contain at most one gallows character (`k, t, p, f`) as their structural core.
   * **Bench-Shifting (`-dy` $\rightarrow$ `-y`):** Adding a bench ligature (`ckh, cth, cph, cfh`) shifts words from procedural/verbal (`-dy`) to stative/qualitative (`-y` in `71.0%` of cases).
   * **Word Repetition as Numbers:** With no digits in the script, quantities ($\times 2, \times 3$) are written via direct repetition (`chol chol` — 47 times; `chol chol chol` — 5 times).
   * **Horizontal Micro-Cycle (1,705 long lines):** Every line acts as a directional process from left to right: *Input/Mixing (`qo-`, `daiin`)* $\rightarrow$ *Heating/Reaction (`-edy`)* $\rightarrow$ *Output to Receiver & End (`ot-`, `-am`)*.

3. **Graph Matching & Blind Humoral Atlas:**
   * Distributive graph matching (Engine B) grouped the Top-200 core into 10 functional roles, automatically separating **descriptive plant catalogs** (`0.0%` action verbs, e.g., `f15v`, `f14v`) from **distillation procedures** (`f75r–f84v`, `f103r–f116r`).
   * A blind **Humoral Atlas** (`voynich_herbal_atlas.txt`) sorted all 118 herbal pages into 5 pharmacological profiles that matched actual drawings on the scans (root-heavy `f1v`, `f39r`, `f43r`; bitter/toxic `f16v`, `f17r`; aquatic `f2v`).

4. **Codicological & Visual Parallels (`BSB Clm 28531` & `f116v`):**
   * Layout and botanical motifs align closely with the 15th-century North Italian herbal **BSB Clm 28531** (Munich), including *Nenufar* (`f2v`), *Aristolochia* with a dragon (`f25v`), and balsam trees in walled fortresses.
   * Cross-section triangulation mapped **284 bridges** connecting Herbal illustrations, Pharma jar/root labels (`f88r–f102v`), and Starred Recipes (`f103r–f116r`), supported by the Early New High German distillation note on `f116v` (*valsch vbren so nim...*).

---

## Files in This Repository

* `VOYNICH_FULL_TRANSLATED_FINAL.txt` — Full structural-pharmacopoeial translation of all **5,217 lines** of MS 408 with 27 triangulated plant/root anchors integrated (in Russian).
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
* **Вклад ИИ:** написание ~50 исследовательских скриптов на Python для очистки корпуса по расстоянию Левенштейна, морфологического разбора, графового выравнивания (Graph Matching), статистической проверки гипотез и сборки итоговых таблиц на базе транскрипции *Zandbergen-Landini (ZL)*.

Мы не претендуем на сенсационную «фонетическую расшифровку» (наши же криптографические тесты показали невозможность простой моноалфавитной подстановки). Вместо этого проект предлагает **очищенный от шума корпус, воспроизводимые скрипты и логически непротиворечивую структурно-фармакопейную модель** текста.

---

## Основные результаты

1. **Ключ «неотредактированных описок писца» (декомпозиция 95.9% текста):**
   * **Контрольный тест на нулевой модели (`scripts/null_model_test.py`):** прогон того же сжатия ($d \le 2$ к Топ-200 слов) на случайно перемешанном тексте с сохранением длин слов и частот символов сжимает лишь **42.10%** токенов против **92.99%** в реальном MS 408 (**+50.89%** чистого структурного сигнала).
   * Из-за отсутствия зачёркиваний на дорогом пергаменте все **8 058 уникальных словоформ EVA** традиционно считались отдельными словами.
   * Учёт неисправленных описок ($d \le 2$), колебаний гласных (`o/e`, `i/ii`) и слитных пар слов сжимает **95.9% всех 38 350 токенов** до ядра из **200 базовых операторов (54.0%)**, скрибальных вариаций с эффектом моторной инерции (**38.8%**) и слитных биграмм (**3.1%**).
   * Оставшиеся **4.1%** (`1 511` уникальных слов) образуют чистые предметные якоря.

2. **Внутренняя грамматика и механика строки:**
   * **Закон «одной виселицы» (`97.65%`):** в одном слове встречается не более одного высокого символа (`k, t, p, f`) в роли структурного ядра.
   * **Переключение «скамеечкой» (`-dy` $\rightarrow$ `-y`):** добавление лигатуры-«скамеечки» (`ckh, cth, cph, cfh`) переводит слово из глагольного класса (`-dy`) в качественный (`-y` в `71.0%` случаев).
   * **Повтор слова вместо цифр:** при отсутствии цифр кратность ($\times 2, \times 3$) передаётся прямым повтором слова (`chol chol` — 47 раз, `chol chol chol` — 5 раз).
   * **Горизонтальный микро-цикл (1 705 длинных строк):** каждая строка работает как направленный технологический вектор слева направо: *Ввод/Смесь (`qo-`, `daiin`)* $\rightarrow$ *Нагрев/Реакция (`-edy`)* $\rightarrow$ *Отвод в приёмник и финал (`ot-`, `-am`)*.

3. **Графовый словарь и слепой Гуморальный атлас:**
   * Выравнивание графов переходов (Движок Б) распределило Топ-200 слов по 10 функциональным ролям, автоматически отделив **описательные страницы-каталоги** (`0.0%` глаголов действия: `f15v`, `f14v`) от **процедурных циклов дистилляции** (`f75r–f84v`, `f103r–f116r`).
   * Слепой **Гуморальный атлас** (`voynich_herbal_atlas.txt`) разделил все 118 листов Травника на 5 фармацевтических групп, точно совпавших с рисунками на сканах (корневые `f1v`, `f39r`, `f43r`; горькие/ядовитые `f16v`, `f17r`; водные `f2v`).

4. **Кодикологические параллели (`BSB Clm 28531` и лист `f116v`):**
   * Выявлена прямая художественная и композиционная связь с североитальянским травником XV века **BSB Clm 28531** (Мюнхен): кувшинка *Nenufar* (`f2v`), аристолохия с драконом (`f25v`), бальзамные сады в крепостях.
   * Перекрёстная триангуляция выявила **284 сквозных моста** между Травником, Аптекой (`f88r–f102v`) и Рецептами (`f103r–f116r`), подтверждённых ранненововерхненемецкой глоссой о перегонке на `f116v` (*valsch vbren so nim...*).

---

## Состав репозитория

* `VOYNICH_FULL_TRANSLATED_FINAL.txt` — Полный структурно-фармакопейный перевод всех **5 217 строк** манускрипта с интеграцией 27 опознанных растений и корней (на русском языке).
* `voynich_healed.txt` — Очищенный корпус с исправленными описками писца (`d=1, 2`) и расклеенными биграммами (`95.9%` покрытия).
* `voynich_top200_graph_dict.txt` — 10-классовый функциональный словарь ядра (результат выравнивания графов).
* `voynich_herbal_atlas.txt` — Слепой гуморальный атлас всех 118 страниц Травника (`f1r–f66v`).
* `voynich_true_roots.txt` и `voynich_atoms_classified.txt` — Реестр неразложимых корней и синтаксическая классификация редких якорей.
* `voynich_pharma_catalog_decoded.txt` — Трёхъязычный (латынь / североитальянский / средневерхненемецкий) каталог ярлыков Аптеки (`f88r–f102v`).
* `/scripts` — Python-скрипты для очистки корпуса, графового анализа, триангуляции и перевода.

*Примечание: исходный файл транскрипции (`ZL_ivtff_2b.txt`) в репозитории не размещается; актуальную версию можно скачать на сайте Рене Цандбергена [voynich.nu](https://voynich.nu).*

Author: Andrey Balashov (@xetland1), 2026
