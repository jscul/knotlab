"""Check the twelve's two sectors and three physical successors of one advanced loss."""

import argparse
import importlib.util
from itertools import combinations
from pathlib import Path


PRIOR = Path(__file__).resolve().parents[2] / "PAY-RETURNS-20261213-001/memory/fan.py"
SPEC = importlib.util.spec_from_file_location("named_fan", PRIOR)
FAN = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(FAN)
R = FAN.R


def replay(variant):
    rows, _ = FAN.schedule(1)
    # Same first fourteen payments, then the two root doubles and their cross.
    state = R.POLICY.seed()
    for row in rows[:18]:  # the eighteenth payment expires the first high
        state = R.write(state, row)[0]
    number = 18
    omitted = None
    direct = []

    def pay(label, pair, watch=None, omit=False, restored=True):
        nonlocal state, omitted, number
        number += 1
        birth = R.step(label, pair, 9 + 6 * (number - 1))
        if watch:
            assert FAN.offered(state, [watch]), (number, label, "actual before")
            if not omit:
                assert FAN.offered(omitted, [watch]), (number, label, "omitted before")
        if omit:
            omitted = state
        elif omitted is not None:
            omitted = R.write(omitted, birth)[0]
        state = R.write(state, birth)[0]
        if watch:
            assert not FAN.offered(state, [watch]), (number, label, "actual after")
            if not omit:
                assert FAN.offered(omitted, [watch]) == restored, (number, label, "omitted after")
                if restored:
                    direct.append((number, pair, watch))
        return birth.output

    def odd_four(group):
        first = pay("four 1", group[:2])
        second = pay("four 2", group[2:])
        pay("force odd four", (first[0], second[0]))

    def odd_six(group):
        first = pay("six 1", group[:2])
        second = pay("six 2", group[2:4])
        pay("six 3", (first[0], second[0]))
        pay("force odd six", (group[4], first[1]))

    def reduce_sixteen(first_five, second_five, old_six):
        extra = pay("cross fives", (first_five[0], second_five[0]))
        odd_four(first_five[1:])
        odd_four(second_five[1:])
        odd_six(extra)
        return old_six

    a, b, old_six = (row.output for row in rows[14:17])
    outer_single = a[-1]
    outer_five = b[1:]
    upper = pay("old U", a[1:3])
    other = pay("old V", a[3:5])
    u = pay("U", upper[1:3])
    v = pay("V", upper[3:5])
    single = upper[-1]
    red = other[1:]
    receipt = pay("advanced loss", (upper[0], other[0]), (single, outer_single), omit=True)
    assert number == 23
    assert set(receipt).isdisjoint(omitted.live)

    if variant == "blocked":
        outer = (outer_single, *outer_five, *old_six)
        dgm, missing = R.missing_diagram(omitted)
        assert dgm.both(missing, dgm.parity(outer, 0))
        spare = pay("red-blue crossing", (red[0], single))
        dgm, missing = R.missing_diagram(omitted)
        assert not dgm.both(missing, dgm.parity(outer, 0))
        pay("first U-V encounter", (u[0], v[0]), (u[1], spare[0]), restored=False)
        print("blocked: row 24 removed the other twelve total. The first U-V cross at row 25 "
              "lost its watch on both tapes.")
        return

    if variant == "sixes":
        c = pay("red double 1", red[:2])
        q_red = pay("red double 2", red[2:4])
        pay("red exit", (c[0], red[4]), (q_red[0], c[1]))
        pay("blue exit", (u[0], single), (v[0], u[1]))
        q_blue = v
    else:
        blue_receipt = pay("blue cross", (u[0], v[0]), (single, u[1]))
        c = pay("red double 1", red[:2])
        d = pay("red double 2", red[2:4])
        red_receipt = pay("red cross", (c[0], d[0]), (red[4], c[1]))
        # Only the six receipt names and the two same-colour singletons remain here.
        dgm, missing = R.missing_diagram(state)
        candidates = [n for n in sorted(state.live) if n != receipt[0]]
        menu = {n for n in candidates if R.POLICY.joint(dgm, missing, [(receipt[0], n)])}
        assert menu == set(receipt[1:]) | {single, red[4]}
        q_red = reduce_sixteen(c[1:], d[1:], red_receipt)
        q_blue = reduce_sixteen(u[1:], v[1:], blue_receipt)

    outer_extra = pay("outer single", (outer_single, outer_five[0]))
    odd_four(outer_five[1:])
    odd_six(outer_extra)
    targets = (old_six, q_red, q_blue)
    assert set(R.modes(state, targets)) == {"000"}
    one_odd = {"100", "010", "001"}
    assert set(R.modes(omitted, targets)) == one_odd | {"000"}

    # The three sections must share one fixed exterior to all eighteen terminal names.
    dgm, missing = R.missing_diagram(omitted)
    names = set().union(*targets)
    common = 1
    for pattern in sorted(one_odd):
        section = dgm.all([missing, *(dgm.parity(g, int(v)) for g, v in zip(targets, pattern))])
        for n in sorted(names):
            section = dgm.hide(section, n)
        common = dgm.both(common, section)
    assert common
    exterior = FAN.WITNESS.one_word(dgm, common, omitted.live - names)
    assert set(R.modes(omitted, targets, exterior)) == one_odd

    watches = []
    for target in targets:
        left = pay("target double 1", target[:2])
        right = pay("target double 2", target[2:4])
        watch = (target[4], left[1])
        pay("target loss", (left[0], right[0]), watch)
        watches.append(watch)
    dgm, missing = R.missing_diagram(omitted)
    witnesses = [dgm.both(missing, R.POLICY.flip(dgm, missing, pair)) for pair in watches]
    assert all(witnesses)
    assert all(not dgm.both(x, y) for x, y in combinations(witnesses, 2))
    assert all(not FAN.offered(state, [watch]) for watch in watches)
    assert set(receipt) <= state.live
    print(f"{variant}: one common exterior has 100, 010, 001. "
          f"No word admits two final watches. Direct losses (row, inputs, watch) {direct}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variant", choices=("sixes", "sixteens", "blocked"))
    replay(parser.parse_args().variant)
