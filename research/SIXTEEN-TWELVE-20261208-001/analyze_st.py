"""Tallies for both parts, written to analysis.json. Run from the repository root after births.py and the Part 2 jobs:
  .venv/bin/python -B research/SIXTEEN-TWELVE-20261208-001/analyze_st.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import glob
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/READER-GUARD-20261208-001'))
from guard import load   # noqa: E402


def arm(path):
    n = Path(path).name
    return 'closed 94' if 'closed' in n else 'open 94' if 'open' in n else 'one law 9/10' if 'c0.9' in n else 'one law 1/2'


def part1():
    d = json.loads((HERE / 'births.json').read_text())
    sets = d['sets']
    native = [r for r in sets if r['one_knot'] and r['names_present_before'] and not r['youngest_born_at_fall']]
    falls = [f for r in sets for f in r['falls'].values()]
    return {
        'sets': len(sets),
        'by_class': dict(Counter(str(tuple(r['signed_class'])) for r in sets)),
        'one_knot': sum(r['one_knot'] for r in sets),
        'one_knot_native': len(native),
        'one_knot_native_by_class': dict(Counter(str(tuple(r['signed_class'])) for r in native)),
        'one_knot_youngest_born_there': sum(r['one_knot'] and r['youngest_born_at_fall'] for r in sets),
        'one_knot_in_lower': sum(r['one_knot'] and all(f['in_lower'] for f in r['falls'].values()) for r in sets),
        'falls': len(falls),
        'falls_by_shares': dict(Counter(f['shares'] for f in falls)),
        'falls_in_lower': sum(f['in_lower'] for f in falls),
        'native_sets': [{k: r[k] for k in ('stage', 'read', 'set', 'signed_class', 'falls')} for r in native],
        'controls': {k: (v['one_knot'], v['names_present_before']) for k, v in d['controls'].items()},
    }


def part2():
    res = defaultdict(lambda: {'stages': 0, 'old_writes': 0, 'falls': 0, 'distinct_sets': 0, 'by_class': Counter(),
                               'stages_with_one': 0, 'first_old_write_index': [], 'holding_later_names': 0, 'seconds': 0.0})
    jobs = [l.split() for l in (HERE / 'jobs.txt').read_text().split('\n') if l.strip()]
    for tape, births, out in jobs:
        d = json.loads((ROOT / out).read_text())
        a = res[arm(out)]
        a['stages'] += 1; a['old_writes'] += d['stats']['old_writes']; a['seconds'] += d['seconds']
        if tape.endswith('.json.gz'):
            originals = set(range(100))
        else:
            V, base, upper = load(ROOT / tape)
            originals = {v for k in base for v in k}
        kept = [r for r in d['falls'] if r['kept']]
        a['falls'] += len(kept)
        a['distinct_sets'] += d['distinct_sets']
        a['by_class'].update(str(tuple(r['signed_class'])) for r in kept)
        a['holding_later_names'] += sum(bool(set(r['set']) - originals) for r in kept)
        if kept:
            a['stages_with_one'] += 1
            # index among old writes of the first kept fall
            if tape.endswith('.json.gz'):
                import gzip
                h = json.loads(gzip.decompress((ROOT / tape).read_bytes()))
                base, upper = [tuple(k) for k in h['start']], [tuple(k) for k in h['accepted']]
            else:
                V, base, upper = load(ROOT / tape)
            names, idx = {v for k in base for v in k}, 0
            first = min(r['birth'] for r in kept)
            for i, K in enumerate(upper[:first + 1]):
                if set(K) <= names:
                    idx += 1
                names |= set(K)
            a['first_old_write_index'].append(idx)
    return {k: {**v, 'by_class': dict(v['by_class']), 'seconds': round(v['seconds'], 1)} for k, v in res.items()}


def main():
    out = {'part1': part1(), 'part2': part2()}
    p2 = out['part2']
    out['prediction_part2_first_100_old_writes_open94'] = any(i <= 100 for i in p2.get('open 94', {}).get('first_old_write_index', []))
    (HERE / 'analysis.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps({k: v for k, v in out['part1'].items() if k != 'native_sets'}, indent=0))
    for k, v in p2.items():
        print(k, v)
    print('pred first 100 old writes open 94:', out['prediction_part2_first_100_old_writes_open94'])


if __name__ == '__main__':
    main()
