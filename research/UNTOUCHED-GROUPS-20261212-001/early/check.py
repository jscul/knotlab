"""Replay matched physical knots and count losses between two older sixes."""

import argparse
import importlib.util
import json
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path


HERE = Path(__file__).resolve().parent
PATH = HERE.parents[1] / "RANDOM-DIFFERENCES-20261212-001/early/check.py"
SPEC = importlib.util.spec_from_file_location("earlier_exact_census", PATH)
EARLIER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(EARLIER)
MATCHED = EARLIER.PHYSICAL.Matched
WRITER = EARLIER.WRITER
PRIMITIVE = json.loads((HERE.parent / "primitive.json").read_text())
ALLOWED = {tuple(map(int, word)) for word in PRIMITIVE["allowed"]}
WORDS = set(product((0, 1), repeat=8))
FORBIDDEN = sorted(WORDS - ALLOWED)
assert tuple(FORBIDDEN) == WRITER.FORBIDDEN
assert all(PRIMITIVE[key] for key in ("binding", "loss_on_erasure", "coexistence"))
OPEN = (36, 36)
LOST = (0, 36)
PREFIX = ((39, 40), (41, 42), (45, 46))
TRIGGER = (43, 47)


def inspect_birth(before, after):
    retained = {i: row[2:] for i, row in enumerate(before.rows) if i and set(row[2:]) <= after.inner_live}
    for i, j in combinations(retained, 2):
        a, b = retained[i], retained[j]
        assert len(a) == len(b) == 6
        assert set(a + b) <= before.inner_live and not set(a + b) & set(after.rows[-1][:2])
        assert set(a + b) <= after.tapes[0].live & after.tapes[1].live
        old, new = (tuple(EARLIER.offered_counts(s, a, b)) for s in (before, after))
        assert set(old + new) <= {0, 36}
        assert all(y <= x for x, y in zip(old, new))
        yield {"old_births": (i, j), "old_sixes": (a, b), "birth": len(after.rows) - 1,
               "written_pair": after.rows[-1][:2], "before_XY_XX": old, "after_XY_XX": new}


def is_loss(comparison):
    return comparison["before_XY_XX"] == OPEN and comparison["after_XY_XX"] == LOST


def literal_trials(before, after, comparison):
    a, b = comparison["old_sixes"]
    totals = []
    for state, offered in ((before, comparison["before_XY_XX"]), (after, comparison["after_XY_XX"])):
        counts = [[0, 0, 0], [0, 0, 0]]
        for pair in product(a, b):
            for i, result in enumerate(state.trial(pair)):
                assert result == [bool(offered[i]), True, True]
                for j, good in enumerate(result):
                    counts[i][j] += good
        totals.append(counts)
    return {"cut_then_history": ["before_XY_XX", "after_XY_XX"], "positive_K1_K2_K3_counts_of_36": totals}


def tally(rows, key, multiplicity, weights, count=1):
    row = rows.setdefault(key, {"representative_occurrences": 0, "named_occurrences": 0,
                                "mass_or_expected_count": [Fraction(0), Fraction(0)]})
    row["representative_occurrences"] += count
    row["named_occurrences"] += multiplicity * count
    for i, weight in enumerate(weights):
        row["mass_or_expected_count"][i] += count * weight


