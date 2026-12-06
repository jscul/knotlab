"""Exact finite checks on path weighting, readiness, and family cloning."""

from collections import defaultdict
from fractions import Fraction
from itertools import product
import json
from math import expm1, log


F = Fraction
# Each row is (spelling, native mass, gate outcome, next state, mark).
MENU = {
    "start": (
        ("early-accepted", F(1, 5), "accepted", "done", True),
        ("prepare-accepted", F(1, 2), "accepted", "primed", False),
        ("syntax-repeat", F(1, 5), "repeat", "start", False),
        ("gate-refusal", F(1, 10), "rejected", "start", False),
    ),
    "primed": (
        ("01+2", F(1, 10), "accepted", "done", True),
        ("02+1", F(1, 10), "accepted", "done", True),
        ("prepare-again", F(3, 10), "accepted", "extra", False),
        ("syntax-repeat", F(1, 5), "repeat", "primed", False),
        ("gate-refusal", F(3, 10), "rejected", "primed", False),
    ),
    "extra": (
        ("after-preparation", F(2, 5), "accepted", "done", True),
        ("unmarked-accepted", F(1, 5), "accepted", "extra", False),
        ("syntax-repeat", F(1, 5), "repeat", "extra", False),
        ("gate-refusal", F(1, 5), "rejected", "extra", False),
    ),
}
GUIDE = {"start": (), "primed": ("01+2",), "extra": ("after-preparation",)}


def paths(policy, state="start", guided=False, raw_left=4, accepted_left=3, prefix=()):
    """Enumerate terminal path mass; include conditional branch choice in its own factor."""
    if not raw_left or not accepted_left:
        yield prefix, False, F(1), F(1)
        return
    menu = MENU[state]
    assert sum(row[1] for row in menu) == 1
    available = GUIDE[state] if not guided else ()
    guide_mass = sum((p for spelling, p, *_ in menu if spelling in available), F())
    for spelling, native, gate, following, hit in menu:
        inside = spelling in available
        branch_factor = F(1)
        consumed = bool(guide_mass) and policy != "native"
        if not consumed:
            proposal = native
        elif policy == "defensive":
            proposal = native / 2 + (native / (2 * guide_mass) if inside else 0)
            branch_factor = native / proposal
        elif policy in ("stratified", "discard_complement"):
            if policy == "discard_complement" and not inside:
                continue
            branch_factor = guide_mass if inside else 1 - guide_mass
            proposal = native / branch_factor
        else:
            raise ValueError(policy)
        step = ((state, spelling, gate, consumed),)
        trace = prefix + step
        if hit:
            yield trace, True, proposal, branch_factor
        else:
            for leaf, success, suffix_proposal, suffix_weight in paths(
                policy, following, guided or consumed, raw_left - 1,
                accepted_left - (gate == "accepted"), trace,
            ):
                yield leaf, success, proposal * suffix_proposal, branch_factor * suffix_weight


def path_fixture():
    expected = {}
    example = {}
    for policy in ("native", "defensive", "stratified", "discard_complement"):
        totals = defaultdict(F)
        for trace, hit, proposal, weight in paths(policy):
            totals["total"] += proposal * weight
            if hit:
                totals["success"] += proposal * weight
                totals[trace[-1][1]] += proposal * weight
            if tuple(row[1] for row in trace) == ("prepare-accepted", "02+1"):
                example[policy] = {"proposal_probability": proposal, "output_weight": weight}
        expected[policy] = dict(totals)
    assert expected["native"] == expected["defensive"] == expected["stratified"]
    assert expected["native"]["total"] == 1
    assert expected["native"]["02+1"] > 0
    assert expected["discard_complement"]["success"] < expected["native"]["success"]
    assert example["defensive"] == {"proposal_probability": F(1, 40), "output_weight": F(2)}
    assert example["stratified"] == {"proposal_probability": F(1, 18), "output_weight": F(9, 10)}
    return {"mass": expected, "unjudged_success_spelling": example}


def clone_fixture():
    """Integrate both weighted parent selection and clone-specific Bernoulli events exactly."""
    arrivals = (F(1, 8), F(3, 8))
    terminal_at_mark = F(1, 4)
    ready = sum(arrivals)
    parent_select = tuple(mass / ready for mass in arrivals)
    clone_count = 3
    clone_weight = ready / clone_count
    # Returns list mutually exclusive terminal grades at the fourth milestone.
    # A third-stage hit can also become terminal before the fourth phase.
    use_rates = (F(2, 3), F(1, 4))
    grades = ((F(1, 6), F(1, 12), F(1, 12)), (F(1, 16), F(1, 32), F(1, 32)))
    expected = tuple(sum(mass * per_parent for mass, per_parent in zip(arrivals, rates, strict=True))
                     for rates in (use_rates, *zip(*grades, strict=True)))
    averaged = defaultdict(F)
    for selection in product(range(2), repeat=clone_count):
        mass = F(1)
        for parent in selection:
            mass *= parent_select[parent]
        for category, rates in enumerate((use_rates, *zip(*grades, strict=True))):
            averaged[category] += mass * sum(rates[parent] * clone_weight for parent in selection)
    assert tuple(averaged[j] for j in range(4)) == expected
    one, new, repetition, unresolved = expected
    two = new + repetition + unresolved
    assert (one, two) == (F(17, 96), F(17, 192))
    assert 0 < two < one < ready < ready + terminal_at_mark <= 1
    return {"earlier_hit_mass": ready + terminal_at_mark, "earlier_ready_mass": ready,
            "run_one": one, "run_two": two, "verified_new": new, "verified_repetition": repetition,
            "unclassified": unresolved, "new_fraction_identification": [new / two, (new + unresolved) / two],
            "incorrect_unit_mass_after_cloning": [one / ready, two / ready]}


def zero_fixture():
    """Bound on average rate for independent finite families, including heterogeneous rates."""
    alpha = 0.05
    pair_rates = [F(1, 16), F(3, 16), F(1, 8), F(1, 4)]
    bound = 2
    actual_zero = F(1)
    for rate in pair_rates:
        actual_zero *= 1 - rate / bound
    equal_means_bound = (1 - sum(pair_rates) / (bound * len(pair_rates))) ** len(pair_rates)
    assert actual_zero <= equal_means_bound
    return {"heterogeneous_zero_probability": actual_zero, "equal_means_upper": equal_means_bound,
            "95_percent_zeros_upper_stratified_for_8_12_24":
                [-expm1(log(alpha) / n) for n in (8, 12, 24)]}


def stringify(obj):
    if isinstance(obj, Fraction):
        return str(obj)
    raise TypeError(type(obj))


if __name__ == "__main__":
    print(json.dumps({"path": path_fixture(), "cloning": clone_fixture(), "interval": zero_fixture()},
                     indent=2, default=stringify, sort_keys=True))
