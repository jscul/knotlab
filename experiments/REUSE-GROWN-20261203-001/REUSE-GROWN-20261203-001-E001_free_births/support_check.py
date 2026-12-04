"""Check intrinsic determining inputs and whether the using birth removes a start state.

The two-copy test varies a single putative input while sharing all other
original names. A positive difference proves that every determining set
contains it. For the start-state check a retained full extension rules out
that lower word as a loss; an exact UNSAT query proves a loss.
"""
import argparse
import json
from pathlib import Path
from pysat.solvers import Solver
from job import ARTIFACTS, unpack
from starts import starts


def clauses(knots, mapping):
    out=[]
    for t in knots:
        v=[mapping[i] for i in t]
        out.extend([v,[-x for x in v]])
    return out


def bits(model, ids):
    true=set(i for i in model if i>0)
    return sum(1<<j for j,x in enumerate(ids) if x in true)


def study(name,birth,output,support):
    case=json.loads((ARTIFACTS/"candidates"/(name+".json")).read_text())
    history=unpack(case["births_zlib"],case["births_sha256"])
    base=starts()[case["start"]]
    pre=base+history[:birth-1]
    knot=history[birth-1]
    n=1+max(v for t in pre+[knot] for v in t)
    first=list(range(1,n+1)); second=list(range(n+1,2*n+1))
    eq=list(range(2*n+1,2*n+28))
    formula=clauses(pre,first)+clauses(pre,second)
    for v,guard in enumerate(eq):
        x,y=first[v],second[v]
        formula.extend([[-guard,-x,y],[-guard,x,-y]])
    with Solver(name="m22",bootstrap_with=formula) as s:
        opposite=[-first[output],second[output]]
        rules={}; examples={}
        determines=not s.solve(assumptions=[*opposite,*(eq[v] for v in support)])
        for v in range(27):
            varies=s.solve(assumptions=[*opposite,*eq[:v],*eq[v+1:]])
            rules[v]=varies
            if varies:
                assignment=s.get_model()
                left=bits(assignment,first); right=bits(assignment,second)
                assert ((left^right)&((1<<27)-1))==(1<<v)
                examples[v]=[hex(left),hex(right)]
    necessary=[v for v,b in rules.items() if b]
    # Try equal upper words before the birth. Block only an examined start
    # word, regardless of the many ways the other names can extend it.
    pinned=[-first[x] for x in knot]
    examined=0; lost=None; exhausted=False
    with Solver(name="m22",bootstrap_with=clauses(pre,first)) as f, Solver(name="g4",bootstrap_with=clauses(pre+[knot],first)) as g:
        while examined < 4096:
            if not f.solve(assumptions=pinned):
                exhausted=True; break
            model=bits(f.get_model(),first)
            word=[first[v] if model>>v&1 else -first[v] for v in range(27)]
            examined+=1
            if not g.solve(assumptions=word):
                lost=dict(original_names_bits=hex(model&((1<<27)-1)),before_extension=hex(model),forbidden_after=True)
                break
            f.add_clause([-lit for lit in word])
    return dict(case=name,birth=birth,output=output,support=support,support_determines=determines,
                mandatory_among_all_27=necessary,unique_minimal=determines and sorted(support)==necessary,
                paired_assignments=examples,using_knot=knot,starting_words_tried=examined,
                all_potentially_lost_start_words_exhausted=exhausted,lost_start_word=lost)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("case");ap.add_argument("birth",type=int);ap.add_argument("output",type=int)
    ap.add_argument("support",type=int,nargs="+");ap.add_argument("--save",type=Path,required=True)
    args=ap.parse_args()
    result=study(args.case,args.birth,args.output,args.support)
    args.save.write_text(json.dumps(result,indent=2)+"\n")
    print({k:v for k,v in result.items() if k not in {"paired_assignments"}})
