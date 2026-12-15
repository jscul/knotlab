"""Two fixed post-double controls using the registered primitive and part replays."""

import argparse
from math import prod
from pathlib import Path
from runpy import run_path

law = run_path(str(Path(__file__).resolve().parents[2]
                   / "TWO-RETURNS-20261215-001/finite/endpoints.py"))


def check(mode):
    t = law["Tape"]()
    x = t.append(t.c[:2], "C double X")
    t.append(t.c[2:4], "C double Y")
    t.append(t.c[4:], "C double Z")
    e = t.append(t.b[1:3], "B double E")
    if mode == "single":
        h = t.append((e[0], x[0]), "mix E with X")
        t.append((t.b[3], h[0]), "pay B4")
    if mode == "private":
        t.append((t.b[3], x[0]), "pay B4")
        i = t.append(e[:2], "E first double")
        k = t.append(e[2:4], "E second double")
        t.append((i[0], k[0]), "cross I and K")
        t.append((e[4], i[1]), "force E odd")
    dia, actual, parts = law["actual"](t)
    slot = (t.b[4], t.a[1])
    rival = (t.a[0], t.a[-1])
    changed = actual[t.source - 1]
    offer = lambda state, pair: law["word_permission"](dia, state, pair)
    for row in t.rows[t.source - 1:]:
        pair = rival if row["rank"] == t.source else row["pair"]
        assert offer(changed, pair) == "offered"
        before = changed
        changed = law["word_pay"](dia, changed, row, pair)
        if row["rank"] == t.source:
            assert offer(changed, (t.t[0], t.a[1])) == "offered"
            assert offer(actual[t.source], (t.t[0], t.a[1])) == "refused"
    if mode == "pilot":
        print("source, turnover, original double and changed prefix checked")
        return
    assert (offer(actual[-2], slot), offer(actual[-1], slot)) == ("offered", "refused")
    assert offer(before, slot) == offer(changed, slot) == "offered"
    family = law["family_window"](t.rows, parts, t.source, len(t.rows))
    print(mode, "acting sizes", [a[1] for a in family], "named watch", slot,
          "named family and global prices", prod(a[3] for a in family),
          prod(row["price"] for row in t.rows[t.source:]))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["pilot", "single", "private"])
    check(p.parse_args().mode)
