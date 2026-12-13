"""Reconstruct normalized 00/11 overlap from only the two marked measurements."""

import argparse
import importlib.util
import json
import sys
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ZERO = Fraction(0)
HALF = Fraction(1, 2)
NEGATIVE_THIRD = Fraction(-1, 3)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def components(vertices, join):
    groups = []
    pending = set(vertices)
    while pending:
        group = {pending.pop()}
        new = group
        while new:
            new = {k for k in pending if any(join(k, l) for l in new)}
            group |= new
            pending -= new
        groups.append(tuple(sorted(group)))
    return sorted(groups)


@dataclass(frozen=True)
class Prediction:
    equal_overlap: Fraction
    unequal_overlap: Fraction
    counted: int | None
    case: str
    residual_part_sizes: tuple[int, ...] = ()


def predict(names, measurements):
    """Accept a complete named map of (d,u), with pairs ordered by names."""
    n = len(names)
    d = [[ZERO] * n for _ in names]
    rays = [[Fraction(1)] * n for _ in names]
    unequal = {}
    for i, j in combinations(range(n), 2):
        exchange, u = measurements[names[i], names[j]]
        d[i][j] = d[j][i] = exchange
        rays[i][j] = rays[j][i] = 1 - 2 * u
        unequal[i, j] = u
    # A site enters the predictor solely through its two named measurements.
    correlates = [{j for j in range(n) if j != i and row[j] != 0} for i, row in enumerate(rays)]

    def has_third(i, j):
        return bool((correlates[i] | correlates[j]) - {i, j})

    reps = [(i, j, abs(rays[i][j])) for i, j in combinations(range(n), 2)
            if d[i][j] == 0 and rays[i][j] != 0 and has_third(i, j)]

    def same_knot(first, second):
        x, y, t = first
        z, w, other = second
        return x in (z, w) or y in (z, w) or rays[x][z] ** 2 == t * other

    distinct = [reps[c[0]] for c in components(range(len(reps)), lambda x, y: same_knot(reps[x], reps[y]))]
    menu = {}
    for group in components(range(n), lambda i, j: d[i][j] < HALF):
        menu.update(dict.fromkeys(group, group))

    result = {}
    for (i, j), u in unequal.items():
        r = rays[i][j]
        o = (u - d[i][j]) / 2
        sizes = ()
        if r == 0:
            count = None
            case = "zero_correlation"
            e = o
        else:
            if has_third(i, j):
                count = 0
                for x, y, strength in distinct:
                    if x == i or y == j:
                        x, y = y, x
                    assert x != i and y != j
                    count += abs(rays[i][x] * rays[y][j]) == abs(r) * strength
                case = "third_correlate"
            elif d[i][j] == 0 and r == NEGATIVE_THIRD:
                residue = set(menu[i]) - {i, j}
                g = {k: 1 - 2 * d[i][k] for k in residue}
                parts = components(residue, lambda k, l: rays[k][l] != 0 or 1 - 2 * d[k][l] != 3 * HALF * g[k] * g[l])
                sizes = tuple(sorted(map(len, parts)))
                count = int(any(k % 2 for k in sizes))
                case = "isolated_negative_third"
            else:
                count = 0
                case = "other_isolated_pair"
            e = o + (2 ** count) * r / 2
        result[names[i], names[j]] = Prediction(e, o, count, case, sizes)
    return result


def tables():
    sys.path.insert(0, str(STUDY / "reduced"))
    return load("reduced_component_evaluator", STUDY / "reduced/test.py")


def oracle(reduced, shape):
    n = shape[0]
    h = reduced.missing(shape, range(n))
    full, high = reduced.masks(n)
    mass = h.bit_count()
    assert mass > 0

    def flip(t, i):
        return ((t & (full ^ high[i])) << (1 << i)) | ((t & high[i]) >> (1 << i))

    exact = {}
    single_flips = [flip(h, i) for i in range(n)]
    for i, j in combinations(range(n), 2):
        both = flip(single_flips[i], j)
        diff = high[i] ^ high[j]
        exit_count = (h & ~both & diff).bit_count()
        unequal_count = (h & diff).bit_count()
        equal_overlap = (h & both & high[i] & high[j]).bit_count()
        unequal_overlap = (h & both & ~high[i] & high[j]).bit_count()
        exact[i, j] = tuple(Fraction(count, mass) for count in (exit_count, unequal_count, equal_overlap, unequal_overlap))
    return exact