def census(start, limit):
    layers = [{} for _ in range(limit + 1)]
    profiles = [Counter() for _ in layers]
    positive = []

    def visit(before, state, trace, multiplicity, weights, earlier_losses):
        depth = len(trace)
        row = layers[depth]
        checks = tuple(inspect_birth(before, state)) if before else ()
        for check in checks:
            profile = (check["before_XY_XX"], check["after_XY_XX"])
            profiles[depth][str(profile)] += 1
            check["literal_trials"] = literal_trials(before, state, check)
        losses = [c for c in checks if is_loss(c)]
        loss_births = (*earlier_losses, losses) if losses else earlier_losses
        tally(row, "prefixes", multiplicity, weights)
        tally(row, "candidate_group_pairs_at_this_birth", multiplicity, weights, len(checks))
        tally(row, "loss_birth_at_this_birth", multiplicity, weights, int(bool(losses)))
        tally(row, "affected_group_pairs_at_this_birth", multiplicity, weights, len(losses))
        tally(row, "prefixes_with_any_loss", multiplicity, weights, int(bool(loss_births)))
        tally(row, "loss_births_in_prefixes", multiplicity, weights, len(loss_births))
        tally(row, "affected_group_pairs_in_prefixes", multiplicity, weights, sum(map(len, loss_births)))
        disjoint = any(not set(a["old_births"]) & set(b["old_births"])
                       for first, second in combinations(loss_births, 2) for a in first for b in second)
        tally(row, "prefixes_with_losses_at_two_births", multiplicity, weights, int(len(loss_births) >= 2))
        tally(row, "prefixes_with_disjoint_losses_at_two_births", multiplicity, weights, int(disjoint))
        if losses:
            positive.append({"named_writes": [r[:2] for r in state.rows[1:]], "supplying_births": trace,
                             "represented_named_histories": multiplicity, "weight": weights, "losses": losses})
        if depth == limit:
            return
        choices, _ = EARLIER.weighted_choices(state)
        for i in range(2):
            assert sum(count * chance[i] for _, _, count, chance in choices) == 1
        for owners, pair, count, chance in choices:
            child = state.copy()
            child.write(pair, f"birth {depth + 1}")
            visit(state, child, (*trace, owners), count * multiplicity,
                  tuple(w * count * p for w, p in zip(weights, chance)), loss_births)

    visit(None, start, (), 1, (Fraction(1), Fraction(1)), ())
    assert all(row["prefixes"]["mass_or_expected_count"] == [1, 1] for row in layers)
    trial_count = 4 * 36 * sum(sum(p.values()) for p in profiles)
    return {"cuts": layers, "representative_comparison_profiles": profiles,
            "physical_trial_relations_checked": trial_count, "loss_births": positive}


def replay(start, pairs):
    states = [start]
    for pair in pairs:
        old = states[-1]
        assert old.trial(pair) == [[True, True, True]] * 2
        state = old.copy()
        state.write(pair, f"control birth {len(states)}")
        states.append(state)
    return states


def one_comparison(before, after, groups):
    answer, = (r for r in inspect_birth(before, after) if r["old_births"] == groups)
    answer["literal_trials"] = literal_trials(before, after, answer)
    return answer


def assignment_check(tape, pair, offered):
    """Check raw conjunctions and save witnesses with every other name fixed."""
    d = EARLIER.PHYSICAL.PHYS.Eight()
    new = tuple(range(tape.last + 1, tape.last + 7))
    new_row = (*pair, *new)
    shown = tape.live - set(pair)
    relation = EARLIER.PHYSICAL.PHYS.physical_read(d, (*tape.roster, new_row), shown | set(new))
    assert bool(relation != 1) == offered
    assert not d.both(d.negate(relation), d.parity(shown | set(new), (len(tape.roster) + 1) % 2))
    assert d.evaluate(relation, dict.fromkeys(shown | set(new), 0))
    if not offered:
        return {"raw_trial_is_full": True}

    a, b = pair
    d = tape.dd
    missing = d.negate(tape.allowed)
    for last_bit in (0, 1):
        before = d.fix(d.fix(missing, a, 0), b, last_bit)
        opposite = d.fix(d.fix(missing, a, 1), b, 1 - last_bit)
        common = d.both(before, opposite)
        if common:
            break
    assert common
    names = sorted(shown)
    exterior = dict(zip(names, map(int, d.example(common, names))))
    assumptions = [n if exterior[n] else -n for n in names]
    clauses = [[-n if b else n for n, b in zip(row, word)] for row in tape.roster for word in FORBIDDEN]
    with WRITER.Solver(name="cadical153", bootstrap_with=clauses) as solver:
        allowed = [solver.solve(assumptions=assumptions + [a if u else -a, b if v else -b])
                   for u, v in product((0, 1), repeat=2)]
        assert allowed == [int(u ^ v) != last_bit for u, v in product((0, 1), repeat=2)]
        fresh = (1, last_bit, 0, 0, 0, 0)
        solver.append_formula([[-n if b else n for n, b in zip(new_row, word)] for word in FORBIDDEN])
        assert not solver.solve(assumptions=assumptions + [n if b else -n for n, b in zip(new, fresh)])
    return {"raw_trial_is_full": False, "fixed_names": names, "fixed_word": "".join(map(str, exterior.values())),
            "old_allowed_00_01_10_11": allowed, "forbidden_new_word": fresh, "trial_fresh_names": new}


