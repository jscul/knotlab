"""The standard A/B intervention, followed by two common joins and ten common payments."""
from collections import Counter, defaultdict
from itertools import combinations, combinations_with_replacement
from math import comb
import json

from counterexample import Decisions, seed, birth


def tape_for(ways):
    tape = []
    def pay(x, y):
        n = 9 + 6 * len(tape)
        tape.append(tuple(sorted((x, y))))
        return tuple(range(n,n + 6))
    s, t = pay(1,2), pay(3,4)
    swap = {}
    for u, way in zip((s,t),ways):
        v = pay(u[0],u[1])
        if way == "B":
            swap[u[3]], swap[v[0]] = v[0], u[3]
        pay(u[2],u[3] if way == "A" else v[0])
    one, two = pay(s[4],t[4]), pay(s[5],t[5])
    v,w = pay(5,6),pay(7,8)
    pay(v[0],w[0])
    def test(u):
        v,w = pay(u[0],u[1]),pay(u[2],u[3])
        pay(u[4],v[0])
        return u[5],w[0]
    pay(*test(two))
    probe = test(one)
    return tape,swap,probe


def main():
    worlds, tallies = [], {}
    for ways in ("AA","AB","BA","BB"):
        tape,swap,probe = tape_for(ways)
        d = Decisions()
        stage = seed(d)
        for i,pair in enumerate(tape,1):
            assert d.shares_word_after_flip(d.negate(stage.allowed),pair), (ways,i,pair)
            stage = birth(d,stage,pair)
        missing = d.negate(stage.allowed)
        assert d.shares_word_after_flip(missing,probe) == (ways != "BB")
        worlds.append((d,stage,missing,swap))
        tallies[ways] = {"tape":tape, "missing_words":d.word_count(missing,stage.live),
                         "probe_legal":ways!="BB"}
    # Group physical live names that came from the same issue in each of the four rows.
    def origin(n):
        return 0 if n <= 8 else 1+(n-9)//6
    def color(n):
        i = origin(n)
        if i in (1,3,4):
            return "S1"
        if i in (2,5,6):
            return "S2"
        return "outside"
    groups = defaultdict(list)
    for n in worlds[0][1].live:
        key = tuple(origin(sw.get(n,n)) for _,_,_,sw in worlds)
        groups[key,color(n)].append(n)
    survey = defaultdict(Counter)
    for ((_,cx),gx),((_,cy),gy) in combinations_with_replacement(groups.items(),2):
        if gx is gy:
            if len(gx)<2:
                continue
            x,y=gx[:2]
            multiplicity=comb(len(gx),2)
        else:
            x,y=gx[0],gy[0]
            multiplicity=len(gx)*len(gy)
        bits="".join(str(int(d.shares_word_after_flip(h,(sw.get(x,x),sw.get(y,y)))))
                     for d,_,h,sw in worlds)
        survey[" ".join(sorted((cx,cy)))][bits]+=multiplicity
    nlive=len(worlds[0][1].live)
    assert sum(sum(v.values()) for v in survey.values())==comb(nlive,2)
    return {"ways":tallies, "probe":probe, "live_per_history":nlive,
            "all_named_pairs":comb(nlive,2),"pair_patterns":survey}


if __name__=="__main__":
    print(json.dumps(main(),indent=2))
