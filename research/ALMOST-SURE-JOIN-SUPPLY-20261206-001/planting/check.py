"""Replay the source order after a direct attachment and one disjoint write."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "artifacts/FIFTH-JOIN-TAIL-20261206-001C/FIFTH-JOIN-TAIL-20261206-001C-E001_native_modules"
sys.path.insert(0, str(ROOT / "research/ROUGH-WEAVE-20261206-001A"))
from accretion import Growth


def check(copies):
    start = perf_counter()
    source = json.loads((SOURCE / "module.json").read_bytes())
    base = source["source_module"]["base"]
    order = json.loads((SOURCE / "depth3.json").read_bytes())["rooted_source_order"]
    assert sorted(order) == list(range(54))
    assert base[order[0]] == [4, 32, 33]
    assert [k for k in base if {35, 44} <= set(k)] == [[30, 35, 44]]
    assert [k for k in base if {4, 33} <= set(k)] == [[4, 32, 33]]

    # The starting singleton 0,1 and the remote singleton 3,4 are disjoint.
    ambient = [(0, 1, 2), (1, 2, 3), (2, 3, 4)]
    growth = Growth.replay(ambient)
    shared, first_entry = 0, 1
    protected = {shared, first_entry}
    planted = []
    private_pairs = []
    max_offers_at_one_name = 0

    def write_planted(*names):
        nonlocal max_offers_at_one_name
        next_name = len(growth.incident)
        offers = growth.offered_knots()
        hits = Counter(v for knot in offers for v in knot if v < next_name)
        max_offers_at_one_name = max(max_offers_at_one_name, max(hits.values()))
        assert max(hits.values()) <= 5 and len(offers) <= 2 * (len(growth.knots) + 2)
        knot = tuple(sorted(names))
        assert knot in offers
        assert {v for v in knot if v < next_name} <= protected
        for pair in private_pairs:
            assert growth.holders[pair] == 1 and pair + (next_name,) in offers
        growth.write(knot)
        planted.append(knot)
        protected.update(knot)

    last_exit = None
    for part in range(copies):
        if part == 0:
            entry = first_entry
        else:
            separator = len(growth.incident)
            write_planted(shared, last_exit, separator)
            entry = len(growth.incident)
            write_planted(shared, separator, entry)
        names = {4: shared, 33: entry}
        for position, source_index in enumerate(order):
            if part == 0 and position == 9:
                remote = (3, 4, len(growth.incident))
                assert not protected.intersection(remote) and remote in growth.offered_knots()
                growth.write(remote)
                ambient.append(remote)
            local = base[source_index]
            missing = [v for v in local if v not in names]
            assert len(missing) <= 1
            if missing:
                names[missing[0]] = len(growth.incident)
            write_planted(*(names[v] for v in local))
        last_exit = names[45]
        private_pairs.append(tuple(sorted((names[35], names[44]))))

    assert len(planted) == 56 * copies - 2 and len(protected) == 47 * copies
    assert {v for knot in ambient for v in knot} & protected == {shared, first_entry}
    assert all(growth.holders[pair] == 1 for pair in private_pairs)
    assert Growth.replay(growth.knots).knots == growth.knots
    return {
        "copies": copies,
        "ambient_knots_at_launch": 3,
        "remote_writes_between_planted_writes": 1,
        "planted_knots": len(planted),
        "protected_names": len(protected),
        "ambient_intersection": [shared, first_entry],
        "singly_held_copies_of_pair_35_44": len(private_pairs),
        "largest_offer_count_at_one_existing_name_on_this_replay": max_offers_at_one_name,
        "growth_sha256": sha256(json.dumps(growth.knots, separators=(",", ":")).encode()).hexdigest(),
        "seconds": perf_counter() - start,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("copies", type=int, choices=(1, 2))
    print(json.dumps(check(parser.parse_args().copies), indent=2))
