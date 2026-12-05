"""Read the retained old triple and the two remaining bits of an explicitly issued finalist."""
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
import gzip
import json

from pysat.solvers import Glucose4

from prior import F,HERE,Q,ROOT,bits


def source():
    path=next((ROOT/"artifacts/IMMEDIATE-JOINT-23-20261204-001").glob("*/comparisons/0001-rank-1206/actual.json"))
    data=path.read_bytes()
    assert sha256(data).hexdigest()=="953647a8bd56a78c02e753ec886cdc3eac477cf14d5c1ba1e8afa601def8ac7d"
    rec=json.loads(data)
    return tuple(map(tuple,rec["base"])),tuple(map(tuple,rec["births"]))


def project(laws, names, fixed=()):
    clauses=[c for law in laws for c in (tuple(x+1 for x in law),tuple(-x-1 for x in law))]
    models={}
    with Glucose4(bootstrap_with=clauses) as solver:
        for vals in product((0,1),repeat=len(names)):
            pins=tuple(fixed)+tuple(zip(names,vals,strict=True))
            if solver.solve(assumptions=[v+1 if b else -v-1 for v,b in pins]):
                state=sum(1<<(k-1) for k in solver.get_model() if k>0)
                assert all(len(set(bits(state,law)))>1 for law in laws)
                assert all((state>>v)&1==b for v,b in pins)
                models["".join(map(str,vals))]=hex(state)
    return models


def characterize(law, names, losses):
    """The caller supplies ordered axes and words from the issued primary stop only."""
    base,births=source()
    law=tuple(law)
    axes=tuple(names)
    i,=(i for i in range(4) if axes[i]!=Q[i])
    old,holder=Q[i],axes[i]
    retained=tuple(v for v in Q if v!=old)
    cut24=base+births[:-1]
    cut13=base[:13]+base[14:]+births
    cut23=base+births[:22]+births[23:]
    systems={"pre":base+births,"post":base+births+(law,),
             "omit24_before":cut24,"omit24":cut24+(law,),
             "omit13_before":cut13,"omit13":cut13+(law,),
             "omit23_before":cut23,"omit23":cut23+(law,)}
    observations=[]
    for lost in losses:
        compatible=tuple(w for w in F if all(w[k]==lost[k] for k in range(4) if k!=i))
        if not compatible:
            observations.append({"new_word":lost,"old_forbidden_compatible":[]})
            continue
        missing,=compatible
        fixed=tuple((v,int(missing[Q.index(v)])) for v in retained)
        table={k:project(s,(old,holder),fixed) for k,s in systems.items()}
        y=missing[i]; h=lost[i]; ybar=str(1-int(y)); hbar=str(1-int(h))
        old_sibling=missing[:i]+ybar+missing[i+1:]
        assert set(table["pre"])=={ybar+"0",ybar+"1"} and set(table["post"])=={ybar+hbar}
        per_cut={}
        for k in ("omit24","omit13"):
            rows=table[k]
            per_cut[k]={"lost_h_restored_at_forbidden_old_word":y+h in rows,
                        "bypass_at_allowed_old_word":ybar+h in rows,
                        "both_values_of_h_at_old_forbidden_word":all(y+v in rows for v in "01")}
        observations.append({"new_word":lost,"compatible_old_forbidden":missing,"old_sibling":old_sibling,
                             "retained":fixed,"table_order_dropped_then_holder":[old,holder],
                             "joint_states":table,"cut_diagnostics":per_cut})
    universe=(*Q,holder)
    all_words=["".join(w) for w in product("01",repeat=5)]
    complete={label:project(laws,universe) for label,laws in systems.items()}
    # Projecting the inherited quartet and the one proposed ternary law into
    # a fresh five-bit universe requires no other assumptions.
    naive={w for w in all_words if w[:4] not in F and len({w[universe.index(v)] for v in law})>1}
    assert set(complete["post"])==naive and len(naive)==20
    def restrict(w,names):
        return "".join(w[universe.index(v)] for v in names)
    projections={}
    for label,rows in complete.items():
        old_tab=sorted({restrict(w,Q) for w in rows})
        new_tab=sorted({restrict(w,axes) for w in rows})
        triples={str(missing):sorted({restrict(w,tuple(v for v in axes if v!=missing)) for w in rows})
                 for missing in axes}
        projections[label]={"old_quartet":old_tab,"new_quartet":new_tab,"new_proper_triples":triples}
    assert len(projections["pre"]["new_quartet"])==16
    assert all(len(t)==8 for t in projections["post"]["new_proper_triples"].values())
    assert projections["pre"]["old_quartet"]==projections["post"]["old_quartet"]
    assert len(projections["post"]["new_quartet"])==14 and all(w not in projections["post"]["new_quartet"] for w in losses)
    assert len(projections["omit23"]["old_quartet"])==16 and projections["omit23"]["new_quartet"]==projections["post"]["new_quartet"]
    return {"fixed_proposed_birth25":law,"old_order":Q,"new_order":axes,"losses":losses,
            "replaced_old_name":old,"grown_holder":holder,"sectors":observations,
            "joint_five_order":universe,"five_name_completions":complete,"projections":projections,
            "exact_composition":{"before_25_five_name_state_count":len(complete["pre"]),
                "after_25_complete_join_size":len(naive),"exact_post_join":True,
                "explanation":"When 3=22=28=x, the old quartet requires 24=x. The new law (3,24,30) then "
                    "requires 30=1-x. Eliminating 24 gives the four-name not-all-equal relation, which the full "
                    "solver confirms on exactly 14 words. Over all five names every single word satisfying the old "
                    "quartet and the new ternary law occurs after the offer.",
                "before_25_other_five_name_exclusions":sorted(w for w in all_words if w[:4] not in F and w not in complete["pre"]),
                "retaining_older_23":"In the genuine cut of 24, the previously unseen old word restores either "
                    "sign of 30. In the lower-only cut, real 23 survives and forces 30=x at each restored forbidden "
                    "word. Omitting only 23 gives a different route: although the old quartet then admits all 16 "
                    "words, its two newly allowed words already have 30=1-x. Neither can restore the new all-equal word."},
            "interpretation":"On each compatible retained triple intact old Q forces the dropped name j opposite "
                "the old forbidden value. K2 for the new post-25 quartet guarantees that triple survives with the "
                "opposite H. Both values of H were available at that very same full old quartet before 25. In a "
                "cut, both H values at the restored forbidden old quartet rule out a deterministic copy of j on "
                "that cut sector. A witness at the allowed old sibling with the lost H is a bypass."}


