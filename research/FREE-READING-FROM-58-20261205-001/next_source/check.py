"""Check prospective signed projections at a single archived, unoffered tip."""
import argparse
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path

from pysat.solvers import Minisat22

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
TICKET = STUDY.name
RELEASE = "da45a66aab45f7ddc8043217a3207efe41bd1021"
S = (46, 4, 44, 25)
R = (3, 4, 44, 25)
Q = (3, 4, 18, 25)
X, PAYER = (3, 44, 46), (3, 46)
PORTS = (46, 44)
OLDER = {"omit_58": ("bare_K", R), "omit_D": ("omit_D", Q), "omit_J": ("omit_J", Q)}


def need(test, reason):
    if not test:
        raise ValueError(reason)


def load_module(path):
    spec = spec_from_file_location("tip_source_checks", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def inputs():
    old = load_module(STUDY / "mechanism/source.py")
    refs = {}
    a = old.helpers(refs)
    base, historical = old.history(a, refs)
    prior = base + historical[:58]
    physical = a.archived(TICKET, "-E001_free", "streams/stream-3/physical.json", RELEASE, refs)
    payments = a.archived(TICKET, "-E001_free", "streams/stream-3/readings.json.gz", RELEASE, refs)
    suffix = tuple(map(tuple, physical["births"][:6]))
    need(len(suffix) == 6 and tuple(physical["births"][6]) != X, "This is not the requested unoffered fork.")
    need(physical["accepted_events"][5]["birth"] == 64 and physical["accepted_events"][5]["stage_sha256"] == a.digest(prior+suffix), "Incorrect incoming roster")

    def local(path):
        raw = path.read_bytes()
        refs[str(path.relative_to(ROOT))] = {"sha256": sha256(raw).hexdigest()}
        return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)

    fork = local(STUDY / "reader/fork.json")
    signed = local(STUDY / "one_birth/signed_counterfactual.json")
    panel = next(item["panel"] for item in signed["summary"]["raw_complete_cases"]
                 if (item["stream"], item["before_birth"], tuple(item["law"])) == (3, 65, X))
    need(tuple(panel["axes"]) == S and panel["pure_logical_pair"] and set(panel["lost_words"]) == {"0001","1110"}, "The signed source differs")
    result = local(STUDY / "one_birth_payment/result.json")["evidence"]
    receipt_path = STUDY / "one_birth_payment/receipts.json.gz"
    need(sha256(gzip.decompress(receipt_path.read_bytes())).hexdigest() == result["details_gzip_payload_sha256"], "Paid receipt hash differs")
    issued = local(receipt_path)
    entry = next(x for x in issued if (x.get("stream"), x.get("before_actual_birth"), tuple(x["knot"]), tuple(x["payer"])) == (3,65,X,PAYER))
    need(result["release"] == RELEASE and len(entry["arms"]) == 11 and set(entry["arms"]) == set(fork["paid"]), "Missing branch")
    return a, refs, prior, suffix, payments, fork, entry, panel, physical["births"][6]


def mapped(layout, names):
    return tuple(n + sum(k for start,k in layout["shifts"] if n >= start) for n in names)


