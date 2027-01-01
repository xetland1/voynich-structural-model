#!/usr/bin/env python3
# Copyright (c) 2026 Andrey Balashov (@xetland1)
# Code licensed under MIT; text, translations, and datasets licensed under CC BY 4.0.
r"""
19_network_topology_and_spatial_audit.py

Топологический анализ ориентированного графа переходов (PageRank + Shannon Entropy)
и аудит вертикального градиента внутри абзацев (Top -> Middle -> Bottom of Paragraph)
с нуль-контролем на перемешанных строках (500 итераций).

Usage:
  python scripts/19_network_topology_and_spatial_audit.py

Standard library only. Python 3.8+.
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

def folio_section(fid):
    m = re.match(r'^f(\d+)', fid)
    if not m:
        return 'OTHER'
    num = int(m.group(1))
    if num <= 66:
        return '1_HERBAL'
    if num <= 73:
        return '2_ZODIAC'
    if num <= 84:
        return '3_BALNEOLOGY'
    if num <= 86:
        return '4_ROSETTES'
    if num <= 102:
        return '5_PHARMA'
    return '6_RECIPES'

def parse_zl_locus_map(zl_path):
    locus_map = {}
    with open(zl_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            if line.strip().startswith('#'):
                continue
            m = re.match(r'^<([^>]+)>\s*(.*)$', line)
            if m:
                clean = re.sub(r'<!.*?>|<[^>]*>|\[([^:\]]+):[^\]]+\]|\{([^}]*)\}|@\d+;|[?!*]', r'\1\2', m.group(2))
                toks = [w.strip().lower() for w in re.split(r'[.,\s]+', clean) if w.strip()]
                if toks:
                    locus_map[m.group(1)] = toks
    return locus_map

def compute_pagerank(edges, nodes, damping=0.85, iters=30):
    n = len(nodes)
    if n == 0:
        return {}
    pr = {u: 1.0 / n for u in nodes}
    out_sum = {u: sum(edges[u].values()) for u in nodes}
    in_links = defaultdict(list)
    for u, nbrs in edges.items():
        for v, w in nbrs.items():
            in_links[v].append((u, w))

    for _ in range(iters):
        new_pr = {}
        sink_sum = sum(pr[u] for u in nodes if out_sum[u] == 0)
        for v in nodes:
            rank = (1.0 - damping) / n + damping * (sink_sum / n)
            for u, w in in_links[v]:
                rank += damping * pr[u] * (w / out_sum[u])
            new_pr[v] = rank
        pr = new_pr
    return pr

def classify_line_stage(toks):
    """Определяет долю начальных (сырьё/вход) и финальных (доза/готово/итог) маркеров в строке."""
    init_hits = sum(1 for t in toks if any(k in t for k in ('трава', 'корень', 'лист', 'цветок', 'herb', 'radix', 'folium', 'flos', 'папоротник', 'орех')))
    final_hits = sum(1 for t in toks if any(k in t for k in ('готово', 'часть', 'сосуд', 'мера', 'fiat', 'pars', 'vas', 'сгущает', 'firmat', 'камень', 'calculum')))
    return init_hits / max(len(toks), 1), final_hits / max(len(toks), 1)

def main():
    here = Path(__file__).resolve().parent
    repo_root = here.parent
    v134_path = repo_root / 'VOYNICH_FULL_TRANSLATED_FINAL_v134.txt'
    zl_path = Path(r'C:\Users\Andrey\Downloads\voynich\ZL_ivtff_2b.txt')

    if not v134_path.exists() or not zl_path.exists():
        print('Error: Required files not found.')
        sys.exit(1)

    locus_map = parse_zl_locus_map(zl_path)
    tok_re = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')

    edges = defaultdict(Counter)
    nodes = set()
    sec_bigrams = defaultdict(Counter)
    sec_unigrams = defaultdict(Counter)

    paragraphs = []
    cur_para = []
    cur_sec = '1_HERBAL'

    with open(v134_path, 'r', encoding='utf-8') as f:
        for line in f:
            s = line.strip()
            m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', s)
            if not m:
                continue
            locus, rest = m.groups()
            tokens = tok_re.findall(rest)
            eva_toks = locus_map.get(locus, [])
            if not tokens or not eva_toks:
                continue

            sec = folio_section(locus)
            for i in range(len(eva_toks)):
                w = eva_toks[i]
                nodes.add(w)
                sec_unigrams[sec][w] += 1
                if i + 1 < len(eva_toks):
                    w2 = eva_toks[i + 1]
                    edges[w][w2] += 1
                    sec_bigrams[sec][(w, w2)] += 1

            # Группируем в абзацы по маркерам @P0 / *P0 / +P0 / =P0
            if '@P' in locus or '*P' in locus:
                if len(cur_para) >= 3:
                    paragraphs.append((cur_sec, cur_para))
                cur_para = [tokens]
                cur_sec = sec
            else:
                cur_para.append(tokens)
                if '=P' in locus and len(cur_para) >= 3:
                    paragraphs.append((cur_sec, cur_para))
                    cur_para = []

    if len(cur_para) >= 3:
        paragraphs.append((cur_sec, cur_para))

    # 1. PageRank по всему графу переходов
    pr = compute_pagerank(edges, nodes)
    top_pr = sorted(pr.items(), key=lambda x: -x[1])[:12]

    # 2. Условная энтропия переходов H(W_{t+1} | W_t) по разделам
    sec_entropy = {}
    for sec in sorted(sec_unigrams.keys()):
        tot_b = sum(sec_bigrams[sec].values())
        tot_u = sum(sec_unigrams[sec].values())
        if tot_b == 0:
            continue
        h_cond = 0.0
        for (w1, w2), c12 in sec_bigrams[sec].items():
            p12 = c12 / tot_b
            p2_given_1 = c12 / max(sec_unigrams[sec][w1], 1)
            h_cond -= p12 * math.log2(max(p2_given_1, 1e-12))
        sec_entropy[sec] = (h_cond, tot_b)

    # 3. Вертикальный пространственный градиент внутри абзацев (Первая строка vs Последняя строка)
    obs_first_init, obs_last_final = [], []
    for _, p_lines in paragraphs:
        i0, _ = classify_line_stage(p_lines[0])
        _, f_last = classify_line_stage(p_lines[-1])
        obs_first_init.append(i0)
        obs_last_final.append(f_last)

    mean_first_init = sum(obs_first_init) / max(len(obs_first_init), 1)
    mean_last_final = sum(obs_last_final) / max(len(obs_last_final), 1)

    # Null-контроль: 500 перемешиваний порядка строк внутри каждого абзаца
    null_first, null_last = [], []
    for _ in range(500):
        nf, nl = [], []
        for _, p_lines in paragraphs:
            sh = p_lines[:]
            random.shuffle(sh)
            i0, _ = classify_line_stage(sh[0])
            _, f_last = classify_line_stage(sh[-1])
            nf.append(i0)
            nl.append(f_last)
        null_first.append(sum(nf) / max(len(nf), 1))
        null_last.append(sum(nl) / max(len(nl), 1))

    m_nf = sum(null_first) / len(null_first)
    sd_nf = math.sqrt(sum((x - m_nf) ** 2 for x in null_first) / len(null_first))
    z_first = (mean_first_init - m_nf) / max(sd_nf, 1e-9)

    m_nl = sum(null_last) / len(null_last)
    sd_nl = math.sqrt(sum((x - m_nl) ** 2 for x in null_last) / len(null_last))
    z_last = (mean_last_final - m_nl) / max(sd_nl, 1e-9)

    out = [
        '=' * 94,
        '  19 — DIRECTED TRANSITION GRAPH (PAGERANK) & WITHIN-PARAGRAPH SPATIAL GRADIENT AUDIT',
        '=' * 94,
        f'  Graph vertices (unique EVA forms) : {len(nodes)} | Directed edges : {sum(len(v) for v in edges.values())}',
        f'  Multi-line paragraphs evaluated   : {len(paragraphs)} (>= 3 lines each)\n',
        '  1. TOP-12 STRUCTURAL HUBS BY PAGERANK:',
        '     ' + ', '.join(f'{w} ({score:.4f})' for w, score in top_pr),
        '\n  2. CONDITIONAL TRANSITION ENTROPY H(W_{t+1} | W_t) ACROSS SECTIONS:'
    ]
    for sec, (h_val, cnt) in sec_entropy.items():
        out.append(f'     * {sec:15s} : H = {h_val:.3f} bits  (transitions = {cnt})')

    out.extend([
        '\n  3. WITHIN-PARAGRAPH VERTICAL GRADIENT (TOP LINE vs BOTTOM LINE, 500 SHUFFLES):',
        f'     * Paragraph-Initial Botanical Input : {mean_first_init*100:.2f}% vs {m_nf*100:.2f}% shuffled null -> Z = {z_first:+.2f}',
        f'     * Paragraph-Final Product/Dose      : {mean_last_final*100:.2f}% vs {m_nl*100:.2f}% shuffled null -> Z = {z_last:+.2f}',
        '=' * 94
    ])

    rep = repo_root / 'reports' / '19_network_and_spatial_report.txt'
    rep.write_text('\n'.join(out) + '\n', encoding='utf-8')
    print('\n'.join(out))

if __name__ == '__main__':
    main()