def fresh_multiplicities():
    allowed = set(json.loads((STUDY / "primitive.json").read_text())["allowed"])
    outcomes = [Counter(), Counter()]
    for bits in product("01", repeat=6):
        word = "".join(bits)
        admissible = {pre for pre in ("00", "01", "10", "11") if pre + word in allowed}
        if admissible in ({"00", "11"}, {"01", "10"}):
            index = int("01" in admissible)
            outcomes[index]["all"] += 1
            outcomes[index]["unequal"] += bits[0] != bits[1]
        else:
            assert len(admissible) > 2
    return outcomes


def predicted_update(answer):
    a, b = answer.unequal_overlap, answer.equal_overlap
    ratio = 30 * a + 32 * b
    return ratio, 16 * (a + b) / ratio if ratio else None


def oracle_update(a, b, multiplicities):
    equal, unequal = multiplicities
    mass = equal["all"] * b + unequal["all"] * a
    discord = equal["unequal"] * b + unequal["unequal"] * a
    return mass, discord / mass if mass else None


def encoded_rows(rows):
    return [[i, j, *measurements] for (i, j), measurements in rows.items()]


def evaluate(reduced, start, through, multiplicities):
    levels, rare, failure = [], {}, None
    for n in range(start, through + 1, 2):
        checked_shapes = 0
        tally = Counter()
        for shape in reduced.all_shapes(n):
            exact = oracle(reduced, shape)
            readings = {p: row[:2] for p, row in exact.items()}
            result = predict(tuple(range(n)), readings)
            for pair, answer in result.items():
                d, u, e, o = exact[pair]
                tally[answer.case] += 1
                wanted = oracle_update(o, e, multiplicities)
                got = predicted_update(answer)
                if wanted[0]:
                    tally["legal_update_readings"] += 1
                if answer.case == "isolated_negative_third":
                    kind = f"m_{answer.counted}"
                    tally[f"isolated_negative_third_{kind}"] += 1
                    if kind not in rare:
                        rare[kind] = {"shape": shape, "marked_pair": pair, "d_u_B_over_Z": [d, u, e],
                                      "residual_part_sizes": answer.residual_part_sizes,
                                      "whole_named_measurements": encoded_rows(readings)}
                if (answer.equal_overlap, answer.unequal_overlap) != (e, o) or got != wanted:
                    failure = {"shape": shape, "marked_pair": pair, "d": d, "u": u, "oracle_B_A_over_Z": [e, o],
                               "predicted_B_A_over_Z": [answer.equal_overlap, answer.unequal_overlap], "branch": answer.case,
                               "counted": answer.counted, "residual_part_sizes": answer.residual_part_sizes,
                               "predicted_mass_and_fresh_u": got, "oracle_mass_and_fresh_u": wanted,
                               "whole_named_measurements": encoded_rows(readings)}
                    break
            if failure:
                break
            checked_shapes += 1
        n_pairs = sum(tally[k] for k in ("zero_correlation", "third_correlate", "isolated_negative_third", "other_isolated_pair"))
        levels.append({"size": n, "completed_shapes": checked_shapes, "pairs_tested": n_pairs,
                       "expected_overlap_from": "literal_words", "cases": tally,
                       "complete": failure is None})
        if failure:
            break
    return {"levels": levels, "first_isolated_negative_third_examples": rare, "first_failure": failure}


def reduced_ties(reduced, multiplicities):
    cases = []
    for left, right in ((3, 3), (2, 4)):
        shape = (8, reduced.C, 2, ((left, reduced.P, left, ()), (right, reduced.P, right, ())))
        exact = oracle(reduced, shape)
        observed = {p: row[:2] for p, row in exact.items()}
        answer = predict(tuple(range(8)), observed)[0, 1]
        d, u, e, o = exact[0, 1]
        ratio, fresh_u = predicted_update(answer)
        literal_update = oracle_update(o, e, multiplicities)
        cases.append({"shape": shape, "marked_pair": (0, 1), "residual_part_sizes": answer.residual_part_sizes,
                      "d_u": (d, u), "predicted_B_A_over_Z": (answer.equal_overlap, answer.unequal_overlap),
                      "literal_B_A_over_Z": (e, o), "counted": answer.counted,
                      "predicted_ratio_and_fresh_u": (ratio, fresh_u),
                      "literal_ratio_and_fresh_u": literal_update,
                      "matches": answer.case == "isolated_negative_third" and answer.residual_part_sizes == (left, right)
                      and (answer.equal_overlap, answer.unequal_overlap) == (e, o) and (ratio, fresh_u) == literal_update,
                      "whole_named_measurements": encoded_rows(observed)})
    return cases


