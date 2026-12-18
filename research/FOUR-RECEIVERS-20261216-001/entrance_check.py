"""Before the turnover test: the one-issue tables of the four-payment copy, by literal
payments from the law, and what they give when composed with the six collected sign lists.

No payment of the transfer is made on the collected state here. The composition uses one
fact proved by hand in entrance.md ("Revised before the run"): a payment between two
descendants of one issue acts on that issue's factor of the table alone.

A table is a boolean array with one axis per living name; True marks a missing word.

Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/entrance_check.py
"""
import itertools
import json
import math
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent


def pay(M, names, a, b, fresh):
    """One payment of the law: payers a, b; fresh names joined by 'odd or constant'; payers forgotten."""
    ia, ib = names.index(a), names.index(b)
    M2 = np.moveaxis(M, (ia, ib), (0, 1))
    even_payers = M2[0, 0] & M2[1, 1]      # missing at both even fillings of the payers
    odd_payers = M2[0, 1] & M2[1, 0]       # missing at both odd fillings
    q = len(fresh)
    ones = np.indices((2,) * q).reshape(q, -1).sum(0).reshape((2,) * q)
    mixed = (ones > 0) & (ones < q)
    odd = ones % 2 == 1
    rest = even_payers.ndim
    wide = even_payers.shape + (1,) * q
    lead = (1,) * rest
    # (s, y) is missing afterwards exactly when y is mixed and (s, p) was missing
    # for both payer fillings p of parity 1 + parity(y)
    N = np.where(odd.reshape(lead + odd.shape), even_payers.reshape(wide), odd_payers.reshape(wide))
    N = N & mixed.reshape(lead + mixed.shape)
    return N, [x for x in names if x not in (a, b)] + list(fresh)


def intact_six(b):
    """An intact issue of six at one setting of the other names: all 32 odd words (b = 1)
    or the 30 mixed even words (b = 0) are missing."""
    ones = np.indices((2,) * 6).reshape(6, -1).sum(0).reshape((2,) * 6)
    return (ones % 2 == b) & (ones > 0) & (ones < 6)


def copy(b, within):
    """The four-payment copy in local names 1..6; births A 7-12, B 13-18, C 19-24, D 25-30 (the output)."""
    M, names = intact_six(b), [1, 2, 3, 4, 5, 6]
    M, names = pay(M, names, 1, 2, range(7, 13))
    M, names = pay(M, names, 3, 4, range(13, 19))
    M, names = pay(M, names, 7, 8 if within else 13, range(19, 25))
    M, names = pay(M, names, 5, 6, range(25, 31))
    return M, names


def mixed_class(size, parity):
    return sum(math.comb(size, w) for w in range(1, size) if w % 2 == parity)


def one_issue(b, within):
    M, names = copy(b, within)
    if within:
        groups = {"rest of A": [9, 10, 11, 12], "B": list(range(13, 19)),
                  "C": list(range(19, 25)), "D": list(range(25, 31))}
    else:
        groups = {"rest of A": list(range(8, 13)), "rest of B": list(range(14, 19)),
                  "C": list(range(19, 25)), "D": list(range(25, 31))}
    words = np.argwhere(M)
    cols = [[names.index(x) for x in g] for g in groups.values()]
    sums = [words[:, c].sum(1) for c in cols]
    every_mixed = bool(np.all([(s > 0) & (s < len(c)) for s, c in zip(sums, cols)]))
    key = sum((s % 2) << j for j, s in enumerate(sums))
    vals, counts = np.unique(key, return_counts=True)
    vectors = {tuple((int(v) >> j) & 1 for j in range(4)): int(c) for v, c in zip(vals, counts)}
    product = every_mixed and all(
        c == math.prod(mixed_class(len(g), p) for g, p in zip(groups.values(), vec))
        for vec, c in vectors.items())
    return {"names": len(names), "missing": int(len(words)), "groups": {k: len(v) for k, v in groups.items()},
            "every group mixed": every_mixed,
            "exactly every mixed word of the listed parity vectors": bool(product),
            "vectors": sorted(vectors)}


def show(v):
    return "".join(map(str, v))


