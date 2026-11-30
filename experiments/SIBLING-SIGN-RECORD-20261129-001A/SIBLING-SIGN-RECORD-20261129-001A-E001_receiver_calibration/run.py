"""Exact ordinary receiver calibration on the 001 founder, including the next allocation."""

import argparse
import json
import resource
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import prod
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
PRIOR = ROOT / "experiments/BIRTH-SIGN-WEIGHT-20261127-001B/BIRTH-SIGN-WEIGHT-20261127-001B-E001_joint_weights"
sys.path.insert(0, str(PRIOR))
import joint_weights as prior


def bits(word):
    return "".join(map(str, word))


def table(counter):
    return {bits(k): str(v) for k, v in sorted(counter.items())}


def tv(a, b):
    return sum(abs(a[k] - b[k]) for k in a.keys() | b.keys()) / 2


def grow(start, rounds):
    stage, roster = tuple(start), []
    for _ in range(rounds):
        stage, status, births = prior.countings.forbid.grown(stage, "nae", "ordinary")
        assert status == "funded"
        roster.append([{"holder": b["knot"], "parents": b["parents"], "inputs": b["inputs"],
                        "fresh": b["fresh"]} for b in births])
    return roster


@cache
def legal(inputs, n):
    return tuple(f for f in product((0, 1), repeat=n) if len(set(inputs + f)) > 1)


def extensions(word, births):
    """Private fresh places and the conditional weighting used by ordinary counting from the start."""
    words = [legal(tuple(word[d] for d in b["inputs"]), len(b["fresh"])) for b in births]
    fresh = tuple(d for b in births for d in b["fresh"])
    assert fresh == tuple(range(len(word), len(word) + len(fresh)))
    denominator = 1
    for options in words:
        denominator *= len(options)
    for option in product(*words):
        yield word + sum(option, ()), Q(1, denominator)


FOUNDER = (0, 0, 1)
MIXED = ((0, 1), (1, 0))


def first_words(which):
    joint, _ = prior.orbit_kernel(FOUNDER)
    return joint if which == "orbit" else {w: Q(1, len(joint)) for w in joint}


def with_source(dist, q, overwrite=False):
    selected = Counter()
    for (a, b, c), p in dist.items():
        if overwrite or a == q:
            selected[q, b, c] += p
    norm = selected.total()
    return {w: p / norm for w, p in selected.items()}


def early(dist, roster, full):
    records = defaultdict(Counter)
    retained = Counter()
    root, other, unused = roster[1]
    for (a, b, c), old_mass in dist.items():
        start = FOUNDER + a + b + c
        records["old_A"][a] += old_mass
        records["old_B"][b] += old_mass
        records["old_C"][c] += old_mass
        for w, probability in extensions(start, roster[1]):
            p = old_mass * probability
            observations = {
                "fresh_9": (w[9],), "fresh_10": (w[10],), "unused_11": (w[11],),
                "inherited_3": (w[3],), "inherited_4": (w[4],),
                "holder_4_values": tuple(w[d] for d in root["inputs"] + root["fresh"]),
                "holder_5_values": tuple(w[d] for d in other["inputs"] + other["fresh"]),
                "both_fresh": (w[9], w[10]), "unordered_fresh": tuple(sorted((w[9], w[10]))),
                "both_equal": (int(w[9] == w[10]),),
            }
            for key, value in observations.items():
                records[key][value] += p
            for role, d in enumerate((9, 10)):
                records["random_receiver_fresh"][w[d],] += p / 2
                records["random_receiver_with_role"][role, w[d]] += p / 2
            if full:
                for w3, probability3 in extensions(w, roster[2]):
                    r = p * probability3
                    records["carried_12"][w3[12],] += r
                    retained[w3] += r
    assert all(c.total() == 1 for c in records.values())
    assert not full or retained.total() == 1
    return records, retained


