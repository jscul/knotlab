"""Independent arithmetic on the ordered sums and the two rows with bounded entries.

Run with --pilot for one complete three-chain stage, or without it for the audit.
The only study data read are the saved Part A observations.
"""

import argparse
import gzip
import json
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import product
from math import comb, pi, tan
from pathlib import Path


HERE = Path(__file__).resolve().parent


def sums(s, m):
    if m == 1:
        yield (s,)
        return
    for first in range(s + 1):
        for tail in sums(s - first, m - 1):
            yield (first,) + tail


@lru_cache(maxsize=None)
def sum_profile(x):
    s = sum(x)
    counts = Counter()
    for y in sums(s, len(x)):
        steps = sum(max(left - right, 0) for left, right in zip(x, y))
        counts[steps] += 1
    for term in x:
        counts[1 + s - term] += 1
    return tuple(counts[k] for k in range(max(counts) + 1))


@lru_cache(maxsize=None)
def extra_profile(s, m, bounded):
    counts = [0] * (s + 3)
    counts[0], counts[-1] = 1, m - 1
    for bits in product((0, 1), repeat=bounded):
        free = s - sum(bits)
        if free >= 0:
            for y in sums(free, m):
                counts[1 + s - y[0]] += 1
    return tuple(counts)


def choose(n, k):
    return comb(n, k) if n >= k else 0


def from_extra(m, s, e):
    """The extra source, on the full window range including 0 and the greatest."""
    d = m - 1
    near = 1 + choose(min(e - 1, s) + d, d) + (m - 1) * (e >= s + 2)
    far = comb(s + d, d) - choose(s - e + d, d) + m - 1 + (e >= s + 2)
    return near, far


def ends(profile, e):
    return sum(profile[:e + 1]), sum(profile[len(profile) - e - 1:])


def centre_formula(x, e):
    """N,F for a sum of least greatest steps when 1 <= e <= its least term."""
    q = min(x)
    d = len(x) - 1
    near = sum(comb(d, j) * comb(d + j, j) * choose(e, j) for j in range(d + 1))
    far = sum(int(a - q <= e) + choose(e - 1 - (a - q) + d, d) for a in x)
    return near, far


@lru_cache(maxsize=None)
def centre_profiles(m, s):
    q, remainder = divmod(s, m)
    shapes = {tuple(sorted(q + u for u in v)) for v in sums(remainder, m)}
    matches = defaultdict(list)
    for x in sorted(shapes):
        profile = sum_profile(x)
        assert len(profile) - 1 == s - q + 1
        for e in range(1, q + 1):
            near, far = centre_formula(x, e)
            assert ends(profile, e) == (near, far)
            d = m - 1
            assert near >= 1 + m * (comb(e + d, d) - 1) > m * (1 + comb(e + d - 1, d)) >= far
        matches[profile].append(x)
    return matches


def slash(value):
    return str(Fraction(value))


def ratio(m, s, e):
    near, far = from_extra(m, s, e)
    return Fraction(far, near)


