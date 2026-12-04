"""Enumerate minimal determining input sets from the intact prefix alone.

When two intact states disagree at the output, every determining set must
contain an original name on which those states differ. Each found minimal set
blocks only its supersets. Exhaustion is an exact enumeration certificate.
"""
import argparse
import json
from pathlib import Path
from pysat.solvers import Solver
from support_check import clauses


def enumerate_supports(pre, output, *, limit=256):
    n=1+max(v for t in pre for v in t)
    a=list(range(1,n+1)); b=list(range(n+1,2*n+1))
    guards=list(range(2*n+1,2*n+28))
    formula=clauses(pre,a)+clauses(pre,b)
    for v,s in enumerate(guards):
        formula.extend([[-s,-a[v],b[v]],[-s,a[v],-b[v]]])
    supports=[]; diff_sets=[]; exhaustive=False
    with Solver(name="m22",bootstrap_with=formula) as twin, Solver(name="g4") as choices:
        for v in range(1,28):
            choices.add_clause([v,-v])
        choices.set_phases([-i for i in range(1,28)])
        def differs(sel):
            return twin.solve(assumptions=[-a[output],b[output],*(guards[v] for v in sel)])
        while len(supports)<limit:
            if not choices.solve():
                exhaustive=True
                break
            sel={x-1 for x in choices.get_model() if 0<x<=27}
            if differs(sel):
                true=set(x for x in twin.get_model() if x>0)
                diff=[v for v in range(27) if (a[v] in true)!=(b[v] in true)]
                if not diff or set(diff)&sel:
                    raise AssertionError("inconsistent determining-set oracle")
                diff_sets.append(diff)
                choices.add_clause([v+1 for v in diff])
            else:
                for v in sorted(sel):
                    if not differs(sel-{v}):
                        sel.remove(v)
                ss=sorted(sel)
                supports.append(ss)
                choices.add_clause([-(v+1) for v in ss])
    return dict(minimal_supports=sorted(supports,key=lambda x:(len(x),x)),exhaustive=exhaustive,
                distinct_pair_differences=diff_sets,limit=limit)


def run(name,birth,output):
    import off_catalogue as off
    from job import unpack,ARTIFACTS
    from starts import starts
    row=json.loads((ARTIFACTS/"candidates"/(name+".json")).read_text())
    base=starts()[row["start"]]
    born=[tuple(t) for t in unpack(row["births_zlib"],row["births_sha256"])]
    pre=base+born[:birth-1]
    found=enumerate_supports(pre,output)
    out=[]
    for s in found["minimal_supports"]:
        # The enumeration above has not read the using birth or a lower deletion.
        tab=off.support_table(pre,output,s)
        panel=off.deletion_panel(base,born[:birth-1],born[birth-1],output,s,tab)
        out.append(dict(support=s,words=tab.get("reachable"),
                        free_before=len(panel["before"])==8,allowed_after=panel["after"],
                        needed_start=panel["needed_start"]))
    return {"case":name,"birth":birth,"output":output,**found,"deletions":out}


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("case");ap.add_argument("birth",type=int);ap.add_argument("output",type=int)
    ap.add_argument("--save",type=Path,required=True)
    args=ap.parse_args()
    result=run(args.case,args.birth,args.output)
    args.save.write_text(json.dumps(result,indent=2)+"\n")
    print("exhaustive",result["exhaustive"],"minimal supports",len(result["minimal_supports"]))
    print(result["deletions"][:8])
