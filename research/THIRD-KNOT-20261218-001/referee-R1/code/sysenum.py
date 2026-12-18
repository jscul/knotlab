"""(a-sys) by the referee: connected labelled systems on k knots, each spent name with 2 or 3 distinct holders, each knot
holding 1..maxdeg spent names, at least one name with three holders; the rest of each knot's 8 places are its own
available names.  Group by labelled hank data (reading 1: the author's; reading 2: cut names carry their holder sets),
compare tables name for name (as functions of the own counts)."""
import sys, json, itertools, hashlib, time, random
from collections import defaultdict
import networkx as nx
import numpy as np
from eng import System

def enum(k, maxdeg):
    edges = [e for r in (2, 3) for e in itertools.combinations(range(k), r)]
    out = []
    def rec(i, deg, chosen):
        if i == len(edges):
            if min(deg) >= 1 and any(len(e) == 3 for e in chosen):
                G = nx.Graph(); G.add_nodes_from(range(k))
                for e in chosen:
                    for a in e:
                        for b in e:
                            if a < b: G.add_edge(a, b)
                if nx.is_connected(G):
                    out.append(list(chosen))
            return
        e = edges[i]
        m = 0
        while True:
            rec(i + 1, deg, chosen + [e] * m)
            m += 1
            if any(deg[a] + m > maxdeg for a in e):
                break
            # deg updated lazily
        return
    # implement degree accounting properly
    out = []
    def rec2(i, deg, chosen):
        if i == len(edges):
            if min(deg) >= 1 and any(len(e) == 3 for e in chosen):
                G = nx.Graph(); G.add_nodes_from(range(k))
                for e in chosen:
                    for a in e:
                        for b in e:
                            if a < b: G.add_edge(a, b)
                if nx.is_connected(G):
                    out.append(list(chosen))
            return
        e = edges[i]
        m = 0
        d = list(deg)
        while True:
            rec2(i + 1, d, chosen + [e] * m)
            m += 1
            d = list(d)
            for a in e:
                d[a] += 1
            if any(d[a] > maxdeg for a in e):
                break
    rec2(0, [0] * k, [])
    return out

def build(k, hedges):
    knots = [[] for _ in range(k)]
    spent = set()
    nm = 1000
    for e in hedges:
        for a in e:
            knots[a].append(nm)
        spent.add(nm); nm += 1
    for v in range(k):
        while len(knots[v]) < 8:
            knots[v].append(100 * (v + 1) + len(knots[v]))
    return System(knots, spent)

if __name__ == '__main__':
    k = int(sys.argv[1]); maxdeg = int(sys.argv[2])
    sample = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    t0 = time.time()
    allsys = enum(k, maxdeg)
    n_all = len(allsys)
    if sample:
        random.Random(seed).shuffle(allsys)
        allsys = allsys[:sample]
    groups = {1: defaultdict(list), 2: defaultdict(list)}
    tri_only = {1: defaultdict(list), 2: defaultdict(list)}
    for hed in allsys:
        s = build(k, hed)
        tk = hashlib.sha1(s.missing().tobytes() + repr(s.shape).encode()).hexdigest()
        for r in (1, 2):
            hk = s.hank_key(r)[0]  # available names are each knot's own; equal degrees follow from block labels
            key = (hk, tuple(s.m))
            groups[r][key].append((tk, hed))
            if all(len(e) == 3 for e in hed):
                tri_only[r][key].append((tk, hed))
    res = dict(k=k, maxdeg=maxdeg, systems_total=n_all, systems_run=len(allsys), sample_seed=seed if sample else None,
               seconds=round(time.time() - t0, 1))
    for r in (1, 2):
        for name, G in (('all', groups[r]), ('three_holder_only', tri_only[r])):
            multi = [v for v in G.values() if len(v) >= 2]
            sep = [v for v in multi if len({t for t, _ in v}) >= 2]
            res[f'r{r}_{name}'] = dict(groups=len(G), multi=len(multi), separating=len(sep),
                                     example=[h for _, h in sep[0]][:2] if sep else None)
    print(json.dumps(res))
