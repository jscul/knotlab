"""Independent sibling-source and receiver calculations; import only the archived growth engine."""

import argparse
import itertools
import json
import math
import resource
import sys
import time
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
ENGINE = ROOT / "experiments/NAE-GROWTH-20261119-001B/NAE-GROWTH-20261119-001B-E001_nae"
sys.path.insert(0, str(ENGINE))
import naelib


PAIRS = tuple(itertools.product(range(2), repeat=2))
OPTIONS = (((0, 1), (1, 0), (1, 1)), ((0, 0), (0, 1), (1, 0)))


def label(bits):
    return "".join(map(str, bits))


def grow_once(stage):
    model = naelib.S.from_junctions(stage)
    old = len(model.bits_of)
    width = model.nbits
    step = model.step(naelib.nae_rule(naelib.F.fewest), None)
    assert step and step["new"] > 0
    new = tuple(tuple(row) for row in model.bits_of[old:])
    rows = tuple((tuple(v for v in row if v < width), tuple(v for v in row if v >= width)) for row in new)
    assert all(v in model.bits_of[-len(new) + j] for j,(old_ids,_) in enumerate(rows) for v in old_ids)
    return stage + new, rows


def rosters():
    stages = [((0, 1, 2),)]
    rounds = []
    for _ in range(6):
        stage, rows = grow_once(stages[-1])
        stages.append(stage)
        rounds.append(rows)
    return stages, rounds


def allocator_check(stages, rounds):
    # A pair of identical loose slots in the R5 parent. Move only those
    # values, preserving the sequence inherited from the engine.
    def renamed(v):
        return {15: 16, 16: 15}.get(v, v)

    transported = tuple(tuple(renamed(v) for v in row) for row in stages[5])
    assert [set(row) for row in transported] == [set(row) for row in stages[5]]
    expected = tuple((tuple(renamed(v) for v in ins), fresh) for ins, fresh in rounds[5])
    _, transported_rows = grow_once(transported)
    assert transported_rows == expected
    _, sorted_rows = grow_once(tuple(tuple(sorted(row)) for row in transported))
    assert sorted_rows == rounds[5] and sorted_rows != expected
    assert rounds[5][:2] == (((15, 17), (19, 20)), ((16,), (21, 22)))
    return {"as_recorded": rounds[5], "transport_in_stored_order": transported_rows,
            "rebuild_with_sorted_coordinates": sorted_rows, "same_old_holding_sets": True}


def initial(weighting):
    result = {}
    for a,b,c in itertools.product(OPTIONS[0], OPTIONS[0], OPTIONS[1]):
        if weighting == "equal_classes":
            pair = F(1, 3) if a == b == (1, 1) else F(1, 12)
            other = F(1, 2) if c == (0, 0) else F(1, 4)
            mass = pair * other
        else:
            mass = F(1, 27)
        result[(0, 0, 1) + a + b + c] = mass
    assert sum(result.values()) == 1
    return result


def extend(history, births):
    for inputs, fresh in births:
        grown = {}
        for w,p in history.items():
            assert fresh == tuple(range(len(w), len(w) + len(fresh)))
            old_bits = tuple(w[i] for i in inputs)
            possible = [bits for bits in itertools.product(range(2), repeat=len(fresh))
                        if len(set(old_bits + bits)) > 1]
            for bits in possible:
                grown[w + bits] = p / len(possible)
        history = grown
    assert sum(history.values()) == 1
    return history


def frequencies(history, requested, condition=()):
    result = defaultdict(F)
    for w,p in history.items():
        if all(w[v] == b for v,b in condition):
            result[label(w[v] for v in requested)] += p
    total = sum(result.values())
    return {word: p / total for word,p in sorted(result.items())}


def sqrt_exact(p):
    top, bottom = math.isqrt(p.numerator), math.isqrt(p.denominator)
    assert top * top == p.numerator and bottom * bottom == p.denominator
    return F(top, bottom)


def reduced_entry(history, requested, a, b, source_sign):
    """Keep all spectator coordinates and pair only words with exactly the same spectators."""
    rho = F()
    for w,p in history.items():
        if tuple(w[i] for i in requested) != a:
            continue
        mate = list(w)
        for i, value in zip(requested, b, strict=True):
            mate[i] = value
        mate = tuple(mate)
        if mate not in history:
            continue
        source_factor = 1
        if source_sign == "-":
            source_factor = (-1) ** (int(w[3] == w[4]) + int(mate[3] == mate[4]))
        rho += source_factor * sqrt_exact(p * history[mate])
    return rho


