"""Apply sufficient conditions after reading the actual postpayment factors."""
import argparse
import json
from fractions import Fraction as F
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = spec_from_file_location("orbit_catalogue", ROOT / "horizons/menu.py")
menu = module_from_spec(SPEC)
SPEC.loader.exec_module(menu)
C = menu.C


def split_projection(table):
    groups = table.transpositions
    for q in range(len(groups)-1):
        for others in combinations(groups[1:], q):
            subset = frozenset().union(groups[0], *others)
            left, right = table.projected(subset), table.projected(table.names-subset)
            if left.count * right.count == table.count:
                return split_projection(left) + split_projection(right)
    return [table]


def subset(left, right):
    assert left.names == right.names
    d = C.DIAGRAM()
    a = left.diagram.copy_to(left.missing, d)
    b = right.diagram.copy_to(right.missing, d)
    return d.both(a, b) == a


def record(entry):
    W = set(entry.paid.output)
    h = next(c for c in entry.children if W <= c.names)
    rem = h.projected(h.names - W)
    # In this sample each receipt sits in an unfixed part larger than six.
    assert len(h.names) > 6
    assert h.count >= 30 * rem.count
    cost = F(0)
    marks, outer = [], []
    fails = []
    for r in split_projection(rem):
        if subset(entry.acting.projected(r.names), r):
            continue
        q = len(r.names)
        d = r.diagram
        marks.append([q, r.count])
        if 3 <= q <= 5 and d.weight(r.names, range(1,q)) == r.missing:
            cost += {3:F(5,14), 4:F(4,21), 5:F(25,154)}[q]
        else:
            fails.append("predicate")
    for part in entry.children:
        if part is h:
            continue
        q = len(part.names)
        outer.append([q, part.count])
        if subset(entry.acting.projected(part.names), part):
            continue
        if q == 2:
            cost += F(1,14)
        elif q == 6 and part.diagram.weight(part.names, (2,4)) == part.missing:
            cost += F(5,14)
        else:
            fails.append("release")
    if not fails and cost > F(135,154):
        fails.append("sum")
    return {"type": entry.number, "receipt_width": len(h.names), "marked": marks,
            "external": sorted(outer), "uncovered": fails, "bound": cost if not fails else None}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", default=112, type=int)
    args = parser.parse_args()
    print(json.dumps([record(entry) for entry in menu.candidates(args.limit)], indent=2, default=str))
