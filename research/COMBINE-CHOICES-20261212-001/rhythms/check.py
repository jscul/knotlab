"""Replay the two return lengths and the shared payments on the physical primitive."""

import argparse
import importlib.util
import json
from itertools import product
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "READ-THE-NEXT-SIX-20261212-001/policy/check.py"
SPEC = importlib.util.spec_from_file_location("physical_bound_pairs", SOURCE)
POLICY = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(POLICY)


class Names:
    def __init__(self):
        self.next = 9

    def birth(self, role, a, b):
        first = self.next
        self.next += 6
        return POLICY.physical.Birth(role, (a, b), tuple(range(first, first + 6)))


def write(state, births):
    for birth in births:
        state, receipt = state.attempt(birth)
        assert state is not None, receipt
    return state


def verdict(state, pairs):
    diagram = POLICY.physical.PHYSICAL.Diagram()
    missing = diagram.negate(state.dd.copy_to(state.allowed, diagram))
    return POLICY.joint(diagram, missing, [p.pair for p in pairs])


def fits(state, offers, allowed):
    expected = [j in allowed for j in range(2)]
    actual = [verdict(state, [b]) for b in offers]
    together = verdict(state, offers)
    assert actual == expected and together == (len(allowed) == 2)
    return actual


def opening():
    names = Names()
    double = names.birth("seed double", 1, 2)
    tape = [double]
    groups = [tuple(range(3, 9)), double.output]
    for count in (4, 4, 3):
        g, z = groups[:2]
        groups = groups[2:]
        for a, b in zip(g[:count], z[:count]):
            made = names.birth("opening cross", a, b)
            tape.append(made)
            groups.append(made.output)
    assert len(groups) == 7 and len(tape) == 12
    h, j, k, l, s, c, d = groups
    forks = [(names.birth("initial X", triple[0], left[0]),
              names.birth("initial Y", triple[1], right[0]))
             for triple, left, right in ((g[3:], h, j), (z[3:], k, l))]
    return names, write(POLICY.seed(), tape), forks, ((h, j), (k, l)), s[1], c, d


def line_plan(names, left, right, donor=None):
    f = names.birth("F", left[1], right[1])
    u = None if donor is None else names.birth("U", left[2], donor)
    t = names.birth("T", left[2] if u is None else u.output[0], right[2])
    w = names.birth("W", left[4], left[5])
    v = names.birth("V", right[4], right[5])
    preparations = [b for b in (f, u, t, w, v) if b is not None]
    offers = [names.birth("local X", w.output[0], f.output[0]),
              names.birth("local Y", v.output[0], t.output[0])]
    return preparations, offers, (f.output, t.output), (w.output, v.output), u


def batch_plan(names, carriers, donor, c, d, counts):
    lines, next_carriers, signals = [], [], []
    for i, count in enumerate(counts):
        rounds = []
        pair = carriers[i]
        for _ in range(count):
            prep, offers, pair, signal, u = line_plan(names, *pair, donor if i else None)
            rounds.append((prep, offers))
            if i:
                latest_u = u.output
                donor = latest_u[1]
        lines.append(rounds)
        next_carriers.append(pair)
        signals.append(signal)
    emissions = [(names.birth("emit X", w[1], c[i]), names.birth("emit Y", v[1], d[i]))
                 for i, (w, v) in enumerate(signals)]
    fresh_c = names.birth("meeting F", c[2], d[2])
    fresh_d = names.birth("meeting T", latest_u[4], d[3])
    w = names.birth("meeting W", c[4], c[5])
    v = names.birth("meeting V", d[4], d[5])
    offers = [names.birth("P", w.output[0], latest_u[2]),
              names.birth("Q", v.output[0], latest_u[3])]
    next_inputs = next_carriers, donor, fresh_c.output, fresh_d.output
    return (lines, emissions, [fresh_c, fresh_d, w, v], offers), next_inputs


def locals_first(state, lines, previous, omit_last=None):
    actuated = []
    for i, (rounds, old) in enumerate(zip(lines, previous)):
        for j, (prep, offers) in enumerate(rounds):
            state = write(state, prep)
            old = 1 - old
            fits(state, offers, {old})
            if (i, j) != (omit_last, len(rounds)-1):
                state = write(state, [offers[old]])
        actuated.append(old)
    return state, actuated


