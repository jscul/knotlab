"""Exact original four-name exclusions, with actual single-hidden-name resolutions identified."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path

from pysat.solvers import Cadical195

from lower_supply import ARTIFACTS, naes


def direct_resolutions(roster):
    found=set()
    for a,b in combinations(map(set,roster),2):
        shared=a&b
        if len(shared)==1:
            support=a^b
            found.add(tuple(sorted(support)))
    return found


def exact(roster,labels):
    group=lambda n:n//27
    triplets=set(map(tuple,roster))
    direct=direct_resolutions(roster)
    columns={v:0 for v in labels}
    count=0
    unsat={}
    sat_calls=0
    signatures=Counter()
    with Cadical195(bootstrap_with=naes(roster)) as board:
        for panel in combinations(labels,4):
            if any(t in triplets for t in combinations(panel,3)):
                continue
            sizes=tuple(sorted(Counter(map(group,panel)).values()))
            if sizes not in ((1,1,2),(2,2)):
                continue
            for tail in range(8):
                bits=(0,tail>>2,(tail>>1)&1,tail&1)
                values=defaultdict(set)
                for n,b in zip(panel,bits):
                    values[group(n)].add(b)
                # Two groups allow a witness by giving opposite group constants and leaving the third free.
                if any(values[left]=={0} and values[right]=={1} for left in values for right in values):
                    continue
                # If one appearing group is constant, a missing group can take its complement.
                if len(values)==2 and any(len(v)==1 for v in values.values()):
                    continue
                matches=(1<<count)-1
                a=panel[0]
                for n,b in zip(panel[1:],bits[1:]):
                    diff=columns[n]^columns[a]
                    matches &= diff if b else ~diff
                if matches:
                    continue
                literals=[(v+1)*(2*b-1) for v,b in zip(panel,bits)]
                sat_calls+=1
                if not board.solve(assumptions=literals):
                    unsat[panel]="".join(map(str,bits))
                    signatures[sizes]+=1
                    break
                model=set(board.get_model())
                for n in labels:
                    if n+1 in model:
                        columns[n]|=1<<count
                count+=1
    assert direct<=set(unsat)
    return unsat,direct,{"original_rows":len(roster),"proper_four_exclusions":len(unsat),"direct_two_knot_supports":len(direct),
                        "additional_indirect_supports":len(set(unsat)-direct),"sat_queries":sat_calls,"witness_models":count,
                        "types":{str(k):v for k,v in signatures.items()}}


def run(stream,level):
    initial=json.loads((ARTIFACTS/f"growth-{stream}.json").read_bytes())
    snap,=[s for s in initial["snapshots"] if level in s["target_sizes"]]
    labels=snap["physical_name_for_original_index"]
    roster=[tuple(labels[v] for v in t) for t in snap["roster"]]
    bad,direct,counts=exact(roster,labels)
    receipt={"stream":stream,"level":level,"physical_sha256":snap["physical_roster_sha256"],"counts":counts,
             "four_name_exclusions":[[list(t),w,t in direct] for t,w in sorted(bad.items())]}
    return receipt


if __name__=="__main__":
    p=ArgumentParser()
    p.add_argument("--stream",type=int,nargs="+",required=True)
    p.add_argument("--level",type=int,nargs="+",required=True)
    p.add_argument("--out",type=Path)
    args=p.parse_args()
    rows=[run(i,n) for i in args.stream for n in args.level]
    if args.out:
        import gzip
        args.out.write_bytes(gzip.compress(json.dumps(rows,separators=(",",":")).encode(),mtime=0))
    print(json.dumps([r["counts"] for r in rows]))
