"""Two actual forks and a fixed comparison on their common outputs."""

import argparse
import importlib.util
import json
from collections import Counter, defaultdict
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "WHICH-CHOICE-20261212-001/combination/replay.py"
SPEC = importlib.util.spec_from_file_location("physical_replacement_replay", SOURCE)
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)
SHORT = ((1, 2), (3, 9), (4, 10), (5, 11))
LONG = SHORT + ((15, 21), (16, 22), (17, 23))
FULL = ("XX", "XY", "YX", "YY")
PARTIAL = tuple(''.join(word) for word in product("-XY", repeat=2))


def run_writes(state, births):
    receipts = []
    for birth in births:
        state, receipt = R.write(state, birth)
        receipts.append(receipt)
    return state, receipts


def fork(number, triple, h, j, slot):
    first = 2000 + 24*number
    return {"X": R.step(f"X{number}", (triple[0], h[slot]), first),
            "Y": R.step(f"Y{number}", (triple[1], j[slot]), first + 6)}


def common_writes(h, j, first, spare=None):
    if spare is None:
        pair_f, pair_t = (h[1], j[1]), (h[2], j[2])
    else:
        pair_f, pair_t = (h[2], j[2]), (spare[0], j[3])
    pairs = (pair_f, pair_t, h[4:], j[4:])
    return [R.step(role, p, first + 6*i) for i, (role, p) in enumerate(zip("FTWV", pairs))]


def fixture(kind):
    tape = SHORT if kind == "shared" else LONG
    state, opening = R.opening(tape)
    g, z = (6, 7, 8), (12, 13, 14)
    sixes = [R.fresh(start) for start in ((15, 21, 27) if kind == "shared" else (27, 33, 39, 45))]
    h, j, *spares = sixes
    first = fork(1, g, h, j, 0)
    if kind == "independent":
        p, q = spares
        second = fork(2, z, p, q, 0)
        writes = common_writes(h, j, 3000) + common_writes(p, q, 3024)
    else:
        second = fork(2, z, h, j, 1)
        writes = common_writes(h, j, 3000, spares[0])
    choices = [*first.values(), *second.values()]
    assert len({n for birth in choices for n in birth.pair}) == 8
    private = {n for birth in choices for n in birth.pair + birth.output}
    assert all(private.isdisjoint(birth.pair) for birth in writes)
    return state, opening, (first, second), writes


def decisions_at_once(state, forks):
    d, h = R.missing_diagram(state)
    results = {}
    for wants in product((False, True), repeat=4):
        requests = [birth for include, birth in zip(wants, [*forks[0].values(), *forks[1].values()]) if include]
        expected = sum(wants[:2]) <= 1 and sum(wants[2:]) <= 1
        assert R.POLICY.joint(d, h, [birth.pair for birth in requests]) == expected
        results[''.join('1' if i else '0' for i in wants)] = expected
    return results


def early_branch(state, forks, word, pilot=False):
    paid = tuple(g[b] for g, b in zip(forks, word) if b != "-")
    current, receipts = run_writes(state, paid)
    if len(paid) == 2:
        reordered, _ = run_writes(state, paid[::-1])
        assert R.exact_equality(current, reordered)
    rivals = {}
    if not pilot:
        for number, (group, selected) in enumerate(zip(forks, word), 1):
            for label, rival in group.items():
                if label == selected:
                    continue
                child, receipt = R.attempt(current, rival)
                assert (child is not None) == (selected == "-")
                rivals[f"{label}{number}"] = receipt
    return current, {"decisions": receipts, "original_alternatives_still_available_to_try": rivals,
                     "both_orders_same_relation": len(paid) == 2}, paid


def read_all(state, births):
    """Named offers from the complete physical complement, with raw trials for each slot type."""
    groups = [birth.output for birth in births]
    counts = Counter(n for row in state.roster for n in row)
    assert all(all(counts[n] == 1 for n in g) and set(g) <= state.live for g in groups)
    names = sorted(n for g in groups for n in g)
    d, h = R.missing_diagram(state)
    actual = R.FIRST.READER.meeting_pairs(d, h, tuple(sorted(state.live)))
    keys = list(combinations_with_replacement(range(len(groups)), 2))
    forward = []
    for i, j in keys:
        if i == j:
            marked = list(combinations(groups[i], 2))
        else:
            marked = [tuple(sorted(p)) for p in product(groups[i], groups[j])]
        verdict, = {p in actual for p in marked}
        child, _ = R.attempt(state, R.step("check fresh pair", marked[0], 9000))
        assert (child is not None) == verdict
        forward.append(verdict)
    sampled = actual & set(combinations(names, 2))
    return {"group_pair_verdicts": forward, "named_pairs_offered": len(sampled),
            "named_pairs_tested": len(names)*(len(names)-1)//2, "physical_slot_representatives": len(keys),
            "full_missing_words": d.count(h, state.live)}, sampled


