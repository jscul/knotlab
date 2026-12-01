"""Cross-check an alternative positive control and small exact roster counts."""
import argparse
import itertools
import json
import resource
from collections import Counter
from functools import lru_cache
from pathlib import Path
from time import perf_counter

from actual_rosters import RosterTester, coverage_table, model_reader
from actual_top import HERE, RawCheck, bits, mask, source_rows, stage_key


def count_by_omitted_names(pool):
    # Choose the at most three unused names first on these two small stages.
    # Each chosen nine-block roster then covers the other names exactly once.
    union = sorted({n for b in pool for n in b})
    by_name = {v: [] for v in union}
    for b in pool:
        m = mask(b)
        for v in b:
            by_name[v].append(m)
    @lru_cache(maxsize=50000)
    def exact(remaining):
        if not remaining:
            return 1
        options = min(([m for m in by_name[v] if (m & remaining) == m] for v in bits(remaining)), key=len)
        return sum(exact(remaining ^ m) for m in options)
    full = mask(union)
    return sum(exact(full ^ mask(rest)) for rest in itertools.combinations(union, len(union)-27))


def verify_control():
    data = json.loads((HERE/'actual_control.json').read_text())['other_route']
    laws = data['laws']
    blocks = [tuple(range(3*i,3*i+3)) for i in range(9)]
    ck = RawCheck(laws)
    states = []
    for w in data['middle_words']:
        s = ck.state([(1 if (w >> i) & 1 else -1) * ck.lower(b) for i,b in enumerate(blocks)])
        assert s is not None
        assert all(0 < len(set(bits(s)) & set(law)) < len(law) for law in laws)
        assert w == sum(((sum((s >> v) & 1 for v in b) >= 2) << i) for i,b in enumerate(blocks))
        states.append(s)
    ck.close()
    cover, full = coverage_table()
    tester = RosterTester(laws, states, model_reader(), cover, full)
    counts = Counter()
    tester.test([tuple(blocks)], counts)
    tester.close()
    checked = sorted(tuple(tuple(blocks.index(tuple(b)) for b in g) for g in hit['grouping']) for hit in tester.found)
    expected = sorted(tuple(tuple(g) for g in hit['parts']) for hit in data['hits'])
    assert checked == expected
    return {'number_of_states': len(states), 'counts': counts, 'matching_positive_groupings': len(checked), 'raw_state_for_each_middle_word': list(map(hex, states))}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--limit', type=int)
    p.add_argument('--out', type=Path, required=True)
    args = p.parse_args()
    args.inventory = None
    begin = perf_counter()
    desired = [('MN', 1751, 8), ('MN', 1598, 8)][:args.limit]
    completion = json.loads((HERE/'actual_rosters_archive.json').read_text())
    prior = {tuple(row['key']): row['counts']['participating_blocks'] for row in completion['rows']}
    out = {'control': verify_control(), 'exact_participating': []}
    for row, triples in source_rows(args):
        k = stage_key(row)
        if k not in desired:
            continue
        pool = sorted({tuple(b) for g in triples for b in g})
        n = count_by_omitted_names(pool)
        assert prior[k]['rosters'] == n
        assert 'reached_roster_limit_before_exhaustion' not in prior[k]
        out['exact_participating'].append({'key': k, 'raw_names': len({v for b in pool for v in b}), 'exact_rosters': n})
    out['seconds'] = round(perf_counter()-begin,3)
    out['peak_kib'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    args.out.write_text(json.dumps(out,separators=(',',':'))+'\n')
    print(out['control']['counts'], out['exact_participating'], out['seconds'])


if __name__ == '__main__':
    main()