def meeting(state, emissions, common, offers, choices, include):
    selected = [choices[i] for i in include]
    for i, which in enumerate(choices):
        fits(state, emissions[i], {which})
    state = write(state, [emissions[i][choices[i]] for i in include])
    state = write(state, common)
    expected = set()
    if selected.count(0) < 2:
        expected.add(0)
    if 1 not in selected:
        expected.add(1)
    fits(state, offers, expected)
    children = []
    for i in range(2):
        child, receipt = state.attempt(offers[i])
        assert (child is not None) == (i in expected), receipt
        if child is not None:
            after, receipt = child.attempt(offers[1-i])
            assert (after is not None) == (len(expected) == 2), receipt
        children.append(child)
    return ''.join('PQ'[i] for i in sorted(expected)), children


def local_omissions(start, batch, second, previous):
    lines, emissions, common, central = batch
    observations = {}
    for i in range(2):
        state, choices = locals_first(start, lines, previous, omit_last=i)
        answer, children = meeting(state, emissions, common, central, choices, (0, 1))
        assert answer == "Q"
        state = children[1]
        if i:
            state, _ = locals_first(state, second[0][:1], choices[:1])
        prep, offers = second[0][i][0]
        state = write(state, prep)
        fits(state, offers, {0, 1})
        a, b = (write(state, order) for order in (offers, offers[::-1]))
        assert a.live == b.live and a.allowed == b.dd.copy_to(b.allowed, a.dd)
        observations['AB'[i]] = "XY payable in either order, identical resulting relation"
    return observations


def run(mode):
    # All role names and both possible offers are allocated before reading a history.
    names, start, forks, carriers, donor, c, d = opening()
    for bits in product((0, 1), repeat=4):
        asked = [b for bit, b in zip(bits, (*forks[0], *forks[1])) if bit]
        assert verdict(start, asked) == (sum(bits[:2]) <= 1 and sum(bits[2:]) <= 1)
    counts = (6, 5) if mode == "cadence" else (1, 1)
    batch, later = batch_plan(names, carriers, donor, c, d, counts)
    second, later = batch_plan(names, *later, counts)
    plans = [batch, second]
    if mode == "cadence":
        third, _ = batch_plan(names, *later, counts)
        plans.append(third)
    starts = [(0, 1)] if mode == "cadence" else [(1, 1)] if mode == "pilot" else product((0, 1), repeat=2)
    records = []
    withheld = {}
    donor_control = {}
    for origin in starts:
        state = write(start, [g[j] for g, j in zip(forks, origin)])
        previous = origin
        origin_word = ''.join('XY'[i] for i in origin)
        if mode == "small" and origin == (1, 1):
            withheld = local_omissions(state, batch, second, previous)
            before_long, _ = locals_first(state, batch[0][:1], previous[:1])
            long_prep, _ = batch[0][1][0]
            before_u = write(before_long, long_prep[:1])
            u = long_prep[1]
            substituted = POLICY.physical.Birth("separate donor", (u.pair[0], 7), u.output)
            for label, trial in (("actual donor", u), ("name 7 from separate opposite pair", substituted)):
                child, receipt = before_u.attempt(trial)
                donor_control[label] = receipt["whole_K1_K2_K3"]
                assert (child is not None) == (trial is u)
        for n, (lines, emissions, common, offers) in enumerate(plans, 1):
            if n > 1 and (mode == "pilot" or mode == "small" and origin != (1, 1)):
                break
            state, previous = locals_first(state, lines, previous)
            windows = [(0, 1)] if mode == "pilot" else [(), (0,), (1,), (0, 1)]
            control = {}
            for include in windows:
                answer, children = meeting(state, emissions, common, offers, previous, include)
                key = ''.join('AB'[i] for i in include) or 'neither'
                control[key] = answer
                if include == (0, 1):
                    assert len(answer) == 1
                    winner = children['PQ'.index(answer)]
            state = winner
            records.append({"initial": origin_word, "meeting": n,
                            "contributions": ''.join('XY'[i] for i in previous),
                            "kept_contributions_and_offers": control,
                            "paid_births_since_seed": len(state.roster)-1,
                            "live_names": len(state.live)})
    report = {"local_returns_per_batch": counts, "all_16_subsets_of_initial_forks_checked": True,
              "both_orders_tested_for_all_reported_PQ_offers": True, "meetings": records}
    if withheld:
        report["reopened_local_offers_after_withholding_last_local_payment_across_paid_meeting"] = withheld
        report["physical_long_line_donor_control"] = donor_control
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("pilot", "small", "cadence"))
    print(json.dumps(run(parser.parse_args().mode), indent=2))
