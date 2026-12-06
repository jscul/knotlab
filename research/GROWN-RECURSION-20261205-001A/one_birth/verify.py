"""Check the registered signed test on every fully funded one-write alternative."""
from argparse import ArgumentParser
from collections import defaultdict
from copy import deepcopy
import gzip
from hashlib import sha256
import json
from pathlib import Path

from options import archive, HERE, physical
import reading


def read(path):
    return json.loads(path.read_bytes())


def evaluate(release, structure, payment):
    candidates = {(c["stream"],c["birth"],tuple(c["knot"])):c["panels"] for c in structure["options"]}
    by_stage = defaultdict(list)
    funded_laws = set()
    options = payment["evidence"]["options"]
    assert candidates.keys() == {(c["stream"],c["birth"],tuple(c["knot"])) for c in options}
    for opt in options:
        if opt["all_seventeen"]:
            law=tuple(opt["knot"])
            key=(opt["stream"],opt["birth"],law)
            funded_laws.add(key)
            by_stage[key[:2]].append((law,tuple(opt["payer"]),candidates[key]))
    source=physical.fixed()
    engine=physical.registered()
    attempts, witnesses=[],[]
    for stream in range(8):
        tape=archive(release,stream,"physical.json")
        cursor=reading.start(source["base"],source["births"],source["events"])
        stage=source["stage"]
        for index,actual in enumerate(tape["accepted_events"]):
            age=actual["birth"]
            for law,payer,panels in by_stage[stream,age]:
                third,=set(law)-set(payer)
                after=stage+(law,)
                support=[i for i,k in enumerate(stage) if set(payer)<set(k)]
                assert support and law not in stage
                event={"birth":age,"absolute_birth":age,"held_pair":payer,"third":third,"knot":law,"verdict":"accepted",
                       "stage_sha256":engine.digest(after),"payer_roster_indices":support,"origin":"static_unoffered_test"}
                # Gate certificates are immutable by ordered-stage digest. All physical and comparison histories are copied.
                alternate=deepcopy(cursor,{id(cursor.book):cursor.book})
                alternate.observe(age,law,after,offer=event)
                paid=alternate.retained_steps[-1]["arms"]
                assert len(paid)==17 and all(a["passes"] for a in paid.values())
                watching={(p["holder"],p["slot"],tuple(p["words"])) for p in panels}
                found=[]
                for loss in alternate.losses:
                    site=(loss["holder"],loss["slot"],tuple(sorted(loss["words"])))
                    if loss["birth"]!=age or site not in watching:
                        continue
                    case={k:loss[k] for k in ("birth","knot","payer","axes","holder","holder_birth","slot","words","gates","primary")}
                    case.update(stream=stream,same_actual_pair=list(payer)==actual["held_pair"],
                                same_actual_knot=list(law)==actual["knot"],actual_payer=actual["held_pair"],actual_third=actual["third"])
                    found.append(case)
                    if loss["primary"]:
                        matched_draws=[row[0] for row in tape["raw"] if 99+row[1]==age and tuple(row[4])==law and tuple(row[2])==payer]
                        assert not matched_draws
                        witnesses.append({"case":case,"lower":source["base"],"inherited_source":source["reference"],
                                        "real_prefix_before_tip":[*source["events"],*tape["accepted_events"][:index]],
                                        "raw_before_tip":tape["raw"][:actual["raw_draw"]-1],"alternative":event,
                                        "canonical":loss["canonical"],"signed":loss["signed"],"all_comparisons_after_99":alternate.retained_steps})
                attempts.append({"stream":stream,"birth":age,"knot":law,"payer":payer,"targets":panels,"exact_cases":found})
            actual_law=tuple(actual["knot"])
            stage += (actual_law,)
            assert cursor.observe(age,actual_law,stage,offer=actual) is None
    unique={(r["case"]["stream"],r["case"]["birth"],tuple(r["case"]["knot"])) for r in witnesses}
    unique_payers={(r["case"]["stream"],r["case"]["birth"],tuple(r["case"]["knot"]),tuple(r["case"]["payer"])) for r in witnesses}
    counts={"structural_knots":len(candidates),"possible_payers":len(options),"physical_legal_knots":len({(o["stream"],o["birth"],tuple(o["knot"])) for o in options if o["physical"]}),
            "all_seventeen_paid_knots":len(funded_laws),"all_seventeen_paid_payers":len(attempts),
            "fully_signed_and_paid_knots":len(unique),"fully_signed_and_paid_payers":len(unique_payers)}
    return counts,attempts,witnesses


def main():
    args=ArgumentParser(description=__doc__)
    args.add_argument("--release",required=True)
    release=args.parse_args().release
    paths=(HERE/"options.json",HERE.parent/"one_birth_payment/result.json")
    structure,payment=map(read,paths)
    assert structure["release"]==release
    counts,attempts,witnesses=evaluate(release,structure,payment)
    result={"release":release,"input_hashes":{p.name:sha256(p.read_bytes()).hexdigest() for p in paths},
            "counts":counts,"attempts":attempts,"passing":[row["case"] for row in witnesses],"new_raw_draws":0}
    (HERE/"result.json").write_text(json.dumps(result,separators=(",",":"))+"\n")
    if witnesses:
        (HERE/"witnesses.json.gz").write_bytes(gzip.compress(json.dumps(witnesses,separators=(",",":")).encode(),mtime=0))
    print(json.dumps(counts))


if __name__=="__main__":
    main()
