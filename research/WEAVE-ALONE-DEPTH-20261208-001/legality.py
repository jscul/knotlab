"""Are the archived upper births legal moves of the A454 law?

Replays the archived 47- and 139-original lowers under the A454 rule (research/ROUGH-WEAVE-20261206-001A/accretion.py,
equal slots, protected unwritten triples), then judges each archived upper birth on the archived stage before it, with
the A454 rule computed from the rows (`a454_legal`): a fresh name on a singly held pair, or an A454 close. Illegal births
stay on the stage, so every later birth is judged where the archive actually made it.
Run from the repository root: .venv/bin/python -B research/WEAVE-ALONE-DEPTH-20261208-001/legality.py
"""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/ROUGH-WEAVE-20261206-001A'))
sys.path.insert(0, str(ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'))
from accretion import Growth, pair  # noqa: E402
import same_payer_replay as old  # noqa: E402


def reason(g, t, fresh):
    if fresh:
        u, v = t[0], t[1]
        held = g.holders.get(pair(u, v), 0)
        return f'fresh on a pair held {held} times' if held != 1 else 'fresh name is not the next name'
    a, b, c = t
    held = [g.holders.get(p, 0) for p in (pair(a, b), pair(a, c), pair(b, c))]
    return f'old knot whose pairs are held {held} times; not an A454 close'


def a454_legal(knots, t, fresh):
    """The A454 rule computed from the rows alone, on any stage (the archived stage may already break its invariants)."""
    from collections import Counter, defaultdict
    holders, incident, neighbors = Counter(), Counter(), defaultdict(set)
    for k in knots:
        a, b, c = k
        for u, v in ((a, b), (a, c), (b, c)):
            holders[pair(u, v)] += 1
            neighbors[u].add(v)
            neighbors[v].add(u)
        for x in k:
            incident[x] += 1
    singly = defaultdict(set)
    for (u, v), m in holders.items():
        if m == 1:
            singly[u].add(v)
            singly[v].add(u)
    if fresh:
        z = max(t)
        u, v = [x for x in t if x != z]
        return holders[pair(u, v)] == 1, f'fresh on a pair held {holders[pair(u, v)]} times'

    def eligible(x):
        return incident[x] >= 3 and incident[x] % 2 == 1
    for center in t:
        u, v = [x for x in t if x != center]
        if singly[center] != {u, v} or not eligible(center):
            continue
        m = holders[pair(u, v)]
        if m == 1:
            if singly[u] == {center, v} and singly[v] == {center, u} and eligible(u) and eligible(v):
                return True, 'close of three singly held pairs'
            continue
        if m == 0 and not any(w != center and w in neighbors[v] for w in neighbors[u]):
            return True, 'close at ' + str(center)
    held = [holders[p] for p in (pair(t[0], t[1]), pair(t[0], t[2]), pair(t[1], t[2]))]
    return False, f'old knot, pairs held {held} times; no name with exactly these two singly held partners and an odd count of three or more'


def main():
    report = []
    for n, src in old.sources().items():
        base = [tuple(sorted(k)) for k in src.base]
        try:
            g = Growth.replay(base)
            replayed = True
        except AssertionError:
            replayed = False
        row = {'originals': n, 'lower_knots': len(base), 'lower_replays_under_A454': replayed, 'births': []}
        if replayed:
            stage = list(base)
            for i, (pr, third, fresh) in enumerate(src.tape, 1):
                t = tuple(sorted((*pr, third)))
                legal, why = a454_legal(stage, t, fresh)
                row['births'].append({'birth': i, 'knot': t, 'fresh': fresh, 'legal': legal, 'why': why})
                stage.append(t)
        row['legal'] = sum(e['legal'] for e in row['births'])
        report.append(row)
        print(n, replayed, row['legal'], 'of', len(row['births']), [(e['birth'], e['legal']) for e in row['births']], flush=True)
    (HERE / 'legality.json').write_text(json.dumps(report, indent=1, default=list) + '\n')


if __name__ == '__main__':
    main()
