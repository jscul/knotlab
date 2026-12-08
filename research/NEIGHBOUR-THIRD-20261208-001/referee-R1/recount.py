"""Referee recount of credited-closing bands (own code; reads only the census JSONs).
Run from the repository root: .venv/bin/python -B research/NEIGHBOUR-THIRD-20261208-001/referee-R1/recount.py
"""
import json, glob, os, sys
from collections import Counter, defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
NB = sorted(glob.glob(os.path.join(ROOT, 'research/NEIGHBOUR-THIRD-20261208-001/census/either_*.json')))
UN = sorted(p for p in glob.glob(os.path.join(ROOT, 'research/RUNNING-CLOSINGS-20261207-001/census/*.json'))
            if not p.endswith('summary.json') and 'run_139' not in p)

def bandof(n):
    if n <= 75: return 'le75'
    if n <= 150: return '75-150'
    if n <= 300: return '150-300'
    if n <= 600: return '300-600'
    if n <= 1200: return '600-1200'
    return 'over1200'

def load(p):
    d = json.load(open(p))
    tape = d['tape']
    t = json.load(open(os.path.join(ROOT, tape))) if os.path.exists(os.path.join(ROOT, tape)) else None
    return d, t

out = {}
for label, paths in (('neighbour', NB), ('uniform', UN)):
    for p in paths:
        d, t = load(p)
        name = os.path.basename(p)[:-5]
        c = Counter(); excluded = []
        for r in d['closings']:
            if r['birth'] <= 10 and r['depth'] >= 2:
                excluded.append((r['birth'], r['operands'], r['free'], r['depth'], r['n'])); continue
            b = bandof(r['n'])
            orig = sum(1 for v in r['operands'] if v < d['lower'])
            for k in ('all', 'orig%d' % orig, 're' if r['held_before'] else 'new', 'd%d' % r['depth'], 'nom%d' % r['nominal_depth']):
                c[(k, b)] += 1
            if r['nominal_depth'] >= 2 and r['depth'] == 1:
                c[('nom2_d1', 'any')] += 1
            if r['birth'] <= 10:
                c[('early_birth_le10', b)] += 1
        # cross-check: credited count in old_writes rows vs closings list
        cred_rows = sum(1 for w in d['old_writes'] if w[3])
        # max names reached: last window names, plus the tape's final names
        last_names = d['windows'][-1]['names'] if d['windows'] else None
        maxn = max((r['n'] for r in d['closings']), default=None)
        final = t['result']['final_names'] if t and 'result' in t else None
        out[name] = {'group': label, 'counts': {f'{k}|{b}': v for (k, b), v in sorted(c.items())},
                     'excluded': excluded, 'closings': len(d['closings']), 'credited_rows': cred_rows,
                     'births': d['births'], 'last_window_names': last_names, 'max_closing_n': maxn, 'tape_final_names': final,
                     'tape_births_field': (t or {}).get('births'), 'tape': d['tape']}

def pooled(names, k='all'):
    a = sum(out[n]['counts'].get(f'{k}|300-600', 0) for n in names)
    b = sum(out[n]['counts'].get(f'{k}|600-1200', 0) for n in names)
    return a, b, (round(b / a, 3) if a else None)

groups = {
    'neighbour bare': [n for n in out if out[n]['group'] == 'neighbour' and 'bare' in n],
    'neighbour after-ten': [n for n in out if out[n]['group'] == 'neighbour' and 'after_ten' in n],
    'uniform bare': [n for n in out if out[n]['group'] == 'uniform' and n.startswith('run_47')],
    'uniform after-ten': [n for n in out if out[n]['group'] == 'uniform' and n.startswith('after10')],
}
groups['neighbour all'] = groups['neighbour bare'] + groups['neighbour after-ten']
groups['uniform all'] = groups['uniform bare'] + groups['uniform after-ten']
summary = {}
for g, ns in groups.items():
    row = {'tapes': len(ns)}
    for k in ('all', 'orig0', 'orig1', 'orig2', 'new', 're', 'd1', 'd2', 'nom2'):
        row[k] = pooled(ns, k)
    row['to300_all'] = sum(out[n]['counts'].get(f'all|{b}', 0) for n in ns for b in ('le75', '75-150', '150-300'))
    row['doublings'] = {b: sum(out[n]['counts'].get(f'all|{b}', 0) for n in ns) for b in ('le75', '75-150', '150-300', '300-600', '600-1200', 'over1200')}
    row['per_tape'] = {n: pooled([n]) for n in ns}
    row['below_one'] = sum(1 for n in ns if pooled([n])[2] is not None and pooled([n])[2] < 1)
    row['nom2_d1'] = sum(out[n]['counts'].get('nom2_d1|any', 0) for n in ns)
    row['names_reached'] = {n: (out[n]['tape_final_names'], out[n]['last_window_names'], out[n]['max_closing_n'], out[n]['births']) for n in ns}
    summary[g] = row
json.dump({'tapes': out, 'groups': summary}, open(os.path.join(os.path.dirname(__file__), 'recount.json'), 'w'), indent=1)
for g, row in summary.items():
    print(g, row['tapes'], 'all', row['all'], 'below1', row['below_one'], 'to300', row['to300_all'])
    print('   orig2', row['orig2'], 'orig1', row['orig1'], 'orig0', row['orig0'], 'new', row['new'], 're', row['re'], 'd2', row['d2'], 'nom2', row['nom2'], 'nom2_d1', row['nom2_d1'])
    print('   doublings', row['doublings'])
    print('   per tape', row['per_tape'])
    print('   names', row['names_reached'])
for n in out:
    if out[n]['excluded'] or out[n]['closings'] != out[n]['credited_rows']:
        print(n, 'excluded', out[n]['excluded'], 'closings', out[n]['closings'], 'credited rows', out[n]['credited_rows'])
