"""Independent, exhaustive replay of the saved three-contribution tapes."""

import argparse
from collections import Counter
from dataclasses import dataclass, field
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "results"
PRIOR_REFEREE = HERE.parent.parent / "SELF-ORGANIZE-20261214-001" / "referee-R1"
sys.path.insert(0, str(PRIOR_REFEREE))
from sample_engine import read_menus


INPUTS = {
    "B": (
        "tree_ref_B_3_4_5_6_7_8.json",
        "tree_ref_B_9_10_11_12.json",
        "tree_law3_B_3.json",
        "tree_law3_B_4.json",
        "tree_law3_B_5.json",
    ),
    "C": ("tree_ref_C_3_4_5_6.json",),
}
SEED = tuple(range(1, 9))


@dataclass
class Position:
    knots: list[tuple[int, ...]] = field(default_factory=lambda: [SEED])
    unpaid: set[int] = field(default_factory=lambda: set(SEED))

    def copy(self):
        return Position(self.knots.copy(), self.unpaid.copy())

    def is_legal(self, pair):
        first, second = pair
        assert first != second and first in self.unpaid and second in self.unpaid, pair
        menus = read_menus(self.knots)
        return bool(menus[first] & (1 << second))

    def pay(self, pair, context):
        assert self.is_legal(pair), (context, "illegal birth", pair)
        start = 1 + len(SEED) + 6 * (len(self.knots) - 1)
        issued = tuple(range(start, start + 6))
        assert self.unpaid.isdisjoint(issued), (context, "reissued name", issued)
        self.knots.append(tuple(pair) + issued)
        self.unpaid.difference_update(pair)
        self.unpaid.update(issued)
        return issued

    def relabel(self, permutation):
        renamed = permutation.get
        return Position(
            [tuple(renamed(name, name) for name in knot) for knot in self.knots],
            {renamed(name, name) for name in self.unpaid},
        )


def histories(position, sixes, variant, mask=0, index=0, matching=()):
    """Pay inside choices on physical names and match names at the end."""
    if index == len(sixes):
        permutation = {}
        for left, right in matching:
            assert left != right and left not in permutation and right not in permutation
            permutation[left] = right
            permutation[right] = left
        yield mask, position.relabel(permutation), permutation.keys()
        return

    position = position.copy()
    u1, u2, u3, u4, _, _ = sixes[index]
    v1, v2, *_ = position.pay((u1, u2), ("inside first", index, mask))
    way_a = position.copy()
    way_a.pay((u3, u4), ("inside A", index, mask))
    yield from histories(way_a, sixes, variant, mask, index + 1, matching)

    if variant == "B":
        pair = (u3, v1)
        swaps = ((u4, v1),)
    else:
        assert variant == "C", variant
        pair = (v1, v2)
        swaps = ((u3, v1), (u4, v2))
    position.pay(pair, ("inside alternate", variant, index, mask))
    yield from histories(
        position, sixes, variant, mask | (1 << index), index + 1, matching + swaps
    )


