"""Cross-check representative switched watches with the raw physical SAT query."""

from argparse import ArgumentParser
import json
import sys

from check import RESEARCH, tape

sys.path.insert(0, str(RESEARCH / "COMPETING-RETURNS-20261213-001/review"))
from occurrence_control import Birth, MissingQuery


def read(query, pair):
    if not set(pair) <= query.live:
        return "absent"
    return "offered" if query.offered(pair) else "apart"


def inspect(h, choice):
    rows, watches = tape()
    tests = {49: [watches[49]], 50: [watches[50], (279, 297)], 53: [watches[53]]}
    physical, results = [], {}
    for k, row in enumerate(rows[1:], 1):
        if k == h and choice is None:
            continue
        pair = choice if k == h else (row.x, row.y)
        before = MissingQuery(physical)
        assert read(before, pair) == "offered", (k, pair)
        physical.append(Birth(pair, row.fresh))
        if k in tests and k > h:
            after = MissingQuery(physical)
            for watch in tests[k]:
                results[f"{k} {watch}"] = [read(before, watch), read(after, watch)]
    return results


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    cases = ((0, ()), (35, (201, 202)), (35, (201, 208)), (49, (222, 239)),
             (49, None), (50, (238, 239)))
    if parser.parse_args().pilot:
        cases = cases[:1]
    result = {f"{h} {pair}": inspect(h, pair) for h, pair in cases}
    if len(cases) > 1:
        g, f, w = "49 (223, 274)", "50 (239, 279)", "50 (279, 297)"
        assert result["0 ()"][g] == result["0 ()"][f] == result["0 ()"][w] == ["offered", "apart"]
        assert result["35 (201, 202)"][g] == ["offered", "offered"]
        assert result["35 (201, 208)"][g] == ["offered", "apart"]
        assert result["49 (222, 239)"][f] == ["absent", "absent"]
        assert result["49 (222, 239)"][w] == ["offered", "offered"]
        assert result["49 None"][w] == ["absent", "absent"]
        assert result["50 (238, 239)"]["53 (283, 310)"] == ["offered", "offered"]
    print(json.dumps(result, indent=2))
