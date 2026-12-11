"""Independently read the T=8 observation with all selected A/B products hidden."""

import json
from itertools import product

from replay import Read, Trace, selected


def test():
    trace = Trace().line(4)
    t = 8
    upstream = [("H", 1, 0), ("A", 1, 5)]
    upstream.extend(("V", p, selected(p)[1]) for p in (1, 2, 4))
    for p in (2, 4):
        e, j, _ = selected(p)
        upstream.extend((f"R{e}", p + k, j - (5 + 2 * e) * k) for k in range(1, min(2, p - 1) + 1))
    e, j, _ = selected(t)
    measured = upstream + [("H", t + 1, 0), (f"R{e}", t + 1, j - (5 + 2 * e)), ("H", t + 2, 0)]
    names = [trace.name(block) for block in measured]
    k = len(upstream)
    cube = set(product((0, 1), repeat=len(names)))
    excluded = {(1,) * k + (0, 0, 1), (0,) * k + (1, 1, 0)}

    def required(word, a):
        b = 1 - a
        return not (word[:k] == (b,) * k and word[k] == a) and word[k:k + 3] != (b, b, a)

    with Read(trace) as read:
        actual = read.words(names)
        assert cube - actual == excluded
        for a in (0, 1):
            fixed = (trace.a if a else -trace.a, -trace.b if a else trace.b)
            assert read.words(names, fixed) == {word for word in cube if required(word, a)}
        applicable = [word[:-1] for word in actual]
        assert len(set(applicable)) == len(cube) // 2
        assert all(len({word[:i] + word[i + 1:] for word in actual}) == len(cube) // 2 for i in range(len(names)))

        held_v = trace.name(("V", t, j))
        actual_v = read.words([*names, held_v])
        assert actual_v == {(*word, value) for word in actual for value in (0, 1)}
        for a in (0, 1):
            fixed = (trace.a if a else -trace.a, -trace.b if a else trace.b)
            allowed_v = {(*word, value) for word in cube for value in (0, 1)
                         if required(word, a) and not (word[:k] == (1 - a,) * k and value == a)}
            assert read.words([*names, held_v], fixed) == allowed_v

    for p in (1, 2, 4, 8):
        _, _, x = selected(p)
        for target in (x, ("H", p + 1, 0)):
            for knot in trace.birth[target].knots:
                with Read(trace, (knot,)) as read:
                    assert read.words(names) == cube
    for knot in trace.birth[("Q0", 4, 20)].knots:
        with Read(trace, (knot,)) as read:
            assert read.words(names) == actual
    return {"t": t, "observed": measured, "allowed": len(actual),
            "excluded": sorted("".join(map(str, word)) for word in excluded),
            "birth_or_use_cuts_release": 16, "q_cut_words": len(actual),
            "extra_v_words": len(actual_v)}


if __name__ == "__main__":
    print(json.dumps(test(), indent=2))
