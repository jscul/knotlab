"""Visit one published eligible reading at a time and stop on a complete positive 33-cut panel."""
import argparse
from contextlib import ExitStack
import json
from pathlib import Path
import sys
from time import perf_counter

from pysat.solvers import Cadical195, Minisat22


HERE=Path(__file__).resolve().parent
FAMILY=HERE.parent
ROOT=FAMILY.parents[2]
OUT=ROOT/"artifacts"/FAMILY.parent.name/FAMILY.name/"actual"
LOWER="LOWER-446-20261204-001"
LOWER_FAMILY=Path(LOWER)/(LOWER+"-E001_starting_knots")
ORIGIN=ROOT/"artifacts"/LOWER_FAMILY/"actual"
sys.path.insert(0,str(ROOT/"experiments"/LOWER_FAMILY/"actual"))
import deletions as earlier

E=earlier.E
R=E.R
S=E.S
SRC=E.SRC
SOURCE_SEAL="573f28344d936e953aa0e5f204d7110954b7aad1"
SOURCE_DIGEST="c65d485b69ff41b3e2d11992cd5049ce111e02bf79ceddfcb36ab05737b58764"
BASELINE_DIGEST="ba9b978a76eb521039b6ae985148e05c0b13e1a2f6e22ff9924fed5923df057b"
FIRST_PANEL_DIGEST="3888dabf5e9a3dea28c28163c3837006326f75ca404ab8c14bb6cbe92cb3df14"
REMAINING_DIGEST="807003bbcebe0074f0fde74e361d75b50669ffa10b70a44b8ff93cc282ec51c7"


def parents():
    first=ORIGIN/"selection.json"
    source=ORIGIN/"source_roster.json"
    early=ORIGIN/"deletions.json"
    SRC.seal(SOURCE_SEAL,(first,source,early,ORIGIN/"ranked_baseline.json.gz",ORIGIN/"source_states.json.gz"))
    SRC.seal(E.SOURCE_SEAL,(source,))
    SRC.seal(earlier.SEAL,(first,ORIGIN/"ranked_baseline.json.gz"))
    assert [SRC.ref(p)["sha256"] for p in (first,source,early)]==[BASELINE_DIGEST,SOURCE_DIGEST,FIRST_PANEL_DIGEST]
    d=SRC.read(first)
    base,births=tuple(map(tuple,d["base"])),tuple(map(tuple,d["births"]))
    assert len(base)==33 and len(births)==446 and SRC.digest(base+births)==d["complete_stage_sha256"]
    assert d["holder"]==157 and d["ports"]==[75,156] and tuple(d["anchors"])==R.ANCHORS and tuple(d["licensed_signs"])==R.SIGNS
    assert d["rank"]==1 and d["eligible_count"]==301 and d["source_count"]==321
    assert d["all_minimum_baselines"]==SRC.ref(ORIGIN/"ranked_baseline.json.gz")
    refs={"predecessor_seal":SOURCE_SEAL,"source_roster":SRC.ref(source),"intact_baselines":d["all_minimum_baselines"],
          "first_eligible":SRC.ref(first),"first_eligible_cut_panel":SRC.ref(early)}
    return d,base,births,refs


def candidates(d):
    ranks=SRC.read(ORIGIN/"ranked_baseline.json.gz")["before_and_after_by_rank"]
    assert [r["rank"] for r in ranks]==list(range(1,322))
    wanted=[r for r in ranks if r["pre_use_eligible"]]
    assert [r["rank"] for r in wanted]==d["eligible_ranks"]
    assert SRC.digest(d["eligible_ranks"][1:])==REMAINING_DIGEST
    for r in wanted:
        assert all(len(b["words"])==4 and len(a["words"])==3
                   for b,a in zip(r["before"],r["after"],strict=True))
    return wanted


