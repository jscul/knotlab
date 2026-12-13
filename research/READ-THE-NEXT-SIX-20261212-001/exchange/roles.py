"""Exact checks of the half threshold, and a legal history with two sorts of six."""
from argparse import ArgumentParser
from itertools import combinations, permutations
from fractions import Fraction
from pathlib import Path
import json
from decode import matrix, seed, trial
from check import joint, read

HERE = Path(__file__).resolve().parent
TRACES = json.loads((HERE.parent / "policy/results.json").read_text())


def count_offers(s):
    t = matrix(s)
    via_count = {(i,j) for i,j in combinations(sorted(t),2) if 2*t[i][j]<1}
    assert all(0<=2*t[i][j]<=1 for i in t for j in t)
    offers = read(s.dd,s.allowed,{i:i for i in t})[0]
    assert offers == via_count
    return dict(names=len(t), legal=len(offers), pairs=len(t)*(len(t)-1)//2,
                largest=str(max(t[i][j] for i,j in offers)))


def saved(pilot):
    local = {}
    for row in TRACES["uniform_legal_pairs"][:1 if pilot else 4]:
        state = seed()
        audits = []
        for n,entry in enumerate(row["trace"]):
            audits.append(count_offers(state))
            state,detail = state.attempt(trial(tuple(entry["pair"]),n))
            assert state, detail
        audits.append(count_offers(state))
        local[row["tie_rule_or_seed"]] = audits
    return local


def build(pilot):
    state = seed()
    steps = []
    def spend(x,y):
        nonlocal state
        proposal = trial(tuple(sorted((x,y))),len(steps))
        state,detail = state.attempt(proposal)
        assert state, detail
        steps.append(proposal.pair)
        return proposal.output
    def odd_only(g):
        p = spend(*g[:2])
        b = spend(*g[2:4])
        c = spend(*p[:2])
        spend(g[4],p[2])
        spend(b[0],c[0])
    sixes = [tuple(range(3,9)),spend(1,2)]
    triples = []
    for _ in range(3):
        g,f = sixes.pop(0),sixes.pop(0)
        triples.extend([g[3:],f[3:]])
        for x,y in zip(g[:3],f[:3]):
            sixes.append(spend(x,y))
    for i,g in enumerate(sixes):
        odd_only(g)
        if pilot and i==1:
            return dict(births=len(steps),live=len(state.live))
    even = [spend(*tr[:2]) for tr in triples]
    odd = tuple(tr[-1] for tr in triples)
    assert len(state.live)==172 and len(steps)==41
    d = state.dd
    h = d.negate(state.allowed)
    total = d.count(h,state.live)
    reading = []
    for j,g in enumerate([odd,*even]):
        exterior = h
        for v in g:
            exterior = d.hide(exterior,v)
        local = d.weight(g,[1,3,5] if j==0 else [2,4])
        assert d.both(local,exterior) == h
        nlocal = d.count(local,g)
        diff = d.both(h,d.weight(g[:2],[1]))
        rate = Fraction(d.count(diff,state.live),total)
        assert rate == (Fraction(1,2) if j==0 else Fraction(16,30))
        reading.append(dict(names=g,missing=nlocal,pair_disagreement=str(rate)))
    return state, dict(births=len(steps),live=len(state.live),pairs=steps,groups=reading)


def compare(s,g):
    first = trial(tuple(g[:2]),41)
    cur,detail = s.attempt(first)
    assert cur,detail
    tests = [trial(tuple(p),n+42) for n,p in enumerate(zip(g[2:5],first.output[:3]))]
    d = cur.dd
    pred = joint(d,d.negate(cur.allowed),[x.pair for x in tests])
    orders = []
    for order in permutations(range(3)):
        a = cur
        statuses = []
        for n in order:
            a,res = a.attempt(tests[n])
            statuses.append(res["status"])
            if a is None:
                break
        assert statuses==["written","written","written" if pred else "refused"]
        orders.append([order,statuses])
    return dict(first=first.pair, trials=[p.pair for p in tests],joint=pred,orders=orders)


if __name__ == "__main__":
    arg = ArgumentParser()
    arg.add_argument("--pilot",action="store_true")
    arg.add_argument("--saved",action="store_true")
    args = arg.parse_args()
    if args.saved:
        result = saved(args.pilot)
    elif args.pilot:
        result = build(True)
    else:
        s, result = build(False)
        result["uses"] = [compare(s,g["names"]) for g in result["groups"][:2]]
        assert [x["joint"] for x in result["uses"]]==[True, False]
    print(json.dumps(result,indent=2))
