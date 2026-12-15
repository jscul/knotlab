"""Three matched links to an eight-name type with two free pairs and one mixed four."""

from argparse import ArgumentParser
from math import prod
from place import START, Tape, offers, truth


def free_five(t, g):
    i, j = t.pay(*g[:2]), t.pay(*g[2:4])
    t.pay(i[0], j[0])
    return g[4]


def guard(t, g):
    a = t.pay(*g[:2])
    b = t.pay(g[2], a[0])
    t.pay(g[3], a[1])
    return g[4], g[5], b


def guarded_five(t, g):
    spare = t.pay(*g[:2])
    group = t.pay(*g[2:4])
    receipt = t.pay(g[4], group[0])
    t.odd_six(receipt)
    return g[5], group[1:], spare


def run(mode, composite=False, location="across"):
    t = Tape(changed=(mode == "J"))
    r = t.pay(*START[4:6])
    s = t.pay(*r[:2])
    y = t.pay(r[2], s[0])
    b = t.pay(s[1], y[0])
    c = t.pay(s[2], y[1])
    u = t.pay(b[0], c[0])
    t.odd_four(y[2:])
    anchor, other = r[3:], s[3:]
    if composite:
        x, outside = b[1:], c[1:]
    else:
        x, outside = (free_five(t, b[1:]),), (free_five(t, c[1:]),)
    x1, x2 = x[0], outside[0]
    d, i, j = [t.pay(*u[m:m+2]) for m in (0, 2, 4)]
    if location == "same":
        d_left, d_right, spare_d = [t.pay(*d[m:m+2]) for m in (0, 2, 4)]
        t.odd_six(spare_d)
        d_groups = (d_left, d_right)
    else:
        t.odd_six(t.pay(*d[:2]))
        d_groups = (d[2:],)
    if composite:
        ti, first_y, spare = guarded_five(t, i)
        tj, second_y, _ = guarded_five(t, j)
    else:
        ti, y1, spare = guard(t, i)
        tj, y2, _ = guard(t, j)
        first_y, second_y = (y1,), (y2,)
    old_g = (anchor[1], x1)
    assert offers(t.diagram, t.stage, old_g)
    k = t.pay(*spare[:2]) if mode == "g" else t.pay(anchor[0], other[0])
    assert offers(t.diagram, t.stage, old_g) == (mode != "actual" and mode != "h")
    print(mode, "g", len(t.prices), old_g, offers(t.diagram, t.stage, old_g), prod(t.prices))
    if mode == "J":
        return
    old_h = (spare[2], k[0])
    assert offers(t.diagram, t.stage, old_h)
    w = t.pay(*spare[:2]) if mode == "h" else t.pay(ti, tj)
    assert offers(t.diagram, t.stage, old_h) == (mode in ("g", "h"))
    print(mode, "h", len(t.prices), old_h, offers(t.diagram, t.stage, old_h), prod(t.prices))
    if mode == "g":
        return
    t.odd_six(k)
    t.odd_six(w)
    left = x + outside
    right = first_y + second_y
    names = tuple(slot for group in d_groups for slot in group) + left + right
    if mode == "actual":
        diagram = t.diagram
        relation = truth(diagram, names, range(1, len(names) + 1, 2))
        for group in d_groups + ((x, outside, first_y, second_y) if composite else ()):
            relation = diagram.conjoin(relation, truth(diagram, group, range(1, len(group))))
        selected = [truth(diagram, side, range(0, len(side) + 1, 2)) for side in (left, right)]
        selected.extend(truth(diagram, group, range(1, len(group) + 1, 2)) for group in d_groups)
        for index, flag in enumerate(selected):
            for other_flag in selected[:index]:
                relation = diagram.conjoin(relation, diagram.negate(diagram.conjoin(flag, other_flag)))
        t.check_exact(set(names), relation)
    if location == "same":
        old_f = (first_y[0], x2)
        pair = (d_groups[0][0], d_groups[1][0])
    elif location == "opposite":
        old_f = (first_y[0], x2)
        pair = (x1, d_groups[0][0])
    else:
        old_f = (d_groups[0][1], x2)
        pair = (x1, first_y[0])
    assert offers(t.diagram, t.stage, old_f)
    t.pay(*pair)
    t.output("four fives" if composite else "free pairs", mode == "h", old_f, mode == "h")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("modes", nargs="*", default=["actual", "J", "g", "h"])
    for mode in parser.parse_args().modes:
        parts = mode.split("-")
        spelling = parts[0]
        if spelling not in ("actual", "J", "g", "h"):
            parser.error(mode)
        if parts[1:] not in ([], ["fives"], ["fives", "opposite"], ["fives", "same"]):
            parser.error(mode)
        run(spelling, composite=len(parts) > 1, location=parts[2] if len(parts) == 3 else "across")
