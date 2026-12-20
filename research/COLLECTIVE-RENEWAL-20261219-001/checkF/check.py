"""Small literal tests of delayed partner exchange at unchanged names."""

import argparse
import hashlib
import json
import sys
import time
from fractions import Fraction
from functools import cache
from itertools import product
from pathlib import Path


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "KEEP-BOTH-20261219-001/replayA"))
from literal_parts import count, ledger, resources, seed_check_and_state, words


def pay(state, pair, stage, trace, must_pay=True):
    issue = state.birth(pair, trace, stage)
    receipt = trace[-1]
    n = receipt["eligible"]
    directional = [Fraction(1,n*d) if issue else Fraction(0) for d in receipt["degrees"]]
    assert Fraction(receipt["price"]) == sum(directional)
    receipt["ordered_prices"] = list(map(str,directional))
    if must_pay:
        assert issue, receipt
    return issue


def prepare(mode):
    state,seed = seed_check_and_state()
    trace = []
    q = pay(state,(1,2),"seed",trace)
    p = tuple(range(3,9))
    a,b,c = [pay(state,(p[i],q[i]),"build two ordinary triples",trace) for i in range(3)]
    triples = p[3:],q[3:]
    if mode in ("ordinary","opposed","triple_double"):
        d = pay(state,(a[0],b[0]),"build mixed fives",trace)
        ordinary = a[1:],b[1:]
        donors = c,d
        guarded = None
    else:
        d,e = [pay(state,(b[i],c[i]),"build mixed fours",trace) for i in range(2)]
        ordinary = b[2:],c[2:]
        donors = d,e
        h = pay(state,a[:2],"build the old guard",trace) if mode=="guarded" else None
        guarded = (a[2:],h) if h else None
    assert len(state.factors)==1
    return state,{"twelve":seed,"steps":trace,"triples":triples,"ordinary":ordinary,
                  "donor_groups":donors,"guarded":guarded,"menu":ledger(state)}


def root_ids(state):
    return frozenset(f.root for f in state.factors)


def overlap(a,b):
    """Count a nonidentical control on the same labels as a literal product."""
    @cache
    def multiply(left,right):
        if not left or not right:
            return 0
        if left==1 or right==1:
            return max(left,right)
        if words.nodes[left][0] < words.nodes[right][0]:
            return multiply(right,left)
        name,zero,one = words.nodes[left]
        assert name > words.nodes[right][0]
        return words.node(name,multiply(zero,right),multiply(one,right))

    complete = []
    for state in (a,b):
        r = 1
        for f in state.factors:
            r = multiply(r,f.root)
        complete.append(r)
    assert a.live()==b.live()
    return count(words.intersect(*complete))


def gap(actual, rival, first, shaped, issued, layout, trace_a, trace_b):
    receipt = []
    p = layout["triples"][0]
    protected = set().union(*layout["donor_groups"])

    def common(pair, stage):
        assert set(pair).isdisjoint(protected)
        l = pay(actual,pair,stage,trace_a)
        r = pay(rival,pair,stage,trace_b)
        assert l==r
        receipt.append({"pair":pair,"issue":l,"actual":trace_a[-1],"exchanged":trace_b[-1]})
        return l

    if shaped=="ordinary":
        children = [common(issued[i:i+2],"spend two original F names") for i in (0,2,4)]
        assert actual.live().isdisjoint(issued) and rival.live().isdisjoint(issued)
        common((children[0][0],layout["ordinary"][1][1]),"use an F descendant with a source companion")
    elif shaped=="opposed":
        offered = p[1:]
        captured = []
        for state in (actual,rival):
            part = state.at(offered[0])
            captured.append({"size":len(part.names),"parity_counts":part.even_odd,"opposed_part":part.names==set(offered)})
        assert captured[0]["opposed_part"]
        assert captured[1]["opposed_part"] == (first==p[0])
        child = common(offered[::-1],"spend the opposed pair or its live counterpart")
        receipt[-1]["before_parts"] = captured
        common(child[:2],"spend from the released pair's child")
    elif shaped in ("guard_head","guard_remainder"):
        r,x = layout["guarded"]
        companion = r[0] if shaped=="guard_head" else r[1]
        child = common((issued[0],companion),"use F with a guard companion")
        common((child[0],x[1]),"use the descendant with the old guarded six")
    elif shaped=="triple_double":
        common(issued[:2],"use the first issue before trying the exchange")
    return receipt