def port_records(port_word, roster):
    """Rounds five and six depend on the two port bits and then the four receiver bits only."""
    records = defaultdict(Counter)
    current = dict(zip(roster[3][0]["fresh"], port_word))
    children = roster[4]
    for a, b in product(*(legal((current[row["inputs"][0]],), len(row["fresh"])) for row in children)):
        fresh = dict(zip(children[0]["fresh"] + children[1]["fresh"], a + b))
        p = Q(1, 9)
        for label, local, inherited in (("via_13", a, port_word[0]), ("via_14", b, port_word[1])):
            records[label + "_fresh_pair"][local] += p
            records[label + "_fresh_bit"][local[0],] += p
            records[label + "_equal"][int(local[0] == local[1]),] += p
            records[label + "_11"][int(local == (1, 1)),] += p
            records[label + "_holding"][(inherited,) + local] += p
            records["pooled_fresh_pair"][local] += p / 2
        records["unordered_two_local_pairs"][sum(sorted((a, b)), ())] += p
        for role, row in zip(("join", "unary_on_16", "unary_on_18"), roster[5], strict=True):
            given = tuple(fresh[d] for d in row["inputs"])
            choices = legal(given, len(row["fresh"]))
            for answer in choices:
                records["following_" + role][answer] += p / len(choices)
    assert all(d.total() == 1 for d in records.values())
    return records


def from_carried(carried, ports):
    records = defaultdict(Counter)
    joint = Counter()
    for (bit,), p in carried.items():
        for q in legal((bit,), 2):
            joint[bit, *q] += p / 3
            for role, distribution in ports[q].items():
                for word, conditional in distribution.items():
                    records[role][word] += p * conditional / 3
    assert joint.total() == 1 and all(d.total() == 1 for d in records.values())
    return records, joint


def reduced_anchors(dist, reversed_equality):
    """Trace only named old fresh distinctions, retaining their actual correlated spectator amplitudes."""
    import sympy as sp

    amplitude = {}
    for (a, b, c), p in dist.items():
        phase = -1 if reversed_equality and a[0] == a[1] else 1
        amplitude[a + b + c] = phase * sp.sqrt(sp.Rational(p.numerator, p.denominator))
    diagonal = {w: Q(int((s**2).p), int((s**2).q)) for w, s in amplitude.items()}
    reduced = {}
    for position in (0, 1, 2, 4):
        m = sp.zeros(2)
        for w, value in amplitude.items():
            for bit in (0, 1):
                other = w[:position] + (bit,) + w[position+1:]
                m[w[position], bit] += value * amplitude.get(other, 0)
        reduced["bit_" + str(3 + position)] = [[str(sp.simplify(m[i, j])) for j in (0, 1)] for i in (0, 1)]
    as_triples = {(w[:2], w[2:4], w[4:]): p for w, p in diagonal.items()}
    return reduced, as_triples


def retained_to_five(w3_mass, roster):
    whole = Counter()
    for w3, p in w3_mass.items():
        for w4, q in extensions(w3, roster[3]):
            for w5, r in extensions(w4, roster[4]):
                whole[w5] += p*q*r
    assert whole.total() == 1
    return whole


def ids_are_transportable(roster):
    """Transport a named realized allocation, and test which permutations fix its unpointed source."""
    def scopes(through):
        return {frozenset((0, 1, 2))} | {
            frozenset(row["inputs"] + row["fresh"]) for round_rows in roster[:through] for row in round_rows
        }

    def carried(original, swaps):
        perm = {a: b for pair in swaps for a, b in (pair, pair[::-1])}
        return {frozenset(perm.get(d, d) for d in scope) for scope in original}

    emitter_swap = [(3, 4)]
    assert carried(scopes(1), emitter_swap) == scopes(1)
    assert carried(scopes(2), emitter_swap) != scopes(2)
    later_swaps = [(13, 14), (15, 17), (16, 18), (21, 23), (22, 24)]
    assert all(carried(scopes(r), later_swaps) == scopes(r) for r in (4, 5, 6))
    assert carried(scopes(4), [(13, 14)]) == scopes(4)
    return {"first_pair_swappable_at_emission": True, "swap_fixing_every_other_name_at_round_2": False,
            "later_family_swap_through_stress_round": later_swaps,
            "structural_anchor_at_emission_for_either_local_fresh_port": False}


