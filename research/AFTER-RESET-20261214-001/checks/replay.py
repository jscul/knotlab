"""Named physical replay of two later losses from one clean fourth single."""

import argparse
import json
from pathlib import Path
import sys

RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "CROSSED-RETURN-20261214-001/review"))
from links import Cut, loss, where


def check(changed, pilot):
    cut = Cut()
    tape = []
    watches = {}

    def pay(pair, name, watch=None):
        nonlocal cut
        before = cut
        cut, fresh = cut.issue(pair)
        tape.append((name, pair, fresh[0], len(where(before.tape, pair[0]))))
        if watch is not None:
            watches[name] = {
                "names": watch,
                "pre": before.legal(watch),
                "post": cut.legal(watch),
                "some_old_loss": loss(before.tape, cut.tape, pair[0]),
            }
        return fresh

    def cross_three(x, y, name):
        return [pay((x[i], y[i]), name + str(i + 1)) for i in range(3)]

    first = pay((1, 2), "seed")
    z1, z2, q = cross_three(range(3, 9), first, "supply ")
    a, b, c = cross_three(z1, z2, "second supply ")
    probe = pay((q[0], a[0]), "first Q single")
    pay((q[1], b[0]), "second Q single")
    pay((q[2], c[0]), "third Q single")
    w = pay(probe[4:6] if changed else (q[3], a[1]), "fourth Q single on actual",
            (q[4], a[4]))
    at_fork = cut.cost
    if not pilot:
        pay(q[4:6], "old Q redemption")
        s = pay(probe[:2], "probe first")
        t = pay(probe[2:4], "probe second")
        h = pay((s[0], t[0]), "probe cross")
        for i in (0, 2, 4):
            pay(w[i:i+2], "retire W " + str(i // 2 + 1))
        pay((a[5], h[0]), "shorten A")
        d = pay(a[2:4], "new D")
        e = pay(d[:2], "divide first")
        f = pay(d[2:4], "divide second")
        l = pay(d[4:], "divide third")
        i = pay(l[:2], "filter first")
        j = pay(l[2:4], "filter second")
        pay((i[0], j[0]), "filter cross")
        pay((l[4], i[1]), "filter last")
        for idx, source in enumerate((e, f), 1):
            g = pay(source[:2], f"daughter {idx} first")
            p = pay(source[2:4], f"daughter {idx} second")
            pay((g[0], p[0]), f"daughter {idx} test", (source[4], g[2]))
    for name, tested in watches.items():
        assert tested["pre"] and tested["post"] == changed, (name, tested)
    return {"actual_change": changed, "watches": watches, "tape": tape,
            "seed_probability": str(cut.cost), "suffix_probability": str(cut.cost / at_fork)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps([check(changed, args.pilot) for changed in (False, True)], indent=2))
