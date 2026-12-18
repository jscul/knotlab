"""Added after the freeze (recorded in finding.md as an added check, not a registered case).
For the states just after the drawn payment of UU, QQ, UP and UQ: a transposition of two names
of the part carries the table onto itself exactly when both lie in one group.  Then every renaming
carries groups onto groups, so "no bijection of groups keeping sizes and parity vectors" (run.json)
means no renaming of the table at all.  Writes bench/out/swap_check.json."""
from itertools import combinations
from pathlib import Path
import json
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as R  # noqa: E402
S, law = R.S, R.law
res = {}
for nm in ('UU', 'QQ', 'UP', 'UQ'):
    st = R.start('transfer')
    (a, b), = [(R.resolve(st, x), R.resolve(st, y)) for x, y in R.CASES[nm]['pays']]
    pl = S.Plan(next_birth=st['k'])
    Z = list(pl.pay(a, b, 'drawn'))
    ex = S.execute(st['h'], st['k'], pl.steps)
    h = ex['h']
    groups = [[x for x in g if x not in (a, b)] for g in st['groups'].values()] + [Z]
    groups = [g for g in groups if g]
    gid = {x: i for i, g in enumerate(groups) for x in g}
    inside = across = 0
    ok = True
    for x, y in combinations(sorted(gid), 2):
        sw = law.swap(h, x, y)
        if gid[x] == gid[y]:
            inside += 1
            ok &= sw
        else:
            across += 1
            ok &= not sw
    res[nm] = dict(pair=[a, b], names=len(gid), groups=len(groups), inside_pairs=inside, across_pairs=across,
                   transpositions_preserve_the_table_exactly_inside_groups=ok)
    print(nm, res[nm], flush=True)
(HERE / 'out' / 'swap_check.json').write_text(json.dumps(res, indent=1, sort_keys=True))
