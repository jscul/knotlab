"""Replay the named eighteen-to-twenty comparison with the earlier block checker."""

import argparse
from pathlib import Path
import sys


CHECKER = Path(__file__).resolve().parents[2] / "KEPT-CHANGES-20261214-001" / "code"
sys.path.insert(0, str(CHECKER))
import law3


def locate(parts, name):
    return next(part for part in parts if name in part.varof)


def meeting(parts, pair):
    left, right = pair
    part = locate(parts, left)
    return right in part.varof and law3.meets(part, left, right)


def run(stop):
    parts = [law3.seed_part()]
    tape = []

    def pay(a, b):
        assert meeting(parts, (a, b)), (len(tape) + 1, a, b)
        part = locate(parts, a)
        receipt = law3.six(len(tape) + 1)
        after = law3.birth(part, a, b, receipt)
        tape.append((a, b))
        parts.remove(part)
        parts.extend(after)
        return receipt

    def pin_odd(group):
        receipt = pay(*group[:2])
        for name in group[2:]:
            receipt = pay(name, receipt[0])

    x = pay(1, 2)
    other = tuple(range(3, 9))
    p = pay(x[0], other[0])
    g = pay(x[1], other[1])
    pin_odd(other[2:])
    pin_odd(p)
    assert len(locate(parts, x[2]).names) == 10
    if stop == "pilot":
        return {"prefix": tape, "prepared": 10}
    b = pay(*g[:2])
    c = pay(*g[2:4])
    t_pair = g[4:]
    s = pay(*b[:2])
    p_b = pay(b[2], s[0])
    v = pay(b[3], b[4])
    pin_odd(p_b)
    k = pay(*c[:2])
    p_c = pay(c[2], k[0])
    q_c = pay(c[3], k[1])
    pin_odd(p_c)
    pin_odd(q_c)
    assert len(locate(parts, s[1]).names) == 24
    pre_h = list(parts)
    start = list(tape)
    h_watch = (v[0], s[4])
    e_watch = (t_pair[0], s[4])
    assert meeting(parts, h_watch)
    y = pay(s[1], c[4])
    assert not meeting(parts, h_watch)
    assert meeting(parts, e_watch)
    assert sorted(len(locate(parts, name).names) for name in (v[0], k[2], s[2])) == [4, 6, 18]
    pre_e = list(parts)
    h_history = list(tape)
    e = (x[2], s[2])
    w = pay(*e)
    assert not meeting(parts, e_watch)
    assert set(locate(parts, w[0]).names) == set((*x[3:], *s[3:], *y, *w, b[5], c[5]))
    assert set(locate(parts, t_pair[0]).names) == set(t_pair)
    gx, gs = (x[5], b[5]), (s[5], c[5])
    x_watch, s_watch = (x[3], y[0]), (s[4], y[0])
    assert meeting(parts, x_watch)
    pay(*gx)
    assert not meeting(parts, x_watch) and meeting(parts, s_watch)
    pay(*gs)
    assert not meeting(parts, s_watch)
    actual = list(tape)
    parts, tape = list(pre_h), list(start)
    pay(x[3], x[4])
    assert meeting(parts, h_watch) and meeting(parts, e_watch)
    pay(*e)
    assert meeting(parts, e_watch)
    parts, tape = list(pre_e), list(h_history)
    pay(y[2], y[3])
    assert meeting(parts, e_watch) and meeting(parts, x_watch)
    pay(*gx)
    assert meeting(parts, x_watch) and meeting(parts, s_watch)
    pay(*gs)
    assert meeting(parts, s_watch)
    parts, tape = list(pre_e), list(h_history)
    joined = pay(b[5], c[5])
    pin_odd(joined)
    pin_odd(y)
    assert len(locate(parts, e[0]).names) == 10
    last = pay(*e)
    assert set(locate(parts, last[0]).names) == set((*x[3:], *s[3:], *last))
    assert set(locate(parts, t_pair[0]).names) == set(t_pair)
    b_rival = (x[3], x[4])
    b_target_rival = (y[2], y[3])
    parts, tape = [law3.seed_part()], []
    issued = pay(1, 2)
    a = pay(issued[0], 3)
    other_six = pay(issued[1], 4)
    pin_odd(issued[2:])
    pin_odd(tuple(range(5, 9)))
    q = pay(a[0], other_six[0])
    left = pay(a[1], other_six[1])
    right = pay(a[2], q[0])
    pin_odd(left)
    pin_odd(right)
    qa = pay(q[1], q[2])
    qb = pay(q[3], q[4])
    pay(qa[0], qb[0])
    assert len(locate(parts, a[3]).names) == 8
    cp, ct = list(parts), list(tape)
    ewatch = (a[4], other_six[4])
    a_source = (a[3], other_six[2])
    a_rival = (other_six[2], other_six[5])
    assert meeting(parts, ewatch)
    fresh = pay(*a_source)
    assert not meeting(parts, ewatch)
    assert set(locate(parts, a[4]).names) == set(a[4:])
    assert len(locate(parts, fresh[0]).names) == 10
    target, gwatch = (other_six[3], fresh[0]), (other_six[4], fresh[1])
    assert meeting(parts, gwatch)
    pay(*target)
    assert not meeting(parts, gwatch)
    parts, tape = cp, ct
    pay(*a_rival)
    assert meeting(parts, ewatch) and meeting(parts, gwatch)
    pay(*target)
    assert meeting(parts, gwatch)
    return {"actual": actual, "h_rank": len(start) + 1, "h_rival": b_rival,
            "e_rival": b_target_rival, "watches": (h_watch, e_watch, x_watch, s_watch),
            "source_parts": (18, 20, 2), "compressed_source_parts": (10, 12, 2),
            "clean_source_parts": (8, 10, 2), "clean_source": a_source, "clean_rival": a_rival}


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--pilot", action="store_true")
    print(run("pilot" if args.parse_args().pilot else "full"))