def compare(start, layout, mode, keep_last=False, reverse_donors=False):
    p = layout["triples"][0]
    a,b = layout["ordinary"]
    if mode=="ordinary":
        x,y = a[0],b[0]
    elif mode=="opposed":
        x,y = p[0],a[0]
    elif mode in ("guard_head","guard_remainder"):
        r,h = layout["guarded"]
        x,y = (h[0] if mode=="guard_head" else r[0]),a[0]
    elif mode=="triple_double":
        x,y = p[:2]
    else:
        x,y = a[:2]
    kept,displaced = (y,x) if keep_last else (x,y)
    donors = layout["donor_groups"][::-1] if reverse_donors else layout["donor_groups"]
    final_first,substitute = [group[0] for group in donors]
    assert len({kept,displaced,final_first,substitute})==4

    actual,rival = start.copy(),start.copy()
    trace_a,trace_b = [],[]
    issued_a = pay(actual,(kept,displaced),"actual opening",trace_a)
    issued_b = pay(rival,(kept,substitute),"exchanged opening",trace_b)
    assert issued_a==issued_b
    first_counts = actual.missing(),rival.missing()
    first_payout = [trace_a[0],trace_b[0]]
    assert first_payout[0]["ordered_prices"]==first_payout[1]["ordered_prices"]
    gap_rows = gap(actual,rival,kept,mode,issued_a,layout,trace_a,trace_b)
    assert substitute in actual.live() and displaced in rival.live()
    before_close = [ledger(s) for s in (actual,rival)]
    f_remaining = [sorted(s.live()&set(issued_a)) for s in (actual,rival)]
    last_a = pay(actual,(final_first,substitute),"actual donor draw",trace_a)
    last_b = pay(rival,(final_first,displaced),"exchanged donor draw",trace_b,must_pay=False)
    expect_same = mode not in ("triple_double","four_double")

    result = {"mode":mode,"fixed_old_payer":kept,"displaced_old_payer":displaced,"reverse_donor_order":reverse_donors,
              "first_counts":first_counts,"first_prices":first_payout,"F":issued_a,"remaining_F_before_close":f_remaining,
              "gap":gap_rows,"before_close":before_close,"close":[trace_a[-1],trace_b[-1]],"rival_closed":bool(last_b)}
    if mode=="triple_double":
        assert not last_b
        assert rival.at(displaced).names=={displaced,p[2]}
        result["rival_isolated_pair"] = sorted(rival.at(displaced).names)
        return result

    assert actual.live()==rival.live() and last_a==last_b
    same = root_ids(actual)==root_ids(rival)
    assert same == expect_same
    result["identical_full_named_table"] = same
    result["final_menus"] = [ledger(s) for s in (actual,rival)]
    if same:
        assert result["final_menus"][0]==result["final_menus"][1]
        next_a = pay(actual,last_a[:2],"same next actual payment",trace_a)
        next_b = pay(rival,last_b[:2],"same next actual payment",trace_b)
        assert next_a==next_b and root_ids(actual)==root_ids(rival)
        assert trace_a[-1]==trace_b[-1]
        result["checked_common_next_draw"] = trace_a[-1]
    else:
        inter = overlap(actual,rival)
        assert inter==rival.missing()<actual.missing()
        result["intersection"] = inter
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot",action="store_true")
    args = parser.parse_args()
    start = time.monotonic()
    supplied = ((("ordinary",),"ordinary"),) if args.pilot else (
        (("ordinary","opposed","triple_double"),"ordinary"),
        (("guard_head","guard_remainder"),"guarded"),
        (("four_double",),"four_double"),
    )
    cases = []
    for modes,launch in supplied:
        initial,layout = prepare(launch)
        settings = [(False,False)] if args.pilot else list(product((False,True),repeat=2))
        trials = [compare(initial,layout,m,k,r) for m in modes for k,r in settings]
        cases.append({"launch":launch,"layout":layout,"trials":trials})
    result = {"cases":cases,"resources":resources(start),
              "registration_sha256":hashlib.sha256((Path(__file__).parents[1]/"delay.md").read_bytes()).hexdigest()}
    print(json.dumps(result,separators=(",",":")))


if __name__=="__main__":
    main()
