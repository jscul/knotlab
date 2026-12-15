"""Test a shortcut fixed before the intervening draw by literal projection."""
import sys
from fractions import Fraction
from itertools import combinations
from collections import defaultdict, Counter
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "RENEWED-USE-20261214-001/replay"))
from check import Decisions, seed, pay, menu, OPEN, FIRST, SECOND, THIRD, RESERVE

RIVAL = (27, 75)
OLDER = (18, 27)
WATCH = (6, 19)
T = (37, 38)
OPENINGS = (FIRST, (35, 41), (35, 46), (35, 51))


def status(m, pair):
    a, b = pair
    if a not in m or b not in m:
        return "missing"
    return "open" if a in m[b] else "refused"


def cost(m, pair):
    assert status(m, pair) == "open"
    return Fraction(2, len(m) * (len(m[pair[0]]) - 1))


def step(d, stage, m, pair):
    p = status(m, pair)
    if p != "open":
        return None, None, {"pair": pair, "status": p}
    after = pay(d, stage, pair)
    n = menu(d, after)
    split = len({n[x] for x in m[pair[0]].difference(pair)}) > 1
    watch = status(n, WATCH)
    if watch != "missing":
        assert (watch == "open") == d.shares_word_after_flip(d.negate(after.allowed), WATCH)
    return after, n, dict(pair=pair, status="paid", split=split, watch=watch,
                          parts=sorted(map(len, set(n.values()))), price=str(cost(m, pair)))


def setup(first):
    d = Decisions()
    a = seed(d)
    for p in OPEN:
        a = pay(d, a, p)
    m = menu(d, a)
    assert len(m) == 56 and len(set(m.values())) == 1
    a, m, one = step(d, a, m, first)
    b, n, two = step(d, a, m, SECOND)
    c, k, substitute = step(d, a, m, OLDER)
    return d, b, n, c, k, [one, two, substitute]


def observe(d, b, n, c, k, rec, i):
    out = {}
    def answer(s):
        return out | {"outcome": s}
    if rec[0]["split"] or n is None or k is None or rec[2]["split"]:
        return answer("entry failed")
    if status(n, i) != "open":
        return answer("intervention " + status(n, i))
    if set(i) & RESERVE:
        return answer("reserve spent")
    a, m, out["intervention"] = step(d, b, n, i)
    if status(m, WATCH) == "missing" or status(m, THIRD) == "missing":
        return answer("final inputs missing")
    if status(m, WATCH) != "open":
        return answer("watch lost earlier")
    _, _, trial = step(d, a, m, THIRD)
    out["last"] = trial
    if trial["status"] != "paid":
        return answer("last proposal refused")
    if trial["watch"] != "refused":
        return answer("watch kept")
    _, _, rival = step(d, a, m, RIVAL)
    out["rival"] = rival
    if rival["status"] != "paid" or rival["split"]:
        return answer("older rival unavailable or separates")
    r, v, sub = step(d, c, k, i)
    out["changed_intervention"] = sub
    if v is None:
        return answer("changed intervention " + sub["status"])
    if sub["watch"] != "open":
        return answer("changed watch lost earlier")
    _, _, sublast = step(d, r, v, THIRD)
    out["changed_last"] = sublast
    if sublast["status"] != "paid":
        return answer("changed proposal refused")
    if sublast["watch"] != "open":
        return answer("changed watch lost")
    out["conditional"] = str(cost(n, i) * cost(m, THIRD))
    return answer("scored")


