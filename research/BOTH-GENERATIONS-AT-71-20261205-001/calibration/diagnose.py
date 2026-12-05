"""Run the pre-birth column test on a released, already-stopped offer ledger."""
import argparse
from collections import defaultdict
from contextlib import ExitStack
import gzip
from itertools import combinations
import json

from forces import (ANCESTORS, CURRENT, Columns, HERE, R, R_BAD, RETURN, ROOT, SINGLES, Survivors,
                    WORDS, bitword, blob, calibration, complement, dataset, digest, kills_and_keeps,
                    need, possible, read_case, rosters)


ORDER=("all_intact_siblings","immediate_51_exclusive","M_and_K_singles_absent",
       "MK_R_and_Q_exclusive","D_R_and_Q_exclusive","J_R_and_Q_exclusive")
AXES=tuple(R[:i]+(46,)+R[i+1:] for i in range(4))


def encoded_mask(words):
    return sum(1<<WORDS.index(w) for w in words)


def tally(items, allowed):
    """A physical reading, a written knot and a payer label are distinct units."""
    total=[]
    for r in items:
        ranks=[x["rank"] for x in r["funding"] if allowed(x)]
        if ranks:
            total.append((tuple(r["law"]),r["slot"],tuple(ranks)))
    return {"readings":len(total),"knots":len({law for law,_,_ in total}),
            "payer_labels":len({rank for _,_,ranks in total for rank in ranks}),
            "reading_payer_labels":sum(len(ranks) for _,_,ranks in total)}


def funnel(items, allowed):
    rows={}
    passing=list(items)
    rows["exact_16_to_14"]=tally(passing,allowed)
    for field in ORDER:
        passing=[r for r in passing if r["gates"][field]]
        rows[field]=tally(passing,allowed)
    minima=[]
    for n in range(1,len(ORDER)+1):
        for wanted in combinations(ORDER,n):
            if any(set(s).issubset(wanted) for s in minima):
                continue
            subset=[r for r in items if all(r["gates"][f] for f in wanted)]
            if not tally(subset,allowed)["readings"]:
                minima.append(wanted)
    return {"in_order":rows,"minimal_empty_intersections_conditioned_on_exact_shape":minima}


def verify_issued(logical,case):
    slot=case["slot"]
    row=logical["panels"][slot]
    need(row["exact"] and tuple(row["words"])==tuple(case["lost"]),"published physical labels differ")
    g=case["gates"]
    need(g["all_intact_siblings"]==row["original_survival"] and
         g["immediate_51_exclusive"]==row["immediate"] and g["M_and_K_singles_absent"]==row["singles_exclude"] and
         all(g[k] for k in ORDER[2:])==row["older"],"projected control gates differ from independent forced columns")
    for w,published in zip(case["lost"],row["cohorts"],strict=True):
        s=case["signed"][w]["sibling_on_complete_original"]
        need(published["word"]==w and published["cohort"]==s["support"] and
             published["counts"].get("sibling",0)==s["survived"],"literal input or pinned sibling counts disagree")
        for arm,controls in case["signed"][w]["cuts"].items():
            observed=row["cut_summary"][arm]
            need(controls["raw"]["returned"]==observed["restores"],"restoration mismatch")
            for mode in ("R","Q"):
                if mode in controls:
                    need((controls["raw"]["returned"] and not controls[mode]["returned"])==observed["only_"+mode],
                         "reinstating only one source differs")


