#!/usr/bin/env python3
import re
import random
from pathlib import Path

random.seed(42)

CORE_38 = [
    'kodalchy', 'okshodeeeb', 'toeoky', 'oaorar', 'zepchy', 'pofochey', 'peshy', 'chkcheeu',
    'tdokchcfhy', 'ycphko', 'poeeockhey', 'yf', 'vo', 'ofadain', 'aofchal', 'okydseog',
    'oeepoaly', 'ypeeeg', 'chkchykoly', 'yakeg', 'stolpchy', 'ofalsheky', 'roseer', 'poraiiidy',
    'toeeedchy', 'dcheeckhos', 'psheodshy', 'oeeepchody', 'kesoar', 'rairapy', 'podaroar',
    'oeesysarx', 'deeoltedy', 'paichy', 'fcheokair', 'kshartar', 'opailo', 'ykedckhy'
]

PAIRS = [
    ('o', 'a'), ('a', 'o'), ('k', 't'), ('t', 'k'),
    ('d', 'l'), ('l', 'd'), ('r', 'n'), ('n', 'r'),
    ('c', 'e'), ('e', 'c'), ('p', 'f'), ('f', 'p')
]

def norm_candidates(w):
    n1 = (
        w.replace('g', 'y')
         .replace('b', 'd')
         .replace('u', 'y')
         .replace('z', 's')
         .replace('x', 's')
         .replace('eee', 'ee')
         .replace('iii', 'ii')
    )
    cands = {n1}
    for i, ch in enumerate(n1):
        for a, b in PAIRS:
            if ch == a:
                cands.add(n1[:i] + b + n1[i + 1:])
        if ch in 'eioay':
            cands.add(n1[:i] + n1[i + 1:])
    return cands

def main():
    v134 = Path('VOYNICH_FULL_TRANSLATED_FINAL_v134.txt').read_text(encoding='utf-8')
    zl = Path('../voynich/ZL_ivtff_2b.txt').read_text(encoding='utf-8')

    lmap = {}
    for l in zl.splitlines():
        if not l.strip().startswith('#'):
            m = re.match(r'^<([^>]+)>\s*(.*)$', l)
            if m:
                clean = re.sub(r'<!.*?>|<[^>]*>|\[([^:\]]+):[^\]]+\]|\{([^}]*)\}|@\d+;|[?!*]', r'\1\2', m.group(2))
                toks = [w.strip().lower() for w in re.split(r'[.,\s]+', clean) if w.strip()]
                if toks:
                    lmap[m.group(1)] = toks

    tre = re.compile(r'(≈【[^】]+】|【[^】]+】|⟦[^⟧]+⟧)')
    dgloss = {}
    for l in v134.splitlines():
        m = re.match(r'^([a-zA-Z0-9.,@+*=\-]+)\s+(.*)$', l.strip())
        if m:
            ts = tre.findall(m.group(2))
            et = lmap.get(m.group(1), [])
            for i, t in enumerate(ts):
                if t.startswith('【') and i < len(et):
                    dgloss[et[i]] = t

    dset = set(dgloss.keys())
    hits, rem = [], []
    for w in CORE_38:
        match = next((c for c in norm_candidates(w) if c in dset), None)
        if match:
            hits.append(f'  * {w:13s} -> {match}{dgloss[match]}')
        else:
            rem.append(w)

    null_hits = 0
    for _ in range(2000):
        wl = list(random.choice(CORE_38))
        random.shuffle(wl)
        if any(c in dset for c in norm_candidates(''.join(wl))):
            null_hits += 1

    obs_r = len(hits) / len(CORE_38) * 100.0
    null_r = null_hits / 2000 * 100.0
    print(f'Combined Stroke + ED=1 hits: {len(hits)}/{len(CORE_38)} ({obs_r:.2f}% vs {null_r:.2f}% random null -> Lift = {obs_r/max(null_r,0.01):.2f}x)')
    print('\n'.join(hits))
    print(f'\nRemaining ({len(rem)}):', ', '.join(rem))

if __name__ == '__main__':
    main()
