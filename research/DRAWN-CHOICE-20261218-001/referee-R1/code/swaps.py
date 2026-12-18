"""Referee R1: transpositions just after the drawn payment (UP, UQ, UU, QQ) and after the two
payments of UP-R and UQ-R.  A transposition of two names of the part carries the table onto itself
exactly when the two cofactors (x, y) = (0, 1) and (1, 0) are one node (the diagram is canonical).
If this holds exactly inside the groups, every renaming carries groups onto groups (conjugating a
group's transposition by a renaming gives another transposition that keeps the table), so a missing
size-keeping bijection of groups means no renaming of the table at all.
Writes referee-R1/out/swaps.json."""
from itertools import combinations
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402

law = core.law
OUT = Path(__file__).resolve().parent.parent / 'out' / 'swaps.json'
CASES = {'UP': [(490, 514)], 'UQ': [(490, 538)], 'UU': [(490, 501)], 'QQ': [(538, 549)],
         'UP-R': [(490, 514), (562, 579)], 'UQ-R': [(490, 538), (562, 579)]}


def main():
    S = core.build_S()
    res = {}
    for nm, pays in CASES.items():
        groups = [list(S['groups'][k]) for k in core.gkeys()]
        run = core.Run(S['h'], S['nxt'])
        for x, y in pays:
            Z, _ = run.pay(x, y)
            groups = [[z for z in g if z not in (x, y)] for g in groups] + [Z]
        groups = [g for g in groups if g]
        gid = {x: i for i, g in enumerate(groups) for x in g}
        ok, inside, across = True, 0, 0
        for x, y in combinations(sorted(gid), 2):
            c = law.cofactors(run.h, x, y)
            sym = c[0, 1] == c[1, 0]
            if gid[x] == gid[y]:
                inside += 1
                ok &= sym
            else:
                across += 1
                ok &= not sym
        res[nm] = dict(names=len(gid), groups=len(groups), inside=inside, across=across,
                       transpositions_keep_the_table_exactly_inside_groups=ok)
        print(nm, res[nm], flush=True)
    OUT.write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
