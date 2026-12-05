"""Exact unpinned projections of the one sealed winning law, with independent erasure."""
from hashlib import sha256
from itertools import combinations, product
import json
import os
from pathlib import Path
import subprocess
import sys

from pysat.solvers import Cadical195, Glucose4

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = "IMMEDIATE-JOINT-23-20261204-001"
RECEIPT = ROOT / "artifacts" / TICKET / (TICKET+"-E001_one_birth") / "comparisons/0001-rank-1206/actual.json"
EXPECTED = "953647a8bd56a78c02e753ec886cdc3eac477cf14d5c1ba1e8afa601def8ac7d"
FIVE = (3, 6, 22, 28, 24)
FOUR = (3, 22, 28, 24)
PINS = (3, 6, 22)


def clauses(laws):
    for law in laws:
        lits = [v+1 for v in law]
        yield lits
        yield [-x for x in lits]


def cube(names, word):
    return [(v+1 if b=="1" else -v-1) for v,b in zip(names,word,strict=True)]


def words(width):
    return ["".join(x) for x in product("01",repeat=width)]


def word(state, names):
    return "".join(str((state>>v)&1) for v in names)


def project(laws, names):
    """Use one solver to find a literal completion per word, a second to enumerate independently."""
    models = {}
    with Glucose4(bootstrap_with=clauses(laws)) as solver:
        for val in words(len(names)):
            if solver.solve(assumptions=cube(names,val)):
                state = sum(1<<(x-1) for x in solver.get_model() if x>0)
                assert word(state,names)==val and all(len(set(word(state,k)))>1 for k in laws)
                models[val] = hex(state)
    found = set()
    with Cadical195(bootstrap_with=clauses(laws)) as independent:
        while independent.solve():
            state = sum(1<<(x-1) for x in independent.get_model() if x>0)
            val=word(state,names)
            assert val not in found
            found.add(val)
            independent.add_clause([-x for x in cube(names,val)])
    assert found==set(models)
    return models


def forget(names, allowed, keep):
    ix=tuple(names.index(v) for v in keep)
    return sorted({"".join(w[i] for i in ix) for w in allowed})


def canonical(names,allowed):
    excluded=sorted(set(words(len(names)))-set(allowed))
    labels=tuple(f"x{i}" for i in names)
    cnf="; ".join(" ".join(("" if b=="0" else "-")+v for v,b in zip(labels,w,strict=True))
                 for w in excluded) or (labels[0]+" -"+labels[0])
    args=["-B","-m","knotlab","check","--cnf",cnf,"--loops",*labels[:-1],"--contact",labels[-1],
          "--erasure","forgetting","--json"]
    run=subprocess.run([sys.executable,*args],cwd=ROOT,env={**os.environ,"PYTHONPATH":str(ROOT/"tools")},
                       check=True,text=True,capture_output=True)
    answer=json.loads(run.stdout)
    assert tuple(answer["allowed"])==tuple(sorted(allowed))
    return {"cnf":cnf,**answer}


def independent_pin_rows(subset,tables):
    rows=[]
    for primary,missing in (("010","01"),("101","10")):
        fixed="".join(primary[PINS.index(v)] for v in subset)
        counts={}
        for name,tab in tables.items():
            obs={w[-2:] for w in tab if "".join(w[FIVE.index(i)] for i in subset)==fixed}
            counts[name]=sorted(obs)
        rows.append({"assign":fixed,"lost_target_pair":missing,"actual_allowed_pairs":counts,
                     "new_loss":missing in counts["actual23"] and missing not in counts["actual24"],
                     "restoration_in_both_actual_cuts":all(missing in counts[name] for name in ("omit23","omit13"))})
    return {"pins":subset,"two_signed_rows":rows,"signed_loss_on_both":all(r["new_loss"] for r in rows)}


def source_witnesses(laws):
    masks=project(laws,(3,6,22,30))
    cases=[]
    for a,b in (("00","1"),("11","0")):
        vals={str(v):next(({"state":h,"original_three_pins":k[:3]} for k,h in masks.items()
                           if k[0]+k[2]==a and k[-1]==str(v)),None) for v in (0,1)}
        assert all(vals.values())
        fixed=a[0]+b+a[1]
        still=[k[-1] for k in masks if k[:3]==fixed]
        assert still==[b]
        cases.append({"raw_pins_3_22":a,"source30_complete_states":vals,
                      "historical_three_pins":fixed,"historical_sign":b})
    return cases


