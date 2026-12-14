"""A seven-payment cycle with two red returns per blue return."""

import argparse
import json

from advance import BASE, R, READER, Cut, legal, lost_pairs, pair
from mutual import aligned, plan as alternating_start, trial, view


def plan(n):
    base, _ = alternating_start(0)
    rows = list(base)

    def pay(role, inputs):
        step = R.step(role, inputs, 9+6*len(rows))
        rows.append(step)
        return step.output

    red, blue, neutral = tuple(range(3, 9)), tuple(range(9, 15)), tuple(range(21, 27))
    watches, parents, rejected = {}, {}, {}
    for i in range(1, n+1):
        r1, prep, r2, b = f"red{i}.1", f"neutral{i}", f"red{i}.2", f"blue{i}"
        x = pay(f"red{i} first double", red[2:4])
        pay(r1, (x[0], neutral[0]))
        neutral = pay(prep, (x[1], neutral[1]))
        y = pay(f"red{i} second double", x[2:4])
        pay(r2, (y[0], blue[1]))
        bnew = pay(f"blue{i} double", blue[2:4])
        pay(b, (bnew[0], y[1]))
        watches.update({r1: pair(red[4], x[5]), r2: pair(x[4], y[5]), b: pair(blue[4], bnew[5])})
        parents[r2] = (r1, prep)
        if i > 1:
            parents[r1] = (f"red{i-1}.2", f"blue{i-1}")
            parents[b] = (f"blue{i-1}", r2)
            rejected[r2] = f"blue{i-1}"
        red, blue = y, bnew
    return tuple(rows), watches, parents, rejected


def score(seed, rows, watches, parents, rejected, check_prediction):
    actual, _ = legal(seed, rows)
    indices = {r.role: i for i, r in enumerate(rows, 1)}
    omitted = {}

    def test(labels, slot, old, watch):
        if labels not in omitted:
            omitted[labels] = BASE.turn(seed, rows, labels)
        states, attempts = omitted[labels]
        if len(states) <= slot:
            return {"blocked": attempts[-1], "last_legal_cut": len(states)-1}
        assert states[slot].roster == aligned(actual, rows, labels, slot)
        before, after = (Cut.of(s) for s in states[slot-1:slot+1])
        return view(before, after, old, watch)

    readings = {}
    for role, watch in watches.items():
        slot = indices[role]
        real = trial(actual, slot, watch)
        if check_prediction:
            assert real == ["written", "refused"]
        before, after = (Cut.of(s) for s in actual[slot-1:slot+1])
        lost = lost_pairs(before, after)
        report = {"slot": slot, "watch": watch, "actual_before_after": real, "actual_lost_pairs": len(lost)}
        if role in parents:
            own, other = parents[role]
            answers = {own: test((own,), slot, lost, watch), other: test((other,), slot, lost, watch),
                       f"{own} + {other}": test((own, other), slot, lost, watch)}
            report["omissions"] = answers
            if check_prediction:
                assert all(a["restored_the_watch"] and a["watched_before_after"] == ["written", "written"]
                           for a in answers.values()), (role, answers)
            if not other.startswith("neutral"):
                alt = omitted[(own,)][0]
                short_cut = indices[other]
                shifted = trial(alt, short_cut, watches[own])
                if check_prediction:
                    assert shifted == ["written", "refused"], (role, shifted)
                report["other_source_keeps_its_loss_under_own_omission"] = {
                    "earlier_loss": other, "watch_from_omitted_own_source": watches[own], "before_after": shifted}
            else:
                stop = indices[other]
                a, b = (Cut.of(s) for s in actual[stop-1:stop+1])
                report["neutral_preparation_actual_losses"] = len(lost_pairs(a, b))
                assert report["neutral_preparation_actual_losses"] == 0
        if role in rejected:
            denied = test((rejected[role],), slot, lost, watch)
            if check_prediction:
                assert not denied["restored_the_watch"] and denied["watched_before_after"] == ["written", "refused"]
            report["previous_blue_omitted"] = denied
        readings[role] = report
    return actual, {"physical_order": [r.role for r in rows], "returns": readings,
                    "red_slots": [indices[r] for r in watches if r.startswith("red")],
                    "blue_slots": [indices[r] for r in watches if r.startswith("blue")]}


def change_phase(rows):
    answer = list(rows)
    for role in ("blue2 double",):
        idx = next(i for i, row in enumerate(answer) if row.role == role)
        row = answer.pop(idx)
        before = next(i for i, r in enumerate(answer) if r.role == "red2.2")
        assert set(row.row).isdisjoint(answer[before].row)
        answer.insert(before, row)
    return tuple(answer)


def run(pilot):
    seed = R.POLICY.seed()
    sequence, watches, parents, ignored = plan(1 if pilot else 3)
    actual, main = score(seed, sequence, watches, parents, ignored, True)
    result = {"rows_by_payment": {r.role: r.row for r in sequence}, "two_red_one_blue": main}
    if not pilot:
        variant, matched = score(seed, change_phase(sequence), watches, parents, ignored, False)
        matched["final_equality"] = READER.REPLAY.compare_whole(actual[-1], variant[-1])
        result["early_blue_double"] = matched
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