out = {"one-issue tables": {}}
pairs = {}          # (within, b) -> set of (kappa, d): total parity of the 16 companions, output sign
nvec = {}
for within in (False, True):
    for b in (0, 1):
        t = one_issue(b, within)
        vecs = t.pop("vectors")
        t["parity vectors, groups in the order listed"] = [show(v) for v in vecs]
        t["total parity over the 22 names"] = sorted({sum(v) % 2 for v in vecs})
        pairs[within, b] = {((v[0] + v[1] + v[2]) % 2, v[3]) for v in vecs}
        nvec[within, b] = len(vecs)
        t["(companions' total, output sign)"] = sorted(pairs[within, b])
        out["one-issue tables"][f"{'within' if within else 'across'}, source sign {b}"] = t

ISSUES = "UPQR"
# first history: the even lists without u = p = 1
S = [s for s in itertools.product((0, 1), repeat=4) if sum(s) % 2 == 0 and not (s[0] and s[1])]


def compose(within_on=()):
    """All (kappa list, d list) after the copy of every issue; the within choice on the issues named."""
    res = set()
    for s in S:
        opts = [sorted(pairs[(X in within_on), s[i]]) for i, X in enumerate(ISSUES)]
        for combo in itertools.product(*opts):
            res.add((tuple(k for k, _ in combo), tuple(d for _, d in combo)))
    return res


def below(a, b):
    return all(x <= y for x, y in zip(a, b))


base = compose()
outs = sorted({d for _, d in base})
comp = sorted({k for k, _ in base})
tot = sorted({tuple((a + b) % 2 for a, b in zip(k, d)) for k, d in base})
by_k = {}
for k, d in base:
    by_k.setdefault(k, set()).add(d)
remainders = {}
for k, d in base:
    remainders.setdefault(d, set()).add(k)
closure = sorted(d for d in itertools.product((0, 1), repeat=4) if any(below(d, s) for s in S))
excluded = [d for d in itertools.product((0, 1), repeat=4) if d not in outs]
minimal = [d for d in excluded if not any(e != d and below(e, d) for e in excluded)]
readable = [d for d in itertools.product((0, 1), repeat=4) if any(below(d, o) for o in outs)]
out["composition with the six collected lists (first history)"] = {
    "collected lists (u,p,q,r)": [show(s) for s in S],
    "parity vectors of the 16 groups": sum(math.prod(nvec[False, x] for x in s) for s in S),
    "pairs (companions' totals, output signs)": len(base),
    "output sign lists over all companion settings": [show(d) for d in outs],
    "they are exactly the lists below a collected list": outs == closure,
    "companions' total lists": [show(k) for k in comp],
    "companions' totals equal the output lists as a set": comp == outs,
    "totals over each issue's 22 descendants": [show(t) for t in tot],
    "totals are the collected six": tot == sorted(S),
    "most output lists at one setting of the companions' totals": max(len(v) for v in by_k.values()),
    "one total parity at each setting": all(len({sum(d) % 2 for d in v}) == 1 for v in by_k.values()),
    "at all-even companions the outputs show the collected six": sorted(by_k[(0, 0, 0, 0)]) == sorted(S),
    "minimal sets of outputs never odd together": ["".join(X for X, x in zip(ISSUES, d) if x) for d in minimal],
    "sets of outputs that sequential odd readers can all read odd":
        ["".join(X for X, x in zip(ISSUES, d) if x) or "none" for d in readable],
    "weight vectors on the four outputs (each weight 1 to 5)":
        sum(math.prod(3 if x else 2 for x in d) for d in outs),
    "distinct sets of companions' totals left by an output list": len({frozenset(v) for v in remainders.values()}),
}
ctl = {}
for X in ISSUES:
    res = compose(within_on=(X,))
    o = {d for _, d in res}
    ctl[f"within choice in the copy of {X}"] = {
        "output sign lists": len(o),
        "outputs of U and P odd together": any(d[0] and d[1] for d in o),
        "three outputs odd together": any(sum(d) >= 3 for d in o),
        "totals are still the collected six": sorted({tuple((a + b) % 2 for a, b in zip(k, d)) for k, d in res}) == sorted(S),
    }
out["controls of prediction 6, by composition"] = ctl
# second replacement: the across copy applied to the four outputs
second = set()
for k, d in base:
    opts = [sorted(pairs[False, x]) for x in d]
    for combo in itertools.product(*opts):
        second.add((k, tuple(a for a, _ in combo), tuple(b for _, b in combo)))
out["second replacement, by composition"] = {
    "triples (first companions' totals, second companions' totals, second outputs)": len(second),
    "second outputs' sign lists": sorted({show(t[2]) for t in second}),
    "same ten lists": sorted({t[2] for t in second}) == outs,
}
(HERE / "entrance_check.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
