"""Upper fixed-rank estimates. Build all reservation rows from full relations."""
from collections import Counter
from fractions import Fraction as F
from math import comb
from importlib.util import module_from_spec, spec_from_file_location
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SPEC = spec_from_file_location("menu_table", ROOT / "menu.py")
menu = module_from_spec(SPEC)
SPEC.loader.exec_module(menu)
C = menu.C
UNIT = 10**12


def service(root):
    pre = root.acting
    a = len(pre.names)
    total = comb(a, 2)
    number, labelled = 0, Counter()
    for pair, count in C.orbits(pre, pre.transpositions):
        is_target = C.matching(pre, root.paid.pair, pre, pair) is not None
        if is_target:
            number += count
        row = C.R.step("local payment", pair, max(pre.names)+1)
        for part in C.split(pre.advance(row)):
            s = len(part.names)
            # Do not reserve a same-size daughter that could possibly pay immediately.
            if s != a or part.count != pre.count or not any(
                C.matching(pre, root.paid.pair, part, p) is not None
                for p, _ in C.orbits(part, part.transpositions)
            ):
                labelled[s] += count
    assert sum(s*m for s, m in labelled.items()) <= (a+4)*total
    return number, total, labelled


def table(a, row):
    # One whole subfamily of size s is reserved until it could have a ready part.
    number, total, labelled = row
    sizes = set(labelled)
    for s in list(sizes):
        sizes.update(range(s+4, a, 4))
    states = sorted(sizes)
    next_state = [states.index(s+4) if s+4 < a else -1 for s in states]
    votes = [(states.index(s), m) for s, m in labelled.items()]
    return number, total, votes, states, next_state


def cap(a, table_row, n, exact=False):
    # Price in units of 10^-12, rounding all values upwards.
    number, total, votes, sizes, nxt = table_row
    v = a+4
    value = F(1) if exact else UNIT
    H = 0
    w = [0]*(len(sizes)+1)  # w[-1] represents expiry of a reservation
    for j in range(n-1, 1, -1):
        S = v+4*j
        numerator = max(0, number*value + sum(m*w[i] for i,m in votes))
        h = F(numerator,total) if exact else -(-numerator//total)
        if not h:
            break
        H += h
        u = [(S-s)*w[i] + s*(w[nxt[i]]-h) for i,s in enumerate(sizes)]
        if exact:
            w = [F(t,S) for t in u] + [0]
            value = F((S-v)*value,S)
        else:
            w = [-(-t//S) for t in u] + [0]
            value = -(-(S-v)*value//S)
    return H if exact else F(H, UNIT)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=112)
    parser.add_argument("--cap", type=int, default=512)
    parser.add_argument("--pilot", action="store_true")
    f = parser.parse_args()
    def read(stem):
        return json.loads((ROOT/(stem+".json")).read_text())
    book = read("menu")
    shares = book if f.pilot else read("live")
    out = []
    for e in menu.candidates(f.limit):
        a, i = len(e.acting.names), e.number
        price = F(shares[i]["p" if f.pilot else "upper_share"])
        assert shares[i]["type"] == i and price <= F(book[i]["p"])
        b, t, votes = service(e)
        assert F(b,t) == F(book[i]["share"])
        tab = table(a,(b,t,votes))
        for n in (8, 21):
            assert cap(a, tab, n, True) <= cap(a, tab, n)
        high = F(0)
        first = None
        for n in range(3,f.cap+1):
            bound = price * cap(a,tab,n)
            if bound >= 1:
                first = [n,bound]
                break
            high = max(bound,high)
        out.append({"type": i, "copies_per_menu":b,"pairs":t,"reservations_per_menu":votes,
                    "live":price,"through":n-int(first is not None),"max_upper":high,"unexcluded":first})
    print(json.dumps(out, indent=2, default=str))


if __name__ == "__main__":
    main()