def specified(start):
    states = replay(start, (*PREFIX, TRIGGER))
    before, after = states[-2:]
    report = one_comparison(before, after, (2, 3))
    assert is_loss(report)
    pair = tuple(group[0] for group in report["old_sixes"])
    report["assignment_checks"] = [[assignment_check(tape, pair, bool(count)) for tape, count in zip(cut.tapes, counts)]
                                   for cut, counts in ((before, OPEN), (after, LOST))]
    return report, states


def other_controls(specified_states):
    before, after = specified_states[-2:]
    alternate = replay(before, ((43, 44),))[-1]
    no_loss = one_comparison(before, alternate, (2, 3))
    assert no_loss["before_XY_XX"] == no_loss["after_XY_XX"] == OPEN
    inherited = replay(after, ((63, 64),))[-1]
    still_lost = one_comparison(after, inherited, (2, 3))
    assert still_lost["before_XY_XX"] == still_lost["after_XY_XX"] == LOST
    earlier = replay(before, ((47, 51),))[-1]
    earlier_trials = [cut.trial((43, 57)) for cut in (before, earlier)]
    assert earlier_trials == [[[True, True, True]] * 2, [[False, True, True], [True, True, True]]]
    assert before.live(0) == earlier.live(0) == (43, 44)
    assert before.live(3) == earlier.live(3) == tuple(range(57, 63))
    assert not any(is_loss(result) for result in inspect_birth(before, earlier))
    return {"alternate_fourth_birth": no_loss, "inherited_at_following_birth": still_lost,
            "earlier_individual_loss": {"birth": (47, 51), "pair": (43, 57),
                                        "untouched_names": [earlier.live(0), earlier.live(3)],
                                        "trial_K1_K2_K3_by_cut_and_preparation": earlier_trials,
                                        "qualified_whole_six_pairs": 0}}


def named_draws(states):
    weight = [Fraction(1), Fraction(1)]
    draws = []
    for before, after in zip(states, states[1:]):
        pair = after.rows[-1][:2]
        xy, partners, _ = EARLIER.menu(before)
        assert pair in xy[0]
        first, second = [len(partners[x]) for x in pair]
        n, m = len(partners), len(xy[0])
        probabilities = ((Fraction(1, first) + Fraction(1, second)) / n, Fraction(1, m))
        for i, chance in enumerate(probabilities):
            weight[i] *= chance
        draws.append({"pair": pair, "N": n, "M": m, "degrees": [first, second], "named_pair_weight": probabilities})
    return {"ordered_draws": draws, "named_sequence_probability": weight}


def repeat(first_states):
    # Use the first separated six as the next source, leaving its partner alone.
    continuation = ((51, 52), (53, 54), (69, 70), (55, 71))
    states = [*first_states, *replay(first_states[-1], continuation)[1:]]
    comparisons = [c for before, after in zip(states, states[1:]) for c in inspect_birth(before, after) if is_loss(c)]
    assert [(c["birth"], c["old_births"]) for c in comparisons] == [(4, (2, 3)), (8, (6, 7))]
    parents = EARLIER.PHYSICAL.lineage(states[-1].rows)
    assert 2 in (parents[6] & parents[7]) and 3 not in (parents[6] | parents[7])
    for c in comparisons:
        k = c["birth"]
        c["literal_trials"] = literal_trials(states[k - 1], states[k], c)
    pair = tuple(group[0] for group in comparisons[-1]["old_sixes"])
    comparisons[-1]["assignment_checks_after"] = [assignment_check(tape, pair, bool(count))
                                                  for tape, count in zip(states[-1].tapes, LOST)]
    return {"trace": [r[:2] for r in states[-1].rows[1:]], "losses": comparisons, "reused_source_birth": 2,
            "weights": named_draws(states)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="test the specified example and enumerate through birth 3")
    args = parser.parse_args()
    start = MATCHED.start()
    report, states = specified(start)
    result = {"weight_order": EARLIER.RULES, "specified_whole_group_loss": report,
              "census": census(start, 3 if args.pilot else 4)}
    if not args.pilot:
        result |= other_controls(states)
        result["prescribed_repeat"] = repeat(states)
    print(json.dumps(result, default=str, indent=2))


if __name__ == "__main__":
    main()
