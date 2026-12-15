"""Literal same-slot controls after spending every earlier marked output."""

import argparse
import json

from collective_return import Cut, prep, roots, support
from suppliers import offered, parts, where


def run(kind, changed, depth):
    start, q, _ = roots(False)["even"]
    cut = start
    record, receipts, extras = [], set(), set()
    rich = False
    for i in range(depth):
        old = cut
        if kind == "short":
            cut, u = cut.issue(q[:2])
            cut, v = cut.issue(q[2:4])
            actual, rival = (u[0],v[0]), (u[0],u[1])
            watch = (q[4],u[2])
        else:
            cut, actual, _, watch = prep(cut,q,"AA")
            b6 = 14 + 6*old.slot
            rival = (b6,actual[1])
        assert offered(cut.tape,rival) == offered(cut.tape,actual) == "yes"
        assert where(cut.tape,rival[0]) == where(cut.tape,actual[0])
        extra, = set(rival) - set(actual)
        assert extra not in extras
        extras.add(extra)
        assert cut.legal(watch)
        size = len(where(cut.tape,actual[0]))
        cut, paid = cut.issue(rival if i == changed else actual)
        assert not receipts.intersection(set().union(*parts(cut.tape)))
        rich |= changed == i
        assert cut.legal(watch) == rich
        lost = not cut.legal(watch)
        actual_price = str(cut.cost/old.cost)
        for j in (0,2,4):
            cut, _ = cut.issue(paid[j:j+2])
        receipts.update(paid)
        assert not receipts.intersection(set().union(*parts(cut.tape)))
        assert cut.legal(watch) == rich
        cut, q = cut.issue(q[4:])
        assert support(cut,q) == ({0,1} if rich else {0})
        assert extras - set().union(*parts(cut.tape)) == (
            set() if changed is None or changed > i else {record[changed]["extra"]} if changed < i else {extra})
        record.append(dict(mark=i+1,changing=i==changed,extra=extra,actual=actual,rival=rival,
                           prepart=size,watch=watch,loss=lost,from_entry_through_payment=actual_price,
                           from_entry_all=str(cut.cost/old.cost)))
    return {"history_price_from_seed":str(cut.cost),"rows":record}


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--pilot",action="store_true")
    pilot = a.parse_args().pilot
    print(json.dumps({kind:{str(c):run(kind,c,2 if pilot else 4)
                            for c in ((None,0) if pilot else (None,0,1,2))}
                      for kind in ("short","collective")},indent=2))
