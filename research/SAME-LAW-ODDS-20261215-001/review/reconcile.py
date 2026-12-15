"""After the frozen runs, reconcile full tables and transitions. No digest decides identity."""
import json
import sys
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
from math import comb, prod
from pathlib import Path

here = Path(__file__).resolve().parents[1]
second = here / "independent"
ticket = here.name+"B"
run = here.parents[1]/"artifacts"/ticket/(ticket+"-E001_four_meetings")/"run"
sys.path.insert(0, str(second))
from relation import canonical_relation, law_list, named_pairs, project, strides
from readings import exact_reading, read_table, role_key, signatures


def code_groups(sizes):
    return [range(sum(sizes[:j]), sum(sizes[:j+1])) for j in range(len(sizes))]


def decode_relation(row):
    # Producer stores the first weight as the low digit. Independent order uses it last.
    sizes, data = row["relation"]
    table = bytes.fromhex(data)
    assert len(table) == (prod(n+1 for n in sizes)+7)//8
    arr = bytearray(prod(n+1 for n in sizes))
    mass = 0
    steps = strides(sizes)
    for i, unit in enumerate(table):
        while unit:
            b = unit & -unit
            unit -= b
            num = 8*i + b.bit_length()-1
            index, ways = 0, 1
            for n, step in zip(sizes, steps):
                num, v = divmod(num, n+1)
                index += v*step
                ways *= comb(n, v)
            assert num == 0 and not arr[index]
            arr[index] = 1
            mass += ways
    assert mass == row["missing"]
    return canonical_relation(code_groups(sizes), bytes(arr))[0]


def decode_reading(row):
    sizes, bits = row["reading"]
    keys = sorted({role_key(k, ids) for k in range(3)
                   for ids in product(range(len(sizes)), repeat=k+2)
                   if all(ids.count(i) <= n for i,n in enumerate(sizes))})
    assert set(bits) <= {"0","1"} and len(keys) <= 210
    answers = {k:v=="1" for k,v in zip(keys,bits,strict=True)}
    return exact_reading(code_groups(sizes),answers)[0]


def compare_level(r, f, n, cell, independently, prices, incoming):
    seen = {}
    for entry in independently["representatives"]:
        assert len(entry["history"]) == n
        code, _ = canonical_relation(*project(r,f,entry["history"]))
        shape, table = code
        assert code not in seen
        assert sha256(bytes(shape)+b"|"+table).hexdigest() == entry["relation_digest"]
        seen[code] = entry
    entries = cell["classes"]
    assert len(entries) == len(seen) == independently["relation_classes"]
    assert cell["paths"] == independently["named_histories"] == sum(x["paths"] for x in entries)
    assert incoming == Counter({j:x["paths"] for j,x in enumerate(entries)})
    assert len(entries) == cell["readings"] == independently["reading_classes"]
    assert not independently["matches"] and not cell["matches"] and not prices["targets"]
    code_list, totals, transitions = [], [], []
    for x in entries:
        h = x["history"]
        assert len(h) == n
        (shape, table), groups = canonical_relation(*project(r,f,h))
        key = (shape,table)
        record = seen.pop(key)
        assert decode_relation(x) == key
        assert sum(shape) == r+n*(r-4) and record["named_histories"] == x["paths"]
        answers = read_table(shape,table)
        assert decode_reading(x) == exact_reading(groups,answers)[0]
        prof = signatures(shape,answers)
        assert sorted(Counter(prof).items()) == [(tuple(v[:4]),v[4]) for v in record["indexed_profile"]]
        s,shared,singly,disjoint = map(sum,zip(*prof))
        a,b,c = x["totals"]
        assert (2*a,b,2*b,4*c) == (s,shared,singly,disjoint)
        assert n == 0 or x["offered"] == a
        code_list.append(key)
        totals.append((a,b,c))
        transitions.extend((x,pair,ways,j) for pair,ways,j in x["steps"])
        if n == 4:
            assert not x["steps"]
    assert not seen
    assert len(totals) == len({(b,c) for a,b,c in totals}) == len({(a,c) for a,b,c in totals})
    stopped = sum(x["paths"] for x in entries if not x["offered"])
    m = len(entries)
    assert prices == dict(r=r,F=list(f),rank=n,states=m,readings=m,aggregate_patterns=m,
                          pairs=comb(m,2),paths=cell["paths"],stopped=stopped,targets=[])
    return code_list, totals, transitions


def check_law(r,f,primary,alternate,prices,depth):
    incoming = Counter({0:1})
    stats = Counter()
    ties = Counter()
    wanted = None
    for n in range(depth+1):
        k = r,f,n
        cell = primary[k]
        codes, totals, steps = compare_level(*k,cell,alternate[k],prices[k],incoming)
        if wanted is not None:
            assert all(want == codes[j] for want,j in wanted)
        for x,y in combinations(totals,2):
            ties["compared"] += 1
            ties["I_total"] += int(sum(x[1:])==sum(y[1:]))
            for t in ("0","1","2","01","02","12"):
                ties[t] += int(all(x[int(i)]==y[int(i)] for i in t))
        stats.update(cells=1, representatives=len(codes), steps=len(steps))
        incoming = Counter()
        wanted = []
        if n == depth:
            break
        for x in cell["classes"]:
            actual = {}
            groups,_ = project(r,f,x["history"])
            for pair,ways in named_pairs(groups):
                g,table = project(r,f,x["history"]+[pair])
                if any(table):
                    actual[tuple(sorted(pair))] = (ways,canonical_relation(g,table)[0])
            assert x["offered"] == sum(v[0] for v in actual.values())
            for p,num,j in x["steps"]:
                w,code = actual.pop(tuple(sorted(p)))
                assert w == num and j >= 0
                wanted.append((code,j))
                incoming[j] += x["paths"]*num
            assert not actual
    return stats,ties


def main(depth):
    for line in (second/"freeze.sha256").read_text().splitlines():
        dig,name = line.split()
        assert sha256((second/name).read_bytes()).hexdigest()==dig
    def read(lines,r="r",f="F"):
        out = {(c[r],tuple(c[f]),c["rank"]):c for c in lines}
        assert len(out)==len(lines)==215
        return out
    a = read(list(map(json.loads,(run/"levels.jsonl").read_text().splitlines())))
    b = read(list(map(json.loads,(second/"census.jsonl").read_text().splitlines())),"width","forbidden")
    c = read(json.loads((run/"comparison.json").read_text()))
    assert set(a)==set(b)==set(c)=={(r,f,n) for r,f in law_list() for n in range(5)}
    stats,ties = Counter(),Counter()
    for r,f in law_list():
        delta,diff = check_law(r,f,a,b,c,depth)
        stats.update(delta)
        ties.update(diff)
    # Verify that erroneous incoming counts, false bits and fabricated empty cells fail.
    k = 6,(2,4),2
    for field in ("paths","answer","empty"):
        bad = json.loads(json.dumps(a[k]))
        x = bad["classes"][0]
        if field=="paths":
            x["paths"] += 1
        elif field=="answer":
            x["reading"][1] = str(1-int(x["reading"][1][0]))+x["reading"][1][1:]
        else:
            bad.update(classes=[],readings=0,paths=0)
        try:
            check_law(*k[:2],{**a,k:bad},b,c,2)
        except AssertionError:
            continue
        raise AssertionError("failed to detect "+field)
    print(json.dumps(dict(depth=depth,counts=stats,ties=ties,rejected=["paths","answer","empty"]),
                     indent=2,sort_keys=True))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions are required")
    main(3 if sys.argv[1:] == ["--pilot"] else 4)
