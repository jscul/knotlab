"""Locate the first loss on both recorded orders and check the enrollment-time word table."""
from hashlib import sha256
import json
from pathlib import Path

from pysat.solvers import Glucose4

from check import EXPECTED, FILE, HERE, WIDTH, assumptions


def clauses(triple):
    return [[sign * (v + 1) for v in triple] for sign in (-1, 1)]


def full_table(solver, names):
    return {w for w in range(1 << WIDTH) if solver.solve(assumptions=assumptions(names,w))}


def changes(roster, names, wanted):
    with Glucose4() as solver:
        last = set(range(1 << WIDTH))
        for n,row in enumerate(roster,1):
            for clause in clauses(row):
                solver.add_clause(clause)
            if solver.solve(assumptions=assumptions(names,wanted)):
                continue
            pre = [c for prev in roster[:n-1] for c in clauses(prev)]
            with Glucose4(bootstrap_with=pre) as before:
                last = full_table(before,names)
            after = full_table(solver,names)
            proper = [len({tuple(w >> j & 1 for j in range(WIDTH) if j != i) for w in after}) for i in range(WIDTH)]
            return dict(prefix=n, write=row, allowed_before=len(last), allowed_after=len(after),
                        newly_lost=[format(w,'08b') for w in sorted(last-after)],
                        flipped_words_survive=all(wanted^(1<<i) in after for i in range(WIDTH)),
                        proper_projection_sizes=proper)
    raise ValueError('Stored lower never lost the nominated word')


if __name__ == '__main__':
    raw=FILE.read_bytes();assert sha256(raw).hexdigest()==EXPECTED
    d=json.loads(raw);result=json.loads((HERE/'result.json').read_text())['first_all_proper']
    tape=d['attempts'][0]['record']; assert d['base']==tape['thinned list']
    names,word=result['names'],int(result['lost'][0],2)
    obj={key:changes(tape[key],names,word) for key in ('knots list','thinned list')}
    (HERE/'source_prefix.json').write_text(json.dumps(obj,indent=2)+'\n')
