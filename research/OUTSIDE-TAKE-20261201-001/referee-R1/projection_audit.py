"""Read each knot's projection, including knots outside the carriers."""
import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent


def missing_words(stage):
    clauses = []
    for k in stage:
        pos = [x+1 for x in k]
        clauses.extend((pos, [-x for x in pos]))
    failures = {}
    with Solver(bootstrap_with=clauses) as solver:
        for j, k in enumerate(stage):
            absent = []
            # Complementing the whole stage supplies the other half of each relation.
            for mask in range(1, 1 << (len(k)-1)):
                prescribed = [x+1 if mask >> b & 1 else -x-1 for b,x in enumerate(k)]
                if not solver.solve(assumptions=prescribed):
                    absent.append(mask)
            if absent:
                failures[j] = absent
    return failures


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pilot', action='store_true')
    a = p.parse_args()
    control = missing_words(((0,1,2),(0,1,2,3)))
    assert control == {1:[7]}
    cache, groups, bad = {}, defaultdict(Counter), []
    with gzip.open(HERE / ('stages_pilot.jsonl.gz' if a.pilot else 'stages.jsonl.gz'), 'rt') as stream:
        for line in stream:
            r=json.loads(line)
            stage=tuple(tuple(sorted(k)) for k in r['stage'])
            counts=groups[r['form'] + ' ' + r['origin']]
            counts['stage appearances'] += 1
            counts['knot appearances'] += len(stage)
            if stage not in cache:
                cache[stage]=missing_words(stage)
            failed=cache[stage]
            counts['stages with an incomplete projection'] += bool(failed)
            counts['incomplete projections'] += len(failed)
            if failed:
                bad.append([r['form'], r['start'], r['round'], sorted(failed)])
    result={'projections on all stages':groups, 'distinct ordered stages':len(cache),
            'number of assignments tested with their complement implicit':
                sum(sum((1 << (len(k)-1))-1 for k in stage) for stage in cache),
            'stages with incomplete projections by form start round law indices':bad}
    if a.pilot:
        print('Distinct ordered stages',len(cache),'stage appearances with a missing word',len(bad))
    else:
        (HERE/'projection_counts.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__=='__main__':
    main()