def pair_report(state, pairs):
    assert len(set(pairs[0] + pairs[1])) == 4
    named = [R.step("reported proposal", pair, 9100 + 6*i) for i, pair in enumerate(pairs)]
    d, h = R.missing_diagram(state)
    joint = R.POLICY.joint(d, h, pairs)
    children = [R.attempt(state, birth) for birth in named]
    individual = [s is not None for s, _ in children]
    assert individual == [R.POLICY.joint(d, h, [pair]) for pair in pairs]
    resolutions, ordered = [], []
    for i, j in ((0, 1), (1, 0)):
        child, first = children[i]
        record = [first["whole_K1_K2_K3"]]
        after = None
        if child is not None:
            after, second = R.attempt(child, named[j])
            record.append(second["whole_K1_K2_K3"])
        assert (after is not None) == joint
        resolutions.append(after)
        ordered.append(record)
    if joint:
        assert R.exact_equality(*resolutions)
    return {"named_proposals": pairs, "individual": individual, "joint": joint, "both_orders": ordered}


def targets(writes):
    f, t, w, v = [b.output for b in writes]
    return (w[0], f[0]), (v[0], t[0])


def all_cuts(kind, pilot=False):
    seed, opening, forks, writes = fixture(kind)
    allowed_subsets = decisions_at_once(seed, forks)
    cases = ("XX",) if pilot else PARTIAL
    held, _ = run_writes(seed, writes)
    records, states, observed = {}, {}, {}
    for word in cases:
        current, paid_writes, paid = early_branch(seed, forks, word, pilot)
        after, common = run_writes(current, writes)
        record, named_offers = read_all(after, writes)
        if not pilot:
            reordered, _ = run_writes(held, paid)
            assert R.exact_equality(after, reordered)
            assert all(set(r.pair) <= after.live for label, g in zip(word, forks) for b, r in g.items() if b != label)
        records[word] = {**paid_writes, **record}
        states[word], observed[word] = after, named_offers
    details = {"opening": opening, "forks": [{k: {"inputs": b.pair, "outputs": b.output} for k, b in g.items()} for g in forks],
               "all_subsets_of_the_four_initial_proposals": allowed_subsets, "common_writes": common,
               "group_pair_order": list(combinations_with_replacement(range(len(writes)), 2)), "cuts": records}
    return details, states, observed, writes


def pivotal(signatures):
    return [[signatures[i] != signatures[i ^ 2], signatures[i] != signatures[i ^ 1]] for i in range(4)]


def signatures_by_name(named, writes):
    names = sorted(n for birth in writes for n in birth.output)
    seen = defaultdict(list)
    for p in combinations(names, 2):
        s = ''.join(str(int(p in named[w])) for w in FULL)
        seen[s].append(p)
    result = {}
    both_essential = []
    for sig, pairs in sorted(seen.items()):
        flips = pivotal(sig)
        dependence = [any(p[i] for p in flips) for i in (0, 1)]
        if all(dependence):
            both_essential.append(sig)
        result[sig] = {"named_pairs": len(pairs), "both_choices_pivotal_in": [x for x, flags in zip(FULL, flips) if all(flags)],
                       "choice_is_essential_somewhere": dependence, "first_example": pairs[0]}
    return result, seen, both_essential


def check_independent(details, states, named, writes):
    observed, by_signature, two_inputs = signatures_by_name(named, writes)
    expected = {"0000": 72, "1111": 336, "0011": 144, "1100": 144, "0101": 144, "1010": 144,
                "0001": 36, "0010": 36, "0100": 36, "1000": 36}
    assert {s: r["named_pairs"] for s, r in observed.items()} == expected

    def complement(s):
        return ''.join("1" if x == '0' else "0" for x in s)

    both = sum(1 for sig in two_inputs for p in by_signature[sig] for q in by_signature.get(complement(sig), [])
               if not set(p).intersection(q))//2
    assert both == 0
    one = sum(1 for sig in ("0011", "0101") for p in by_signature[sig] for q in by_signature[complement(sig)]
              if not set(p).intersection(q))
    assert one == 39744
    checks = (targets(writes[:4]), targets(writes[4:]),
              ((writes[2].output[0], writes[6].output[0]), (writes[3].output[0], writes[7].output[0])))
    controls = []
    for pairs in checks:
        outcomes = {word: pair_report(state, pairs) for word, state in states.items()}
        assert all(r["joint"] for r in outcomes.values() if r["individual"] == [True, True])
        controls.append(outcomes)
    details.update(four_history_pair_signatures=observed, disjoint_opposed_pair_sets_requiring_one_choice=one,
                   disjoint_opposed_pair_sets_requiring_both_choices=both, registered_pair_trials=controls)