def density(history, v):
    p = frequencies(history, (v,))
    return {"p0": p["0"], "p1": p["1"],
            "coherence_source_plus": reduced_entry(history, (v,), (0,), (1,), "+"),
            "coherence_source_minus": reduced_entry(history, (v,), (0,), (1,), "-")}


def rooted_output(q, slot):
    full = defaultdict(F)
    fresh = defaultdict(F)
    for word,p in q.items():
        incoming = word[slot]
        for new in OPTIONS[incoming]:
            full[label((incoming,) + new)] += p / 3
            fresh[label(new)] += p / 3
    return {"paid_and_fresh": dict(sorted(full.items())), "fresh_pair": dict(sorted(fresh.items())),
            "new_bit_is_1": sum(p for w,p in fresh.items() if w[0] == "1"),
            "new_11": fresh["11"], "fresh_equal": fresh["00"] + fresh["11"]}


def spent(q0, c, gauge):
    # The two mixed effects have cross terms +g/3 and -g/3.
    shift = 2 * c * gauge / 3
    result = dict(zip(PAIRS, ((1-q0)/3, F(1,3)+shift, F(1,3)-shift, q0/3), strict=True))
    assert sum(result.values()) == 1 and min(result.values()) >= 0
    return result


def one_input(row, both_unary=True):
    q0 = row["p0"]
    results = {}
    for kind,gauge in (("retained_input_or_incoherent_mixture", 0),
                       ("erased_gauge_plus", 1), ("erased_gauge_minus", -1),
                       ("erased_imaginary_gauge", 0), ("half_residual_overlap", F(1,2))):
        for arm,c in (("original_sibling_plus", row["coherence_source_plus"]),
                      ("original_sibling_minus", row["coherence_source_minus"]),
                      ("new_Z_at_actual_paid_bit", -row["coherence_source_plus"])):
            output = spent(q0,c,gauge)
            first,second = (rooted_output(output, i) for i in (0,1))
            record = {"birth_outputs": {label(w):p for w,p in output.items()}, "root_second": second,
                      "disconnected_preinitialized_zero": 0}
            if both_unary:
                record["root_first"] = first
                record["unlogged_fair_root_new11"] = (first["new_11"] + second["new_11"])/2
                # An independent refusal is counted as a separate outcome on every launch.
                score = first["new_11"]
                fallible = {"refusal": F(1, 2), "writes_11": score / 2,
                            "writes_other": (1 - score) / 2}
                assert sum(fallible.values()) == 1
                record["half_refusing_root_first"] = fallible
            results[f"{kind}/{arm}"] = record
    return results


def explicit_lifts(row):
    """Use the two columns of a 4-by-2 isometry, scaled by sqrt(3)."""
    result = {}
    for role, phase in (("plus",1), ("minus",-1), ("quarter_turn",1j)):
        columns = ((0,1,1,1),(1,phase,-phase,0))
        assert sum(a.conjugate()*b for a,b in zip(*columns,strict=True)) == 0
        assert all(sum(x.conjugate()*x for x in col)==3 for col in columns)
        comparisons = 0
        for c in (row["coherence_source_plus"],row["coherence_source_minus"],-row["coherence_source_plus"]):
            for overlap in (0,F(1,2),1):
                expected = spent(row["p0"],c,F(phase.real)*overlap)
                for word,a,b in zip(PAIRS,*columns,strict=True):
                    diagonal = row["p0"]*F((a.conjugate()*a).real)+(1-row["p0"])*F((b.conjugate()*b).real)
                    cross = 2*c*overlap*F((a*b.conjugate()).real)
                    assert expected[word]==(diagonal+cross)/3
                    comparisons+=1
        result[role]=comparisons
    return result


