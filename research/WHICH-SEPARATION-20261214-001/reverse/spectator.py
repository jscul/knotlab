"""Unpadded 22-name three-parity-arm loss and the same postpayment table at 28."""

from argparse import ArgumentParser
from math import prod

from eight import free_five, guarded_five
from place import START, Tape, offers, truth
from replay import Stage, apply


def parity(diagram, names, odd):
    return truth(diagram, names, range(odd, len(names) + 1, 2))


def three_arm_table(diagram, x, y, d, spare=()):
    names = x[0] + x[1] + y[0] + y[1] + d + spare
    table = parity(diagram, names, 0)
    for group in x + y + ((spare,) if spare else ()):
        table = diagram.conjoin(table, truth(diagram, group, range(1, len(group))))
    flags = [parity(diagram, arm, 0) for arm in (x[0] + x[1], y[0] + y[1], d + spare)]
    for index, flag in enumerate(flags):
        for other in flags[:index]:
            table = diagram.conjoin(table, diagram.negate(diagram.conjoin(flag, other)))
    if spare:
        forbidden = diagram.conjoin(parity(diagram, spare, 1), parity(diagram, d, 0))
        table = diagram.conjoin(table, diagram.negate(forbidden))
    return names, table


def replay(mode):
    t = Tape(changed=(mode == "J"))
    r = t.pay(*START[4:6])
    old = t.pay(*r[:2])
    upper = t.pay(r[2], old[0])
    first = t.pay(old[1], upper[0])
    second = t.pay(old[2], upper[1])
    u = t.pay(first[0], second[0])
    t.odd_four(upper[2:])
    anchor, other = r[3:], old[3:]
    x = (first[1:], second[1:])

    if mode == "original":
        k = t.pay(anchor[0], other[0])
        t.odd_six(k)
        left = t.pay(*u[:2])
        right = t.pay(*u[2:4])
        t.odd_six(t.pay(left[0], right[0]))
        y = (left[1:], right[1:])
        d, spare = u[4:], ()
    else:
        middle, left, right = [t.pay(*u[i:i + 2]) for i in (0, 2, 4)]
        spare = t.pay(*middle[:2])
        s = t.pay(*middle[2:4])
        v = t.pay(*middle[4:])
        t.odd_six(t.pay(s[0], v[0]))
        d = (free_five(t, s[1:]), free_five(t, v[1:]))
        t1, y1, holder = guarded_five(t, left)
        t2, y2, _ = guarded_five(t, right)
        y = (y1, y2)
        watch_g = (anchor[1], x[0][0])
        assert offers(t.diagram, t.stage, watch_g)
        k = t.pay(*holder[:2]) if mode == "g" else t.pay(anchor[0], other[0])
        assert offers(t.diagram, t.stage, watch_g) == (mode in ("J", "g"))
        print(mode, "g", len(t.prices), watch_g, offers(t.diagram, t.stage, watch_g), prod(t.prices))
        if mode == "J":
            return
        watch_h = (holder[2], k[0])
        assert offers(t.diagram, t.stage, watch_h)
        w = t.pay(*holder[:2]) if mode == "h" else t.pay(t1, t2)
        assert offers(t.diagram, t.stage, watch_h) == (mode in ("g", "h"))
        print(mode, "h", len(t.prices), watch_h, offers(t.diagram, t.stage, watch_h), prod(t.prices))
        if mode == "g":
            return
        t.odd_six(k)
        t.odd_six(w)

    names, original = three_arm_table(t.diagram, x, y, d)
    if mode in ("actual", "original", "source-rival"):
        paid_names, paid = three_arm_table(t.diagram, x, y, d, spare)
        t.check_exact(set(paid_names), paid)
    watch = (d[0], x[1][0])
    actual_pair = (x[0][0], y[0][0])
    rival_pair = x[0][:2]
    assert offers(t.diagram, t.stage, watch)
    if mode == "source-rival":
        receipt = t.pay(*rival_pair)
        original_rival = apply(t.diagram, Stage((), names, t.diagram.negate(original)), rival_pair, receipt)
        retained_names = set(original_rival.live)
        local = t.diagram.forget(t.diagram.negate(t.stage.allowed), set(t.stage.live) - retained_names - set(spare))
        even_spare = t.diagram.conjoin(parity(t.diagram, spare, 0), truth(t.diagram, spare, range(1, 6)))
        expect = t.diagram.conjoin(even_spare, t.diagram.negate(original_rival.allowed))
        assert t.diagram.conjoin(even_spare, local) == expect
        print(mode, "source", len(t.prices), rival_pair, "full changed section", prod(t.prices))
        return
    receipt = t.pay(*actual_pair)
    if mode != "h":
        original_post = apply(t.diagram, Stage((), names, t.diagram.negate(original)), actual_pair, receipt)
        t.check_exact(set(original_post.live), t.diagram.negate(original_post.allowed))
        if spare:
            t.check_independent((spare,), 0)
    t.output("all three parity arms", mode == "h", watch, mode == "h")


if __name__ == "__main__":
    choices = ("original", "J", "g", "actual", "h", "source-rival")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("modes", nargs="*", default=choices)
    for mode in parser.parse_args().modes:
        if mode not in choices:
            parser.error(mode)
        replay(mode)