def write_report(name,rows):
    target=HERE/name
    data=json.dumps(rows,indent=2)+"\n"
    if target.exists() and target.read_text()!=data:
        raise ValueError("A different scientific result was already recorded")
    if not target.exists(): target.write_text(data)
    return sha256(target.read_bytes()).hexdigest()


def main():
    family=ROOT/"artifacts/REUSE-QUARTET-25-20261205-001/REUSE-QUARTET-25-20261205-001-E001_one_birth"
    results_raw=(family/"result.json").read_bytes()
    assert sha256(results_raw).hexdigest()=="b8f9c6d8fe79b01526b44d07d6704119fe3c0a0f726fb72b0fb4e8df3f2d5e19"
    summary=json.loads(results_raw)
    witness=summary["winner"]
    file=family/"finalists/rank-0834-h30-slot3-0000-raw.json.gz"
    data=file.read_bytes()
    assert sha256(data).hexdigest()=="d9daf8d2fc6d28f7123315817d6d32986bdc2b37d94d7161f5edad81b630873d"
    issued=json.loads(gzip.decompress(data))
    assert (witness["rank"],issued["knot"],issued["axes"])==(834,[3,24,30],[3,22,28,30])
    rows=characterize(issued["knot"],issued["axes"],issued["lost_by_bin"])
    reference=summary["evidence"]["readings"]
    desc=(ROOT/reference["path"]).read_bytes()
    assert sha256(desc).hexdigest()==reference["sha256"]
    arms=json.loads(gzip.decompress(desc))["arms"]
    last=arms[-1]
    assert last["rank"]==834 and last["knot"]==issued["knot"]
    rows["history_of_the_measured_holder"]={
        "introduced_at19":[15,25,30],"licensed_at21":[3,25,30],"used_at23":[5,24,30],
        "this_use":[3,24,30],"earlier_quartet_formed_at24":[5,22,28],
        "all_12_winner_readings":last["readings"],
        "counts_by_holder_over_212_scored_legal_offers":{
            str(h):dict(Counter(r["classification"] for a in arms for r in a["readings"] if r["holder"]==h))
            for h in (27,29,30)},
        "scope":"All four substitutions for each of holders 27 and 29 remained free on the winning offer. "
            "Both new-knot observations across the scored prefix involved 30. This result reuses a grown name "
            "already in 23, and the actual winning ternary law expressly contains it. It establishes a finite "
            "causally checked composition. A claim of a new downstream distinction, or production without the "
            "externally chosen offer and prospective reading, would require separate evidence."}
    print(write_report("winner.json",rows))


if __name__=="__main__":
    main()