class Actual:
    def __init__(self,base,births):
        self.base=base
        self.births=births
        self.stage=base+births
        self.reference=base+births[:397]
        self.width=max(map(max,self.stage))+1
        self.tags=[self.width+j+1 for j in range(len(base))]
        self.start_clauses=[]
        for j,knot in enumerate(base):
            for clause in S.clauses((knot,)):
                self.start_clauses.append([-self.tags[j],*clause])
        self.clauses=self.start_clauses+list(S.clauses(births))
        self.deletions=[[(-x if i==j else x) for j,x in enumerate(self.tags)] for i in range(len(base))]
        self.stack=ExitStack()

    def __enter__(self):
        self.sol=self.stack.enter_context(Minisat22(bootstrap_with=self.clauses))
        self.cross=self.stack.enter_context(Cadical195(bootstrap_with=self.clauses))
        self.refsol=self.stack.enter_context(Cadical195(bootstrap_with=S.clauses(self.reference)))
        self.intact=self.stack.enter_context(Cadical195(bootstrap_with=S.clauses(self.stage)))
        return self

    def __exit__(self,*args):
        self.stack.close()

    def one(self,item):
        support=item["support"]
        mask=sum(1<<v for v in support)
        models=[]
        bins=[]
        for w,t in zip(R.ANCHORS,R.SIGNS):
            pins=earlier.pin_support(support,w)
            assert self.refsol.solve(assumptions=pins+[S.literal(157,t)])
            refstate=S.packed(self.refsol,max(map(max,self.reference))+1)
            assert all(S.allows(refstate,k) for k in self.reference) and refstate>>157&1==t
            assert refstate&mask==w&mask and not self.refsol.solve(assumptions=pins+[S.literal(157,1-t)])
            bins.append((w,t,pins,refstate))
        rows=[]
        for i,cut in enumerate(self.deletions):
            outcomes=[]
            for bin_index,(w,t,pins,refstate) in enumerate(bins):
                q=cut+pins+[S.literal(75,t),S.literal(156,t)]
                answer=self.sol.solve(assumptions=q)
                assert answer==self.cross.solve(assumptions=q)
                outcomes.append(answer)
                if not answer:
                    continue
                actual=S.packed(self.sol,self.width)
                assert all(S.allows(actual,k) for k in self.births)
                assert [j for j,k in enumerate(self.base) if not S.allows(actual,k)]==[i]
                assert actual&mask==refstate&mask==w&mask and actual>>157&1==1-t
                assert {actual>>p&1 for p in (75,156)}=={t} and not self.intact.solve(assumptions=S.pins(actual&R.FULL))
                assert self.cross.solve(assumptions=q+[S.literal(v,actual>>v&1) for v in range(self.width)])
                models.append({"deleted_start_indices":[i],"deleted_knot":self.base[i],"bin_index":bin_index,
                               "anchor":w,"reference_holder":t,"equal_word":str(t)*3,"actual_state_hex":hex(actual),
                               "reference_state_hex":hex(refstate),"actual_original_word_hex":f"0x{actual&R.FULL:07x}",
                               "reference_original_word_hex":f"0x{refstate&R.FULL:07x}","actual_holder":1-t,
                               "actual_join_word":earlier.physical_bits(actual,E.AXES),
                               "support_word":earlier.physical_bits(w,support),"violated_start_indices":[i],
                               "actual_full_original_word_feasible_intact":False})
            assert outcomes[0]==outcomes[1]
            rows.append(outcomes)
        return {"rank":item["rank"],"support":support,"mask":mask,
                "signed_equal_allowed_by_zero_based_start_index":rows,
                "releasing_start_indices":[i for i,signs in enumerate(rows) if any(signs)],
                "release_witnesses":models}


def pilot():
    d,base,births,refs=parents()
    rank1={"support":d["support"],"rank":1}
    observed=SRC.read(ORIGIN/"deletions.json")
    t=perf_counter()
    with Actual(base,births) as scan:
        panel=scan.one(rank1)
    assert panel["signed_equal_allowed_by_zero_based_start_index"]==[r["equal_word_allowed"] for r in observed["cut_rows"]]
    assert not panel["release_witnesses"]
    p=OUT/"pilot.json"
    if not p.exists():
        SRC.store(p,{"rank":1,"support":d["support"],"past_panel":refs["first_eligible_cut_panel"],
                     "agreeing_signed_comparisons":66,"seconds":round(perf_counter()-t,6)})
    return p


