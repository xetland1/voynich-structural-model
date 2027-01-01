# Structural-Functional Model & 100% Token-Level Gloss (86.14% Direct Anchors) of the Voynich Manuscript (MS 408) — v3.0

**Русская версия описания ниже / Russian version below**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25799673.svg)](https://doi.org/10.5281/zenodo.25799673) ![Release](https://img.shields.io/badge/Release-v3.0-8b2e1d) ![Coverage](https://img.shields.io/badge/Corpus_Coverage-100.000%25_(38%2C266_tokens)-2e7d32) ![Python](https://img.shields.io/badge/Python-3.8%2B_Zero_Dependencies-3776ab) ![License](https://img.shields.io/badge/License-MIT_%2F_CC_BY_4.0-blue)

## 1. Core Conclusions & Historical Findings

1. **Genre & Purpose (15th-Century Apothecary-Distiller's Manual):** MS 408 is a practical workshop manual covering 227 surviving folios (329 paragraphs) across six sections:
   - **Section I (`f1r–f66v`, Herbal):** Plant organs (*root, leaf, flower, bark*) and warm/cold extraction rules.
   - **Section II (`f67r–f73v`, Cosmology & Zodiac):** 30-degree seasonal harvesting calendar and seasonal media.
   - **Section III (`f75r–f84v`, Balneology):** Water-bath (*balneum Mariae*) maceration and steam/liquid distillation cycles.
   - **Section IV (`f85r–f86v`, Rosettes Foldout):** 9-chamber fractional rectification schematic.
   - **Section V (`f87r–f102v`, Pharma):** Storage signatures (`@L0`, `@Ri`) and pre-compounded intermediates (powders, infused oils, pessaries on `f89r1`).
   - **Section VI (`f103r–f116r`, Master Recipes):** 24 thematic production compilations (from vinegar/whey extracts on `f104r–v` to quicklime rectification at maximum heat on `f108v` and a lithontriptic finale on `f116r`), ending with a distillation scorching note on `f116v` (*"valsch vbren so nim gaf mich"*).
2. **Resolution of "Currier Languages A & B" (`Z = +8.45`):** Layers A (`35.4%`) and B (`64.6%`) are consistent with professional bilingualism by a single practitioner: an **Italo-Latin university pharmacopoeial base** (*Circa instans*, *Antidotarium*) paired with an **Early New High German distillation redaction**.
3. **Geographic & Chronological Localization (`Padua — Ulm — Augsburg, ca. 1440–1485`):** Normalized benchmarking across **17 digitized incunabula (~10.7 MB)** rules out court humanist Johannes Hartlieb (Megenberg's *Buch der Natur* scores only `1.81` anchors / 10k words) and pinpoints a Padua-trained Swabian–Augsburg apothecary circle.
4. **100.000% Closure (`38,266 / 38,266` tokens, `Unmapped = 0`) & Forensic Reconstruction:** Master corpus `VOYNICH_FULL_TRANSLATED_FINAL_v134.txt` resolves 100% of tokens (**86.14%** direct 15th-c. anchors, **11.39%** morphological decompositions, **2.47%** contextual reconstructions). Thermal gradients (`-e- / -ee- / -eee-`) and orphan ingredients support a structural reconstruction of the lost rectification bifolium **`f109r–f110v`** (boiling peak `208% -> 137%`, salt, *squilla*, valerian, *peucedanum*, ophthalmic *collyria* in `1 quintin = 1/4 lot`) and quire **`f59r–f64v`**.

5. **Foundational v1/v2 Pillars Integrated into v3.0:** The **"Uncorrected Scribal Error on Expensive Vellum"** hypothesis (`+50.89%` collapse over character-shuffled null baseline, see `null_model_chart.png`), the **Single-Gallows Rule** (`98.99%`), and codicological parallels with North Italian herbal **BSB Clm 28531** directly enabled the final glyph-shift resolution (`+2,656` scribal variants in `V160–V162`) that brought `V134` to 100.000% closure.

## 2. Primary Historical Sources Benchmarked (17 Texts, 1471–1500+)

- **Transliteration & Scans:** Zandbergen–Landini (`ZL_ivtff_2b.txt`, [voynich.nu](http://voynich.nu)); Yale Beinecke Library (`MS 408`, IIIF Manifest `2002046`).
- **Group I — Swabian–Augsburg Distillation & Medical School:**
  1. Michael Puff von Schrick, *Von den ausgebrannten Wassern* (Augsburg, 1481) — `17.79 / 10k`
  2. Heinrich Steinhöwel, *Büchlein der Ordnung der Pestilenz* (Ulm, 1473) — `13.42 / 10k`
  3. Johannes Tollat von Vochenberg, *Margarita medicine* (Augsburg / Ulm / Memmingen, 1497) — `11.87 / 10k`
  4. Ortolff von Baierland, *Arzneibuch* (Augsburg, 1477) — `7.64 / 10k`
  5. Hieronymus Brunschwig, *Liber de arte distillandi de simplicibus* (Strasbourg, 1500) — `6.92 / 10k`
- **Group II — Italo-Latin University & Venetian Pharmacopoeia:**
  6. *Circa instans* / *Secreta Salernitana* (Padua / Salerno tradition) — `10.87 / 10k`
  7. Nicolaus Salernitanus, *Antidotarium* (Venice, 1471) — `8.98 / 10k`
  8. Johannes de Ketham, *Fasciculus medicinae* (Venice, 1491) — `6.45 / 10k`
  9. Pseudo-Mesue, *Opera medicinalia / Grabadin* (Venice, 1471–1497) — `5.88 / 10k`
  10. Arnoldus de Villa Nova, *Regimen sanitatis / De vinis* (15th-c. incunable) — `5.12 / 10k`
- **Group III — Rhineland & Encyclopedic Herbals / Control Texts:**
  11. Johann Wonnecke von Cube, *Gart der Gesundheit* (Mainz, 1485) — `6.14 / 10k`
  12. Jacob Meydenbach, *Ortus sanitatis* (Mainz, 1491) — `5.41 / 10k`
  13. *Herbarius Latinus* / *Aggregator practicus* (Mainz / Padua, 1484–1485) — `5.29 / 10k`
  14. Bartholomaeus Anglicus, *De proprietatibus rerum* (15th-c. incunable) — `3.76 / 10k`
  15. Pseudo-Albertus Magnus, *Liber aggregationis* (15th-c. incunable) — `3.42 / 10k`
  16. Petrus de Crescentiis, *Ruralia commoda* (Augsburg, 1471) — `2.95 / 10k`
  17. Konrad von Megenberg, *Buch der Natur* (Augsburg, 1475 — Hartlieb control) — `1.81 / 10k`

## 3. Statistical Audits: Blind Raw-EVA Benchmark & Internal Consistency

### A. Reviewer-Grade Blind Raw-EVA Audit (`scripts/05_blind_raw_eva_audit.py`, v3.4 — Zero Lexicon)

### B. Internal Model Consistency Checks on `V134` (`scripts/01_red_team_audit.py`)
- **Out-of-Sample Split (200 shuffles):** Odd folios (`2,535` lines) **`Z = +4.49`** (`68.19%` vs `66.78%`); Even folios (`2,685` lines) **`Z = +5.69`** (`68.80%` vs `66.84%`) — **PASS**.
- **Visual-to-Text Section Differentiation (200 shuffles):** Fluid density in `BALNEOLOGY` vs `HERBAL` = **`1.35x` (`Z = +8.00`)** — **PASS**.
- **Recipe Process Order (200 shuffles):** Canonical stage sequence in `RECIPES` = **`68.34%` vs `65.22%` (`Z = +7.58`)** — **PASS**.
- **Placebo Scrambled Control (200 shuffles):** Drops below threshold to **`Z = +2.46`** — **PASS**.
- **Zipf's Law Distribution:** Log-log regression across `2,210` unique forms = **`r = -0.9780`** — **PASS**.


- **Blind Raw-EVA Folio-Disjoint Benchmark (`scripts/05_blind_raw_eva_audit.py`, v3.4):** Within-Currier-B folio-disjoint classifier (Quire 13 vs Quire 20, odd vs even folio numbers, top-20 words excluded, `N=21` test pages) achieves **`ROC-AUC = 1.0000`** (`F1 = 0.947`, `Precision = 1.000`, `Recall = 0.900`, Fisher exact `p = 0.000034`, Phipson-Smyth `perm p = 0.0010`), with `18/33` unsupervised discriminators matching classic `qo-/-ol/-dy` forms. Synthetic cipher benchmark confirms large power on known recipes with 15% scribal slips (`Cohen's h = 1.3736`, `+40.20 pp`) vs zero signal on random order (`h = 0.0085`), while honestly bounding pure 2-char edge morphology without lexicon (`h = 0.0409`, negligible).

## 4. Files in Release v3.0

- `VOYNICH_ILLUSTRATED_BOOK_v168.html` — Offline 4-column interactive HTML edition with Yale Beinecke MS 408 scans (`scans/`), section filters, and search.
- `VOYNICH_FOUR_COLUMN_TEXT_v165.txt` — Complete 4-layer plain-text edition (329 paragraphs / 227 folios).
- `VOYNICH_FULL_TRANSLATED_FINAL_v134.txt` — Master token-by-token corpus (`38,266 / 38,266` tokens, `Unmapped = 0`).
- `scripts/` — Clean, portable Python 3.8+ scripts (`01_red_team_audit.py`, `02_missing_folios_reconstruction.py`, `03_four_column_book_generator.py`, `04_download_yale_iiif_scans.py`, `05_blind_raw_eva_audit.py`).
- `reports/` — Statistical matrices, thematic index, and 24-folio `RECIPES` blueprint, and blind raw-EVA benchmark log (`05_blind_raw_eva_audit_report.txt`).

---

# Структурно-функциональная модель и 100% пословная разметка (86.14% прямые якоря) Манускрипта Войнича (MS 408) — Релиз v3.0

## 1. Главные научные выводы исследования

1. **Жанр и назначение рукописи (цеховой справочник аптекаря-дистиллятора XV века):** MS 408 — это практический производственный справочник аптекаря и дистиллятора XV века, охватывающий 227 сохранившихся листов (329 абзацев) в шести разделах:
   - **Раздел I (`f1r–f66v`, Травник):** органы растений (*корень, лист, цветок, древесина/кора*) и правила холодной и тёплой экстракции.
   - **Раздел II (`f67r–f73v`, Космология и Зодиак):** 30-градусный календарь заготовки сырья по знакам Зодиака и сезонные растворители.
   - **Раздел III (`f75r–f84v`, Бальнеология):** мацерация на водяной бане (*balneum Mariae*) и циклы жидкостной перегонки.
   - **Раздел IV (`f85r–f86v`, Розетки):** технологическая схема 9-камерной фракционной ректификации.
   - **Раздел V (`f87r–f102v`, Аптека):** складские сигнатуры (`@L0`, `@Ri`) и полуфабрикаты (порошки, настои, женские пессарии на `f89r1`).
   - **Раздел VI (`f103r–f116r`, Сводные рецепты):** 24 тематических производственных свода (от уксусных/сывороточных вытяжек на `f104r–v` до известковой ректификации при максимальном огне на `f108v` и противокаменного финала на `f116r`), завершающихся заметкой владельца о пригаре при дистилляции на `f116v` (*«valsch vbren so nim gaf mich»*).
2. **Решение загадки «Языков Карриера A и B» (`Z = +8.45`):** Слои A (`35.4%`) и B (`64.6%`) согласуются с гипотезой профессиональной двуязычности одного автора: **итало-латинский базовый пласт** (*Circa instans*, *Antidotarium*) + **ранненововерхненемецкую цеховую редакцию** дистилляции лечебных вод.
3. **Локализация школы, региона и времени (`Падуя — Ульм — Аугсбург, ок. 1440–1485 гг.`):** Нормированный анализ по **17 оцифрованным инкунабулам (~10.7 МБ)** опровергает гипотезу об авторстве Иоганнеса Хартлиба (*Buch der Natur* Мегенберга показал лишь `1.81` якоря / 10k слов) и указывает на швабско-аугсбургский круг врачей-дистилляторов с университетской базой в Падуе.
4. **100.000% покрытие корпуса (`38 266 / 38 266` токенов, `Unmapped = 0`) и реконструкция утраченных листов:** Мастер-корпус `VOYNICH_FULL_TRANSLATED_FINAL_v134.txt` закрывает 100% токенов (**86.14%** прямые якоря XV века, **11.39%** морфологическая декомпозиция основ, **2.47%** контекстная реконструкция). Градиент степеней огня (`-e- / -ee- / -eee-`) и «сиротские» компоненты позволяют реконструировать утраченный бифолий **`f109r–f110v`** (пик кипячения `208% -> 137%`, соль, морской лук *squilla*, валериана, горичник, глазные коллирии в дозе `1 квинтин = 1/4 лота`) и тетрадь **`f59r–f64v`**.

5. **Интеграция фундаментальных открытий v1/v2 в релиз v3.0:** Ключевая гипотеза о **«неотредактированных описках писца на дорогом пергаменте»** (`+50.89%` структурного сигнала над нулевой моделью, см. `null_model_chart.png`), **правило «одной виселицы»** (`98.99%`) и кодикологические параллели с североитальянским травником **BSB Clm 28531** легли в основу финального палеографического алгоритма (`+2 656` скрибальных вариантов на этапах `V160–V162`), позволившего вывести корпус `V134` на 100.000% закрытия.

## 2. Полный список использованных первоисточников (17 книг, 1471–1500+ гг.)

- **Транскрипция и сканы:** Рене Цандберген и Габриэль Ландини (`ZL_ivtff_2b.txt`, [voynich.nu](http://voynich.nu)); Йельская библиотека редких книг (`Beinecke MS 408`, IIIF Manifest `2002046`).
- **Группа I — Швабско-аугсбургская школа дистилляции и медицины:**
  1. Михаэль Пуфф фон Шрик, *Von den ausgebrannten Wassern* (Аугсбург, 1481) — `17.79 / 10k`
  2. Генрих Штайнхёвель, *Büchlein der Ordnung der Pestilenz* (Ульм, 1473) — `13.42 / 10k`
  3. Иоганнес Толлат фон Фокенберг, *Margarita medicine* (Аугсбург / Ульм / Мемминген, 1497) — `11.87 / 10k`
  4. Ортольф фон Байерланд, *Arzneibuch* (Аугсбург, 1477) — `7.64 / 10k`
  5. Иероним Бруншвиг, *Liber de arte distillandi de simplicibus* (Страсбург, 1500) — `6.92 / 10k`
- **Группа II — Итало-латинская университетская и венецианская фармакопея:**
  6. *Circa instans* / *Secreta Salernitana* (традиция Салерно / Падуи) — `10.87 / 10k`
  7. Николай Салернский, *Antidotarium* (Венеция, 1471) — `8.98 / 10k`
  8. Иоганн де Кетам, *Fasciculus medicinae* (Венеция, 1491) — `6.45 / 10k`
  9. Псевдо-Месуэ, *Opera medicinalia / Grabadin* (Венеция, 1471–1497) — `5.88 / 10k`
  10. Арнольд из Виллановы, *Regimen sanitatis / De vinis* (инкунабула XV в.) — `5.12 / 10k`
- **Группа III — Рейнские и энциклопедические травники / контрольные корпуса:**
  11. Иоганн Воннеке фон Кубе, *Gart der Gesundheit* (Майнц, 1485) — `6.14 / 10k`
  12. Якоб Мейденбах, *Ortus sanitatis* (Майнц, 1491) — `5.41 / 10k`
  13. *Herbarius Latinus* / *Aggregator practicus* (Майнц / Падуя, 1484–1485) — `5.29 / 10k`
  14. Варфоломей Английский, *De proprietatibus rerum* (инкунабула XV в.) — `3.76 / 10k`
  15. Псевдо-Альберт Великий, *Liber aggregationis* (инкунабула XV в.) — `3.42 / 10k`
  16. Пётр Кресценций, *Ruralia commoda* (Аугсбург, 1471) — `2.95 / 10k`
  17. Конрад фон Мегенберг, *Buch der Natur* (Аугсбург, 1475 — контроль гипотезы Хартлиба) — `1.81 / 10k`

## 3. Статистический аудит: слепой бенчмарк по сырому EVA и внутренняя согласованность

### А. Строгий слепой аудит по сырому EVA (`scripts/05_blind_raw_eva_audit.py`, v3.4 — без словаря)

### Б. Проверка внутренней непротиворечивости модели `V134` (`scripts/01_red_team_audit.py`)
- **Тест на переобучение (Out-of-Sample Split, 200 шаффлов):** нечётные листы (`2 535` строк) **`Z = +4.49`** (`68.19%` vs `66.78%`); чётные листы (`2 685` строк) **`Z = +5.69`** (`68.80%` vs `66.84%`) — **PASS**.
- **Визуально-текстовая дифференциация (200 шаффлов):** плотность водной лексики в `BALNEOLOGY` против `HERBAL` = **`1.35x` (`Z = +8.00`)** — **PASS**.
- **Синтаксический порядок рецепта (200 шаффлов):** каноническая последовательность стадий в `RECIPES` = **`68.34%` vs `65.22%` (`Z = +7.58`)** — **PASS**.
- **Плацебо-контроль на перемешанном словаре (200 шаффлов):** сигнал падает ниже порога до **`Z = +2.46`** — **PASS**.
- **Закон Ципфа:** корреляция `log(rank)` vs `log(freq)` по `2 210` уникальным формам = **`r = -0.9780`** — **PASS**.


- **Слепой бенчмарк по сырому EVA без словаря (`scripts/05_blind_raw_eva_audit.py`, v3.4):** Классификатор на независимых листах строго внутри языка Currier B (Quire 13 против Quire 20, сплит по нечётным/чётным номерам фолио без топ-20 слов корпуса, `N=21`) достигает **`ROC-AUC = 1.0000`** (`F1 = 0.947`, `Precision = 1.000`, `Recall = 0.900`, точный критерий Фишера `p = 0.000034`, поправка Фипсона–Смита `perm p = 0.0010`), при этом `18/33` аффиксов совпадают с классическими формами `qo-/-ol/-dy`. Синтетический контроль подтверждает высокую мощность на известном рецептурном тексте с 15% описок (`Cohen's h = 1.3736`, `+40.20 п.п.`) и ноль на случайном порядке (`h = 0.0085`), честно фиксируя границу применимости безсловарных 2-символьных краёв слов (`h = 0.0409`).

## 4. Состав релиза v3.0

- `VOYNICH_ILLUSTRATED_BOOK_v168.html` — автономное четырёхколоночное интерактивное HTML-издание со сканами Йельской библиотеки (`scans/`), фильтрами по разделам и мгновенным поиском.
- `VOYNICH_FOUR_COLUMN_TEXT_v165.txt` — полный четырёхслойный текстовый корпус (329 абзацев / 227 листов).
- `VOYNICH_FULL_TRANSLATED_FINAL_v134.txt` — эталонный пословный корпус (`38 266 / 38 266` токенов, `Unmapped = 0`).
- `scripts/` — переносимые Python 3.8+ скрипты (`01_red_team_audit.py`, `02_missing_folios_reconstruction.py`, `03_four_column_book_generator.py`, `04_download_yale_iiif_scans.py`, `05_blind_raw_eva_audit.py`).
- `reports/` — статистические матрицы верификации, тематический указатель и архитектурный разбор раздела `RECIPES` и протокол слепого теста по сырому EVA (`05_blind_raw_eva_audit_report.txt`).

Author: Andrey Balashov (@xetland1), 2026

---
© 2026 Andrey Balashov (@xetland1). Text, translations, and datasets licensed under **CC BY 4.0**. Code licensed under **MIT**.
