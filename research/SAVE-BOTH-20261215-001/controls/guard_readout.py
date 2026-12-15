"""Literal checks of the next-payment roles used by the anonymous size readout."""

from fractions import Fraction
import json

from guard import clear, data_at, make
from guard_order import physical_trace
from paired import compact, conjunction, pay


def one_site(choice):
    panel = make(choice, (0,))
    extra, _, cuts = clear(panel)
    observed_at = cuts[0]
    rows = [*panel["rows"], extra[0]]
    d, saved, _, failed, names = physical_trace(panel, rows, {6, observed_at})
    assert failed is None
    cut = data_at(d, saved, observed_at, panel["sites"], names)
    root, live = saved[observed_at]
    guard, = cut["guarded"]
    x, z = guard["raw"]
    private = frozenset(n for group in guard["private"] for n in group)
    main = max(names.parts(d, saved[observed_at]), key=len)
    outside, inside = cut["ordinary_bank"][0][0], min(private)
    n, total, capacity = len(private), len(live), len(main)
    fresh = tuple(range(rows[-1].issue[-1] + 1, rows[-1].issue[-1] + 7))
    cases = {
        "raw_outside": ((x, outside), private | {z}),
        "raw_inside": ((x, inside), (private - {inside}) | set(fresh)),
        "two_twins": ((x, z), frozenset(fresh)),
    }
    reports = {}
    for kind, (pair, expected) in cases.items():
        work, old = compact(d, {"pre": (root, live)})
        after, result = pay(work, old["pre"], pair, fresh)
        assert result == "paid"
        parts = names.parts(work, after)
        assert expected in parts, (kind, expected, sorted(map(len, parts)))
        reports[kind] = {"pair": pair, "new_part": sorted(expected), "sizes": sorted(map(len, parts))}

    pinned = conjunction(d, (d.negate(root), d.node(x, 1, 0), d.node(z, 1, 0)))
    assert pinned != 0
    reduced = d.exists(pinned, {x, z})
    pinned_parts = names.parts(d, (d.negate(reduced), live - {x, z}))
    assert private in pinned_parts and main - private - {x, z} in pinned_parts
    return {"rank": observed_at, "N": total, "main_size": capacity, "private": sorted(private),
            "raw_pins": (x, z), "pinned_sizes": sorted(map(len, pinned_parts)), "draw_roles": reports,
            "P_new_size_40": Fraction(4 * (capacity - n - 2), total * (capacity - 1)) if n == 39 else Fraction()}


if __name__ == "__main__":
    print(json.dumps({choice: one_site(choice) for choice in ("0", "1")}, default=str, separators=(",", ":")))
