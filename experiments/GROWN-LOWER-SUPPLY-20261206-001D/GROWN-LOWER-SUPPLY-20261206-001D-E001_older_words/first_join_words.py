"""The complete standalone five-letter table of a registered first join, for every leaf ordering."""

from argparse import ArgumentParser
from collections import Counter
import gzip
from itertools import product
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Minisat22


def clause(v, bit):
    return v+1 if bit else -(v+1)


def nae(*values):
    return len(set(values)) > 1


def prove_local_table():
    for original in product((0,1), repeat=4):
        for order in ((0,1,2,3), (2,3,0,1)):
            x,y,u,v=(original[k] for k in order)
            for contact in (x,y):
                before,after=set(),set()
                for a,b,o in product((0,1), repeat=3):
                    if nae(x,y,a) and nae(u,v,b) and nae(contact,a,o):
                        before.add(o)
                        if nae(a,o,b):
                            after.add(o)
                assert before == {0,1} and after == set(original)


def leaf_check(leaf, old, sign, board, cache):
    axes=tuple(leaf["public"])+tuple(f["measured"] for f in leaf["feeds"])
    feeds=tuple(v for f in leaf["feeds"] for v in (f["measured"],f["hidden"]))
    target=tuple(old[v] for v in axes)+(sign,)
    expected={target,tuple(1-x for x in target)}
    key=(axes,feeds,target)
    if key in cache:
        return cache[key]
    for values in product((0,1),repeat=len(axes)):
        pins=[clause(v,b) for v,b in zip(axes,values,strict=True)]
        if not board.solve(assumptions=pins):
            result={"stage":"first_join_original_projection", "axes":axes, "word":values}
            break
        for output in (0,1):
            word=values+(output,)
            allowed=any(board.solve(assumptions=[*pins,clause(v,output)]) for v in set(feeds))
            if allowed != (word not in expected):
                result={"stage":"first_join_after_table","original_axes":axes,"feeders":feeds,"word":word,"allowed":allowed}
                break
        else:
            continue
        break
    else:
        result={"stage":"first_join_intact_table_passes"}
    cache[key]=result
    return result


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--folder",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--limit",type=int,default=0)
    args=parser.parse_args()
    prove_local_table()
    values={};summary={};solvers={};caches={}
    start=perf_counter()
    for f in sorted(args.folder.glob("sample_distance_stream-*-full-*.json.gz"))[:args.limit or None]:
        doc=json.loads(gzip.decompress(f.read_bytes()))
        cell=doc["roster_id"]
        if cell not in solvers:
            solvers[cell]=Minisat22(bootstrap_with=[[clause(v,b) for v in knot] for knot in doc["base"] for b in (0,1)])
            caches[cell]={};summary[cell]=Counter()
        row,=doc["passing_candidates"]
        fails=[]
        for i,p in enumerate(row["parents"]):
            old=dict(p["old_original_pins"])
            for j,leaf in enumerate(p["first_joins"]):
                result=leaf_check(leaf,old,p["output_value_at_canonical_signed_pins"],solvers[cell],caches[cell])
                if result["stage"]!="first_join_intact_table_passes":
                    fails.append({"parent":i,"first_join":j,**result})
        values[f.name]=fails
        summary[cell]["refused" if fails else "all_four_unrestricted"]+=1
    for solver in solvers.values():
        solver.delete()
    d={"cells":summary,"rows":len(values),"elapsed_seconds":perf_counter()-start,"by_file":values}
    args.output.write_bytes(gzip.compress((json.dumps(d,separators=(",",":"))+"\n").encode(),mtime=0))
    print(json.dumps({k:v for k,v in d.items() if k!="by_file"}))


if __name__=="__main__":
    main()
