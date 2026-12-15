"""Use W on the four shortened by f, then double g's actual issue."""

from fractions import Fraction
import json

from two_triples import Payment, literal_parts, make, next_issue, trace


def panel(spent, cross):
    tape, groups, sources, _, _ = make(spent)
    side = "R" if cross else "L"
    b = groups["L"][0]
    c = next(g for g in groups[side] if len(g) == 4)
    helpers = [g for g in groups[side] if g not in (b, c) and len(g) >= 4]
    alternate = helpers[0][-1], helpers[1][-1]
    left_out = next(n for g in groups["L"][1:] if g != c for n in g if n not in alternate)
    c_out = next(n for group in helpers for n in group if n not in alternate)
    f_pair = b[0], c[0]
    w, issue_g, issue_t = [next_issue(tape.rows, i) for i in range(3)]
    f, g, t = range(len(tape.rows) + 1, len(tape.rows) + 4)
    common = [Payment("use_one_f_output_and_C", (w[0], c[1]), issue_g),
              Payment("double_the_issue_of_g", issue_g[:2], issue_t)]
    results = {}
    for label, pair in (("actual", f_pair), ("f_rival", alternate)):
        rows = [*tape.rows, Payment("f", pair, w), *common]
        d, saved, prices, fail = trace(rows, {f - 1, f, g, t})
        assert fail is None, fail
        watched = {}
        for key, (first, second), (r0, r1) in (("B", (b[1], left_out), (f - 1, f)),
                                               ("C", (c[2], c_out), (f, g))):
            assert all({first, second} <= saved[r][1] for r in (r0, r1))
            values = [d.meet(saved[r][0], (first, second)) for r in (r0, r1)]
            assert values == [True, label == "f_rival"]
            watched[key] = {"names": (first, second), "before_after": values}
        ends = {r: sorted(map(len, literal_parts(d, saved[r]))) for r in (f, g, t)}
        results[label] = {"watches": watched, "part_sizes": ends, "payments": prices[-3:]}
    return results


def formula(n, s):
    cross_prices = Fraction(-4320 * 4, (n + 4) * (n + 8) * (s - 6) * (s - 1) * (s + 1) * (s + 3))
    common = Fraction(60 * 18, (n + 4) * (n + 8) * (s - 6))
    u = common * (Fraction(8, (s + 1) * (s + 3)) + Fraction(4, (s - 1) * (s + 1)))
    v = common * (Fraction(4, (s + 1) * (s + 3)) + Fraction(8, (s - 1) * (s + 1)))
    assert u - v == cross_prices
    return {"U": u, "V": v, "U_minus_V": cross_prices}


if __name__ == "__main__":
    output = {f"spent_{spent}_across_{cross}": panel(spent, cross) for spent in (False, True) for cross in (False, True)}
    output["conditional_link_and_double_formula"] = {str(n): formula(n, s) for n, s in ((64, 60), (104, 88))}
    print(json.dumps(output, default=str, separators=(",", ":")))
