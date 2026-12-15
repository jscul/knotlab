"""Check the saved R2 tapes, including the parity needed to flip each probe."""

from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
R1 = HERE.parent / "referee-R1"
sys.path.insert(0, str(R1))
from exact_replay import Position, histories
from probe_parities import physical_closure, supports
from sample_engine import make_incidence, members, read_menus


def inspect(row):
    pos = Position()
    issued = [pos.pay(pair, ("prelude", step)) for step, pair in enumerate(row["prelude"])]
    sixes = [issued[i] for i in row["contrib"]]
    first, second = row["probe"]
    fixed_names = {first, second}.union(*row["tape"])
    result = {}
    common_roster = None
    for mask, matched, moved in histories(pos, sixes, "B"):
        label = "".join("B" if mask & (1 << i) else "A" for i in range(len(sixes)))
        assert fixed_names.isdisjoint(moved)
        if common_roster is None:
            common_roster = matched.unpaid.copy()
        assert matched.unpaid == common_roster
        for index, pair in enumerate(row["tape"]):
            if label == "BB" and index == len(row["tape"]) - 1:
                # 99..104 are the six issued by the penultimate payment, (61,87).
                menu = read_menus(matched.knots)
                spare = set(range(99, 105))
                assert spare == set(matched.knots[-1][2:]) and spare <= matched.unpaid
                assert all(menu[x] == menu[first] == menu[second] for x in spare)
                parity_before_last = supports(make_incidence(matched.knots), spare, set())
                assert parity_before_last == [0, 1]
            matched.pay(pair, (label, "common", index))
        menu = read_menus(matched.knots)
        assert len(menu) == row["live"]
        incidence = make_incidence(matched.knots)
        flip = {first, second}
        groups = []
        for i in range(0, len(sixes), 2):
            # The six of (1,2) in both tapes. The four-input tape also uses (3,4).
            parent = issued[i // 2]
            retained = set(parent[-2:])
            assert retained <= matched.unpaid
            below = physical_closure(matched.knots, parent, matched.unpaid) - retained
            parities = supports(incidence, below, set())
            assert parities == ([0, 1] if "A" in label[i:i+2] else [0])
            groups.append({"retained": sorted(retained), "below_size": len(below),
                           "below_parities": parities, "below_parities_with_probe_flip":
                           supports(incidence, below, flip)})
        allowed = bool(menu[first] & (1 << second))
        assert allowed == all("A" in label[i:i+2] for i in range(0, len(label), 2))
        assert allowed == bool(row["pattern"][mask])
        assert all(g["below_parities_with_probe_flip"] == ([1] if allowed else []) for g in groups)
        outside_six = set(range(3, 9) if len(sixes) == 2 else range(21, 27))
        assert outside_six <= matched.unpaid
        entry = {"mask": mask, "legal": allowed, "groups": groups,
                 "outside_six": sorted(outside_six),
                 "outside_six_parities": supports(incidence, outside_six, set()),
                 "probe_meeting_parts": [list(members(menu[x])) for x in (first, second)]}
        if label == "BB":
            entry["before_last_common_birth"] = {
                "probe_in_one_part_with_six": sorted(spare),
                "six_parities": parity_before_last,
                "following_payment": row["tape"][-1]}
            # This untouched issued six belongs to a finished join after the last payment.
            entry["same_six_parities_after_last"] = supports(incidence, spare, set())
            assert spare <= matched.unpaid
        result[label] = entry
    assert len(result) == 2 ** row["k"]
    return result


def main():
    files = [HERE.parent / "results" / f"witnesses2_{source}.json" for source in ("ref", "law3")]
    data = files[0].read_bytes()
    assert data == files[1].read_bytes()
    cases = {name: inspect(row) for name, row in json.loads(data).items()}
    print(json.dumps({"input_sha256": sha256(data).hexdigest(), "cases": cases}, indent=1))


if __name__ == "__main__":
    main()