def paid_tips(a, prior, suffix, fork, payments, entry):
    tips = {}
    receipt = {}
    need(a.digest(prior) == fork["fork_stage_sha256"] == payments["fork_stage_sha256"], "Different paid origin")
    for name, layout in fork["paid"].items():
        stage = tuple(map(tuple, layout["roster"]))
        need(mapped(layout, a.O)==a.O and layout["gate_at_fork"]["passes"] and a.digest(stage)==layout["gate_at_fork"]["ordered_stage_sha256"],
             "Mapping of originals or the root gate differs")
        for law, step in zip(suffix, payments["retained_steps"][:6], strict=True):
            row = step["arms"][name]
            need(row["passes"] and row["drawn_used"] and row["before_sha256"] == a.digest(stage)
                 and tuple(row["mapped_knot"]) == mapped(layout,law) and tuple(row["required_payer"]) == mapped(layout,step["payer"]),
                 "Archived pre-tip chronology differs")
            stage += (mapped(layout,law),)
            gate = row["gate"]
            need(gate["ordered_stage_sha256"] == a.digest(stage) and payments["whole_stage_certificates"][gate["gate_key"]]["passes"], "Archived pre-tip gate differs")
        before = stage
        verdict = entry["arms"][name]
        knot, pair = mapped(layout,X), mapped(layout,PAYER)
        donors = [i for i,law in enumerate(before) if set(pair) <= set(law)]
        need(donors == verdict["payer_donor_indices"] and donors and tuple(verdict["mapped_payer"]) == pair and tuple(verdict["mapped_knot"]) == knot
             and verdict["before_sha256"] == a.digest(stage) and verdict["passes"], "Issued payer/law mismatch")
        stage += (knot,)
        gate = verdict["gate"]
        need(gate["passes"] and gate["ordered_stage_sha256"] == a.digest(stage), "Issued tip gate mismatch")
        tips[name] = (layout,before,stage)
        receipt[name] = {"mapped_law":knot,"mapped_payer":pair,"donors_zero_based":donors,"before_sha256":a.digest(before),"after_sha256":a.digest(stage)}
    return tips, receipt


def pin_models(a, stage, inputs, axes, bits):
    with Minisat22(bootstrap_with=a.cnf(stage)) as solver:
        return {u:m for u in inputs if (m:=a.state(solver,a.pins(a.O,a.word(u,a.O))+a.pins(axes,bits),stage)) is not None}


def match_paid(a, cut, paid_layout, units, paid_units, real_models):
    layout,paid_stage = paid_layout
    exact = a.projected(paid_stage,paid_units)
    need(set(real_models)==set(exact), "A paid arm loses or gains an original")
    width = 1+max(max(k) for k in cut)
    physical_names = tuple(range(width))
    private_names = mapped(layout, physical_names)
    example = None
    with Minisat22(bootstrap_with=a.cnf(paid_stage)) as solver:
        for u,state in sorted(real_models.items()):
            paid_state = a.state(solver,paid_units+a.pins(private_names,a.word(state,physical_names)),paid_stage)
            need(a.valid(state,cut) and (state&a.ORIGINAL_MASK)==u and all(((state>>(abs(v)-1))&1)==(v>0) for v in units)
                 and paid_state is not None, "Full raw state cannot be kept at all mapped real identities")
            if example is None:
                example = {"original":hex(u),"full_real":hex(state),"full_paid":hex(paid_state)}
    return example


def prove_flips(a,stage, receiving,units, name):
    """An unsafe flip must falsify a receiving law at equal sign. Only changed laws need tests."""
    tests=[]
    with Minisat22(bootstrap_with=a.cnf(stage)) as solver:
        for knot in receiving:
            if name not in knot and knot in stage:
                continue
            verdict=[]
            for bit in (0,1):
                necessary = "".join(str(bit ^ (v==name)) for v in knot)
                model=a.state(solver, units+a.pins(knot,necessary),stage)
                verdict.append(None if model is None else hex(model))
            tests.append({"knot":knot,"counterexample_before_flip_for_receiving_000_111":verdict})
    return tests


def opposites_ok(rows):
    return all(r["counterexample_before_flip_for_receiving_000_111"]==[None,None] for r in rows)


def overlaps(a,cut,axes,source_word,sw):
    """Read the source partitions with the three real names held and future h free."""
    out={}
    with Minisat22(bootstrap_with=a.cnf(cut)) as solver:
        for j in (1,2,3):
            visible=tuple(v for i,v in enumerate(S) if i!=j)
            word="".join(b for i,b in enumerate(sw) if i!=j)
            cells={}
            for old in (False,True):
                for new in (False,True):
                    sample=None
                    for v in a.WORDS:
                        if (v in ("0110","1001"))!=old:
                            continue
                        for w in a.WORDS:
                            if (w in ("1110","0001"))!=new:
                                continue
                            test=a.pins(visible,word)+a.pins(axes,v)+a.pins(S,w)
                            sample=a.state(solver,test,cut)
                            if sample is not None:
                                need(not old or a.word(sample,axes)==source_word,"Other complementary orientation matched retained names")
                                break
                        if sample is not None:
                            break
                    cells[f"{int(old)}{int(new)}"]=None if sample is None else hex(sample)
            need(cells["11"] is not None and cells["01"] is None,"Old allowed with missing S, or missing common restoration")
            out[str(S[j])]=cells
    return out


