"""Check the exact two directed equalities on the physical original lowers."""
from heapq import heappush, heappop
from itertools import combinations
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
FAMILY = "FIFTH-JOIN-TAIL-20261206-001C"
DATA = HERE.parents[2] / "artifacts" / FAMILY / (FAMILY + "-E001_native_modules")


def distances(neighbors, source):
    best = {source: 0}
    queue = [(0,source)]
    while queue:
        cost, u = heappop(queue)
        if best[u] != cost:
            continue
        for v, step in neighbors[u].items():
            proposal = cost + step
            if proposal < best.get(v,float("inf")):
                best[v] = proposal
                heappush(queue,(proposal,v))
    return best


def check(path):
    stage = json.loads(path.read_bytes())
    colors = {}
    adjacent = [{} for _ in range(stage["lower_names"])]
    for row in stage["lower"]:
        missing = [v for v in row if v not in colors]
        used = {colors[v] for v in row if v in colors}
        colors.update(zip(missing,sorted({0,1,2}-used),strict=True))
        assert len({colors[v] for v in row})==3
        for u,v in combinations(row,2):
            adjacent[u][v] = (colors[v]-colors[u]) % 3
            adjacent[v][u] = (colors[u]-colors[v]) % 3
    d=[distances(adjacent,u) for u in range(len(adjacent))]
    x=stage["shared_original"]
    checked=0
    for left,right in combinations(stage["modules"],2):
        for u in left["original_map"]:
            if u==x:
                continue
            for v in right["original_map"]:
                if v==x:
                    continue
                for first,last in [(u,v),(v,u)]:
                    assert d[first][last]==d[first][x]+d[x][last]
                    checked+=1
    for seam in stage["separators"]:
        a,b,t = (seam[key] for key in ("exit","entry","separator"))
        for first,last in [(a,b),(b,a)]:
            via_t=adjacent[first][t]+adjacent[t][last]
            assert via_t==d[first][last]==adjacent[first][x]+adjacent[x][last]==3
    return dict(input_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                cross_constituent_directed_equalities=checked,
                certified_ties=2*len(stage["separators"]))


if __name__ == "__main__":
    result={stage:check(DATA/(stage+".json")) for stage in ["depth3","depth5"]}
    print(json.dumps(result,indent=2,sort_keys=True))