def diagnose(revision,bound):
    path=f"artifacts/{CURRENT}/{CURRENT}-E001_offers/scan.json.gz"
    issued,ref=blob(revision,path)
    need(issued["bound"]==bound and len(issued["rows"])==bound and
         (issued["winner"] is not None or bound==280),"requested scan bound or stop differs")
    by_law=defaultdict(list)
    for rank,row in enumerate(issued["rows"],1):
        need(row["rank"]==rank,"gap before the primary stop")
        law=tuple(row["knot"])
        need(46 in law and len(set(law))==3 and max(law)==46,"law outside existing-name direct census")
        by_law[law].append({"rank":rank,"payer":row["payer"],"physical":row["gates"]["arms"]["physical"]["passes"],
                            "all_paid":row["gates"]["passes"]})
    need(len(by_law)==issued["distinct_laws"] and list(by_law)==[tuple(v["knot"]) for v in issued["logicals"]],
         "primary physical labels or stop order changed")
    base,births,refs=dataset(71)
    stages=rosters(base,births)
    need(births[-1]==(12,15,46) and all(46 not in a for a in base+births[:-1]) and
         digest(stages["intact"])=="5d9923804a8bb14b7fd48407590ec64f957d7a864755598674a5bf11f0e26e23","not the post-71 stage")
    names={v for law in by_law for v in law if v!=46}
    logical_by_law={tuple(row["knot"]):row for row in issued["logicals"]}
    items=[]
    symbolic=[]
    with ExitStack() as stack:
        cols=Columns("reached printed laws",stack,stages,names)
        cohorts=Survivors(stages["intact"],cols.solver("intact","raw")[0])
        modes=dict.fromkeys(AXES)
        for slot,axes in enumerate(AXES):
            modes[axes]={w:cols.column("intact","raw",axes,slot,w) for w in WORDS}
        for law,labels in by_law.items():
            pair=tuple(v for v in law if v!=46)
            logical=logical_by_law[law]
            need(all(l["physical"]==logical["physical"] for l in labels),"paid aliases alter physical gate")
            for slot,axes in enumerate(AXES):
                pre={w for w,c in modes[axes].items() if c["example"] is not None}
                post={w for w,c in modes[axes].items() if possible(c,pair)}
                lost=sorted(pre-post)
                if logical["physical"]:
                    row=logical["panels"][slot]
                    need(encoded_mask(pre)==row["before_mask"] and encoded_mask(post)==row["after_mask"] and lost==row["words"],
                         "one-name counterwitnesses disagree with direct physical after-state")
                if len(pre)!=16 or len(post)!=14:
                    continue
                case=read_case(cols,cohorts,stages["intact"],46,pair,axes,slot,post,lost)
                if logical["physical"]:
                    verify_issued(logical,case)
                if set(pair)&{12,15}:
                    need(case["gates"]["all_intact_siblings"],"shared founding operand should preserve each older full state")
                items.append({"law":law,"funding":labels,**case})
        if bound==280 and issued["winner"] is None:
            need(names==set(range(46)),"every old name must occur in the measured labels for a name-only impossibility")
            for slot,axes in enumerate(AXES):
                for w in WORDS:
                    if w>complement(w):
                        continue
                    if not any(w[:slot]+w[slot+1:]==r[:slot]+r[slot+1:] for r in R_BAD):
                        continue
                    symbolic.append(kills_and_keeps(cols,46,axes,slot,w))
        stored=cols.encoded()
    def legal(f):
        return f["physical"]
    def common(f):
        return f["all_paid"]
    scopes={"all_issued_semantic_only":lambda r:True,"physical_whole_gate":legal,"common_paid_and_whole_gate":common}
    base_counts={key:{"knots":sum(any(test(f) for f in fs) for fs in by_law.values()),
                      "payer_labels":sum(test(f) for labels in by_law.values() for f in labels)} for key,test in scopes.items()}
    counts={name:funnel(items,allowed) for name,allowed in scopes.items()}
    paid_items=[r for r in items if any(common(f) for f in r["funding"])]
    nearest=None
    if paid_items:
        def ranking(r):
            scores=[r["gates"][f] for f in ORDER]
            prefix=next((i for i,val in enumerate(scores) if not val),len(scores))
            ranks=[f["rank"] for f in r["funding"] if common(f)]
            return (-sum(scores),-prefix,min(ranks),r["slot"],r["lost"][0])
        nearest=min(paid_items,key=ranking)
    summary={"source_prefix_sha256":digest(stages["intact"]),"input_receipts":refs+[ref],"bound":bound,
             "full_horizon_reached":bound==280,"winner":issued["winner"] and {key:issued["winner"][key] for key in ("rank","knot","payer","slot","axes","words")},
             "checked_cut_stage_sha256":{arm:digest(stage) for arm,stage in stages.items()},
             "offer_denominators":base_counts,"criterion_counts":counts,"nearest_fully_funded_shape":nearest,
             "symbolic_unrestricted_obstructions":symbolic,"exact_cases":items,
             "pre_birth_conditional_columns":stored,
             "symbolic_limit":"Only name sets were queried. No unissued or out-of-envelope law was created or evaluated."}
    return summary


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("archived","released"))
    p.add_argument("--revision")
    p.add_argument("--bound",type=int)
    p.add_argument("--write",action="store_true")
    opts=p.parse_args()
    if opts.mode=="archived":
        r=calibration()
        fname="force_calibration.json"
        data=(json.dumps(r,indent=2)+"\n").encode()
    else:
        need(isinstance(opts.revision,str) and len(opts.revision)==40 and opts.bound and 1<=opts.bound<=280,
             "supply the exact outcome seal and its independently reported stopping rank")
        r=diagnose(opts.revision,opts.bound)
        fname="force_results.json.gz"
        data=gzip.compress((json.dumps(r,separators=(",",":"))+"\n").encode(),mtime=0)
        print(json.dumps({"bound":r["bound"],"denominators":r["offer_denominators"],"funnel":
                         {k:{key:v["readings"] for key,v in value["in_order"].items()} for k,value in r["criterion_counts"].items()},
                         "symbolic_blocked":[(s["slot"],s["lost_representative"],len(s["symbolic_no_pair_reasons"])) for s in r["symbolic_unrestricted_obstructions"]]}))
    if opts.write:
        path=HERE/fname
        if path.exists():
            need(path.read_bytes()==data,"existing diagnostic differs")
        else:
            path.write_bytes(data)


if __name__=="__main__":
    main()
