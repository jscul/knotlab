"""Choose the two readings on births 197/198 before opening the later registered incidence."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter

from pysat.solvers import Cadical195

HERE = Path(__file__).resolve().parent
FAMILY = HERE.parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name / "reading"
EARLY_TICKET = "LOWER-AND-REPEAT-20261204-001"
EARLY_FAMILY = Path(EARLY_TICKET) / (EARLY_TICKET+"-E001_two_tests")
EARLY_STAGE = ROOT / "artifacts" / EARLY_FAMILY / "replication/followup.json"
EARLY_SHA = "ab256c6415f8364be2fba11608ec1a1f4cc4f60756ac1da01f58c4f901c61511"
LATE_TICKET = "FOLLOW-HOLDER-30-20261204-001"
LATE_FAMILY = Path(LATE_TICKET) / (LATE_TICKET+"-E001_determination_and_use")
LATE_STAGE = ROOT / "artifacts" / LATE_FAMILY / "stream/terminal.json"
LATE_SHA = "a40ff425e2c507d37a7b5bfea353cb7c00bc054c8492dadf72de9c8056ccf350"
METHOD_DIR = ROOT / "experiments" / EARLY_FAMILY / "lower"
METHOD_SHA = "ec3c52d6e49d28ca60d5649d97f67246c6e1424200a2f6e80612fe0ecdf6e067"
sys.path.insert(0,str(METHOD_DIR))
import actual

HOLDER = 30
TARGETS = (0x003a53f,0x7fc5ac0)
ORIGINALS = tuple(range(27))
LAW348 = (30,44,74)


def encode(x):
    return json.dumps(x,separators=(",",":"),ensure_ascii=True).encode("ascii")


def file_sha(p):
    return sha256(p.read_bytes()).hexdigest()


def ref(p):
    return {"path":str(p.relative_to(ROOT)),"sha256":file_sha(p)}


def write(name,x):
    path=OUT/name
    payload=encode(x)+b"\n"
    if path.suffix==".gz":
        payload=gzip.compress(payload,compresslevel=6,mtime=0)
    if not path.exists():
        with path.open("xb") as f:
            f.write(payload)
    assert path.read_bytes()==payload, f"Different result already saved at {path}"
    return path


def frozen(commit):
    paths=(FAMILY/"contract.json",ROOT/"research"/FAMILY.parent.name/"preregistration.md")
    for p in paths:
        text=subprocess.check_output(["git","show",f"{commit}:{p.relative_to(ROOT)}"],cwd=ROOT)
        assert text==p.read_bytes()
    assert json.loads(paths[0].read_bytes())["status"]=="Frozen"
    return {"commit":commit,"contract":ref(paths[0]),"preregistration":ref(paths[1])}


def early_stages():
    assert file_sha(EARLY_STAGE)==EARLY_SHA and file_sha(Path(actual.__file__))==METHOD_SHA
    d=json.loads(EARLY_STAGE.read_bytes())
    b,births=(tuple(map(tuple,d[k])) for k in ("base","births"))
    assert len(b)==33 and len(births)==198 and births[-1]==(11,55,58)
    assert d["holder"]==HOLDER and tuple(d["targets"])==TARGETS and len(set(TARGETS))==2
    assert actual.digest(b+births)==d["stage_sha256"]
    return b,births


def later_stages(base,early):
    assert file_sha(LATE_STAGE)==LATE_SHA
    d=json.loads(LATE_STAGE.read_bytes())
    births=tuple(map(tuple,d["births"][:348]))
    assert tuple(map(tuple,d["base"]))==base and births[:198]==early and len(births)==348
    assert not any(HOLDER in law for law in births[198:347]) and births[-1]==LAW348
    return base+births[:-1],base+births


def direct(stage,support,targets,holder,*,models):
    """A separate SAT backend pins the requested original coordinates and retains every available sign."""
    cnf=[[sign*(x+1) for x in law] for law in stage for sign in (1,-1)]
    width=max(map(max,stage))+1
    ans={"holder_masks":[],"states_by_bin_then_holder":[]}
    with Cadical195(bootstrap_with=cnf) as sat:
        for w in targets:
            pins=[(n+1) if w & (1<<n) else (-1-n) for n in support]
            mask=0
            states=[]
            for sign in (0,1):
                live=sat.solve(assumptions=[*pins,holder+1 if sign else -1-holder])
                if not live:
                    states.append(None)
                    continue
                mask |= 1<<sign
                if models:
                    state=sum(1<<(v-1) for v in sat.get_model() if 0<v<=width)
                    assert (state>>holder)&1==sign and all(((state^w)>>n)&1==0 for n in support)
                    assert all(0<sum((state>>n)&1 for n in law)<3 for law in stage)
                    states.append(hex(state))
            ans["holder_masks"].append(mask)
            if models:
                ans["states_by_bin_then_holder"].append(states)
    if not models:
        ans.pop("states_by_bin_then_holder")
    return ans


def pilot():
    base,early=early_stages()
    ts=perf_counter()
    pre,post=base+early[:-1],base+early
    with actual._Reader(pre) as a, actual._Reader(post) as b:
        for _ in range(32):
            assert actual._preserves(actual._intact(a,b,ORIGINALS,TARGETS,HOLDER,witness=True))
    elapsed=perf_counter()-ts
    record={"inputs":ref(EARLY_STAGE),"solver":ref(Path(actual.__file__)),
            "signed_decisions":256,"source_births":[197,198],"full_named_words":[hex(w) for w in TARGETS],
            "elapsed_seconds":round(elapsed,6)}
    path=OUT/"pilot.json"
    if not path.exists():
        write(path.name,record)
    return json.loads(path.read_bytes())


def select(commit):
    gate=frozen(commit)
    base,early=early_stages()
    pre,post=base+early[:-1],base+early
    data=actual.choose_supports(base,early[:-1],early[-1],HOLDER,TARGETS)
    assert data["stage_before_sha256"]==actual.digest(pre) and data["stage_after_sha256"]==actual.digest(post)
    for order in data["orders"].values():
        for row in [*order["attempts"],*order["minimality"],*order["path"]]:
            for key,stage in (("before",pre),("after",post)):
                check=direct(stage,row["support"],TARGETS,HOLDER,models=False)
                assert row[key]["holder_masks"]==check["holder_masks"]
        # Full assignment examples on each retained support make their standing
        # positive 197 witnesses and the surviving 198 sign directly readable.
        for path in order["path"]:
            for key,stage in (("before",pre),("after",post)):
                path[key]=direct(stage,path["support"],TARGETS,HOLDER,models=True)
    result={"design":gate, "selection_source":ref(EARLY_STAGE), "actual_reader":ref(Path(actual.__file__)),
            "holder":HOLDER, "targets":TARGETS,"reference_births":[197,198],
            "reference_stage_sha256":actual.digest(post),"stage_before_sha256":actual.digest(pre),
            "support_orders":data["orders"],"deduplicated_retained_supports":data["scoring_order"],
            "minimality":"One-deletion necessity verified on the final pins. The other word is the exact complement."}
    return write("supports.json",result)


def target_ledger(stages):
    result={}
    for birth,stage in stages.items():
        literal=direct(stage,ORIGINALS,TARGETS,HOLDER,models=True)
        with actual._Reader(stage) as sat:
            cross=sat.bins(ORIGINALS,TARGETS,HOLDER,witness=False)
        assert literal["holder_masks"]==cross["holder_masks"]
        result[str(birth)]=literal
    assert result["197"]["holder_masks"]==[3,3] and result["198"]["holder_masks"]==[1,2]
    for prev,last in (("198","347"),("347","348")):
        a=result[prev]["holder_masks"]
        b=result[last]["holder_masks"]
        assert all(y & ~x == 0 for x,y in zip(a,b)) and b in ([1,2],[0,0])
    return result


def projection(mask,which):
    # 4-bit word order (physical, reference, first port, second port).
    return sum(1<<i for i in range(8)
               if any(mask & (1<<joint) for joint in range(16)
                      if (joint&3) + 4*((joint>>which)&1)==i))


def independently_expected(actual_stage,reference,support):
    """Pinned S makes the two complete stages independent inside each selected bin."""
    formula=[[sign*(n+1) for n in law] for law in actual_stage for sign in (1,-1)]
    reference_masks=direct(reference,support,TARGETS,HOLDER,models=False)["holder_masks"]
    masks=[]
    with Cadical195(bootstrap_with=formula) as system:
        for target,refmask in zip(TARGETS,reference_masks,strict=True):
            bin_pins=actual._bin_pins(support,target)
            mask=0
            for code in range(8):
                h,a,b=(code>>2,(code>>1)&1,code&1)
                assumptions=[*bin_pins,*(actual._pin(n,bit) for n,bit in zip(LAW348,(h,a,b),strict=True))]
                if system.solve(assumptions=assumptions):
                    for sign in (0,1):
                        if refmask & (1<<sign):
                            mask|=1<<(8*h+4*sign+2*a+b)
            masks.append(mask)
    return masks


def summarize(before,after):
    a,b=before[0]|before[1],after[0]|after[1]
    raw=[projection(mask,3) for mask in (a,b)]
    refout=[projection(mask,2) for mask in (a,b)]
    return {"per_bin_joint_masks":{"before":before,"after":after},"pooled_joint_masks":[a,b],
            "raw_triple_masks":raw,"substituted_triple_masks":refout,
            "raw_8_to_6":raw==[255,126],"substituted_8_to_6":refout==[255,126],
            "missing_before_substituted":[f"{i:03b}" for i in range(8) if not refout[0]&(1<<i)],
            "missing_after_required_mixed":[f"{i:03b}" for i in range(1,7) if not refout[1]&(1<<i)]}


def binding(commit,support_seal):
    import tuple_projector
    declared=frozen(commit)
    selection_file=OUT/"supports.json"
    saved=subprocess.check_output(["git","show",f"{support_seal}:{selection_file.relative_to(ROOT)}"],cwd=ROOT)
    assert saved==selection_file.read_bytes()
    selected=json.loads(saved)
    assert selected["design"]==declared and selected["selection_source"]["sha256"]==EARLY_SHA
    base,early=early_stages()
    reference=base+early
    before,after=later_stages(base,early)
    ledger=target_ledger({197:base+early[:-1],198:reference,347:before,348:after})
    preserved=ledger["347"]["holder_masks"]==ledger["348"]["holder_masks"]==[1,2]
    summaries,details={},[]
    for candidate in selected["deduplicated_retained_supports"]:
        support=tuple(candidate["support"])
        actual_pre=independently_expected(before,reference,support)
        actual_post=independently_expected(after,reference,support)
        table=tuple_projector.analyze(reference,before,after,support,TARGETS,holder=HOLDER,ports=(44,74))
        pre=[one["before"]["joint"]["mask"] for one in table["bins"]]
        post=[one["after"]["joint"]["mask"] for one in table["bins"]]
        assert pre==actual_pre and post==actual_post
        pared=summarize(pre,post)
        assert all((mask & sum(1<<n for n in range(16) if ((n>>3)&1)!=((n>>2)&1)))==0 for mask in (*pre,*post))
        for ix,stage in enumerate(("before","after")):
            projected=table["pooled"][stage]
            assert projected["joint"]["mask"]==pared["pooled_joint_masks"][ix]
            assert projected["raw"]["mask"]==pared["raw_triple_masks"][ix]
            assert projected["substituted"]["mask"]==pared["substituted_triple_masks"][ix]
        summary={**candidate,**pared,"named_inputs_survive":preserved,
                 "qualified":preserved and pared["raw_8_to_6"] and pared["substituted_8_to_6"]}
        summaries[support]=summary
        details.append({"retained_rank":candidate["rank"],"support":support,"table":table})
    witness_file=write("tuple_witnesses.json.gz",{"four_coordinate_order":["physical_30","reference_30",44,74],
                       "word_mask_index":"ascending binary numeral", "records":details})
    ordered={}
    for order,data in selected["support_orders"].items():
        path=[summaries[tuple(row["support"])] for row in data["path"]]
        for prev,following in zip(path,path[1:]):
            assert set(following["support"]) < set(prev["support"])
            for side in ("before","after"):
                assert all(a & ~b==0 for a,b in zip(prev["per_bin_joint_masks"][side],following["per_bin_joint_masks"][side]))
        last=path[-1]
        ordered[order]={"support_ranks":[p["rank"] for p in path],"final_rank":last["rank"],
                        "final_support":last["support"],"final_result":last,
                        "passing_path_ranks":[p["rank"] for p in path if p["qualified"]],
                        "verified_nested_transitions":len(path)-1}
    # Any missing required word at the loosest retained S is also missing at
    # all earlier, more restrictive supports on that same greedy path.
    result={"design":declared,"support_seal":support_seal,"selected_supports":ref(selection_file),"source_early":ref(EARLY_STAGE),
            "source_later":ref(LATE_STAGE),"reference_stage_sha256":actual.digest(reference),
            "actual_347_stage_sha256":actual.digest(before),"actual_348_stage_sha256":actual.digest(after),
            "holder":HOLDER,"use":348,"joining":LAW348,"targets":TARGETS,"first_accepted_incidence_after_198":True,
            "literal_named_input_record":ledger,"named_inputs_survive_through_use":preserved,
            "terminal_word_requirement":"A pooled physical or reference triple must give all eight words before and exactly the six mixed words after.",
            "unconditional_raw_triple":details[0]["table"]["unconditioned_raw"],
            "scored_deduplicated_retained_supports":len(summaries),"path_summaries":ordered,
            "all_supports_in_rank_order":list(summaries.values()),
            "second_reader":"Separately solve the intact 198 reference holder and the actual (30,44,74) tuple within each fully pinned S-bin; the four-bit masks are the resulting product.",
            "witnesses":ref(witness_file),"source_checksums":[ref(HERE/"conditional.py"),ref(HERE/"tuple_projector.py")]}
    return write("binding.json",result)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("pilot","supports","binding"))
    parser.add_argument("--frozen")
    parser.add_argument("--support-seal")
    args=parser.parse_args()
    start=perf_counter()
    if args.mode=="pilot":
        output=pilot()
    else:
        p=select(args.frozen) if args.mode=="supports" else binding(args.frozen,args.support_seal)
        data=json.loads(p.read_bytes())
        if args.mode=="supports":
            output={"supports":{k:v["support"] for k,v in data["support_orders"].items()},
                    "distinct_retained":len(data["deduplicated_retained_supports"])}
        else:
            output={"ordered_final":{k:v["final_result"] for k,v in data["path_summaries"].items()}}
        output["file"]=ref(p)
    print(json.dumps({**output,"seconds":round(perf_counter()-start,6)}),flush=True)
