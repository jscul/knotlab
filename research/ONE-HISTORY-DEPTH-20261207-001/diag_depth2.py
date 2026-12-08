"""Why no closing reaches depth two: every candidate join of two depth-one parts, and the condition that stops it.

Runs the frozen reader (through `reader/growing.py`) along one case exactly as census.py does. Before each old write it
enumerates the candidates the reader would rank at depth two or more (both parts' supports of depth at least one, with
the reader's own filters: no shared upper or lower knot, neither measured set inside the other, measured originals at
most kmax, an upper-born output) and tests them, in the reader's order of checks, with the reader's own solver calls:
allowed before, absent after, prime, full panel table, and the separately necessary lower knots on each side. It records
the first condition each candidate fails, separately for well-formed candidates (each part's support carrying at least
two lower knots) and thin ones (prefix "thin:"), and, for those reaching the cause test, how many causes each side has. Nothing
here changes the reader's decisions: the write itself then goes through `write` as usual.

Run from the repository root, for example:
  prlimit --as=8589934592 -- .venv/bin/python -B research/ONE-HISTORY-DEPTH-20261207-001/diag_depth2.py --law A --seed 2 --W 100 --stop 3
"""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'reader'))
sys.path.insert(0, str(HERE / 'histories'))
from closings_snapshot import SEL, lit, merge  # noqa: E402
from pysat.solvers import Minisat22  # noqa: E402
from growing import Growing  # noqa: E402
from prefix import reading, tape  # noqa: E402


def deep_candidates(C, knot):
    out = []
    for f in range(3):
        fname = knot[f]
        if fname < C.V:
            continue
        p, q = [knot[i] for i in range(3) if i != f]
        for s in (0, 1):
            for sp in C.sup[(p, s)].values():
                for sq in C.sup[(q, s)].values():
                    if min(sp.depth, sq.depth) < 1:
                        continue
                    if sp.up & sq.up or sp.low & sq.low or sp.S <= sq.S or sq.S <= sp.S:
                        continue
                    S = merge(sp, sq, C.kmax)
                    if S is None:
                        continue
                    out.append((1 + min(sp.depth, sq.depth), fname, s, sp, sq, S))
    return out


def examine(C, knot, birth):
    cands = deep_candidates(C, knot)
    if not cands:
        return None
    a, b, c = knot
    sel = 4 * SEL + birth
    C.solver.add_clause([a + 1, b + 1, c + 1, -sel])
    C.solver.add_clause([-(a + 1), -(b + 1), -(c + 1), -sel])
    C.newsel = sel
    cache = {}

    def sat(word, drop=None, new=True):
        key = (word, drop, new)
        if key not in cache:
            cache[key] = C.sat(list(word), drop=drop, new=new)
        return cache[key]
    first, sides = Counter(), []
    for depth, fname, s, sp, sq, S in cands:
        # a well-formed candidate carries at least two lower knots in each part's support
        tag = '' if min(len(sp.low), len(sq.low)) >= 2 else 'thin:'
        word = tuple([lit(o, bb) for o, bb in sorted(S)] + [lit(fname, s)])
        if not sat(word, new=False):
            # either the two parts' measured originals cannot hold together, or they can and the output is
            # already decided by them before the write
            if sat(word[:-1], new=False):
                first[tag + 'not_allowed_before:output_already_held'] += 1
            elif tag:
                first[tag + 'not_allowed_before:parts_incompatible'] += 1
            elif not sat(tuple(lit(o, bb) for o, bb in sorted(sp.S)), new=False) or \
                    not sat(tuple(lit(o, bb) for o, bb in sorted(sq.S)), new=False):
                # the advisor's ladder, step 1: one part's own measured word already has no state
                first['not_allowed_before:parts_incompatible:a_part_alone'] += 1
            elif any(set(k) <= equal[0] or set(k) <= equal[1] for k in (*C.base, *C.upper)
                     for equal in [({o for o, bb in S if bb == 0}, {o for o, bb in S if bb == 1})]):
                # step 2: a knot of the stage lies wholly on measured originals the word makes equal
                first['not_allowed_before:parts_incompatible:knot_on_equal_names'] += 1
            else:
                # well-formed: were the parts already incompatible on the stage where the later part was completed,
                # or did births after both parts tie them?
                last = max(sp.up | sq.up) - len(C.base)   # frozen reading only: the lower does not grow here
                stage = list(C.base) + list(C.upper[:last])
                with Minisat22(bootstrap_with=[[sg * (v + 1) for v in k] for k in stage for sg in (1, -1)]) as old:
                    apart_then = old.solve(assumptions=list(word[:-1]))
                with Minisat22(bootstrap_with=[[sg * (v + 1) for v in k] for k in C.base for sg in (1, -1)]) as low:
                    apart_on_lower = low.solve(assumptions=[x for x in word[:-1] if abs(x) <= C.V])
                kind = 'tied_later' if apart_then else 'already_at_parts' if apart_on_lower else 'on_the_lower_alone'
                first['not_allowed_before:parts_incompatible:' + kind] += 1
            continue
        if sat(word):
            first[tag + 'not_lost'] += 1
            continue
        if not all(sat(word[:i] + word[i + 1:]) for i in range(len(word))):
            first[tag + 'not_prime'] += 1
            continue
        if not C.exact_table(word, sat):
            first[tag + 'table'] += 1
            continue
        cp = {k for k in sp.low if sat(word, drop=k)}
        cq = {k for k in sq.low if sat(word, drop=k)}
        sides.append((len(cp), len(cq), len(cp | cq), len(sp.low), len(sq.low), depth))
        if len(cp) >= 2 and len(cq) >= 2 and len(cp | cq) >= 4:
            first[tag + 'passes_depth2_causes'] += 1
        else:
            first[tag + 'too_few_causes'] += 1
    C.solver.add_clause([-sel])
    C.newsel = None
    return {'birth': birth, 'n': C.n, 'candidates': len(cands), 'first_fail': dict(first), 'cause_sides': sides}


def main():
    p = ArgumentParser()
    p.add_argument('--law', required=True)
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--W', type=int, required=True)
    p.add_argument('--stop', type=float, default=3.0)
    p.add_argument('--cap', type=int, default=12)
    a = p.parse_args()
    start, births = tape(a.law, a.seed)
    r = reading(start, births, a.W)
    C = Growing(r['lower'], a.W, cap=a.cap)
    rows, credited = [], Counter()
    for i, knot in r['upper']:
        if max(knot) >= C.n and C.n + 1 > a.stop * a.W:
            break
        fresh = max(knot) == C.n
        if not fresh and max(knot) >= a.W:
            got = examine(C, tuple(sorted(knot)), C.birth + 1)
            if got:
                rows.append(got)
        out = C.write(knot, fresh)
        if out and out['credited']:
            credited[out['depth']] += 1
    total = Counter()
    for row in rows:
        total.update(row['first_fail'])
    summary = {'law': a.law, 'seed': a.seed, 'W': a.W, 'stop': a.stop, 'cap': a.cap, 'final_names': C.n,
               'writes_with_deep_candidates': len(rows), 'deep_candidates': sum(r['candidates'] for r in rows),
               'first_fail': dict(total), 'credited_by_depth': dict(credited), 'rows': rows}
    path = HERE / 'diag' / f'{a.law}_s{a.seed}_W{a.W}{"_cap" + str(a.cap) if a.cap != 12 else ""}.json.gz'
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(gzip.compress(json.dumps(summary).encode(), mtime=0))
    print(json.dumps({k: v for k, v in summary.items() if k != 'rows'}))


if __name__ == '__main__':
    main()
