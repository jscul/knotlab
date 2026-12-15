"""Replay the one-cross result from the original eight names."""

from fractions import Fraction
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "small"))
from sides import Comparison, Diagram, Numbering, Replay, literal_at, ordinary_factor
from sides import private_odd_preparation, word_filter


def main():
    number = Numbering()
    number.pay(1, 2)
    a = (6, 7, 8)
    b = (12, 13, 14)
    g, d, e = (number.pay(3 + i, 9 + i) for i in range(3))
    for names in (d, e):
        private_odd_preparation(number, names)
    private_odd_preparation(number, number.pay(*g[:2]))
    u = number.pay(*g[2:4])
    r = g[4:]
    private_odd_preparation(number, number.pay(*u[:2]))
    t = u[2:]

    cut, _ = Replay.start().play(number.tape)
    diagram = Diagram()
    allowed, live = literal_at(diagram, cut.tape)
    missing = diagram.negate(allowed)
    expected, names = ordinary_factor(diagram, (a, b, t), r, 1)
    r_is_constant = diagram.negate(word_filter(diagram, r, None, True))
    t_is_odd = word_filter(diagram, t, 1, False)
    guard = diagram.negate(diagram.and_(r_is_constant, t_is_odd))
    expected = diagram.and_(expected, guard)
    assert diagram.exists(missing, live.difference(names)) == expected
    assert diagram.and_(expected, diagram.exists(missing, set(names))) == missing
    assert len(cut.tape) == 23 and len(cut.state.part_of(a[0])) == 12

    comparison = Comparison(cut, number, (a[0], b[0]), (r[0], t[0]))
    comparison.watch((a[1], b[1]), False, True)
    w = comparison.actual_f.fresh
    comparison.section((w,), (), 1, False)
    comparison.pay(r[1], t[1])
    comparison.section((w,), (), 0, False, True)
    comparison.section((w,), (), 1, True)
    watch, _ = comparison.make_j(w)
    conditional_family_price = 66 * comparison.family_price
    assert watch == (151, 160)
    assert conditional_family_price == Fraction(1, 86_486_400)
    print("actual/changed birth 24", comparison.actual_f, comparison.rival_f)
    print("birth 28 watch", watch, "lost on actual, preserved on rival")
    print("conditional four-service family price", conditional_family_price)


if __name__ == "__main__":
    main()