def replay(variant, record):
    started = perf_counter()
    k = record["k"]
    position = Position()
    issued_by_start = {}
    for step, pair in enumerate(record["prelude"]):
        six = position.pay(pair, ("prelude", variant, k, step))
        issued_by_start[six[0]] = six
    sixes = [issued_by_start[start] for start in record["contrib_sixes"]]
    assert len(set(sixes)) == k == len(sixes)
    assert all(position.unpaid.issuperset(six) for six in sixes)
    common_tape = record["tape"]
    assert len(common_tape) == record["births"]
    probe = record["probe"]

    matched_unpaid = None
    by_mask = {}
    fixed_common_names = set(probe).union(*common_tape)
    for mask, matched, moved_names in histories(position, sixes, variant):
        if matched_unpaid is None:
            assert mask == 0
            matched_unpaid = matched.unpaid.copy()
        assert matched.unpaid == matched_unpaid, (variant, k, mask, "unpaid roster")
        # A transposition applied to the physical tape must preserve all
        # names used later. The only moved names came from the inside choices.
        assert fixed_common_names.isdisjoint(moved_names)
        for step, pair in enumerate(common_tape):
            matched.pay(pair, ("common", variant, k, mask, step))
        assert len(matched.unpaid) == record["live"], (variant, k, mask, "live")
        assert mask not in by_mask
        by_mask[mask] = matched.is_legal(probe)

    history_count = 1 << k
    assert set(by_mask) == set(range(history_count)), (variant, k, "history coverage")
    legal_by_mask = "".join(str(int(by_mask[mask])) for mask in range(history_count))
    critical = [
        sum(
            by_mask[mask] != by_mask[mask | (1 << index)]
            for mask in range(history_count) if not mask & (1 << index)
        )
        for index in range(k)
    ]
    legal_count = legal_by_mask.count("1")
    denied_masks = [mask for mask in range(history_count) if not by_mask[mask]]
    expected_denials = [history_count - 1] if variant == "B" else []
    assert denied_masks == expected_denials, (variant, k, denied_masks, expected_denials)
    assert legal_count == record["legal_in"]
    assert history_count == record["histories"]
    assert (denied_masks == [history_count - 1]) == record["illegal_only_in_all_B"]
    assert sum(bool(count) for count in critical) == record["essential"]

    return {
        "variant": variant,
        "k": k,
        "histories": history_count,
        "prelude_payments_checked": len(record["prelude"]),
        "inside_payments_checked_once_per_identical_prefix": 3 * (history_count - 1),
        "common_payments_checked": len(common_tape) * history_count,
        "probe_checks": history_count,
        "probe": probe,
        "probe_legal_by_ascending_history_mask": legal_by_mask,
        "probe_legal_histories": legal_count,
        "probe_denied_masks": denied_masks,
        "decisive_comparisons_per_contribution": critical,
        "elapsed_seconds": round(perf_counter() - started, 3),
    }


def read_inputs():
    inputs = {}
    digests = {}
    for variant, filenames in INPUTS.items():
        for filename in filenames:
            data = (RESULTS / filename).read_bytes()
            digests[filename] = sha256(data).hexdigest()
            for row in json.loads(data):
                key = variant, row["k"]
                comparable = {field: value for field, value in row.items() if field != "seconds"}
                if key in inputs:
                    assert comparable == inputs[key], (key, "saved tape mismatch", filename)
                else:
                    inputs[key] = comparable
    assert set(inputs) == {("B", k) for k in range(3, 13)} | {("C", k) for k in range(3, 7)}
    return inputs, digests


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    inputs, digests = read_inputs()
    totals = Counter()
    output = {
        "input_sha256": digests,
        "earlier_referee_engine_sha256": sha256((PRIOR_REFEREE / "sample_engine.py").read_bytes()).hexdigest(),
        "mask_definition": "Bit i selects the alternate for contribution i in saved order, from i=0.",
        "pilot": args.pilot,
        "cases": [],
    }
    for variant, k in sorted(inputs):
        if args.pilot and k not in (3, 6):
            continue
        result = replay(variant, inputs[variant, k])
        output["cases"].append(result)
        for key in ("histories", "prelude_payments_checked",
                    "inside_payments_checked_once_per_identical_prefix",
                    "common_payments_checked", "probe_checks", "probe_legal_histories"):
            totals[key] += result[key]
        print(
            f"{variant} k={k}: {result['probe_legal_histories']}/{result['histories']} legal, "
            f"{result['common_payments_checked']} common births checked, "
            f"{result['elapsed_seconds']:.3f} s",
            flush=True,
        )
    output["totals"] = dict(totals)
    print(json.dumps(output["totals"], sort_keys=True), flush=True)
    if args.output:
        args.output.write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    main()