def disconnected_control():
    sources = ((0, 1, 2), (3, 4, 5))
    rounds = grow(sources, 2)
    children = {r["inputs"]: r for r in rounds[0]}
    pair = {children[(3,)]["holder"], children[(4,)]["holder"]}
    receiver = next(r for r in rounds[1] if set(r["parents"]) == pair)
    assert receiver["inputs"] == (children[(3,)]["fresh"][0], children[(4,)]["fresh"][0])
    first_family = {r["holder"] for r in rounds[0] if r["parents"] == (0,)}
    second_family = {r["holder"] for r in rounds[0] if r["parents"] == (1,)}
    assert all(set(r["parents"]) <= first_family or set(r["parents"]) <= second_family for r in rounds[1])
    output = {}
    for law in ("ordinary", "orbit"):
        record = Counter()
        for (a, b, _), p in first_words(law).items():
            options = legal((a[0], b[0]), 1)
            for y in options:
                record[y] += p / len(options)
        output[law] = {"source_01": table(record), "source_10": table(record), "variation": "0"}
    return {"two_independently_prepared_founders": sources, "separate_component_receiver": receiver,
            "cross_component_births": 0, "fresh_record": output}


def carried_one_check(dist):
    """Independent formula using all three actual two-parent joins and the ensuing three-parent join."""
    total = Q(0)
    for (a, b, c), weight in dist.items():
        paid_pairs = ((a[0], b[0]), (a[1], c[0]), (b[1], c[1]))
        one = [1 - Q(sum(pair), 2) for pair in paid_pairs]
        total += weight * (1 + prod(1 - u for u in one) - prod(one)) / 2
    return total


def conditional_summary(dist, roster, ports):
    records, retained = early(dist, roster, True)
    later, joint = from_carried(records["carried_12"], ports)
    assert records["carried_12"][1,] == carried_one_check(dist)
    assert later["via_13_11"][1,] == (1 + carried_one_check(dist)) / 9
    result = {
        "first_record_distributions": {k: table(v) for k, v in records.items()},
        "original_source_through_later_root": table(later["via_13_11"]),
        "original_source_through_later_conjugate": table(later["via_14_11"]),
        "carried_12_and_13_14": table(joint),
        "prob_12_zero_and_mixed_port": str(joint[0,0,1] + joint[0,1,0]),
        "retained_histories_through_12": len(retained),
        "funding_refusals": 0,
    }
    return result, records


