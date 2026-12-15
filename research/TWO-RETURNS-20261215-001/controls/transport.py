"""Whole-table controls for equal sides, chronological reversal and cleared twins."""

from functools import cache
import json
from pathlib import Path

from turnover import open_site
from guard import clear, data_at, make
from guard_order import Names
from compose import trace
from paired import Diagram, rename


def match_groups(mapping, first, second):
    first, second = set(map(tuple, first)), set(map(tuple, second))
    common = first & second
    for group in common:
        mapping.update(zip(group, group))
    key = lambda group: (len(group), group)
    for a, b in zip(sorted(first - common, key=key), sorted(second - common, key=key), strict=True):
        mapping.update(zip(a, b, strict=True))


def match_cut(first, second):
    mapping = {}
    for kind in ("ordinary_bank", "outside"):
        match_groups(mapping, first[kind], second[kind])
    for one, other in zip(first["guarded"], second["guarded"], strict=True):
        assert (one["size"], one["phase"]) == (other["size"], other["phase"])
        match_groups(mapping, one["private"], other["private"])
        match_groups(mapping, (one["raw"],), (other["raw"],))
    return mapping


def exact_transport(first, second):
    da, a, am = first
    db, b, bm = second
    mapping = match_cut(am, bm)
    assert set(mapping) == a[1] and set(mapping.values()) == b[1] and len(mapping) == len(b[1])
    replaced = rename(da, a[0], mapping)
    common = Diagram()

    @cache
    def transfer(source, node):
        if node < 2:
            return node
        name, low, high = source.nodes[node]
        return common.node(name, transfer(source, low), transfer(source, high))

    assert transfer(da, replaced) == transfer(db, b[0])
    return {k: v for k, v in mapping.items() if k != v}


def without_decoration(choice):
    panel = make(choice, (0,))
    extra, marked, ranks = clear(panel)
    rank = ranks[0]
    full_rows = [*panel["rows"], extra[0]]
    remove, = [i for i, row in enumerate(full_rows, 1) if row.tag == "site1_decorate_second"]
    d, saved, prices, failure = trace(full_rows, {6, rank}, omit=remove)
    assert failure is None
    modified = [tuple(dict(side, phase=0, size=39) for side in site) for site in marked[rank]]
    cut = data_at(d, saved, rank, modified, Names(panel, full_rows))
    assert set(guard["size"] for guard in cut["guarded"]) == {39}
    assert len(prices) == 54 and len(saved[rank][1]) == 224
    return d, saved[rank], cut


def match_paid_receipts(first, second):
    one = {tuple(sorted(row["paid"])): row["received"] for row in first["full_ledger"]}
    other = {tuple(sorted(row["paid"])): row["received"] for row in second["full_ledger"]}
    assert set(one) == set(other)
    rename_tape = {n: q for pair in one for n, q in zip(one[pair], other[pair], strict=True)}
    for key in first["end"]["completed_regions"]:
        a, b = first["end"]["completed_regions"][key], second["end"]["completed_regions"][key]
        assert {rename_tape[n] for n in a["names"]} == set(b["names"])
        assert (a["phase"], a["pure"]) == (b["phase"], b["pure"])
    return {k: v for k, v in rename_tape.items() if k != v}


def run():
    equal = exact_transport(without_decoration("0"), without_decoration("1"))
    early = open_site("0")
    late = open_site("0", reverse_age=True)
    reversed_age = exact_transport(early[:3], late[:3])
    assert tuple(row["price"] for row in early[-1]) == tuple(row["price"] for row in late[-1])
    replay = json.loads(Path(__file__).with_name("results.json").read_text())
    forward_reverse = match_paid_receipts(replay["0_pure"], replay["0_pure_reversed"])
    a, b = replay["0_erase"], replay["1_erase"]
    assert a["named_price_conditional_on_opening"] == b["named_price_conditional_on_opening"]
    shape = lambda record: (record["end"]["part_sizes"], record["end"]["pure_regions"])
    assert shape(a) == shape(b)
    # The two unpinned ordinary factors are matched by their whole fresh issues.
    # All remaining factors are independent identical even sixes or Q3s.
    return {"matched_identical_guard_openings": equal, "reversed_age_openings": reversed_age,
            "physical_pair_matching_forward_and_reverse": forward_reverse,
            "all_cleared_twin_sweeps_have_same_anonymous_factors": shape(a)}


if __name__ == "__main__":
    print(json.dumps(run(), separators=(",", ":")))