def single_source_omission(base,births):
    # The reference remains intact through 21 and shares only (3,6,22). Both pin
    # patterns have certified reference states, so its joint presence gives exactly
    # these raw projections on each licensed pattern.
    context=base+births[:20]+births[21:23]
    intact=base+births[:21]
    reference_rows=project(intact,PINS+(30,))
    out={}
    for age,laws in ((23,context),(24,context+births[23:24])):
        four=project(laws,FOUR)
        pair_table=project(laws,PINS+(28,24))
        physical=project(laws,PINS+(30,))
        signed=[]
        for pat,t in (("010","1"),("101","0")):
            licensed={k[-1]:h for k,h in reference_rows.items() if k[:3]==pat}
            assert set(licensed)=={t}
            pair={k[3:]:v for k,v in pair_table.items() if k[:3]==pat}
            holder={k[3:]:v for k,v in physical.items() if k[:3]==pat}
            signed.append({"fixed_3_6_22":pat,"intact_reference_30_and_full_state":licensed,
                           "raw_30_and_full_states":holder,"allowed_28_24_and_full_states":pair})
        out[str(age)]={"unrestricted_quartet":sorted(four),"missing":sorted(set(words(4))-set(four)),
                       "signed":signed}
    assert out["23"]["missing"]==[] and out["24"]["missing"]==["0001","1110"]
    assert [list(r["allowed_28_24_and_full_states"]) for r in out["24"]["signed"]]==[
        ["00","10","11"],["00","01","11"]]
    upstream={}
    for age in (22,23):
        laws=base+births[:20]+births[21:age]
        table=project(laws,PINS+(5,24,30))
        rows=[]
        for pat,t in (("010","1"),("101","0")):
            allowed=sorted({w[3:5] for w in table if w[:3]==pat})
            equal={w[-1]:st for w,st in table.items() if w[:5]==pat+t*2}
            assert set(equal)==({t} if age==22 else set())
            assert allowed==(words(2) if age==22 else [w for w in words(2) if w!=t*2])
            rows.append({"pins":pat,"licensed_intact_t":t,"allowed_raw_5_24":allowed,
                         "raw_30_and_full_states_given_5_24_both_t":equal})
        upstream[str(age)]=rows
    return {"only_omitted_law":births[20],"otherwise_retained_through_exact_endpoint":out,
            "upstream_5_24_choices_at_22_23":upstream,
            "persistence":"With only birth 21 omitted, birth 23 already excludes 5=24=t on each original "
            "pin pattern. Adding further constraints cannot restore either excluded choice in that same cut."}


def earlier_conditional_route(base,births):
    # The candidate fixes 5 opposite to 22 on the particular lost 28 value.
    # Use only the earlier real laws to test the other names under that condition.
    inputs=(3,22,28,24,5)
    through18=project(base+births[:18],inputs+(15,25))
    through19=project(base+births[:19],inputs+(30,))
    rows=[]
    for x in ("0","1"):
        opposite=str(1-int(x))
        condition=x*3+opposite*2
        v18={k[-2:]:v for k,v in through18.items() if k[:-2]==condition}
        v19={k[-1]:v for k,v in through19.items() if k[:-1]==condition}
        assert set(v18)=={x*2} and set(v19)=={opposite}
        rows.append({"x":x,"condition_in_order_3_22_28_24_5":condition,
                     "allowed_15_25_after18_with_raw_state":v18,"allowed_30_after19_with_raw_state":v19})
    # Ascending law inclusion suffices here: the final two old laws, 23 and 24,
    # already exclude both four-name words after the birth-19 prefix.
    subset=base+births[:19]+(births[22],births[23])
    present=project(subset,FOUR)
    absent=sorted(set(words(4))-set(present))
    assert absent==["0001","1110"] and births[18]==(15,25,30)
    return {"conditional_assignments":rows,"actual_laws_appended_to_prefix19":[births[22],births[23]],
            "absent_quartet_words_with_just_prefix19_and_23_24":absent,
            "deduction":"If 3=22=28=x and 24 is opposite to x, birth 24 requires 5 also opposite to x. "
            "The retained prefix through 18 then forces 15=25=x on those five actual values. "
            "Birth 19 forces 30 opposite to x, which makes birth 23 all equal. The argument leaves 6 free. "
            "This is sufficiency of a subsystem of the actual prefix; it does not test which paid offers could have grown with omissions."}