def joint_effect_controls(history):
    """Compare complete effects on raw inputs 00,01,10,11 and the complemented founder."""
    source = {}
    complemented = {tuple(1-x for x in w):p for w,p in history.items()}
    for founder, histories in (("001", history), ("110", complemented)):
        for arm in "+-":
            rows = [[reduced_entry(histories, (3,5), a, b, arm) for b in PAIRS] for a in PAIRS]
            source[(founder,arm)] = rows
    result = {}
    for gauge, (real,imag) in {"positive":(1,0), "negative":(-1,0), "imaginary":(0,1), "zero":(0,0)}.items():
        # Matrices are twice E. Their only off-diagonal pair is z and its conjugate.
        effect = [[0j]*4 for _ in PAIRS]
        for i,diag in enumerate((2,1,1,0)):
            effect[i][i] = diag
        effect[1][2], effect[2][1] = complex(real,imag), complex(real,-imag)
        swap = (0,2,1,3)
        comp = (3,2,1,0)
        symmetric = all(effect[swap[i]][swap[j]] == effect[i][j] for i,j in itertools.product(range(4),repeat=2))
        covariant = all(effect[comp[i]][comp[j]] == 2*(i==j)-effect[i][j] for i,j in itertools.product(range(4),repeat=2))
        assert symmetric == (imag==0) and covariant == (real==0)
        probabilities = {}
        for (founder,arm),rho in source.items():
            # All source matrices here are real. Cross-check a full matrix contraction
            # against its two nontrivial terms; the imaginary terms sum to zero.
            val = sum(rho[j][i]*F(effect[i][j].real)/2 for i,j in itertools.product(range(4),repeat=2))
            assert sum(rho[j][i]*F(effect[i][j].imag) for i,j in itertools.product(range(4),repeat=2))==0
            base = rho[0][0]+(rho[1][1]+rho[2][2])/2
            assert val == base + real*rho[1][2]
            probabilities[f"{founder} {arm}"] = {"new_1":val, "new_0":1-val, "tagged_new_1":base}
        result[gauge] = {"raw_input_exchange":symmetric,"raw_input_and_output_complement":covariant,
                         "probabilities":probabilities}
    for arm in "+-":
        for a,b in (("positive","negative"),("negative","positive"),
                    ("imaginary","imaginary"),("zero","zero")):
            one = result[a]["probabilities"][f"001 {arm}"]["new_1"]
            other = result[b]["probabilities"][f"110 {arm}"]["new_1"]
            assert one+other==1
    return {"density":{f"{f} {s}":rows for (f,s),rows in source.items()},"effects":result,
            "reference_switch_001_to_110": {"positive":"negative","negative":"positive","imaginary":"imaginary"}}


def stress_receipt(history, inputs):
    """Marginalize the other R6 births, whose conditional kernels sum to one."""
    records = defaultdict(F)
    for w,p in history.items():
        paid = tuple(w[i] for i in inputs)
        allowed = [fresh for fresh in PAIRS if len(set(paid + fresh)) > 1]
        for fresh in allowed:
            records[label(paid+fresh)] += p/len(allowed)
    assert sum(records.values()) == 1
    return dict(sorted(records.items()))


def stress_calibration(history):
    records = {}
    for pair in ((0, 1), (1, 0)):
        selected = {w: p for w, p in history.items() if (w[13], w[14]) == pair}
        weight = sum(selected.values())
        selected = {w: p / weight for w, p in selected.items()}
        per_reader = {}
        for inputs in ((15, 17), (16,), (18,)):
            fresh = defaultdict(F)
            for word, p in stress_receipt(selected, inputs).items():
                fresh[word[len(inputs):]] += p
            per_reader[str(inputs)] = dict(sorted(fresh.items()))
        records[label(pair)] = per_reader
    assert records["01"]["(15, 17)"] == records["10"]["(15, 17)"]
    assert records["01"]["(16,)"] == records["10"]["(18,)"]
    assert records["10"]["(16,)"] == records["01"]["(18,)"]
    assert (records["01"]["(16,)"]["11"], records["10"]["(16,)"]["11"]) == (F(1, 9), F(2, 9))
    return records


def stress_orientation(row):
    p0, c = row["p0"], row["coherence_source_plus"]
    fixed = spent(p0, c, 1)
    transported = spent(p0, c, -1)
    neutral = spent(p0, c, 0)
    recorded = rooted_output(fixed, 1)["new_11"]
    opposite = rooted_output(fixed, 0)["new_11"]
    renamed = rooted_output(transported, 0)["new_11"]
    assert recorded == renamed and recorded != opposite
    assert rooted_output(neutral, 0)["new_11"] == rooted_output(neutral, 1)["new_11"]
    return {"recorded_second_slot_fixed_positive_gauge": recorded,
            "reallocate_to_first_slot_hold_gauge_fixed": opposite,
            "transport_receiver_and_gauge_to_first_slot": renamed}


