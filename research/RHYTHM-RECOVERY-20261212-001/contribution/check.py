"""Check the exact projections for the two indistinguishable double children of Y."""

import argparse
import importlib.util
from pathlib import Path


PRIOR = Path(__file__).resolve().parents[2] / "MEETINGS-AND-RETURNS-20261212-001"
spec = importlib.util.spec_from_file_location("partner_replay", PRIOR / "replay/check.py")
partner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(partner)


def interrupted_start():
    starts = partner.initial()
    f, g, _ = partner.first_round(starts)
    tape = starts[1]
    a, b = (tape.roster[i][2:] for i in (3, 4))
    u = tape.add((f[0], g[0]), "first opening cross")
    v = tape.add((f[1], g[1]), "second opening cross")
    h = tape.add(partner.Y[2:4], "extra double on Y")
    return tape, a, b, partner.Z[1:], f[2:], g[2:], u, v, h


def check_projection(tape, mixing, even, alternative_even=None):
    """Compare the proposed predicate with the full physical projection."""
    dd = tape.dd
    factors = [dd.parity(tape.live, (len(tape.roster) - 1) % 2)]
    factors.extend(dd.weight(group, range(1, len(group))) for group in mixing)
    factors.extend(dd.parity(group, 0) for group in even)
    if alternative_even is not None:
        left, right = alternative_even
        factors.append(dd.either(dd.parity(left, 0), dd.parity(right, 0)))
    proposed = dd.all(factors)
    assert proposed == dd.negate(tape.allowed)
    return dd.count(proposed, tape.live)


def meeting_count(tape, left, right):
    candidates = {tuple(sorted((x, y))) for x in left for y in right}
    assert len(candidates) == 36
    return len(candidates & tape.offers(set(left) | set(right)))


def chosen_twin_route(tape, twin, x, u, v):
    """Meet a specified twin and both openings, then test the two comparisons."""
    start_size = len(tape.roster)
    r = tape.add((twin[0], u[0]), "use specified twin and first opening")
    r = tape.add((r[0], v[0]), "use the other opening")
    while len(x) > 2:
        r = tape.add((x[0], r[0]), "use one remaining name of X")
        x = x[1:]
    t = tape.add(x, "double on last two names of X")
    first = meeting_count(tape, r, t)
    weights = {sum(word) for word in partner.missing_words(tape, r)}
    assert weights == {1, 2, 3, 4, 5}

    d = tape.add(r[:2], "first within-group birth")
    tape.add(t[:2], "second within-group birth")
    tape.add((r[2], d[0]), "first later cross")
    j = tape.add((r[3], d[1]), "second later cross")
    k = tape.add(r[4:], "last within-group birth")
    result = (first, meeting_count(tape, j, k), len(tape.roster) - start_size)
    assert result == (0, 36, 10)
    return result


def check(pilot):
    tape, a, b, z, f, g, u, v, h = interrupted_start()
    mixing = (a, b, z, f, g, u, v, h)
    count = check_projection(tape, mixing, (a,), (b, h))
    assert count == 1_912_190_112_000
    print("Y double missing words", count)
    if pilot:
        return

    joined = tape.copy()
    w = joined.add((h[0], b[0]), "cross the two twins")
    inside = (*h[1:], *b[1:], *w)
    count = check_projection(joined, (a, z, f, g, u, v, h[1:], b[1:], w), (a, inside))
    assert count == 18_918_476_640_000
    print("cross between twins, missing words", count)

    opened = tape.copy()
    w = opened.add((h[0], u[0]), "cross one twin and one opening")
    count = check_projection(opened, (a, z, f, g, u[1:], v, h[1:], b, w), (a, b))
    assert count == 18_308_203_200_000
    print("cross with opening, missing words", count)

    for designation, twin in (("older double", b), ("extra double", h)):
        first, second, steps = chosen_twin_route(tape.copy(), twin, f, u, v)
        print(designation, "comparison offers", first, second, "further births", steps)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    check(parser.parse_args().pilot)