def sizes_of_parts(state):
    d, h = R.missing_diagram(state)
    pairs = R.FIRST.READER.meeting_pairs(d, h, tuple(sorted(state.live)))
    return sorted(map(len, R.FIRST.READER.components(state.live, pairs)), reverse=True)


def shared_responses(details, states, named, writes):
    report = targets(writes)
    decisions = {}
    masses, parts = {}, {}
    held = {}
    for word, state in states.items():
        result = pair_report(state, report)
        expected = [word != "XX", "Y" not in word]
        assert result["individual"] == expected and result["joint"] == all(expected)
        details["cuts"][word]["reports"] = result
        if word in FULL:
            masses[word] = details["cuts"][word]["full_missing_words"]
            held[word] = [tuple(sorted(p)) in named[word] for p in report]
            parts[word] = sizes_of_parts(state)
            doubled, receipt = R.write(state, R.step("double W2,W3", writes[2].output[1:3], 9200))
            answer = pair_report(doubled, report)
            assert answer["individual"] == expected and not answer["joint"]
            decisions[word] = {"birth": receipt, "component_sizes": sizes_of_parts(doubled), "opposed_proposals": answer}
    assert all(decisions[word]["component_sizes"] != decisions["XX"]["component_sizes"] for word in FULL[1:])
    details.update(four_full_histories=held, before_double={"full_missing_words": masses, "parts": parts},
                   symmetry_control=decisions, pivotal_inputs={w: p for w, p in zip(FULL, pivotal("0111"))})


def first_stage(state, forks, writes):
    held, _ = run_writes(state, writes)
    out = {}
    for word in PARTIAL:
        early, _, paid = early_branch(state, forks, word)
        early, _ = run_writes(early, writes)
        late, _ = run_writes(held, paid)
        assert R.exact_equality(early, late)
        out[word] = early
    return out


def extra_paid_and_third():
    initial, opening, forks, writes = fixture("larger shared")
    stages = first_stage(initial, forks, writes)
    f, t, _, _ = [b.output for b in writes]
    prior_probes = targets(writes)
    paid = [R.step(f"pay first {label}", p, 6000+6*i) for i, (label, p) in enumerate(zip("WV", prior_probes))]
    third = fork(3, (18, 19, 20), t, f, 1)
    next_writes = common_writes(t, f, 3100, R.fresh(45))
    after_reports = targets(next_writes)
    private = {n for b in (*paid, *third.values()) for n in b.pair+b.output}
    assert all(private.isdisjoint(b.pair) for b in next_writes)
    rows = {}
    for history in FULL:
        stage = stages[history]
        expected = (history != "XX", history == "XX")
        report = pair_report(stage, prior_probes)
        assert tuple(report["individual"]) == expected
        chosen = 0 if expected[0] else 1
        path, paid_receipt = R.write(stage, paid[chosen])
        alternatives = pair_report(path, tuple(b.pair for b in third.values()))
        assert alternatives["individual"] == [True, True] and not alternatives["joint"]
        continuations = {}
        for letter, step in third.items():
            actual, third_receipt = R.write(path, step)
            completed, receipts = run_writes(actual, next_writes)
            actual_reports = pair_report(completed, after_reports)
            v = chosen == 1 and letter == "X"
            assert actual_reports["individual"] == [not v, v] and not actual_reports["joint"]
            withheld, _ = R.write(stage, step)
            withheld, _ = run_writes(withheld, next_writes)
            omitted_reports = pair_report(withheld, after_reports)
            assert omitted_reports["individual"] == [True, letter == "X"]
            assert omitted_reports["joint"] == (letter == "X")
            upstream = {}
            for masked in (history[0]+"-", "-"+history[1], "--"):
                still_paid, earlier = R.write(stages[masked], paid[chosen])
                later, _ = run_writes(still_paid, (step, *next_writes))
                reply = pair_report(later, after_reports)
                assert reply == actual_reports
                upstream[masked] = {"same_actual_intermediate_payment": earlier, "reply": reply}
            continuations[letter] = {"third_birth": third_receipt, "next_common_writes": receipts,
                                     "paid_first_readout": actual_reports, "with_first_readout_withheld": omitted_reports,
                                     "with_upstream_choices_omitted_and_first_readout_fixed": upstream}
        rows[history] = {"first_winning_proposal": paid_receipt, "third_choice_availability": alternatives,
                         "fixed_common_continuations": continuations}
    return {"opening": opening, "reports": rows}


def run(pilot):
    original, olds, first, plan = all_cuts("independent", pilot)
    if pilot:
        return {"first_history": original["cuts"]["XX"], "tested_only": "one original history"}
    check_independent(original, olds, first, plan)
    shared, new, second, shared_plan = all_cuts("shared")
    shared_responses(shared, new, second, shared_plan)
    return {"separate_forks": original, "shared_forks": shared, "actual_paid_result_and_third_choice": extra_paid_and_third()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    print(json.dumps(run(parser.parse_args().pilot), indent=2))
