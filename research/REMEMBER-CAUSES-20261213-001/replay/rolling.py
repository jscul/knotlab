"""Exact rolling omissions from an independently released even six."""

import argparse
import json
import sys
from dataclasses import dataclass
from itertools import product

from check import BASE, R, legal_tape, parity_support, seed_check, watch


@dataclass(frozen=True)
class Round:
    high_slot: int
    read_pair: tuple[int, int]
    outgoing: tuple
    end_slot: int | None = None
    selector_family: tuple = ()


def make_tape(bits):
    add = BASE.birth_factory()
    rows = []

    def emit(role, pair):
        birth = add(role, pair)
        rows.append(birth)
        return birth.output

    for i, pair in enumerate(BASE.SHORT_OPEN, 1):
        q = emit(f"opening {i}", pair)
    rounds = []
    for i, bit in enumerate((*bits, None), 1):
        label = f"round {i}"
        b = emit(f"{label} B", q[:2])
        d = emit(f"{label} D", q[2:4])
        c = emit(f"{label} C", q[4:])
        p = emit(f"{label} I", b[:2])
        s = emit(f"{label} S", b[2:4])
        t = emit(f"{label} T", p[:2])
        w = emit(f"{label} W", (b[4], p[2]))
        emit(f"{label} J", (t[0], w[0]))
        emit(f"{label} high", (s[0], p[3]))
        high_slot = len(rows)
        read_pair = (c[0], d[0])
        if bit is None:
            rounds.append(Round(high_slot, read_pair, (c, d)))
            break

        crossed, doubled = (t, s) if bit else (s, t)
        emit(f"{label} R", (crossed[1], w[1]))
        v = emit(f"{label} V", doubled[1:3])
        emit(f"{label} L", (crossed[2], w[2]))
        u = emit(f"{label} U", v[:2])
        k = emit(f"{label} K", v[2:4])
        n = emit(f"{label} N", (u[0], k[0]))
        f = emit(f"{label} F", (v[4], u[1]))
        assert len(rows) - high_slot == 7
        rounds.append(Round(high_slot, read_pair, (c, d), len(rows), v[5:] + u[2:] + k[1:] + n + f))
        q = d

    assert len(rows) == 5 + 16 * len(bits) + 9
    return tuple(rows), tuple(rounds)


def pair_section(state, pair, values, flip):
    d, missing = R.missing_diagram(state)
    p, q = pair
    a, b = values
    primary = d.fix(d.fix(missing, p, a), q, b)
    if flip:
        opposite = d.fix(d.fix(missing, p, 1 - a), q, 1 - b)
        primary = d.both(primary, opposite)
    return d, primary


def examine_fixed_exterior(actual_end, pair, flip_contexts):
    """Use one assignment on the untested names of the actual post-high cut."""
    names = actual_end.live - set(pair)
    d, shared = pair_section(actual_end, pair, (0, 0), flip=False)
    for state in flip_contexts:
        source, context = pair_section(state, pair, (0, 1), flip=True)
        local, projected = R.FIRST.project(source, context, names & state.live)
        shared = d.both(shared, local.copy_to(projected, d))
    result = {"common_exterior_exists": bool(shared), "tested_flip_contexts": len(flip_contexts)}
    if shared:
        order = sorted(names)
        word = d.example(shared, order)
        assert d.evaluate(shared, dict(zip(order, map(int, word))))
        result.update(exterior_names=order, exterior_word=word,
                      actual_missing_pair_word="00", common_flip_words=["01", "10"])
    return result


def check_word(bits, rows, rounds, actual, contexts):
    assert BASE.FAN.mixed_factor(actual[5], (R.fresh(33),), 0) == 30
    for cell in rounds[:-1]:
        assert parity_support(actual[cell.end_slot], (cell.selector_family,)) == ["1"]
    targets = [watch(actual, cell.high_slot, cell.read_pair, "refused") for cell in rounds]
    for cell, record in zip(rounds, targets):
        before, after = actual[cell.high_slot - 1:cell.high_slot + 1]
        assert parity_support(before, cell.outgoing) == ["00", "01", "10"]
        assert parity_support(after, cell.outgoing) == ["00"]
        assert all(BASE.FAN.mixed_factor(after, (six,), 0) == 30 for six in cell.outgoing)
        contexts[cell.high_slot].append(before)
        record["outgoing_six_parities_before_after"] = [["00", "01", "10"], ["00"]]
        record["both_outgoing_sixes_are_separate_factors"] = True

    omissions = []
    for i, (cell, bit) in enumerate(zip(rounds, bits)):
        start = cell.high_slot - 1
        high = rows[start]
        omitted = actual[:start] + legal_tape(actual[start], rows[start:], (high.role,))
        BASE.row_correspondence(actual[-1], omitted[-1], (high,))
        assert set(high.pair) <= omitted[-1].live
        receipt_trial = high.output[:2]
        BASE.read(actual[-1], receipt_trial, "written")
        BASE.read(omitted[-1], receipt_trial, "unavailable")
        trials = []
        for later in rounds[i + 1:]:
            before, after = omitted[later.high_slot - 1:later.high_slot + 1]
            verdict = watch(omitted, later.high_slot, later.read_pair, "written" if bit else "refused")
            support = parity_support(after, later.outgoing)
            assert support == (["00", "01", "10"] if bit else ["00"])
            contexts[later.high_slot].append(before)
            if bit:
                contexts[later.high_slot].append(after)
            trials.append({**verdict, "outgoing_six_parities_after": support})
        for settled in rounds[:-1]:
            assert parity_support(omitted[settled.end_slot], (settled.selector_family,)) == ["1"]
        omissions.append({"omitted_slot": cell.high_slot, "omitted_row": high.row,
                          "all_other_rows_retained": True, "same_receipt_trial_actual_omitted": ["written", "unavailable"],
                          "receipt_trial": receipt_trial, "later_trials": trials})

    return {"actual_rows": [r.row for r in rows], "actual_high_losses": targets, "single_omissions": omissions}


def run(width):
    initial = R.POLICY.seed()
    rows, rounds = make_tape((0,) * width)
    reference = legal_tape(initial, rows)
    contexts = {cell.high_slot: [] for cell in rounds}
    equal_cuts = sorted({i for cell in rounds for i in (cell.high_slot - 1, cell.high_slot, cell.end_slot) if i is not None})
    records = {}
    for bits in product((0, 1), repeat=width):
        current, markers = make_tape(bits)
        assert markers == rounds
        assert [r.output for r in current] == [r.output for r in rows]
        assert all(current[cell.high_slot - 1] == rows[cell.high_slot - 1] for cell in rounds)
        actual = legal_tape(initial, current) if any(bits) else reference
        assert all(R.exact_equality(reference[i], actual[i]) for i in equal_cuts)
        for bit, cell in zip(bits, rounds):
            intermediate = cell.high_slot + 3
            assert reference[intermediate].live == actual[intermediate].live
            assert R.exact_equality(reference[intermediate], actual[intermediate]) == (bit == 0)
        records["".join(map(str, bits))] = check_word(bits, current, rounds, actual, contexts)

    exteriors = {cell.high_slot: examine_fixed_exterior(reference[cell.high_slot], cell.read_pair, contexts[cell.high_slot])
                 for cell in rounds[1:]}
    return {"seed": seed_check(), "births_per_history": len(rows),
            "full_relations_equal_by_name_at_cuts": equal_cuts, "histories": records,
            "fixed_exterior_tests": exteriors}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="read the second high after one private choice")
    args = parser.parse_args()
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 6000))
    print(json.dumps(run(1 if args.pilot else 2), indent=2))
