"""summarize.py: the rates runs, rule by rule and bias by bias, beside PAIR-TOWER's refusing-rule runs.
TAKE-UP-20261202-001.  Reads out/run_rates_*/results.jsonl (latest record per case) and writes out/rates_summary.json.

Fields follow the PAIR-TOWER referee's names: "one layer" = some strict bound triple at a checkpoint; "free-reading
binding found" = the seeded screen found a binding set of crossing triples on free readings (a screen, not a reading);
"on 27 or more distinctions" = at a checkpoint whose stage holds at least 27 distinctions (fewer cannot hold nine
blocks).  Verdicts are per evaluated proposal: a birth with two faults is counted under the first in the gate's order
(no state; frozen or tie; bond of another shape; implied relations)."""
import json, glob, sys
from pathlib import Path
from collections import Counter, defaultdict
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from longrun import load_results


def flags(rows, key):
    one = any(r[key]['strict bound triples'] > 0 for r in rows if key in r)
    free = any(r[key].get('binding sets', 0) > 0 for r in rows if key in r)
    free27 = any(r[key].get('binding sets', 0) > 0 and r[key]['distinctions'] >= 27 for r in rows if key in r)
    return one, free, free27


def summarize(path):
    recs = [r['result'] for r in load_results(str(path)).values() if r['status'] == 'ok']
    out = {}
    for b in sorted({r['b'] for r in recs}):
        R = [r for r in recs if r['b'] == b]
        v = Counter(); ch = Counter(); lay = Counter(); firsts = []
        row = {'runs': len(R), 'stalled before 49 births': sum(r['stalled'] for r in R)}
        diff = [r for r in R if r['first implied knot at birth'] is not None]
        row['runs laying an implied knot (history differs from the refusing rule)'] = len(diff)
        for r in R:
            v.update(r['gate verdicts']); ch.update(r['implied-knot checks'])
            lay.update({k: v_ for k, v_ in r['births laying k implied knots'].items() if k != '0'})
        row['implied knots laid in all'] = sum(int(k) * n for k, n in lay.items())
        row['births by implied knots laid (k > 0)'] = dict(sorted(lay.items()))
        row['first implied knot at birth (min, median, max)'] = (
            [min(f := sorted(r['first implied knot at birth'] for r in diff)), f[len(f) // 2], max(f)] if diff else None)
        tot = sum(v.values())
        row['proposals evaluated'] = tot
        row['verdicts'] = dict(v)
        row['share of proposals whose only fault is implied relations'] = round(
            (v.get('kept, implied knots laid', 0) + v.get('implied relation unheld', 0)
             + v.get('two or more implied relations', 0)) / tot, 5) if tot else None
        row['implied-knot checks'] = dict(ch)
        row['PAIR-TOWER history reused (stage equal)'] = sum(r.get('same history as PAIR-TOWER (final stage equal)') is True
                                                             for r in R)
        row['PAIR-TOWER history differs though nothing laid'] = sum(
            r.get('same history as PAIR-TOWER (final stage equal)') is False for r in R)
        f_all = [flags(r['rows'], 'all knots') for r in R]
        # before the first implied knot the born knots are all the knots: fall back checkpoint by checkpoint (the
        # referee's fix; it changes no saved flag)
        f_born = [flags([{'born knots only': x.get('born knots only', x['all knots'])} for x in r['rows']], 'born knots only')
                  for r in R]
        row['one layer (all knots)'] = sum(x[0] for x in f_all)
        row['one layer (born knots only)'] = sum(x[0] for x in f_born)
        row['free-reading binding found (all knots)'] = sum(x[1] for x in f_all)
        row['free-reading binding found on 27 or more distinctions (all knots)'] = sum(x[2] for x in f_all)
        row['free-reading binding found on 27 or more distinctions (born knots only)'] = sum(x[2] for x in f_born)
        row['readings differ between all knots and born knots only (runs)'] = sum(a != c for a, c in zip(f_all, f_born))
        row['final distinctions (min, median, max)'] = (lambda d: [d[0], d[len(d) // 2], d[-1]])(
            sorted(len({x for k in r['final stage'] for x in k}) for r in R))
        out[str(b)] = row
    return out


if __name__ == '__main__':
    res = {}
    for d in sorted(glob.glob(str(HERE / 'out/run_rates_*'))):
        if d.endswith('_v1') or not Path(d, 'results.jsonl').exists():
            continue
        res[Path(d).name] = summarize(d)
    pt = json.load(open(ROOT / 'research/PAIR-TOWER-20261202-001/out/rates_summary.json'))
    res['PAIR-TOWER refusing rule (its rates_summary.json)'] = pt
    print(json.dumps(res, indent=1))
    json.dump(res, open(HERE / 'out/rates_summary.json', 'w'), indent=1)