def classes(m):
    # Each permutation fixes spent names, every marked proposal and the
    # three comparison openings. Surviving names of one issuer occur only there.
    fixed = set(WATCH + THIRD + RIVAL + T + SECOND + FIRST + (41, 46, 51))
    def role(x):
        return -x if x in fixed else max(0, (x - 3) // 6)
    groups = defaultdict(list)
    for i in combinations(sorted(m), 2):
        if status(m, i) == "open":
            groups[tuple(sorted(map(role, i)))].append(i)
    return list(groups.values())


def run(first, pilot=False):
    t = setup(first)
    m, prefix = t[2], t[-1]
    assert prefix[1]["split"] == (first == FIRST)
    assert not prefix[0]["split"] and not prefix[2]["split"]
    groups = classes(m)
    mass = Fraction()
    total = Fraction()
    positive = {}
    counts = Counter()
    sample = {}
    for j, block in enumerate(groups):
        if pilot and block[0] != T and j % 10:
            continue
        if j % 6 == 0 and j:
            t = setup(first)
        i = block[0]
        result = observe(*t, i)
        counts[result["outcome"]] += len(block)
        mass += len(block) * cost(m, i)
        if result["outcome"] == "scored":
            w = Fraction(result["conditional"])
            total += len(block) * w
            positive.update(dict.fromkeys(block, w))
        if i == T or i in [(41, 42), (42, 43), (41, 46), (46, 51)]:
            sample[str(i)] = result
    if not pilot:
        assert mass == 1 and T in positive
    return positive, dict(first=first, prefix=prefix, classes=len(groups), intervening_pairs_by_outcome=counts,
                          conditional=str(total), full=str(total / (1540*1770)), sample=sample)


def report(pilot=False):
    rows, wins = [], {}
    for first in OPENINGS:
        wins[first], row = run(first, pilot)
        rows.append(row)
    if pilot:
        return rows
    full = set(wins[FIRST])
    assert wins[FIRST][T] == 63 * wins[OPENINGS[1]][T]
    compared = []
    for first in OPENINGS[1:]:
        v = wins[first]
        lost = full - v.keys()
        compared.append(dict(first=first, either=len(full | v.keys()), both=len(full & v.keys()),
                             only_changed=len(v.keys()-full), only_actual=len(lost),
                             spent_only=sum(bool(set(first)&set(p)) for p in lost),
                             otherwise_failed=sorted(p for p in lost if set(first).isdisjoint(p))[:10],
                             common_actual_price=str(sum(wins[FIRST][i] for i in full & v.keys())),
                             common_changed_price=str(sum(v[i] for i in full & v.keys()))))
    cover = next(subset for size in range(1,4) for subset in combinations(OPENINGS[1:],size)
                 if full <= set().union(*(wins[s].keys() for s in subset)))
    start = set(range(1,81)).difference(*OPEN)
    fixed = start.difference(RESERVE, SECOND, THIRD, WATCH, *full)
    candidates = []
    for first in combinations(sorted(fixed), 2):
        if first == FIRST:
            continue
        t = setup(first)
        if t[-1][1].get("split", True):
            candidates.append(dict(first=first, fail="second separation" if t[-1][1]["status"] == "paid" else t[-1][1]["status"],
                                   prefix=t[-1]))
            continue
        for j, i in enumerate([T] + sorted(full - {T})):
            if j and j % 6 == 0:
                t = setup(first)
            value = observe(*t, i)
            if value["outcome"] != "scored":
                candidates.append(dict(first=first, fail=value["outcome"], counterexample=i))
                break
        else:
            candidates.append(dict(first=first, covers=True))
    assert all(r["fail"] == "second separation" for r in candidates)
    a, b = OPENINGS[:2]
    premium = sum(wins[a].values()) - sum(wins[b].values())
    part = wins[a][T] - wins[b][T]
    assert 0 < premium < part and len(cover) == 3
    return dict(preamble=OPEN, watch=WATCH, last=THIRD, cases=rows, common=compared,
                actual_less_cross=dict(full_last_two=str(premium), from_T=str(part),
                                       all_other_draws=str(premium - part)),
                cover=cover, fixed_inputs_left=sorted(fixed), fixed_trials=candidates)


if __name__ == "__main__":
    print(json.dumps(report("--pilot" in sys.argv), indent=2))
