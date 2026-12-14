"""Exact surviving family shares two services after each fresh source."""
import argparse
import json
from fractions import Fraction as F
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SPEC = spec_from_file_location("charge_menu", ROOT / "menu.py")
menu = module_from_spec(SPEC)
SPEC.loader.exec_module(menu)
C = menu.C


def possible(part, alt):
    # An absent receipt can be restored at either required parity, so test the remainder.
    common = part.names & alt.names
    assert len(part.names - common) in (0, 6)
    if not common:
        return False
    actual = part if common == part.names else part.projected(common)
    earlier = alt.projected(common)
    d = C.DIAGRAM()
    a = actual.diagram.copy_to(actual.missing, d)
    b = earlier.diagram.copy_to(earlier.missing, d)
    return d.both(a, b) != b


def live(root):
    v = len(root.acting.names) + 4
    cost, raw, visited = F(0), F(0), 0
    next_name = max(root.paid.output) + 1

    def visit(parts, alts, groups, step, mass):
        nonlocal cost, raw, visited
        if not alts:
            return
        if step == 2:
            visited += 1
            raw += mass
            n = sum(len(p.names) for p in parts if any(possible(p, a) for _, a in alts))
            cost += mass * F(n, v+8)
            return
        for part in parts:
            for pair, count in C.orbits(part, groups):
                if not any(a.names.issuperset(pair) for _, a in alts):
                    continue
                row = C.R.step(f"family {step+1}", pair, next_name + 6*step)
                _, children, reduced, restored = menu.fresh.successor(parts, alts, row)
                if restored:
                    reduced.append((step+1, C.joined(parts)))
                remain = tuple(tuple(n for n in g if n not in pair) for g in groups)
                visit(tuple(x for x in parts if x is not part) + children, tuple(reduced),
                      tuple(g for g in remain if g) + (row.output,), step+1,
                      mass*F(2*count, (v+step*4)*(len(part.names)-1)))

    visit(root.children, ((0, root.acting),), C.safe_groups(root.acting,root.paid), 0, F(1))
    assert 0 <= cost <= raw <= 1
    return {"type": root.number, "nonempty_prefixes": visited, "upper_share": cost, "unspent": raw}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", default=112, type=int)
    args = parser.parse_args()
    print(json.dumps([live(entry) for entry in menu.candidates(args.limit)], indent=2, default=str))
