"""Extract the single verified history, replay its physical prefixes and check its returning original inputs."""
from contextlib import ExitStack
from itertools import product
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FAMILY = ROOT / "experiments" / HERE.name / (HERE.name + "-E001_offers")
sys.path.insert(0,str(FAMILY))
import scan

SEALED = "e861747297537ac23f2f27dee9c74e604c98b267"
TARGET = (0,3,32,46)


def local_flip_certificate():
    """If the new law rejects an old state, changing only 46 preserves the old law."""
    table = []
    for v12,v15,v9,h in product((0,1), repeat=4):
        old = len({v12,v15,h})>1
        added = len({v9,v15,h})>1
        if old and not added:
            assert len({v12,v15,1-h})>1 and len({v9,v15,1-h})>1
            table.append({"old_values_12_15_9_46":[v12,v15,v9,h],"after_46":1-h})
    return table


def compare_lineage(source, actual, origins):
    before = scan.earlier.split(source, origins)
    correspondence = dict(zip(("0011","1100"),scan.earlier.R_LOST,strict=True))
    result = {}
    for name,targets in actual.items():
        unions = scan.earlier.returning_inputs(before[name], scan.earlier.R, scan.earlier.R_LOST)
        assert all(targets[t] == unions[r] for t,r in correspondence.items())
        result[name] = {"count_per_target":{t:len(targets[t]) for t in correspondence},
                        "originals_at_51":unions,"originals_at_72":targets,"same_originals":True}
    return result


def build():
    path = scan.OUT / "scan.json.gz"
    scan.earlier.check_seal(SEALED,(path,))
    raw = scan.earlier.archived(path)
    w = raw["winner"]
    assert w["rank"]==raw["bound"]==134 and tuple(w["axes"])==TARGET
    origin = scan.offers.origin()
    lower, stages = origin["donor"], origin["stage"]
    events = list(origin["events"])
    events.append({"absolute_birth":72,"knot":w["knot"],"held_pair":w["payer"],"third":9})
    written = lower
    gates = scan.earlier.deep.paid.GateBook()
    assert gates.check(lower)["passes"]
    history = []
    for event in events:
        law,pair = tuple(event["knot"]),tuple(event["held_pair"])
        age = event["absolute_birth"]
        width = scan.earlier.mask_of(written).bit_length()
        pay = scan.earlier.deep.paid.funding(written,law,width,pair)
        assert pay["original_pair_retained"]
        donors = [i for i,k in enumerate(written) if set(pair)<=set(k)]
        if age<=71:
            assert donors == list(event["payer_roster_indices"])
        written += (law,)
        gate = gates.check(written)
        assert gate["passes"] and (age==72 or event["stage_sha256"]==gate["ordered_stage_sha256"])
        history.append({"birth":age,"knot":law,"payer":pair,"third":event["third"],
                        "provenance":"registered next offer at rank 134" if age==72 else "sampled accepted birth",
                        "earlier_payer_indices":donors,"gate_passed":True,"stage_sha256":gate["ordered_stage_sha256"]})
    assert written[:-1] == stages
    assert [h["birth"] for h in history if 46 in h["knot"]] == [71,72]
    assert history[2]["knot"] == (0,3,9)
    assert history[-1]["earlier_payer_indices"]==[102] and written[102] == (12,15,46)
    panel = raw["logicals"][raw["rows"][-1]["logical_index"]]["panels"][w["slot"]]
    cohorts = {c["word"]: [v["input"] for v in c["rows"]] for c in panel["cohorts"]}
    sets = {k: {word:set(v) for word,v in by.items()} for k,by in {"intact":cohorts,**w["restoring_inputs"]}.items()}
    overlap = {word:{k:{j:len(by[word] & other[word]) for j,other in sets.items()} for k,by in sets.items()}
               for word in w["words"]}
    lineage = compare_lineage(stages[:len(lower)+51],w["restoring_inputs"],lower)
    before = {"intact":stages, **scan.earlier.split(stages,lower)}
    forced = {}
    for name, stage in before.items():
        with ExitStack() as stack:
            q = scan.read.Projection(stack, stage, scan.earlier.mask_of(stages))
            pair_table = {}
            for word in w["words"]:
                fixed = scan.read.literals(TARGET, word)
                pair_table[word] = [a+b for a,b in product("01",repeat=2)
                                    if q.read_units(fixed+scan.read.literals((9,15),a+b)) is not None]
            forced[name] = pair_table
    # 71 introduced a fresh name. Keeping the proposed law while dropping 71
    # separates its logical effect from the only payer of this exact offer.
    raw_without_71 = written[:-2] + written[-1:]
    with ExitStack() as stack:
        q=scan.read.Projection(stack,raw_without_71,scan.earlier.mask_of(written))
        without_71 = scan.read.table_mask(q.table(TARGET))
        direct_q = scan.read.Projection(stack,written,scan.earlier.mask_of(written))
        written_law_words = [word for word in (format(i,"03b") for i in range(8)) if direct_q.read(written[-1],word) is not None]
    assert without_71==panel["after_mask"] and len(written_law_words)==6
    assert not any(set(w["payer"])<=set(k) for k in written[:-2])
    return {"study":HERE.name,"seal":SEALED,"source":origin["reference"],"lower_knots":lower,
            "zero_based_roster_indices":True,"physical_prefixes":history,"sampled_births":71,
            "alternative_birth":72,"target":TARGET,"words":w["words"],
            "whole_original_inputs":27,"intact_originals":cohorts,"intact_siblings":panel["cohorts"],
            "target_words_before":scan.read.listed(panel["before_mask"]),"target_words_after":scan.read.listed(panel["after_mask"]),
            "knotted_target":panel["canonical"],"written_law_words":written_law_words,
            "restoration_set_lineage":lineage,"signed_overlap":overlap,"values_on_9_15_before_72":forced,
            "old_knots_containing_46":[written[102]],"single_flip_certificate":local_flip_certificate(),
            "keep_72_but_delete_71":{"target_mask":without_71,"actual_payer_available":False,
                                     "interpretation":"Literal comparison only. Birth 71 is the sole donor for its actual payer."}}


if __name__=="__main__":
    result = build()
    dest = HERE/"witness.json"
    if dest.exists():
        assert json.loads(dest.read_bytes()) == json.loads(json.dumps(result))
    else:
        with dest.open("x") as f:
            json.dump(result,f,indent=2)
            f.write("\n")
    print(len(result["physical_prefixes"]), "legal physical prefixes, with all four signed original-input sets passed on from 51")
