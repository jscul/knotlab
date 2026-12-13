"""Two draws avoiding g's receipt inside one actual sixteen-name part."""

import argparse
import importlib.util
import json
import sys
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("physical_fan_replay", HERE / "check.py")
FAN = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(FAN)
R, BASE = FAN.R, FAN.BASE


@dataclass(frozen=True)
class Local:
    d: object
    missing: int
    names: frozenset
    parity: int

    def menu(self):
        return R.FIRST.READER.meeting_pairs(self.d, self.missing, self.names)

    def pay(self, birth):
        assert set(birth.pair) <= self.names and set(birth.output).isdisjoint(self.names)
        d = R.FIRST.DIAGRAM()
        source = self.d.copy_to(self.missing, d)
        allowed = d.both(d.negate(source), d.weight(birth.row, BASE.PHYSICAL.WRITER.PHYSICAL))
        for name in birth.pair:
            allowed = d.hide(allowed, name)
        missing = d.negate(allowed)
        names = (self.names - set(birth.pair)) | set(birth.output)
        parity = 1 - self.parity
        assert missing == R.reverse_write(d, source, birth.pair, birth.output)
        good = [bool(missing), not d.both(missing, d.parity(names, 1 - parity)),
                d.evaluate(allowed, dict.fromkeys(names, 0))]
        assert good == [True, True, True]
        next_dd = R.FIRST.DIAGRAM()
        return Local(next_dd, d.copy_to(missing, next_dd), names, parity)


def fixture():
    before_e, active, e, terminals, _, _, _, _, _ = FAN.setup(2)
    first, target, third, _ = terminals
    f = R.step("cross the two root halves", (first.q[2], third.q[2]), 10000)
    opened, f_receipt = R.write(active, f)
    omit_e_opened, _ = R.write(before_e, f)
    actual_pre_g, prep = R.write(opened, target.b)
    omitted_pre_g, _ = R.write(active, target.b)
    omit_e_pre_g, _ = R.write(omit_e_opened, target.b)
    actual, paid = R.write(actual_pre_g, target.g)
    omitted_f, _ = R.write(omitted_pre_g, target.g)
    omitted_e, _ = R.write(omit_e_pre_g, target.g)
    FAN.omissions(actual, omitted_f, f)
    FAN.omissions(actual, omitted_e, e)
    actual_read = FAN.observed_g(actual_pre_g, actual, target, False)
    omit_f_read = FAN.observed_g(omitted_pre_g, omitted_f, target, True)
    omit_e_read = FAN.observed_g(omit_e_pre_g, omitted_e, target, False)

    a, b, d = target.a.output[1:], target.b.output[1:], target.g.output
    assert FAN.mixed_factor(actual, (a, b, d), 0) == 27900
    names = frozenset(a + b + d)
    diagram, missing = FAN.local_factor(actual, names)
    state = Local(diagram, missing, names, 0)
    info = {"f": f_receipt, "second_double_in_departed_part": prep, "g": paid,
            "g_test_actual_f_omitted_e_omitted": [actual_read, omit_f_read, omit_e_read], "A_B_D_in_order": [a, b, d]}
    return state, (actual, actual_pre_g, omitted_f, omitted_e), (a, b, d), (target.g, f, e), info


def retained_losses(old, new):
    return {pair for pair in old.menu() - new.menu() if set(pair) <= new.names}


def second_pass(state, groups, receipt, pilot):
    remaining = state.names - set(receipt)
    assert len(remaining) == 14
    all_pairs = tuple(combinations(sorted(remaining), 2))
    blocks = tuple(groups.values())
    probes = tuple(a[:2] if a == b else (a[0], b[-1])
                   for i, a in enumerate(blocks) for b in blocks[i:])
    selected = probes if pilot else all_pairs
    kind = {name: key for key, group in groups.items() for name in group}
    totals = {}
    for pair in selected:
        trial = R.step("second hit avoiding D", pair, 20006)
        after = state.pay(trial)
        assert len(after.names) == 24 and after.menu() == set(combinations(sorted(after.names), 2)), pair
        key = " / ".join(sorted(kind[n] for n in pair))
        totals[key] = totals.get(key, 0) + 1
    return {"pairs_in_each_class": totals, "literal_second_hits": len(selected), "old_offer_losses": 0}