def design(commit):
    prereg=ROOT/"research"/FAMILY.parent.name/"preregistration.md"
    contract=FAMILY/"contract.json"
    SRC.seal(commit,(prereg,contract))
    assert SRC.read(contract)["status"]=="Frozen"
    return {"commit":commit,"preregistration":SRC.ref(prereg),"contract":SRC.ref(contract)}


def rank_dir(n):
    return OUT/f"rank-{n:04d}"


def run(commit,previous):
    locked=design(commit)
    d,base,births,refs=parents()
    rank1=pilot()
    all_items=candidates(d)
    rank_ids=[x["rank"] for x in all_items]
    assert previous in rank_ids
    if previous!=1:
        prior_scan=rank_dir(previous)/"selection.json"
        assert SRC.read(prior_scan)["rank"]==previous
    current=all_items[rank_ids.index(previous)+1:]
    panels=[]
    stop=None
    with Actual(base,births) as runner:
        for item in current:
            panel=runner.one(item)
            panels.append(panel)
            if panel["releasing_start_indices"]:
                stop=item["rank"]
                break
    chronology={"source":refs,"pilot":SRC.ref(rank1),"design":locked,"initial_previous_rank":previous,
                "frozen_remaining_eligible_order_sha256":REMAINING_DIGEST,
                "terminal_positive_rank":stop,"last_rank_visited":panels[-1]["rank"],
                "number_of_complete_actual_cut_panels":len(panels),"phase_after_rank":previous,
                "signed_output_order":list(R.SIGNS),"single_cuts_per_panel":len(base),
                "guarded_physical_formula_sha256":SRC.digest(runner.clauses),"base_clause_activators":runner.tags,
                "proof_of_complete_substituted_tables":"Each intact bin had four words before and three after the use. Removing one actual starting knot preserves those witnesses. The intact reference can produce only its one sign in the bin, so only the same-sign equal word can be newly admitted after the use.",
                "solver_backends":["MiniSat 2.2","CaDiCaL 1.9.5"],"panels":panels,
                "producer":SRC.ref(Path(__file__))}
    log=SRC.store(OUT/f"scan-after-{previous:04d}.json.gz",chronology)
    if stop is None:
        return SRC.store(OUT/"exhaustion.json",{"last_eligible_rank":rank_ids[-1],"checkpoint":SRC.ref(log),"source":refs})
    root=rank_dir(stop)
    z=panels[-1]
    baseline=next(x for x in current if x["rank"]==stop)
    selected={"design":locked,"raw_clock":d["history"],"base":base,"births":births,"use":446,"pre_use":445,"source_birth":397,
              "holder":157,"anchors":R.ANCHORS,"licensed_signs":R.SIGNS,"ports":[75,156],"triple_order":E.AXES,
              "support":z["support"],"rank":stop,"mask":z["mask"],"qualifying_raw_cut_indices":z["releasing_start_indices"],
              "actual_witnesses":z["release_witnesses"],"raw_scan":SRC.ref(log),"selected_baseline":baseline,
              "complete_stage_sha256":d["complete_stage_sha256"],"source_stage_sha256":d["source_stage_sha256"]}
    return SRC.store(root/"selection.json",selected)


if __name__=="__main__":
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("mode",choices=("pilot","scan"))
    arg.add_argument("--freeze")
    arg.add_argument("--after",type=int,default=1)
    a=arg.parse_args()
    t=perf_counter()
    if a.mode=="pilot":
        result=pilot()
    else:
        if not a.freeze: arg.error("--freeze is required before scanning")
        result=run(a.freeze,a.after)
    d=SRC.read(result)
    print(json.dumps({"record":SRC.ref(result),"rank":d.get("rank"),"cuts":d.get("qualifying_raw_cut_indices"),
                      "seconds":round(perf_counter()-t,6)}),flush=True)