def run():
    a,refs,prior,suffix,payments,fork,entry,old_panel,actual65 = inputs()
    tips,all_paid = paid_tips(a,prior,suffix,fork,payments,entry)
    pre,tip = prior+suffix, prior+suffix+(X,)
    need(tips["physical"][1:] == (pre,tip) and [k for k in pre if 46 in k] == [(3,26,46)]
         and [k for k in tip if 44 in k] == [(6,20,44),(6,15,44),X], "Incident laws have changed")
    pre_words = a.full_table(pre,S)
    after_words = a.full_table(tip,S)
    bad = set(pre_words)-set(after_words)
    need(len(pre_words)==16 and bad=={"1110","0001"} and len(after_words)==14, "Wrong new quartet")
    out={}
    original_ids={}
    for w,old_word in (("1110","0110"),("0001","1001")):
        orig={}
        local_units=a.pins(S,w)
        singles=a.projected(pre,local_units)
        flip=prove_flips(a,pre,tip,local_units,46)
        need(len(singles)==137 and opposites_ok(flip),"Missing immediate held-original flip")
        first_u, state=min(singles.items())
        mate=state^(1<<46)
        need(a.valid(mate,tip) and (state&a.ORIGINAL_MASK)==(mate&a.ORIGINAL_MASK) and a.word(state,X) in ("000","111"),"Failed immediate example")
        opp=a.complement(w[0])
        support_by_pair = {bits:set(pin_models(a,tip,singles,PORTS,bits)) for bits in ("00","01","10","11")}
        forced={u for u in singles if not any(u in support_by_pair[w[0]+b] for b in "01")}
        patterns={}
        for u in singles:
            key=" ".join(bits for bits in support_by_pair if u in support_by_pair[bits])
            patterns.setdefault(key,[]).append(u)
        need(len(forced)==19 and support_by_pair[opp+w[2]]==set(singles) and sorted(map(len,patterns.values()))==[19,118],"Conditional 46 strength differs")
        old_receipts={}
        orig["omit_X"]=set(singles)
        local_paid={}
        for label in ("physical","fresh_true","requested_intact","intact"):
            layout,before,after=tips[label]
            p=a.pins(mapped(layout,S),w)
            sample=match_paid(a,pre,(layout,before),local_units,p,singles)
            need(not a.projected(after,p),"A true paid context permits a missing signed S")
            local_paid[label]={"before_originals":len(singles),"full_state_example":sample,"after_originals":0}
        for label,(role,axes) in OLDER.items():
            cut=tuple(k for i,k in enumerate(prior) if i not in fork["cuts"][role])+suffix+(X,)
            layout,_,paid=tips[role]
            anchor=a.pins(axes,old_word)
            cells={}
            source_models=a.projected(cut,anchor)
            for sw in a.WORDS:
                literal=anchor+a.pins(S,sw)
                real=a.projected(cut,literal)
                paid_units=a.pins(mapped(layout,axes),old_word)+a.pins(mapped(layout,S),sw)
                sample=match_paid(a,cut,(layout,paid),literal,paid_units,real)
                if real:
                    cells[sw]={"originals":list(map(hex,sorted(real))),"example":sample}
                if label=="omit_58":
                    neutral,_,after=tips["fresh_null"]
                    neutral_pins=a.pins(mapped(neutral,axes),old_word)+a.pins(mapped(neutral,S),sw)
                    neutral_example=match_paid(a,cut,(neutral,after),literal,neutral_pins,real)
                    if real:
                        cells[sw]["matched_fresh_null_example"]=neutral_example
            if label=="omit_58":
                need(set(cells)=={w} and len(source_models)==12,"Older immediate does not force the same missing S")
                flip_44=prove_flips(a,cut,tip,anchor,44)
                old_post={key:set(pin_models(a,tip,source_models,PORTS,key)) for key in ("00","01","10","11")}
                need(old_post[w[0]+a.complement(w[2])]==set(source_models) and sum(map(len,old_post.values()))==12 and opposites_ok(flip_44),"Older immediate same-input mate differed")
            else:
                need(set(cells)=={w,a.sibling(w,2)} and len(source_models)==(1 if label=="omit_D" else 2)
                     and all(set(map(hex,source_models))==set(cell["originals"]) for cell in cells.values()),"Unexpected older Q source types")
                flip_44=prove_flips(a,cut,cut,anchor,44)
                need(opposites_ok(flip_44) and not pin_models(a,tip,source_models,(),""),"Q returned on an intact original or 44 could not flip")
            # In every arm an S return on the tip is out of reach after reinstating just its old word relation.
            bypass=a.projected(cut,a.pins(S,w),a.forbid(axes,("0110","1001")))
            need(not bypass,"Restored S has an old-allowed bypass")
            overlap=overlaps(a,cut,axes,old_word,w)
            for swapped,bits in overlap.items():
                need((bits["10"] is not None)==(label!="omit_58" and swapped=="44"),"Unexpected older law/S bypass")
            orig[label]=set(source_models)
            old_receipts[label]={"paid_role":role,"old_axes":axes,"old_word":old_word,"S_cells":cells,
                           "full_44_flip_to":("intact" if label=="omit_58" else "same_cut"),"counterexample_tests":flip_44,
                           "intact_originals_on_this_cohort":len(source_models) if label=="omit_58" else 0,
                           "S_returns_after_only_old_relation_reinstated":len(bypass),
                           "possible_old_bad_S_bad_by_swapped_name":overlap}
        need(all(not orig[a1]&orig[a2] for a1,a2 in combinations(orig,2)),"Older original cohorts unexpectedly coincide")
        pub=old_panel["signed"][w]["counts"]
        need(pub["intact_support"]==len(singles) and pub["restorations"]=={k:len(v) for k,v in orig.items() if k!="omit_X"},"Published signed counts differ")
        out[w]={"before_X_originals":list(map(hex,sorted(singles))),"before_X_all_states_keep_every_other_name_when_46_flips":flip,
                "full_state_example":{"original":hex(first_u),"before":hex(state),"after_only_46_reversed":hex(mate),"before_X_word":a.word(state,X)},
                "after_X_possible_46_44_on_same_originals":{k:list(map(hex,sorted(v))) for k,v in patterns.items()},
                "originals_requiring_46_reversed_without_pinning_44":len(forced),
                "local_originals_and_paired_true_paid_rows":local_paid,
                "older_arms":old_receipts}
        original_ids[w]=orig
    for branch,us in original_ids["1110"].items():
        need({u^a.ORIGINAL_MASK for u in us}==original_ids["0001"][branch],"Complement original mismatch")
    slots=[]
    for j in (1,2,3):
        fixed=tuple(v for i,v in enumerate(S) if i!=j)
        orientation="".join(b for i,b in enumerate("1110") if i!=j)
        compatible=[w for w in a.WORDS if "".join(b for i,b in enumerate(w) if i!=j)==orientation]
        slots.append({"swap_out":S[j],"retained":fixed,"retained_orientation":orientation,
                      "necessary_pairs":[[w,a.complement(w)] for w in compatible],
                      "retains_44":44 in fixed,"h_has_no_real_value_at_this_tip":True})
    return {"scope":"Static alternate at the archived actual stream 3 prebirth 65. No further law is supplied or scored.",
            "actual_65":actual65,"unoffered_X":X,"payer":PAYER,"R":R,"Q":Q,"S":S,
            "pre_X_sha256":a.digest(pre),"after_X_sha256":a.digest(tip),"new_missing_words":sorted(bad),
            "fresh_source_intervention_for_X":"not assessed","prior_11_paid":all_paid,"signed":out,
            "slot_projections":slots,"source_refs":refs}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    result=run()
    raw=(json.dumps(result,sort_keys=True,separators=(",",":"))+"\n").encode()
    path=HERE/"result.json"
    if args.write and not path.exists():
        with path.open("xb") as f:
            f.write(raw)
    if path.exists():
        need(raw==path.read_bytes(),"Issued result differs from literal rerun")
    print(f"Static tip, three retained-46 possibilities, SHA-256 {sha256(raw).hexdigest()}")
