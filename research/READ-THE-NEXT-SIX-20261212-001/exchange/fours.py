"""Reconstruct the first two fours and test all orders of the two triples."""
from argparse import ArgumentParser
from itertools import combinations, permutations
from pathlib import Path
import json
from decode import matrix, decode, seed, trial
from check import joint

HERE = Path(__file__).resolve().parent


def run(pilot):
    trace = json.loads((HERE.parent / "policy/results.json").read_text())["preference"][0]["trace"]
    state = seed()
    steps = [tuple(x["pair"]) for x in trace[:7]] + [(45,46)]
    for n, pair in enumerate(steps):
        state, detail = state.attempt(trial(pair,n))
        assert state, detail
    r, a, b = [tuple(range(start,stop)) for start,stop in [(41,45),(47,51),(51,57)]]
    part = r+a+b
    assert set(part) <= state.live and len(state.live)==40
    d, t = state.dd, matrix(state)
    assert decode(t) is None
    h = d.negate(state.allowed)
    local = h
    for name in sorted(state.live-set(part)):
        local = d.hide(local,name)
    mixed = lambda g: d.weight(g, range(1,len(g)))
    assert local == d.all([mixed(r), mixed(b), d.parity(part,0),
                           d.either(mixed(a), d.parity(b,0))])
    other = h
    for name in part:
        other = d.hide(other,name)
    assert h == d.both(local, other)
    num = d.count(local,part)
    assert num == 6432
    per = dict(zip(r+a,a+r))
    for x in state.live:
        for y in state.live:
            u,v = t[x][y], t[per.get(x,x)][per.get(y,y)]
            assert (u==0,2*u==1) == (v==0,2*v==1)
    raw = [t[g[0]][f[0]]*num for g,f in [(r,a),(r,b),(a,b)]]
    assert raw == [624,696,336]
    assert all(0 <= 2*v <= 1 for row in t.values() for v in row.values())
    # Pack the indicator independently in lexicographic bit order, least bit first.
    size = 1 << 14
    full = (1 << size)-1
    mask = [full // ((1 << (1 << i))+1) for i in range(14)]
    def flip(table, pair):
        for x in pair:
            k = part.index(x)
            table = ((table & mask[k]) << (1 << k)) | ((table >> (1 << k)) & mask[k])
        return table
    def missing(w):
        i,j,k = [(w>>offset)&limit for offset,limit in [(0,15),(4,15),(8,63)]]
        return (i not in (0,15) and k not in (0,63) and not w.bit_count()%2
                and (j not in (0,15) or not k.bit_count()%2))
    table = sum(1 << w for w in range(size) if missing(w))
    assert table.bit_count() == num
    zeros = [(table & mask[i] & mask[i+1] & mask[i+2] & mask[i+3]).bit_count()
             for i in (0,4)]
    assert zeros == [0,180]
    good = {p: table & flip(table,p) for p in combinations(part,2)}
    assert all(good.values())
    two = 0
    for p,q in combinations(good,2):
        if set(p).isdisjoint(q):
            assert good[p] & flip(good[p],q)
            two += 1
    assert two==3003
    answer = {"first_pairs":steps, "available":len(t), "local_missing":num,
              "raw_RA_RB_AB":list(map(int,raw)), "zero_four":zeros,
              "legal_singles":len(good),"legal_pairings":two, "trials":{}}
    for kind,g,want in [("R",r,0),("A",a,2304)]:
        pairs = list(zip(g[:3],b[:3]))
        base = table
        for p in pairs:
            base &= flip(base,p)
        assert base.bit_count() == want and joint(d,h,pairs) == bool(want)
        seq = [trial(p,n+8) for n,p in enumerate(pairs)]
        orders = []
        for order in permutations(range(3)):
            cur = state
            outcomes = []
            for i in order:
                cur,res = cur.attempt(seq[i])
                outcomes.append(res["status"])
                if cur is None:
                    break
            assert outcomes == ["written"]*2 + ["written" if want else "refused"]
            orders.append([order,outcomes])
            if pilot:
                break
        answer["trials"][kind] = dict(pairs=pairs, starts=want, orders=orders)
    return answer


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--pilot",action="store_true")
    print(json.dumps(run(parser.parse_args().pilot),indent=2))
