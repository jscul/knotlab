"""Collect the search's runs into analysis.json.

Exact search (exact/*.json, first version; exact2/*.json, second version with C' and E'): per base and bound, the
stages and, per number of births, the closes with three upper-born names after two earlier closes and how many meet A, B,
A and B together (one free name), C (C' in the second version) and E'; survivors meet A, B and C (C');
separate*.json: survivors meeting D (and E'); graded_separate*.json: the reader on those in every legal order. Reader search
(runs/*.json, 7 births) and the partial reversed-order runs (swap/*.json). Run from the repository root:
  .venv/bin/python -B research/WEAVE-PAID-SEARCH-20261208-001/analyze.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import json
import re

HERE = Path(__file__).resolve().parent


def exact(folder='exact'):
    out = {}
    for path in sorted((HERE / folder).glob('s*_n60_k6_b*_w*.json')):
        seed, births, w = map(int, re.match(r's(\d+)_n60_k6_b(\d+)_w(\d+)\.json', path.name).groups())
        r = json.loads(path.read_text())['windows'][0]
        key = f'sample {seed}, up to {births} births'
        o = out.setdefault(key, {'stretches': 0, 'stages': Counter(), 'by_births': defaultdict(Counter),
                                 'stretches_with_survivors': 0, 'survivors': 0, 'allowed_patterns': Counter()})
        o['stretches'] += 1
        o['allowed_patterns'][r['allowed_patterns']] += 1
        for d, n in enumerate(r['states_at_depth']):
            o['stages'][d] += n
        for k, v in r['tally'].items():
            m = re.match(r'(candidates|A|B|C|AB|ABC|ABE)_d(\d+)', k)
            if m:
                o['by_births'][int(m.group(2))][m.group(1)] += v
        for s in r['survivors']:
            o['by_births'][len(s['continuation']) + 1]['survivors'] += 1
        o['survivors'] += len(r['survivors'])
        o['stretches_with_survivors'] += bool(r['survivors'])
    for o in out.values():
        o['stages'] = dict(sorted(o['stages'].items()))
        o['by_births'] = {d: dict(c) for d, c in sorted(o['by_births'].items())}
        o['allowed_patterns'] = dict(o['allowed_patterns'])
    return out


def reader():
    runs = [json.loads(p.read_text()) for p in sorted((HERE / 'runs').glob('s0_n60_k6_b7_w*.json'))]
    ws = [w for r in runs for w in r['windows']]
    swap = [json.loads(p.read_text()) for p in sorted((HERE / 'swap').glob('s0_n60_k6_b7_rev_w*.json'))]
    sw = [w for r in swap for w in r['windows']]
    tally = Counter()
    for w in sw:
        tally.update(w.get('reader_tally', {}))
    return {'forward_7_births': {'stretches': len(ws), 'graded': sum(w.get('candidates_graded', 0) for w in ws),
                                 'depth_two_credits': sum(len(w['depth_two_credits']) for w in ws),
                                 'paid': sum(bool(w.get('paid_found')) for w in ws)},
            'reversed_7_births_partial': {'stretches': len(sw),
                                          'graded': sum(w.get('candidates_graded', 0) for w in sw),
                                          'depth_two_credits': sum(len(w['depth_two_credits']) for w in sw),
                                          'reader_tally': dict(tally)}}


def main():
    res = {'exact': exact(), 'exact2': exact('exact2'), 'reader': reader()}
    for name in ('separate.json', 'separate2.json', 'graded_separate.json', 'graded_separate2.json', 'exact_control.json',
                 'exact_control2.json', 'separate_control.json', 'control.json'):
        p = HERE / name
        if p.exists():
            d = json.loads(p.read_text())
            res[name] = d.get('summary', {'passes': d.get('passes')})
    g0 = HERE / 'graded' / 's0_b10_w0.json'
    if g0.exists():
        d = json.loads(g0.read_text())
        res['stretch0_nine_birth_survivors_by_reader'] = [{k: s[k] for k in ('close', 'exact_free', 'orders',
                                                                               'credited_depth', 'paid_orders')}
                                                          for s in d['survivors']]
    (HERE / 'analysis.json').write_text(json.dumps(res, indent=1, default=list) + '\n')
    print(json.dumps(res, indent=1, default=list)[:4000])


if __name__ == '__main__':
    main()
