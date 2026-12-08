"""Referee R1: compare the referee's runs (runs/*_author.json) with the study's stored exact2 files and separate2.json.
Run from the repository root: .venv/bin/python -B research/WEAVE-PAID-SEARCH-20261208-001/referee-R1/compare.py"""
import json, glob, re
from pathlib import Path
HERE = Path(__file__).resolve().parent
D = HERE.parent
sep = json.loads((D / 'separate2.json').read_text())['rows']
out = []
for f in sorted(glob.glob(str(HERE / 'runs' / 's*_w*_b*_author.json'))):
    m = json.loads(Path(f).read_text())
    seed, w, b = m['seed'], m['window_index'], m['births']
    stored_b = 10 if seed == 0 else 9
    st = json.loads((D / 'exact2' / f's{seed}_n60_k6_b{stored_b}_w{w}.json').read_text())['windows'][0]
    mismatches = []
    for k, v in st['tally'].items():
        d = int(re.search(r'_d(\d+)$', k).group(1)) if re.search(r'_d(\d+)$', k) else None
        if k == 'closes' or d is None or d > b:
            continue
        if m['tally'].get(k, 0) != v:
            mismatches.append((k, v, m['tally'].get(k, 0)))
    states_ok = m['states_at_depth'][:b] == st['states_at_depth'][:b]
    if b == stored_b:
        mine = {(json.dumps(r['continuation']), json.dumps(r['close'])): (sorted(r['free']), r['e']) for r in m['survivors']}
        theirs = {(json.dumps(r['continuation']), json.dumps(list(r['close']))): (sorted(r['free']), r['e']) for r in st['survivors']}
        surv_ok = mine == theirs
        # D and E' against separate2.json rows of this stretch
        srows = {(json.dumps([list(k) for k in r['continuation']]), json.dumps(list(r['close']))): r for r in sep
                 if r['seed'] == seed and r['window'] == w}
        d_mism = 0; d_pass = de_pass = 0
        for r in m['survivors']:
            key = (json.dumps(r['continuation']), json.dumps(r['close']))
            s = srows[key]
            mine_d = {f: r['d'][f] for f in r['d']}
            if mine_d != {k: v for k, v in s['free_d'].items()}:
                d_mism += 1
            d_pass += any(mine_d.values()); de_pass += any(mine_d[f] and r['e'][f] for f in mine_d)
        rec = {'run': Path(f).name, 'tally_mismatches': mismatches, 'states_equal': states_ok,
               'survivors_equal': surv_ok, 'survivors': len(mine), 'D_mismatches': d_mism,
               'D_pass': d_pass, 'D_and_E_pass': de_pass,
               'stored_D_pass': sum(r['passes_d'] for r in srows.values()),
               'stored_DE_pass': sum(r['passes_de'] for r in srows.values())}
    else:
        rec = {'run': Path(f).name, 'tally_mismatches': mismatches, 'states_equal': states_ok}
    rec['kept_vs_distinct_stages'] = list(zip(m['states_at_depth'], m['distinct_at_depth']))
    rec['candidates_kept_vs_distinct'] = {d: (m['tally'].get(f'candidates_d{d}', 0), m['distinct_candidates'].get(str(d), 0))
                                          for d in range(6, b + 1)}
    rec['ABE_vs_ABCE'] = {d: (m['tally'].get(f'ABE_d{d}', 0), m['tally'].get(f'ABCE_d{d}', 0)) for d in range(6, b + 1)}
    out.append(rec)
    print(json.dumps(rec))
(HERE / 'compare.json').write_text(json.dumps(out, indent=1) + '\n')
