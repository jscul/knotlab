"""Check the registered direct lower omissions with one shared public name."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from subprocess import check_output

from pysat.solvers import Cadical195


ROOT = Path(__file__).resolve().parents[3]
DESIGN = "1933b6ab2938b15b547cef64aaa4a4528d3089a6"
SEAL = "da460c2d9ee8286ef9a3f38826939674cb9eb4f8"
SOURCE = ("artifacts/GROWN-RECURSION-20261205-001J/"
          "GROWN-RECURSION-20261205-001J-E001_unselected/donors/group-0.json")
SHA = "95fa2e4840e10afc76158d7cd9f88467a3fe30242bfdb20663b45adb3fa0193b"
MASK = (1 << 27) - 1


def clauses(laws):
    return [tuple(sign * (v + 1) for v in knot) for knot in laws for sign in (1, -1)]


def signed_model(board, assumptions, laws):
    if not board.solve(assumptions=assumptions):
        return None
    state = sum(1 << (v - 1) for v in board.get_model() if v > 0)
    assert all((state >> (abs(v) - 1) & 1) == (v > 0) for v in assumptions)
    assert all(0 < sum(state >> v & 1 for v in knot) < 3 for knot in laws)
    return [hex(state), hex(state ^ MASK)]


def run():
    spec = "research/COMPOSE-GROWN-JOINS-20261206-001B/preregistration.md"
    design = check_output(["git", "show", f"{DESIGN}:{spec}"], cwd=ROOT)
    raw = check_output(["git", "show", f"{SEAL}:{SOURCE}"], cwd=ROOT)
    assert sha256(raw).hexdigest() == SHA
    laws = [tuple(knot) for knot in json.loads(raw)["base"]]
    third = defaultdict(list)
    held = defaultdict(set)
    for index, law in enumerate(laws):
        for pair in combinations(law, 2):
            hidden, = set(law) - set(pair)
            third[pair].append((hidden, index))
            x, y = pair
            held[x].add(y)
            held[y].add(x)
    public_pairs = [p for p in sorted(third) if len(third[p]) >= 2]
    base = Cadical195(bootstrap_with=clauses(laws))
    cut_rows = [laws[:i] + laws[i + 1:] for i in range(len(laws))]
    cuts = [Cadical195(bootstrap_with=clauses(row)) for row in cut_rows]
    counts = Counter()
    widths = defaultdict(Counter)
    winners = defaultdict(list)
    try:
        for pair_left, pair_right in combinations(public_pairs, 2):
            public = set(pair_left) | set(pair_right)
            if len(public) != 3:
                continue
            counts["one_shared_public_pair_assignments"] += 1
            public_pins = [-(v + 1) for v in sorted(public)]
            for left, right in product(combinations(third[pair_left], 2), combinations(third[pair_right], 2)):
                firing = left + right
                hidden = {h for h, _ in firing}
                if len({i for _, i in firing}) != 4 or len(hidden) != 4 or hidden & public:
                    continue
                counts["four_distinct_direct_lower_row_assignments"] += 1
                neighbors = [sorted(held[h] - hidden - public) for h, _ in firing]
                for measured in product(*neighbors):
                    if measured[0] == measured[1] or measured[2] == measured[3]:
                        continue
                    measured_names = set(measured)
                    if len(measured_names) not in (3, 4):
                        continue
                    width = len(public) + len(measured_names)
                    widths[width]["held_root_configurations"] += 1
                    pins = public_pins + [v + 1 for v in sorted(measured_names)]
                    original = signed_model(base, pins, laws)
                    if original is None:
                        continue
                    widths[width]["intact_word_configurations"] += 1
                    assert not any(base.solve(assumptions=pins + [-h - 1]) for h, _ in firing)
                    released = []
                    for own, cut in firing:
                        crossed = [h + 1 for h, _ in firing if h != own]
                        model = signed_model(cuts[cut], pins + crossed + [-own - 1], cut_rows[cut])
                        released.append(model)
                    widths[width][f"exactly_{sum(m is not None for m in released)}_lower_releases"] += 1
                    if not all(released):
                        continue
                    for (own, cut), states in zip(firing, released, strict=True):
                        assert len({int(states[0], 16) >> v & 1 for v in laws[cut]}) == 1
                        assert not any(cuts[cut].solve(assumptions=pins + [-h - 1]) for h, _ in firing if h != own)
                        assert all(any({m, h} <= set(knot) for knot in cut_rows[cut])
                                   for m, (h, _) in zip(measured, firing, strict=True))
                    members = [{"measured": m, "hidden": h, "paying_pair": sorted((m, h)),
                                "lower_index": i, "lower_knot": laws[i], "restored_original_hexes": states}
                               for m, (h, i), states in zip(measured, firing, released, strict=True)]
                    winners[width].append({"public_zero": sorted(public), "private_one": sorted(measured_names),
                                           "shared_public": sorted(set(pair_left) & set(pair_right)),
                                           "shared_private": sorted(set(measured[:2]) & set(measured[2:])),
                                           "intact_original_hexes": original,
                                           "sources": [{"public_pair": pair_left, "roots": members[:2]},
                                                       {"public_pair": pair_right, "roots": members[2:]}]})
    finally:
        base.delete()
        for side in cuts:
            side.delete()
    return {"design": DESIGN, "registration_sha256": sha256(design).hexdigest(),
            "original_source": {"seal": SEAL, "path": SOURCE, "sha256": SHA},
            "distinct_held_pairs": len(third), "counts": counts, "by_width": dict(widths),
            "scope": "Original projections and first-root pairs only. Upper legality and matched controls are separate.",
            "surviving_original_role_configurations": dict(winners), "new_draws": 0}


if __name__ == "__main__":
    print(json.dumps(run(), separators=(",", ":")))