def direct_common(state, pair, diagram_factory):
    d = diagram_factory()
    h = d.negate(state.dd.copy_to(state.allowed, d))
    a, b = pair
    off = state.live - set(pair)
    mass = d.count(h, state.live)

    def at(u, v):
        return d.fix(d.fix(h, a, u), b, v)

    equal = d.count(d.both(at(0, 0), at(1, 1)), off)
    unequal = d.count(d.both(at(0, 1), at(1, 0)), off)
    return Fraction(equal, mass), Fraction(unequal, mass), mass


def physical_marks(prior, steps, marks):
    state = prior.POLICY.seed()
    for n, pair in enumerate(steps):
        state, _, _ = prior.write(state, tuple(pair), n)
    matrix, _ = prior.measurements(state)
    prediction = predict(matrix.names, matrix.values)
    rows = []
    for pair in marks:
        e, o, old_mass = direct_common(state, pair, prior.DIAGRAM)
        d, u = matrix.values[pair]
        answer = prediction[pair]
        after, birth, receipt = prior.write(state, pair, len(steps))
        new, _ = prior.measurements(after)
        u_after = new.value(*birth.output[:2])[1]
        _, _, new_mass = direct_common(after, birth.output[:2], prior.DIAGRAM)
        ratio, fresh_u = predicted_update(answer)
        rows.append({"marked_pair": pair, "input_d_u": (d, u),
                     "predicted_B_A_over_Z": (answer.equal_overlap, answer.unequal_overlap), "direct_B_A_over_Z": (e, o),
                     "branch": answer.case, "residual_part_sizes": answer.residual_part_sizes, "trial": receipt,
                     "predicted_new_to_old_mass": ratio, "direct_new_to_old_mass": Fraction(new_mass, old_mass),
                     "predicted_new_pair_u": fresh_u, "direct_new_pair_u": u_after,
                     "matches": (answer.equal_overlap, answer.unequal_overlap) == (e, o)
                     and ratio == Fraction(new_mass, old_mass) and fresh_u == u_after})
    return {"physical_births_before_marks": len(steps), "physical_birth_pairs": steps,
            "available_names": len(state.live), "marks": rows}


def named_births(seed, births):
    remaining = {seed: list(range(1, 9))}
    steps = []
    for i, (new, first, second) in enumerate(births):
        steps.append(tuple(sorted((remaining[first].pop(0), remaining[second].pop(0)))))
        remaining[new] = list(range(9 + 6 * i, 15 + 6 * i))
    return steps, remaining


def physical_controls():
    prior = load("first_two_counts", STUDY / "first/check.py")
    sentinel = json.loads((STUDY / "tree/two.json").read_text())
    marked = physical_marks(prior, sentinel["start"], [tuple(entry["before"]) for entry in sentinel["rows"]])
    for receipt, entry in zip(marked["marks"], sentinel["rows"], strict=True):
        assert receipt["direct_B_A_over_Z"][0] == Fraction(*entry["old_counts"][2])
        assert receipt["direct_new_pair_u"] == Fraction(*entry["new_counts"][1])

    passive_births = [("A", "S", "S"), ("v", "S", "A"), ("D", "v", "v"), ("W", "v", "D"), ("X", "v", "W")]
    passive, passive_names = named_births("S", passive_births)
    counted_births = [(f"{r}{i}", a if a == "v" else f"{a}{i}", b if b == "v" else f"{b}{i}")
                      for i in (1, 2) for r, a, b in (("U", "v", "v"), ("W", "v", "U"),
                                                    ("X", "U", "W"), ("Y", "U", "X"))]
    counted, counted_names = named_births("v", counted_births)
    return {"marked_eighteen_birth_control": marked,
            "passive_isolated_example": physical_marks(prior, passive, [tuple(passive_names["v"])]),
            "counted_isolated_example": physical_marks(prior, counted, [tuple(counted_names["v"])])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", type=int, default=2)
    parser.add_argument("--through", type=int, default=12)
    parser.add_argument("--control", action="store_true")
    args = parser.parse_args()
    assert 2 <= args.start <= args.through and args.start % 2 == args.through % 2 == 0
    reduced = tables()
    multiplicities = fresh_multiplicities()
    data = evaluate(reduced, args.start, args.through, multiplicities)
    data["fresh_literal_multiplicities_equal_unequal_orientation"] = multiplicities
    data["reduced_ties"] = reduced_ties(reduced, multiplicities)
    if args.control and data["first_failure"] is None:
        data["control"] = physical_controls()
    print(json.dumps(data, default=str, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