def shares():
    rods = 1 / tan(pi / 360)
    rows = []
    for e in (1, 2, 3, 10):
        for denominator, s in (("sum s", 90 * e), ("greatest witnessed steps", 90 * e - 2)):
            rows.append({"denominator": denominator, "s": s, "round": s + 1, "e": e,
                         "greatest_steps": s + 2, "far_over_near": slash(ratio(3, s, e))})
    first_floor = next(s for s in range(1, 271) if ratio(3, s, (s + 2) // 90) > rods)
    at = Fraction(1, 90)
    return {
        "finite_integer_windows": rows,
        "fixed_share_limit": {"m3_a1over90": slash((1 - (1 - at) ** 2) / at ** 2),
                              "m4_a1over10": slash((1 - Fraction(9, 10) ** 3) * 1000)},
        "m4_a1over10_s1000_finite_ratio": slash(ratio(4, 1000, 100)),
        "m3_floor_greatest_steps_over_90_first_above_rods": {
            "s": first_floor, "round": first_floor + 1, "e": (first_floor + 2) // 90,
            "far_over_near": slash(ratio(3, first_floor, (first_floor + 2) // 90)),
            "rods_at_one_degree": rods,
        },
        "m3_fixed_e1_ratio": "(s+3)/2, so (e/s) times the ratio tends to 1/2",
        "fixed_share_regime": "For fixed m and e/s tending to a in (0,1], the limit is (1-(1-a)^(m-1))/a^(m-1).",
        "small_share_regime": "For fixed m, as e tends to infinity and e/s tends to zero, the ratio times (e/s)^(m-2) tends to m-1.",
    }


def audit(trials):
    counters = Counter()
    holder_by_row = defaultdict(Counter)
    holder_by_name = {}
    centre_examples = defaultdict(Counter)
    window_counts = Counter()
    centre_windows = Counter()
    pure_windows = Counter()
    dense_shapes = {}
    shortest_examples = {}
    for stage in trials:
        row, law, t = stage["row"], stage["law"], stage["round"]
        if stage["parts"] != 1:
            continue
        s = t - 1
        m, bounded = (stage["m"] or 3), {"row 3": 2, "row 4": 4}.get(row, 0)
        sources = stage["sources"]
        extras = [key for key in sources if key.startswith("extra ") and "," not in key]
        witnessed = extra_profile(s, m, bounded)
        D = len(witnessed) - 1
        assert D == s + 2
        if bounded:
            degree_one = [sum(comb(bounded, i) * max(k - i, 0)
                              for i in range(bounded + 1)) for k in range(1, s + 2)]
            assert list(witnessed[1:-1]) == degree_one
            assert all(witnessed[k] == 2 ** bounded * (k - bounded // 2) for k in range(bounded, s + 2))
            dense_shapes[f"{bounded} bounded entries, s={s}"] = {
                "linear_from_k": bounded, "linear_through_k": s + 1, "greatest_steps": D,
                "count_at_greatest_steps": witnessed[-1], "penultimate_count": witnessed[-2],
                "initial_counts": witnessed[:min(7, D)],
                "window_e_and_ratio_times_e_over_s": [
                    [e, slash(Fraction(ends(witnessed, e)[1] * e, ends(witnessed, e)[0] * s))]
                    for e in (2, 5, 8, 11) if e <= D
                ],
            }
        for key in extras:
            assert tuple(sources[key]["profile"]) == witnessed
            counters["extra profiles verified from ordered sums and bounded entries"] += 1
            if bounded:
                counters["extra profiles on the two denser rows verified from finite subsets"] += 1
            if law == "L0":
                holder = sources[f"{key}, holder steps"]["profile"]
                for k in range(2 * D - 1):
                    assert holder[k] == (0 if k % 2 else witnessed[k // 2])
                shorter = holder[2 * D - 1]
                equal = holder[2 * D] if len(holder) > 2 * D else 0
                assert len(holder) in (2 * D, 2 * D + 1) and shorter + equal == m - 1
                holder_by_row[row]["other extra at twice witnessed"] += equal
                holder_by_row[row]["other extra at twice witnessed less one"] += shorter
                holder_by_row[row]["all targets at twice witnessed"] += sum(holder) - shorter
                holder_by_row[row]["extra sources read"] += 1
                for e in range(1, D):
                    assert ends(holder, 2 * e) == ends(witnessed, e)
                    counters["ordinary equal near/far at doubled interior window"] += 1
                if stage["start"] == "census:177" and t == 8:
                    holder_by_name[key] = {"twice witnessed": equal, "twice witnessed less one": shorter}
            if bounded:
                continue
            for e in range(D + 1):
                assert ends(witnessed, e) == from_extra(m, s, e)
                counters["simple extra source windows verified including endpoints"] += 1
            if law == "L0":
                for e in range(1, D):
                    _, far = ends(witnessed, e)
                    pre = sum(witnessed[D-e-1:D])
                    widest = max(sum(witnessed[i:i+e+1]) for i in range(D-e+1))
                    assert widest == sources[key]["near, far, widest by e"][e][3] == max(pre, far)
                    assert (pre > far) == (e <= s - 2)
                    assert (pre == far) == (e == s - 1)
                    assert (pre < far) == (e >= s)
                    label = ("only one before greatest" if pre > far else
                             "equal last two windows" if pre == far else "only greatest")
                    window_counts[label] += 1
        if bounded:
            continue
        pure = sum_profile((s,) + (0,) * (m - 1))
        pure_names = [key for key in sources if key.startswith("pure sum ")]
        for key in pure_names:
            assert tuple(sources[key]["profile"]) == pure
            for e in range(len(pure)):
                n, f = ends(pure, e)
                ne, _ = ends(witnessed, e + 1)
                _, fe = ends(witnessed, e)
                assert n - ne == (-1 if e == 0 else 0)
                assert f - fe == (1 if e >= s else 0)
                if law == "L0":
                    pure_windows["interior both identities" if 1 <= e < s else
                                 "N differs at e=0" if e == 0 else "F differs at e=s or s+1"] += 1
            counters["simple pure sum profiles checked"] += 1
        for key in sources:
            if not key.startswith("balanced "):
                continue
            profile = tuple(sources[key]["profile"])
            matches = centre_profiles(m, s).get(profile)
            assert matches
            counters["simple least-greatest-steps sources identified by profile"] += 1
            if law != "L0":
                continue
            counters["ordinary simple least-greatest-steps sources checked"] += 1
            pretty = " or ".join(",".join(map(str, x)) for x in matches)
            centre_examples[f"m={m}, s={s}"][pretty] += 1
            spread = {x[-1] - x[0] for x in matches}
            if min(spread) > 1:
                counters["ordinary selected source demonstrably differs by at least two"] += 1
                shortest_examples.setdefault(f"m={m}, s={s}", {
                    "start": stage["start"], "observed_source": key, "matching_sorted_sums": matches,
                    "far_at_e0": profile[-1], "first_seven_counts": profile[:7],
                })
            for e in range(len(profile)):
                n, f = ends(profile, e)
                label = "far less" if f < n else "far more" if f > n else "equal"
                centre_windows[label] += 1
                if 1 <= e <= 6:
                    centre_windows[f"e=1..6 where present {label}"] += 1
                if 1 <= e <= min(s // m, 6):
                    centre_windows[f"e=1..min(6,floor(s/m)) {label}"] += 1
    return {
        "checks": dict(counters),
        "window_ending_at_greatest_or_one_before_ordinary_simple_1_to_D_minus_1": dict(window_counts),
        "ordinary_simple_pure_source_identity_windows": dict(pure_windows),
        "ordinary_other_extra_ordered_pairs_by_row": dict(holder_by_row),
        "four_chain_census_177_round_8_holder_steps_by_extra_source": holder_by_name,
        "ordinary_least_greatest_steps_source_shapes_by_stage": dict(centre_examples),
        "ordinary_least_greatest_steps_examples_not_balanced_to_one": shortest_examples,
        "ordinary_simple_least_greatest_steps_windows": dict(centre_windows),
        "dense_extra_profiles": dense_shapes,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    with gzip.open(HERE.parent / "a.json.gz", "rt") as handle:
        records = json.load(handle)
    trials = [stage for stage in records if "not reached" not in stage]
    if args.pilot:
        trials = [stage for stage in trials if stage["law"] == "L0" and stage["start"] == "census:19"
                  and stage["round"] == 66]
    counts = audit(trials)
    if args.pilot:
        print(json.dumps({"stages": len(trials), "checks": counts["checks"]}, indent=2))
        return
    counts["raw_stages_read"] = len(trials)
    counts["source_and_denominator_limits"] = shares()
    x = (13, 13, 13)
    profile = sum_profile(x)
    counts["three_chain_round_40_equal_terms"] = {
        "source": x, "greatest_steps": len(profile)-1,
        "windows_e_near_far": [[e, *ends(profile, e)] for e in (0, 1, 6, 13, 26, 27)],
        "exact_intermediate_forms": "1 <= e <= 13: N=1+3e(e+1), F=3+3e(e+1)/2",
    }
    counts["three_chain_round_66_equal_greatest_step_control"] = []
    for source in ((21, 22, 22), (21, 21, 23)):
        history = sum_profile(source)
        counts["three_chain_round_66_equal_greatest_step_control"].append({
            "source": source, "greatest_steps": len(history) - 1,
            "farthest_extra_members": history[-1], "near_far_at_e2": ends(history, 2),
        })
    counts["centre_limit"] = {
        "conditions": "Fixed m, e grows without bound and e <= floor(s/m); this includes any positive fixed share e/s below 1/m.",
        "near": "U_m(e) from the prior maximum-count proof: leading term C(2m-2,m-1)*e^(m-1)/(m-1)!.",
        "far": "For q=floor(s/m), u_i=x_i-q, a sum qualifies near the far end at i when s-y_i <= e-1-u_i. Its extra qualifies when e >= u_i.",
        "strict_reversal_on_intermediate_windows": (
            "For 1 <= e <= q and d=m-1 >= 2, transfers decreasing only one term give "
            "N >= 1 + m(C(e+d,d)-1). Counting the far sets gives F <= m(1+C(e+d-1,d)). "
            "Their difference is at least 1 + m(C(e+d-1,d-1)-2), which is positive."
        ),
        "ratio": {str(m): slash(Fraction(m, comb(2*m-2, m-1))) for m in (3, 4, 5)},
    }
    with (HERE / "source_limits.json").open("w") as handle:
        json.dump(counts, handle, indent=2, sort_keys=True)
        handle.write("\n")
    print(json.dumps({"stages": len(trials), "checks": counts["checks"]}, indent=2))


if __name__ == "__main__":
    main()