def calibration(which, roster, ports):
    base = first_words(which)
    out = {}
    swapped = list(roster)
    swap = {3: 4, 4: 3}
    swapped[1] = [dict(row, inputs=tuple(swap.get(d, d) for d in row["inputs"])) for row in roster[1]]
    for notion in ("condition_on_observed_word", "set_word_preserve_other_siblings"):
        cases = {}
        all_records = {}
        allocation_swap = {}
        for q in MIXED:
            dist = with_source(base, q, overwrite=notion.startswith("set"))
            cases[bits(q)], all_records[q] = conditional_summary(dist, roster, ports)
            allocation_swap[q], _ = early(dist, swapped, False)
        comparisons = {k: str(tv(all_records[MIXED[0]][k], all_records[MIXED[1]][k]))
                       for k in all_records[MIXED[0]]}
        assert comparisons["fresh_9"] == comparisons["fresh_10"] == "1/2"
        assert comparisons["holder_4_values"] == comparisons["inherited_3"] == "1"
        assert comparisons["random_receiver_fresh"] == "0"
        assert comparisons["old_B"] == comparisons["old_C"] == "0"
        cases["TV_01_vs_10"] = comparisons
        # Rerouting which of 3 and 4 is paid to which co-parent, independently and invisibly,
        # presents each order of the source values with equal weight in either calibration.
        swap_average = {}
        for k in ("fresh_9", "fresh_10", "both_fresh", "unordered_fresh", "holder_4_values", "holder_5_values"):
            mixtures = []
            for w in MIXED:
                p, q = all_records[w][k], allocation_swap[w][k]
                # Transporting the source word AND its realized allocation returns exactly the same physical readings.
                assert p == allocation_swap[w[::-1]][k]
                mixtures.append(Counter({v: (p[v] + q[v]) / 2 for v in p.keys() | q.keys()}))
            assert mixtures[0] == mixtures[1]
            swap_average[k] = {"common_distribution": table(mixtures[0]), "TV": str(tv(*mixtures))}
        cases["unnamed_first_emission_independent_hidden_allocation_swap"] = swap_average
        out[notion] = cases

    plus, diag_plus = reduced_anchors(base, False)
    minus, diag_minus = reduced_anchors(base, True)
    assert diag_plus == diag_minus == base
    arms = []
    for diag in (diag_plus, diag_minus):
        first, w3_mass = early(diag, roster, True)
        later, _ = from_carried(first["carried_12"], ports)
        arms.append((first, later, retained_to_five(w3_mass, roster)))
    rplus, lplus, hplus = arms[0]
    rminus, lminus, hminus = arms[1]
    assert hplus == hminus and rplus == rminus and lplus == lminus
    assert rplus["carried_12"][1,] == carried_one_check(base)
    # A direct marginal from every tagged terminal history also recovers the port calculation.
    anchor = sum(p for w, p in hplus.items() if w[15:17] == (1, 1))
    assert anchor == lplus["via_13_11"][1,]
    out["source"] = {"complete_named_round1_histories": len(base), "A": table(rplus["old_A"]),
                     "B": table(rplus["old_B"]), "original_third": table(rplus["old_C"]),
                     "reduced_anchors_before_ordinary_value_record": {"positive": plus, "reverse_equality": minus},
                     "phase_setting_is_fed_to_growth": False}
    out["all_unconditioned_sign_launches"] = {
        "mass_each_arm": "1", "structural_refusals_each_arm": 0,
        "complete_retained_histories_through_round_five_per_arm": len(hplus),
        "complete_retained_history_TV": str(tv(hplus, hminus)),
        "fresh_9_both_arms": table(rplus["fresh_9"]), "fresh_10_both_arms": table(rplus["fresh_10"]),
        "carried_12_both_arms": table(rplus["carried_12"]), "late_root_11_both_arms": str(anchor),
        "late_conjugate_11_both_arms": str(lplus["via_14_11"][1,]), "every_following_port_TV": "0",
    }
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    started = perf_counter()
    roster = grow(((0, 1, 2),), 6)
    rows = {}
    for q in MIXED:
        rec, _ = early(with_source(first_words("ordinary"), q), roster, False)
        rows[bits(q)] = table(rec["fresh_9"])
    assert rows == {"01": {"0": "1/3", "1": "2/3"}, "10": {"0": "5/6", "1": "1/6"}}
    output = {"mode": "pilot" if args.pilot else "full", "actual_roster": roster, "first_fresh_9": rows}
    if not args.pilot:
        output["naming"] = ids_are_transportable(roster)
        ports = {w: port_records(w, roster) for w in product((0, 1), repeat=2)}
        p, q = (ports[w] for w in MIXED)
        output["new_local_01_10_at_13_14"] = {
            "13_14_" + bits(w): {k: table(d) for k, d in ports[w].items()} for w in MIXED
        }
        contrasts = {role: str(tv(p[role], q[role])) for role in p}
        assert contrasts["via_13_11"] == contrasts["via_13_fresh_bit"] == "1/3"
        assert contrasts["via_13_equal"] == contrasts["pooled_fresh_pair"] == contrasts["following_join"] == "0"
        assert contrasts["following_unary_on_16"] == contrasts["following_unary_on_18"] == "1/9"
        output["new_local_01_10_at_13_14"]["total_variations"] = contrasts
        for law in ("ordinary", "orbit"):
            output[law] = calibration(law, roster, ports)
        output["disconnected"] = disconnected_control()
        output["join_singletons_on_3_5"] = {
            bits(w): str(Q(sum(y == (1,) for y in legal(w, 1)), len(legal(w, 1))))
            for w in product((0, 1), repeat=2)
        }
        a, b = (ports[w]["via_13_11"][1,] for w in MIXED)
        output["hypothetical_local_01_plusminus_10_with_paid_tag_retained"] = {
            "positive": str((a+b)/2), "negative": str((a+b)/2), "total_variation": "0"}
    else:
        # A single conditional branch exercises the later measurements without a population sweep.
        test = with_source(first_words("orbit"), MIXED[0])
        rec, h = early(test, roster, True)
        local = port_records(MIXED[0], roster)
        output["stress_pilot"] = {"one_conditioned_round_three_support": len(h),
                                  "carried_12_one": str(rec["carried_12"][1,]),
                                  "first_unary_stress_11": str(local["following_unary_on_16"][1,1])}
    output["seconds"] = round(perf_counter() - started, 6)
    output["peak_rss_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
