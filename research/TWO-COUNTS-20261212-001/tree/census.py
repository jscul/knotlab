"""Breadth-first proof check. Protect every matched survivor, including inside one pattern."""
import argparse
from collections import defaultdict, Counter
import json
from math import comb
from functools import lru_cache
from trees import SEED, tree_code, measure, birth, legal
from partition import compress, row_keys, maps, actor, successor, compare_updates, val


def generators(t):
    # Orbit representatives for each successive point stabilizer generate all maps.
    keys = row_keys(t)
    for i in range(len(keys)):
        for j in range(i+1,len(keys)):
            if keys[i]!=keys[j]:
                continue
            fixed = [(h,h) for h in range(i)]+[(i,j)]
            f = next(maps(t,t,fixed),None)
            if f is not None:
                yield f


def quotient_trial_count(sizes,i,j):
    return comb(sizes[i],2) if i==j else sizes[i]*sizes[j]


def named(tape):
    remaining = [list(range(1,9))]
    out = []
    for n,(i,j) in enumerate(tape):
        out.append((remaining[i].pop(0),remaining[j].pop(0)))
        remaining.append(list(range(9+6*n,15+6*n)))
    return out


@lru_cache(maxsize=768)
def measured(state):
    return measure(state)[0]


def liftable(a,b,mapping):
    # Sufficient test only. Preserve sizes, each block and every individual incidence.
    state,g = a
    other,h = b
    if len(state[0])!=len(other[0]) or len(state[1])!=len(other[1]):
        return False
    if any(len(c)!=1 for c in g+h) or len(g)!=len(state[0]) or len(h)!=len(other[0]):
        return False
    f = {g[i][0]:h[j][0] for i,j in enumerate(mapping)}
    return sorted(tuple(sorted(f[i] for i in block)) for block in state[1])==sorted(other[1])


def compare(a,b,mapping,tally):
    s,g,t,orders = a
    v,h,z,other = b
    if liftable((s,g),(v,h),mapping):
        tally["tree_lifts"] += 1
        return None
    tally["other_maps"] += 1
    extended = compress(s,measured(s),True)[1][1]
    zextra = compress(v,measured(v),True)[1][1]
    for (i,j),label in t[1].items():
        ij = i,j
        kl = tuple(sorted((mapping[i],mapping[j])))
        assert label==z[1][kl]
        if not label or not legal(label):
            continue
        tally["marked_map_tests"] += 1
        if extended[ij]!=zextra[kl]:
            tally["unequal_extra"] += 1
        p = actor(s,g,ij)
        q = actor(v,h,kl)
        one,two = birth(s,*p),birth(v,*q)
        left = successor(s,g,ij,one,measured(one))
        right = successor(v,h,kl,two,measured(two))
        failure = compare_updates(left,right,mapping)
        if failure:
            return dict(left=named(orders+(p,)), right=named(other+(q,)), left_state=s, right_state=v,
                        source_classes=g, target_classes=h, class_map=mapping, paid_classes=[ij,kl],
                        old_counts=[extended[ij],zextra[kl]], changed=failure)
    return None


def level(front,expand):
    # A key groups potential matches only. The exact maps decide if a match exists.
    buckets = defaultdict(list)
    tally = Counter()
    next_front = {}
    for state,orders in front.values():
        values = measured(state)
        assert values
        groups,t = compress(state,values)
        cur = state,groups,t,orders
        tally["states"] += 1
        signature = tuple(sorted(row_keys(t)))
        for other in buckets[signature]:
            mapping = next(maps(t,other[2]),None)
            if mapping is not None:
                tally["equivalent_trees"] += 1
                mismatch = compare(cur,other,mapping,tally)
                if mismatch:
                    return tally,next_front,mismatch
                break
        else:
            buckets[signature].append(cur)
            tally["different_patterns"] += 1
            for mapping in generators(t):
                tally["internal_generators"] += 1
                mismatch = compare(cur,cur,mapping,tally)
                if mismatch:
                    return tally,next_front,mismatch
        for (i,j),entry in values.items():
            if not legal(entry):
                continue
            tally["legal_named"] += quotient_trial_count(state[0],i,j)
            tally["knot_pairs"] += 1
            if expand:
                child = birth(state,i,j)
                code = tree_code(child)
                if code not in next_front:
                    next_front[code] = child,orders+((i,j),)
    return tally,next_front,None


def run(depth):
    front = {tree_code(SEED):(SEED,())}
    for n in range(depth):
        tally,front,fail = level(front,n+1<depth)
        print(json.dumps(dict(into=n+1,counts=dict(tally),complete=fail is None,witness=fail)),flush=True)
        if fail:
            break


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("depth",type=int)
    run(p.parse_args().depth)
