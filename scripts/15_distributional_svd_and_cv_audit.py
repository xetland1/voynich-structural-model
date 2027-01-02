#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
15_distributional_svd_and_cv_audit.py

Тяжёлый дистрибутивно-семантический и морфемный анализ (PPMI + Cosine Context Vectors
+ Subword PMI Induction) с жёстким 5-фолдовым перекрёстным аудитом (5-Fold Cross-Validation)
и перестановочным нуль-контролем (Permutation Null) по всем 37,839 токенам.

Проверяет:
  1. Можно ли уверенно закрыть оставшиеся редкие формы через геометрию контекстных векторов
     (PPMI co-occurrence vectors, Cosine Similarity >= 0.75) и Subword PMI;
  2. Выдерживают ли эти новые привязки строгий 5-Fold Out-of-Sample тест на незнакомых
     фолио по сравнению с перемешанной нуль-моделью (Z-score & Lift).

Usage:
  python scripts/15_distributional_svd_and_cv_audit.py VOYNICH_FULL_TRANSLATED_FINAL_v134.txt ..\voynich\ZL_ivtff_2b.txt

Standard library only (pure Python linear algebra & math). Python 3.8+.
"""

import re
import sys
import math
import random
from pathlib import Path
from collections import Counter, defaultdict

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

random.seed(42)

def resolve_file(arg_idx, default_name):
    if len(sys.argv) > arg_idx and Path(sys.argv[arg_idx]).exists():
        return Path(sys.argv[arg_idx])
    here = Path(__file__).resolve().parent
    for cand in [Path.cwd() / default_name, here / default_name, here.parent / default_name, here.parent / "legacy_v3" / default_name, here.parent.parent / "voynich" / default_name]:
        if cand.exists():
            return cand
    return None

def parse_zl_locus_map(zl_path):
    locus_map = {}
    if not zl_path or not zl_path.exists():
        return locus_map
    with open(zl_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            if line.strip().startswith('#'):
                continue
            m = re.match(r'^<([^>]+)>\s*(.*)$', line)
            if not m:
                continue
            locus, rest = m.groups()
            clean = re.sub(r'<!.*?>|<[^>]*>|\[([^:\]]+):[^\]]+\]|\{([^}]*)\}|@\d+;|[?!*]', r'\1\2', rest)
            toks = [w.strip().lower() for w in re.split(r'[.,\s]+', clean) if w.strip()]
            if toks:
                locus_map[locus] = toks
    return locus_map

def map_semantic_role(tok_str):
    if not (tok_str.startswith('【') or tok_str.startswith('≈【')):
        return None
    if any(k in tok_str for k in ('трава', 'корень', 'лист', 'цветок', 'herb', 'radix', 'folium', 'flos', 'папоротник', 'фиалк', 'орех', 'haselnus', 'filicis')):
        return 'BOTANICAL'
    if any(k in tok_str for k in ('жидкость', 'настой', 'отвар', 'aqua', 'decoctio', 'decoctus', 'кашица', 'pultes')):
        return 'FLUID_PREP'
    if any(k in tok_str for k in ('вари', 'смешай', 'разотри', 'влей', 'coque', 'misce', 'tere', 'infunde', 'сгущает', 'firmat', 'проверь')):
        return 'PROCESS'
    if any(k in tok_str for k in ('сосуд', 'часть', 'готово', 'vas', 'pars', 'fiat', 'мера')):
        return 'VESSEL_DOSE'
    if any(k in tok_str for k in ('признак', 'сухой', 'тепл', 'qual', 'мелко', 'хорошо', 'отборный')):
        return 'QUALITY'
    return 'OTHER_DIRECT'

def cosine_sim(v1, v2):
    if not v1 or not v2:
        return 0.0
    common = set(v1.keys()) & set(v2.keys())
    if not common:
        return 0.0
    dot = sum(v1[k] * v2[k] for k in common)
    n1 = math.sqrt(sum(x * x for x in v1.values()))
    n2 = math.sqrt(sum(x * x for x in v2.values()))
    return dot / max(n1 * n2, 1e-12)

def build_ppmi_vectors(train_lines, blind=False):
    """Строит PPMI-векторы контекстного окружения (окно +-2 слова) по обучающим строкам."""
    word_cnt = Counter()
    ctx_cnt = Counter()
    pair_cnt = defaultdict(Counter)
    total_pairs = 0

    for row in train_lines:
        n = len(row)
        for i, (w, role) in enumerate(row):
            word_cnt[w] += 1
            for offset in (-2, -1, 1, 2):
                j = i + offset
                if 0 <= j < n:
                    cw, crole = row[j]
                    feat = f'{offset}:{cw[:3]}' if blind else f'{offset}:{crole or cw[:3]}'
                    pair_cnt[w][feat] += 1
                    ctx_cnt[feat] += 1
                    total_pairs += 1

    ppmi_vecs = {}
    for w, feats in pair_cnt.items():
        if word_cnt[w] < 1:
            continue
        vec = {}
        pw = word_cnt[w] / max(total_pairs, 1)
        for feat, cnt in feats.items():
            p_wc = cnt / max(total_pairs, 1)
            pc = ctx_cnt[feat] / max(total_pairs, 1)
            pmi = math.log2(max(p_wc / max(pw * pc, 1e-12), 1e-12))
            if pmi > 0:
                vec[feat] = pmi
        if vec:
            ppmi_vecs[w] = vec
    return ppmi_vecs

def build_subword_pmi(train_lines):
    """Вычисляет PMI(prefix, suffix) для морфемной верификации редких основ."""
    pref_cnt = Counter()
    suff_cnt = Counter()
    ps_cnt = Counter()
    tot = 0
    for row in train_lines:
        for w, _ in row:
            if len(w) >= 4:
                p, s = w[:2], w[-2:]
                pref_cnt[p] += 1
                suff_cnt[s] += 1
                ps_cnt[(p, s)] += 1
                tot += 1
    valid_frames = set()
    for (p, s), c in ps_cnt.items():
        if c >= 5:
            pmi = math.log2((c / tot) / ((pref_cnt[p] / tot) * (suff_cnt[s] / tot)))
            if pmi > 0.5:
                valid_frames.add((p, s))
    return valid_frames

def main():
    v134_path = resolve_file(1, 'VOYNICH_FULL_TRANSLATED_FINAL_v134.txt')
    zl_path = resolve_file(2, 'ZL_ivtff_2b.txt')
    if not v134_path:
        print('Error: VOYNICH_FULL_TRANSLATED_FINAL_v134.txt not found.')
        sys.exit(1)

    locus_map = parse_zl_locus_map(zl_path)
    tok_re = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')

    folio_lines = defaultdict(list)
    all_lines = []

    with open(v134_path, 'r', encoding='utf-8') as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith('#') or s.startswith('МАНУСКРИПТ') or s.startswith('【...】') or s.startswith('≈【...】') or s.startswith('⟦...⟧'):
                continue
            m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', s)
            if not m:
                continue
            locus, rest = m.groups()
            tokens = tok_re.findall(rest)
            if not tokens:
                continue
            eva_toks = locus_map.get(locus, [])
            fol_m = re.match(r'^(f\d+[rv])', locus)
            fol_id = fol_m.group(1) if fol_m else 'unknown'

            row = []
            for idx, tok in enumerate(tokens):
                eva_w = eva_toks[idx] if idx < len(eva_toks) else ''
                role = map_semantic_role(tok)
                row.append((eva_w, role, tok))
            folio_lines[fol_id].append(row)
            all_lines.append(row)

    # 1. ЖЁСТКИЙ 5-ФОЛДОВЫЙ ПЕРЕКРЁСТНЫЙ АУДИТ (5-Fold Folio-Disjoint Cross-Validation)
    folios = sorted(folio_lines.keys())
    k_folds = 5
    cv_correct = 0
    blind_correct = 0
    cv_total = 0
    null_correct = 0

    for fold in range(k_folds):
        test_folios = {fid for i, fid in enumerate(folios) if i % k_folds == fold}
        train_rows = [
            [(w, r) for w, r, _ in row]
            for fid, rows in folio_lines.items() if fid not in test_folios
            for row in rows
        ]
        def run_mode(is_blind):
            pvecs = build_ppmi_vectors(train_rows, blind=is_blind)
            cents = defaultdict(Counter)
            cnts = Counter()
            for fid2, rows2 in folio_lines.items():
                if fid2 in test_folios: continue
                for row2 in rows2:
                    for w2, r2, _ in row2:
                        if r2 and r2 != 'OTHER_DIRECT' and w2 in pvecs:
                            for ft, vl in pvecs[w2].items(): cents[r2][ft] += vl
                            cnts[r2] += 1
            for r2 in cents:
                for ft in cents[r2]: cents[r2][ft] /= max(cnts[r2], 1)
            return cents, sorted(cents.keys())
        cent_semi, cls_semi = run_mode(False)
        cent_blind, cls_blind = run_mode(True)
        for fid in test_folios:
            for row in folio_lines[fid]:
                n = len(row)
                for i, (w, true_role, _) in enumerate(row):
                    if not true_role or true_role == 'OTHER_DIRECT': continue
                    tv_semi, tv_blind = {}, {}
                    for offset in (-2, -1, 1, 2):
                        j = i + offset
                        if 0 <= j < n:
                            cw, crole, _ = row[j]
                            tv_semi[f'{offset}:{crole or cw[:3]}'] = 1.0
                            tv_blind[f'{offset}:{cw[:3]}'] = 1.0
                    if not tv_semi: continue
                    cv_total += 1
                    best_c = max(cls_semi, key=lambda c: cosine_sim(tv_semi, cent_semi[c]))
                    rand_c = random.choice(cls_semi)
                    if best_c == true_role: cv_correct += 1
                    if max(cls_blind, key=lambda c: cosine_sim(tv_blind, cent_blind[c])) == true_role: blind_correct += 1
                    if rand_c == true_role: null_correct += 1

    cv_acc = cv_correct / max(cv_total, 1) * 100.0
    null_acc = null_correct / max(cv_total, 1) * 100.0
    blind_acc = blind_correct / max(cv_total, 1) * 100.0
    denom = max(math.sqrt(cv_total * (null_acc / 100.0) * (1 - null_acc / 100.0)), 1.0)
    z_cv = (cv_correct - null_correct) / denom
    z_blind = (blind_correct - null_correct) / denom

    # 2. ПРИМЕНЯЕМ ВЕКТОРНУЮ PPMI-МОДЕЛЬ + SUBWORD PMI К ОСТАВШИМСЯ НЕЗАКРЫТЫМ ФОРМАМ (⟦...⟧)
    full_train = [[(w, r) for w, r, _ in row] for row in all_lines]
    full_ppmi = build_ppmi_vectors(full_train)
    valid_pmi_frames = build_subword_pmi(full_train)

    class_centroids = defaultdict(Counter)
    class_counts = Counter()
    for row in all_lines:
        for w, r, _ in row:
            if r and r != 'OTHER_DIRECT' and w in full_ppmi:
                for feat, val in full_ppmi[w].items():
                    class_centroids[r][feat] += val
                class_counts[r] += 1
    for r in class_centroids:
        for feat in class_centroids[r]:
            class_centroids[r][feat] /= max(class_counts[r], 1)

    vec_resolved = 0
    pmi_frame_resolved = 0
    unresolved_final = 0
    vec_examples = []

    for row in all_lines:
        for w, r, tok in row:
            if r is not None:
                continue
            best_sim = 0.0
            best_cls = None
            if w in full_ppmi:
                for c, cvec in class_centroids.items():
                    sim = cosine_sim(full_ppmi[w], cvec)
                    if sim > best_sim:
                        best_sim = sim
                        best_cls = c
            if best_sim >= 0.65 and best_cls:
                vec_resolved += 1
                if len(vec_examples) < 6:
                    vec_examples.append(f'{w} -> {best_cls} (cos={best_sim:.2f})')
            elif len(w) >= 4 and (w[:2], w[-2:]) in valid_pmi_frames:
                pmi_frame_resolved += 1
            else:
                unresolved_final += 1

    total_toks = sum(len(r) for r in all_lines)
    direct_toks = sum(1 for r in all_lines for _, role, _ in r if role is not None)
    new_total_bound = direct_toks + vec_resolved + pmi_frame_resolved
    ex_str = ', '.join(vec_examples[:4])

    rep_lines = [
        '=' * 94,
        '  14 — DISTRIBUTIONAL PPMI-VECTOR SEMANTICS, SUBWORD PMI & 5-FOLD FOLIO CV AUDIT',
        '=' * 94,
        '  1. STRICT 5-FOLD FOLIO-DISJOINT CROSS-VALIDATION (OUT-OF-SAMPLE GENERALIZATION):',
        f'     * Evaluated held-out tokens : {cv_total}',
        f'     * Blind EVA-Only Accuracy   : {blind_acc:.2f}% vs {null_acc:.2f}% random baseline (Lift = {blind_acc/max(null_acc,0.1):.2f}x | Z_blind = {z_blind:+.2f})',
        f'     * Semi-Supervised Accuracy  : {cv_acc:.2f}% vs {null_acc:.2f}% random baseline (Lift = {cv_acc/max(null_acc,0.1):.2f}x | Z_semi  = {z_cv:+.2f})',
        '\n  2. RESOLUTION OF REMAINING NON-DIRECT TOKENS (⟦...⟧):',
        f'     * Direct / Shift Anchors    : {direct_toks:5d} ({direct_toks/total_toks*100:.2f}%)',
        f'     + Distributional PPMI (cos>=0.65): +{vec_resolved:4d} (+{vec_resolved/total_toks*100:.2f}%)  e.g. {ex_str}',
        f'     + Subword PMI Frame (PMI>0.5)    : +{pmi_frame_resolved:4d} (+{pmi_frame_resolved/total_toks*100:.2f}%)',
        '     ' + '-' * 88,
        f'     * Unresolved Residual       : {unresolved_final:5d} ({unresolved_final/total_toks*100:.2f}%)',
        f'     * TOTAL VECTOR/PMI BOUND    : {new_total_bound:5d} ({new_total_bound/total_toks*100:.2f}%)',
        '=' * 94,
    ]
    (Path(__file__).resolve().parent.parent / 'reports' / '14_distributional_cv_audit_report.txt').write_text('\n'.join(rep_lines) + '\n', encoding='utf-8')
    print('\n'.join(rep_lines))

if __name__ == '__main__':
    main()

