"""Check the Boolean transfer and named physical uses, without factor-law updates."""

import argparse
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import sys

from suppliers import RESEARCH, offered, parts, payment_price, row


OLD = RESEARCH / "THREE-INPUTS-20261214-001/referee-R2/literal_replay.json"
TEMPLATES = {r["history"]: r for r in json.loads(OLD.read_text())["cases"][0]["histories"]}


@dataclass(frozen=True)
class Cut:
    tape: tuple = ()
    slot: int = 0
    cost: Fraction = Fraction(1)

    def issue(self, pair):
        assert offered(self.tape, pair) == "yes", (self.slot, pair)
        r = row(self.slot, tuple(pair))
        price = payment_price(self.tape, pair)
        return Cut(self.tape + (r,), self.slot + 1, self.cost * price), r.fresh

    def omit(self):
        return Cut(self.tape, self.slot + 1, self.cost)

    def legal(self, pair):
        return offered(self.tape, pair) == "yes"


def take(cut, pairs):
    for p in pairs:
        cut, fresh = cut.issue(p)
    return cut, fresh


def projection(q, high, bb):
    pairs = [(b, c) for b, c in product((0, 1), repeat=2)
             if (b or not high) and (c or not bb)]
    return {d for b, c in pairs for d in (0, 1)
            if (not d or not (b and c)) and (b ^ c ^ d ^ 1) in q}


def support(cut, q):
    """Three actual acquisitions, then the physical watch testing odd support."""
    cut, u = cut.issue(q[:2])
    cut, v = cut.issue(q[2:4])
    cut, _ = cut.issue((u[0], v[0]))
    return {0, 1} if cut.legal((q[4], u[1])) else {0}


def roots(whole):
    if not whole:
        rich, q = Cut().issue((1, 2))
        even, e = take(rich, [(3, 9), (4, 10), (5, 11), (6, 12), (7, 8)])
        return {"even": (even, e, {0}), "both": (rich, q, {0, 1})}
    replaced = {}
    for raw, record in TEMPLATES.items():
        priors = [a["pair"] for a in record["payments_in_order"]]
        swaps = {i: j for a, b in record["physical_to_baseline_swaps"] for i, j in ((a,b),(b,a))}
        adjacent = lambda a, b: [(i, i+1) for i in range(a, b, 2)]
        joining = [(64,65),(66,67),(70,71),(72,73),(68,74),
                   *adjacent(75,80), *adjacent(81,86)]
        retirement = [*adjacent(27,50), *joining, *[(i+24,j+24) for i,j in joining],
                      *adjacent(3,8)]
        pairs = [*priors, *(tuple(swaps.get(i,i) for i in p) for p in retirement), (13,14)]
        large, _ = take(Cut(), pairs)
        for action, middle in (("actual",(333,315)), ("changed",(333,334))):
            assert large.legal(middle) == (action == "changed" or raw != "BB")
            if not large.legal(middle):
                continue
            stage, _ = large.issue(middle)
            assert stage.legal((339,321)) == (raw != "BB")
            if not stage.legal((339,321)):
                continue
            stage, _ = stage.issue((339,321))
            assert stage.legal((316,327)) == (action == "changed")
            r = tuple(range(327,333))
            expected = {0} if action == "actual" else {0,1}
            assert support(stage, r) == expected
            stage, u = stage.issue(r[:2])
            stage, v = stage.issue(r[2:4])
            stage, _ = stage.issue((u[0],v[0]))
            stage, q = stage.issue(r[4:])
            replaced[raw + "/" + action] = (stage, q, expected)
    return replaced


def prep(cut, q, setting):
    cut, b = cut.issue(q[:2])
    cut, c = cut.issue(q[2:4])
    physical = dict(zip(range(9,15), c))
    for i, source_row in enumerate(TEMPLATES[setting]["payments_in_order"][1:], 1):
        pair = tuple(physical[n] for n in source_row["pair"])
        cut, fresh = cut.issue(pair)
        physical.update(zip(range(9+6*i, 15+6*i), fresh))
    cut, p = cut.issue(b[:2])
    cut, s = cut.issue(b[2:4])
    cut, t = cut.issue(p[:2])
    cut, w = cut.issue((b[4], p[2]))
    cut, j = cut.issue((t[0],w[0]))
    return cut, (s[0], p[3]), (j[0], p[4]), (q[4], c[4])


def one(cut, q, known, setting, action, retire=False):
    start = cut
    mid, high, low, watch = prep(cut, q, setting)
    assert mid.legal(watch) == (setting != "BB")
    assert mid.legal(low)
    want = projection(known, action == "H", setting == "BB")
    if action == "H" and not mid.legal(high):
        assert not want
        return None, None, set(), {"status": "refused", "prepare": str(mid.cost/start.cost)}
    if action == "omit":
        assert not retire
        changed = mid.omit()
        price = None
    else:
        changed, out = mid.issue(high if action == "H" else low)
        price = str(changed.cost/mid.cost)
        if retire:
            for a in (0,2,4):
                changed, _ = changed.issue(out[a:a+2])
    watch_after = (setting != "BB" and (action != "H" or 1 in known))
    assert changed.legal(watch) == watch_after
    end, fresh = changed.issue(q[4:6])
    assert support(end, fresh) == want
    assert not any(set(q) & p for p in parts(end.tape))
    observed = {"status": action, "watch": [mid.legal(watch), watch_after],
                "choice_price": price, "all_from_entry": str(end.cost/start.cost),
                "odd": 1 in want}
    return end, fresh, want, observed


def verify(pilot):
    counts, evidence = Counter(), {}
    for whole in ([False] if pilot else [False, True]):
        for name, (start,q,known) in roots(whole).items():
            assert support(start,q) == known
            for setting in (["AA"] if pilot else TEMPLATES):
                for action in ("H", "L", "omit"):
                    for retire in ([False] if action == "omit" else [False,True]):
                        if whole and retire:
                            continue
                        mid, d, known1, r = one(start,q,known,setting,action,retire)
                        counts["first "+r["status"]] += 1
                        key = "/".join((name, setting, action, "spent" if retire else "intact"))
                        if not whole or setting == "BB":
                            evidence[key] = {**r, "source_from_seed": str(start.cost)}
                        if mid is None or whole:
                            continue
                        for second in (["AA"] if pilot else TEMPLATES):
                            for final in (["H"] if pilot else ["H","L","omit"]):
                                _,_,_,r2 = one(mid,d,known1,second,final)
                                counts["second "+r2["status"]] += 1
                                if second == "BB" and final == "H" or (
                                        name == "even" and setting == second == "AA" and final == "H"):
                                    evidence[key+"/"+second+"/"+final] = r2
    return {"counts": dict(counts), "selected records": evidence}


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--pilot", action="store_true")
    print(json.dumps(verify(args.parse_args().pilot), indent=2))
