"""Read the two actual writes alone, forgetting their shared distinction 13."""

from itertools import product
import json

from measure import CURRENT, SCIENCE, artifact


def project(laws, target):
    names = sorted(set(target).union(*laws))
    allowed = set()
    for bits in product("01", repeat=len(names)):
        values = dict(zip(names, bits, strict=True))
        if all(len({values[name] for name in law}) == 2 for law in laws):
            allowed.add("".join(values[name] for name in target))
    return sorted(allowed)


def main():
    rows = artifact(CURRENT, "streams/stream-6/N.json", SCIENCE)["accepted_events"]
    by_birth = {row["birth"]: row for row in rows}
    first = by_birth[46]["knot"]
    assert first == [4, 13, 29]
    words = {"".join(bits) for bits in product("01", repeat=4)}
    receipts = []
    for birth, holder in ((74, 38), (77, 44)):
        second = by_birth[birth]["knot"]
        assert second == [3, 13, holder] and by_birth[birth]["held_pair"] == [3, 13]
        target = (3, 4, 29, holder)
        combined = project([first, second], target)
        assert set(project([first], target)) == set(project([second], target)) == words
        assert sorted(words - set(combined)) == ["0110", "1001"]
        forgotten = [sorted({w[:i] + w[i + 1:] for w in combined}) for i in range(4)]
        assert all(len(v) == 8 for v in forgotten)
        receipts.append({"birth": birth, "writes": [first, second], "target": target, "shared_name_forgotten": 13,
                         "each_write_alone": sorted(words), "both_together": combined, "after_forgetting_one": forgotten})
    return {"source_seal": SCIENCE, "new_draws": 0, "checks": receipts}


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