def all_equal_pin_certificate(base,births):
    # The second explanation is for the exact extension 3=6=22=28=0,24=1.
    # Globally complement each value to cover the other all-equal pin pattern.
    laws={**{f"S{i}":k for i,k in enumerate(base)},**{f"B{i}":k for i,k in enumerate(births,1)}}
    order="B24 B23 B21 S12 S19 S13 B15 B11 B6 S16 S17 B5 S4 S29 S6 B9".split()
    labels="S4 S6 S12 S13 S19 S29 B6 B9 B11 B15 B23 B24".split()
    groups=[[k] for k in labels]+[g.split() for g in (
        "B19 B21","S11 S17 S20 B20","S2 S31 B5","S0 S14 S16 S28 B14")]
    used=set()
    witnesses=[]
    for group in groups:
        assert not used.intersection(group)
        used.update(group)
        keep=[law for tag,law in laws.items() if tag not in group]
        cnf=list(clauses(keep))
        for tag in group:
            a,b,c=(v+1 for v in laws[tag])
            # Violating exactly this knot sets a=b=c.
            cnf.extend([[-a,b],[a,-b],[-a,c],[a,-c]])
        with Glucose4(bootstrap_with=cnf) as solver:
            assert solver.solve(assumptions=cube(FIVE,"00001"))
            st=sum(1<<(v-1) for v in solver.get_model() if v>0)
        assert sorted(group)==sorted(tag for tag,law in laws.items() if len(set(word(st,law)))==1)
        witnesses.append({"violates_exactly":group,"raw_state":hex(st)})
    known=dict(zip(FIVE,map(int,"00001"),strict=True))
    chain=[]
    for i,tag in enumerate(order):
        k=laws[tag]
        missing=[v for v in k if v not in known]
        if i==len(order)-1:
            assert not missing and len({known[v] for v in k})==1
            chain.append({"source":tag,"law":k,"impossible_identical_values":[known[v] for v in k]})
        else:
            v,=missing
            other={known[u] for u in k if u!=v}
            assert len(other)==1
            known[v]=1-other.pop()
            chain.append({"source":tag,"law":k,"forced":[v,known[v]]})
    assert len(order)==len(groups)==16
    return {"fixed_3_6_22_28_24":"00001","complement_also_excluded":True,"minimal_sufficient_law_count":16,
            "unit_deduction":chain,"disjoint_violations_lower_bound":witnesses,
            "meaning":"Each full state must be excluded by some retained law, and their 16 sets of violated "
            "laws are pairwise disjoint. This lower bound concerns one fixed full five-name word and raw "
            "subsets of the 56 actual laws. No paid regrowth is assumed."}


def run():
    raw=RECEIPT.read_bytes()
    assert sha256(raw).hexdigest()==EXPECTED
    r=json.loads(raw)
    base,births=(tuple(map(tuple,r[k])) for k in ("base","births"))
    assert (len(base),len(births),births[-2:],base[13])==(32,24,((5,24,30),(5,22,28)),(3,14,22))
    stages={"actual23":base+births[:-1],"actual24":base+births,
            "omit23":base+births[:22]+births[23:],"omit13":base[:13]+base[14:]+births}
    tables={k:project(stage,FIVE) for k,stage in stages.items()}
    proper=[]
    for n in range(1,6):
        for subset in combinations(FIVE,n):
            row={"names":subset}
            for k,tab in tables.items():
                present=forget(FIVE,tab,subset)
                row[k]={"allowed_count":len(present),"missing":sorted(set(words(n))-set(present))}
            proper.append(row)
    canon={name:{k:canonical(group,forget(FIVE,tables[k],group)) for k in ("actual23","actual24")}
           for name,group in (("four",FOUR),("five",FIVE))}
    assert [canon[name]["actual24"]["is_knot"] for name in ("four","five")]==[True,False]
    assert not any(canon[name]["actual23"]["binding"] for name in ("four","five"))
    minimal=[row for row in proper if row["actual24"]["missing"]]
    assert [row["names"] for row in minimal]==[FOUR,FIVE]
    assert all(len(tables[k])==32 for k in ("actual23","omit23","omit13"))
    pin_tests=[independent_pin_rows(s,tables) for n in range(4) for s in combinations(PINS,n)]
    assert [r["pins"] for r in pin_tests if r["signed_loss_on_both"]]==[(3,22),PINS]
    return {"winning_receipt_sha256":EXPECTED,"rank":1206,"proposed_birth24":births[-1],"five_name_order":FIVE,
            "four_name_order":FOUR,"all_four_stages_raw_fullstate_witnesses_by_projected_word":tables,
            "all_31_nonempty_name_subsets":proper,"pin_subset_interventions":pin_tests,
            "canonical_checks":canon,"birth21_source_when_pin6_forgotten":source_witnesses(base+births[:21]),
            "earlier_conditioned_explanation":earlier_conditional_route(base,births),
            "single_omission_of_source_birth21":single_source_omission(base,births),
            "outside_registered_bins_sparse_certificate":all_equal_pin_certificate(base,births),
            "verdict":"Before the proposed birth all 32 five-name assignments exist. After it the only inclusion-minimal constrained "
                "projection on subsets of these five names is the four-name table excluding 0001 and 1110 on (3,22,28,24). "
                "The five-name table is that table with either value independently available at name 6. "
                "Each old omission alone restores all 16 quartet words and all 32 five-name words. "
                "The earlier source sign requires pin 6 for this registered reading."}

if __name__=="__main__":
    d=run()
    (HERE/"reading.json").write_text(json.dumps(d,indent=2)+"\n")
    print(d["verdict"])