def sharpness(state, histories, groups, omitted_births):
    a, b, d = groups
    crosses = tuple(R.step(f"shorten original fives {i + 1}", (a[i], b[i]), 21000 + 6 * i) for i in range(3))
    watch = a[3], crosses[0].output[0]
    readings = []
    for i, step in enumerate(crosses):
        prior = [FAN.pair_trial(track, watch, "written") for track in histories] if i else []
        update = state.pay(step)
        removed = retained_losses(state, update)
        assert len(removed) == (76 if i == 2 else 0)
        histories, writes = zip(*(R.write(track, step) for track in histories))
        assert all(r == writes[0] for r in writes) and set(d) <= histories[0].live
        for omitted, birth in zip(histories[1:], omitted_births):
            FAN.omissions(histories[0], omitted, birth)
        after = [FAN.pair_trial(track, watch, "refused" if i == 2 and j != 1 else "written")
                 for j, track in enumerate(histories)]
        readings.append({"cross": writes[0], "old_offers_lost": len(removed),
                         "before_actual_g_omitted_f_omitted_e_omitted": prior,
                         "after_actual_g_omitted_f_omitted_e_omitted": after})
        state = update
    return readings


def renewing_losses(histories, groups, omitted_births, rounds):
    labels = ("actual", "g", "f", "e")
    states = dict(zip(labels, histories))
    omissions = dict(zip(labels[1:], omitted_births))
    a, b, _ = groups
    previous = "g"
    readings = []
    for i in range(1, rounds + 1):
        start = 22000 + 18 * (i - 1)
        first = R.step("cross A and B", (a[0], b[0]), start)
        second = R.step("cross A with the first output", (a[1], first.output[0]), start + 6)
        h = R.step(f"renewed loss h{i}", (a[2], second.output[0]), start + 12)
        watched = a[3:], b[1:]
        pair = watched[0][0], watched[1][0]
        earlier_writes = []
        for step in (first, second):
            for key, board in states.items():
                states[key], receipt = R.write(board, step)
            earlier_writes.append(receipt)
        before_own_omission = states["actual"]
        by_omission = {}
        for key, before in states.items():
            for group in watched:
                BASE.check_group_exchange(before, group)
            before_read = FAN.pair_trial(before, pair, "written")
            after, receipt = R.write(before, h)
            for group in watched:
                BASE.check_group_exchange(after, group)
            restored = key == previous
            after_read = FAN.pair_trial(after, pair, "written" if restored else "refused")
            by_omission[key] = {"before_h": before_read, "after_h": after_read,
                                "equivalent_offers_before_after": [8, 8 * restored]}
            states[key] = after
        for key, birth in omissions.items():
            FAN.omissions(states["actual"], states[key], birth)
        readings.append({"loss": h.role, "new_omission_restoring_all_watched_pairs": previous,
                         "preparation": earlier_writes, "h": receipt, "watched_names": watched,
                         "trials_by_single_omission": by_omission})
        previous = f"h{i}"
        omissions[previous] = h
        states[previous] = before_own_omission
        FAN.omissions(states["actual"], before_own_omission, h)
        a, b = second.output[1:], first.output[1:]
    return readings


def run(pilot):
    state, histories, groups, omitted_births, info = fixture()
    a, b, d = groups
    first_pairs = tuple(combinations(sorted(a + b), 2))
    assert len(first_pairs) == 45
    double, cross = a[:2], (a[0], b[0])
    representatives = {}
    for pair in ((double, cross) if pilot else first_pairs):
        birth = R.step("first hit avoiding D", pair, 20000)
        after = state.pay(birth)
        assert not retained_losses(state, after), pair
        assert len(after.menu()) == 190
        if pair == double:
            thirds = {"S of H3": a[2:], "U of H3": birth.output, "B": b}
            representatives["double"] = {"first_pair": pair, **second_pass(after, thirds, d, pilot)}
        elif pair == cross:
            thirds = {"A": a[1:], "B": b[1:], "new six": birth.output}
            representatives["cross"] = {"first_pair": pair, **second_pass(after, thirds, d, pilot)}
    return {"initial_part": info, "first_hits_tested": 2 if pilot else 45,
            "second_hits_by_first_hit_class": representatives,
            "second_histories_covered_by_symmetry": None if pilot else 4095,
            "sharpness_on_one_actual_tape": sharpness(state, histories, groups, omitted_births),
            "renewal_on_successive_fives": renewing_losses(histories, groups, omitted_births, 1 if pilot else 3)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="one second hit per supplier pair")
    args = parser.parse_args()
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 6000))
    print(json.dumps(run(args.pilot), indent=2))