def weighted_case(weighting, rounds, pilot=False):
    stages = {1: initial(weighting)}
    for index in range(1, 4 if pilot else 5):
        stages[index + 1] = extend(stages[index], rounds[index])
    actual = {}
    for rnd,v in ((1,3), (3,12), (4,13)):
        actual[str(v)] = density(stages[rnd],v)
    first = stages[1]
    cplus = reduced_entry(first, (3,5), (0,1), (1,0), "+")
    cminus = reduced_entry(first, (3,5), (0,1), (1,0), "-")
    p9 = frequencies(stages[2], (9,))["1"]
    pair = {"old_3_and_5": frequencies(first, (3,5)), "first_join_bit_ordinary": p9,
            "other_join_bit_ordinary": frequencies(stages[2], (10,))["1"],
            "mixed_offdiagonal_plus": cplus, "mixed_offdiagonal_minus": cminus,
            "max_real_effect_plus_minus": [p9 + cplus, p9 + cminus],
            "reversed_effect_plus_minus": [p9 - cplus,p9 - cminus],
            "imaginary_or_retained_plus_minus": [p9,p9]}
    pair["joins_given_source_sibling"] = {
        label(a): frequencies(stages[2], (9,10), ((3,a[0]),(4,a[1]))) for a in OPTIONS[0]}
    pair["first_join_given_raw_inputs"] = {
        label(a): frequencies(stages[2], (9,), ((3,a[0]),(5,a[1]))) for a in PAIRS}
    data = {"prefix_word_counts": {str(r):len(d) for r,d in stages.items()},
            "all_mass_retained_at_each_round": True, "actual_reduced_inputs": actual, "two_input_join": pair}
    if pilot:
        return data
    pair["effect_comparisons"] = joint_effect_controls(first)
    # Our R4 and R5 ordinary kernels come directly from complete grown words.
    ordinary = {}
    for paid,child,fresh in ((12,(13,14),(15,16)), (12,(13,14),(17,18))):
        ordinary[str(fresh)] = {
            "full_paid_and_fresh": frequencies(stages[5], (child[0] if fresh[0]==15 else child[1],) + fresh),
            "given_mixed_paid_output": {
                label(a): frequencies(stages[5], fresh, tuple(zip(child,a,strict=True))) for a in ((0,1),(1,0))}}
    data["canonical_full_history_r5"] = ordinary
    data["one_input"] = {key: one_input(actual[v], both_unary=(v!="13")) for key,v in
                         (("deposited_first_sibling", "3"), ("actual_round_four_input","12"),
                          ("actual_round_five_input","13"))}
    data["explicit_lift_checks"]={v:explicit_lifts(row) for v,row in actual.items()}
    assert data["one_input"]["actual_round_four_input"]["retained_input_or_incoherent_mixture/original_sibling_plus"]["root_first"]["paid_and_fresh"] == ordinary["(15, 16)"]["full_paid_and_fresh"]
    data["stress_ordinary_r6"] = {str(ins):stress_receipt(stages[5],ins) for ins in ((15,17),(16,),(18,))}
    data["stress_r6_calibration_given_round4_pair"] = stress_calibration(stages[5])
    data["stress_r6_allocation_vs_orientation"] = stress_orientation(actual["13"])
    assert data["stress_ordinary_r6"]["(16,)"] == data["one_input"]["actual_round_five_input"]["retained_input_or_incoherent_mixture/original_sibling_plus"]["root_second"]["paid_and_fresh"]
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    start = time.perf_counter()
    stages, rounds = rosters()
    out = {"funded_rounds": rounds, "stress_allocation": allocator_check(stages, rounds)}
    modes = ["equal_classes"] if args.pilot else ["equal_classes","uniform_named_words"]
    for mode in modes:
        out[mode] = weighted_case(mode,rounds,args.pilot)
    out["timing_seconds_after_import"] = time.perf_counter() - start
    out["peak_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    report = json.dumps(out, default=str, indent=2) + "\n"
    if args.output:
        args.output.write_text(report)
    else:
        print(report, end="")


if __name__ == "__main__":
    main()
