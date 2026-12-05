"""Rebuild the free witness from the sealed physical offer tapes and test the intervening birth 107."""
import argparse
import gzip
import json
from itertools import product
from pathlib import Path
import sys

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FAMILY = ROOT / "experiments" / HERE.name / (HERE.name + "-E001_free")
OUT = ROOT / "artifacts" / HERE.name / FAMILY.name
sys.path.insert(0, str(FAMILY))
import branches
import controls
from lifetime import clauses, literals

SEAL = "893320812319eeeca43a27f781730c11c1330d80"
TARGET = (60, 1, 45, 10)
SIGNS = ("0000", "1111")
MIDDLE = (58, 1, 45, 10)
MIDDLE_LOST = ("0111", "1000")


def query(stage, axis, word, extra=()):
    cnf = [c for law in stage for c in clauses(law)] + list(extra)
    models = set()
    with Solver(name="g4", bootstrap_with=cnf) as solver:
        while solver.solve(assumptions=literals(axis, word)):
            original = solver.get_model()[:27]
            models.add(sum(1 << i for i,n in enumerate(original) if n > 0))
            solver.add_clause([-lit for lit in original])
    return sorted(models)


def block(axis, words):
    return [[-v for v in literals(axis, word)] for word in words]


def mark_107(base, events, book):
    """Sensitivity asked only after stopping, on the already recorded physical history."""
    laws = tuple(tuple(e["knot"]) for e in events)
    before = base + laws[:106]
    missing = controls.Arm("omit_107", before, (), ())
    payments = []
    for age in range(108,115):
        e = events[age-1]
        item = missing.retain(book, age, tuple(e["knot"]), tuple(e["held_pair"]),
                              controls.width(base + laws[:age-1]), require_drawn=True)
        payments.append({"birth":age, "actual_payer":e["held_pair"],
                         "passes":item["passes"], "reason":item["reason"]})
        if not item["passes"]:
            break
    raw = base + laws[:106] + laws[107:]
    tests = {}
    for label, extras in (("omit_107", ()), ("reimpose_58_reading_only", block(MIDDLE, MIDDLE_LOST)),
                          ("reimpose_99_reading_only", block(controls.R, controls.R_WORDS))):
        tests[label] = {word:query(raw, TARGET, word, extras) for word in SIGNS}
    return {"birth":107, "knot": laws[106], "reading":MIDDLE, "excluded":MIDDLE_LOST,
            "subsequent_payment":payments, "restored_originals":tests,
            "status":"Post-outcome diagnostic on the reached history. The separate matched private-pair comparison at 107 was outside the registered test."}


def check_two_routes(removals,stage,donor):
    """Look for return routes that survive reinstating the earlier reading on 58."""
    counts = {}
    compare = {"N":(len(donor)+98,), "MK":(len(donor)+17,len(donor)+21),
               "D":(donor.index((1,11,21)),), "J":(len(donor)+12,)}
    for name, omit in compare.items():
        cut = tuple(law for i,law in enumerate(stage) if i not in omit)
        ids = {word:query(cut,TARGET,word,block(MIDDLE,MIDDLE_LOST)) for word in SIGNS}
        assert all(set(ids[word]) <= set(removals[name]["open"][word]) for word in SIGNS)
        counts[name] = ids
    return {"reimposed_reading":MIDDLE,"excluded":MIDDLE_LOST,"returning_originals":counts,
            "description":"Post-outcome comparison on the four original stopping-test deletions."}


def build():
    engine = branches.registered()
    tape = OUT / "physical/group-1.json"
    scores = OUT / "readings/group-1.json.gz"
    engine.check_seal(SEAL, (tape, scores))
    origin = branches.origin()
    physical = json.loads(tape.read_bytes())
    with gzip.open(scores) as f:
        records = json.load(f)
    target, = [v for v in records["losses"] if v["primary"]]
    assert tuple(target["axes"]) == TARGET and tuple(target["words"]) == SIGNS
    events = list(origin["events"]) + physical["accepted_events"]
    donor = origin["donor"]
    stage = donor
    book = controls.paid.GateBook()
    assert book.check(stage)["passes"]
    primary = []
    for i,event in enumerate(events,1):
        law, pair = tuple(event["knot"]), tuple(event["held_pair"])
        donors = [j for j, old in enumerate(stage) if set(pair) < set(old)]
        assert i == event["birth"] and donors == event["payer_roster_indices"] and donors
        assert tuple(sorted((*pair,event["third"]))) == law
        stage += (law,)
        gate = book.check(stage)
        assert gate["passes"] and gate["ordered_stage_sha256"] == event["stage_sha256"]
        primary.append({"birth":i, "knot":law,"payer":pair,"third":event["third"],"payer_roster_indices":donors,
                        "raw_draw_in_stream":event["raw_draw"],"after_gate_sha256":event["stage_sha256"]})
    assert len(events) == 114 and [i for i,e in enumerate(events,1) if 60 in e["knot"]] == [104,114]
    before = stage[:-1]
    rows = []
    for word, retained in zip(SIGNS, target["intact_originals"], strict=True):
        ids = query(before, TARGET, word)
        assert not query(stage, TARGET, word)
        sibling = str(1-int(word[0])) + word[1:]
        assert set(ids) <= set(query(stage, TARGET, sibling))
        assert len(ids) == retained["cohort"] == 24
        state = int(retained["rows"][0]["before"],16)
        flipped = state ^ (1 << 60)
        assert controls.deep.law_holds(flipped,stage)
        rows.append({"word":word,"sibling":sibling,"signed_originals":ids,"example_before":hex(state),"example_after":hex(flipped)})
    # On every rejected state the new triple is constant. Birth 104 is the only previous occurrence of 60.
    for v17,v19,v58,h in product(range(2),repeat=4):
        if len({v17,v19,h}) > 1 and v17 == v58 == h:
            assert len({v17,v19,1-h}) > 1 and len({v17,v58,1-h}) > 1
    omissions = {"N":(len(donor)+98,), "M":(len(donor)+17,), "K":(len(donor)+21,),
                 "MK":(len(donor)+17,len(donor)+21),"D":(donor.index((1,11,21)),),"J":(len(donor)+12,)}
    removals = {}
    for key,omit in omissions.items():
        remaining=tuple(law for i,law in enumerate(stage) if i not in omit)
        modes={"open":(),"R_only":block(controls.R,controls.R_WORDS),"Q_only":block(controls.Q,controls.Q_WORDS)}
        result={mode:{word:query(remaining,TARGET,word,extra) for word in SIGNS} for mode,extra in modes.items()}
        counts = {"N":32, "M":0, "K":0, "MK":16, "D":6, "J":2}
        assert all(len(result["open"][w]) == counts[key] and not result["R_only"][w] for w in SIGNS)
        if key in ("MK","D","J"):
            assert all(not result["Q_only"][w] for w in SIGNS)
        removals[key]=result
    return {"input_freeze":physical["authority"],"raw_freeze":SEAL,"source_lower_seed":origin["reference"]["donor_seed"],
            "initial_knots":donor, "physical_prefix":primary,"stream_restart_after_99":True,"target":TARGET,
            "excluded":SIGNS,"native":target["canonical"],"winner":records["decision"],"intact":rows,
            "signed_deletion_original_inputs":removals,"paid_at_114":records["payments"]["steps"][-1],
            "diagnostic_107":mark_107(donor,events,book),
            "earlier_reading_on_58":check_two_routes(removals,stage,donor)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    result = build()
    value = json.dumps(result,indent=2)+"\n"
    dest=HERE/"witness.json"
    if parser.parse_args().write:
        with dest.open("x") as out:
            out.write(value)
    else:
        assert json.loads(dest.read_bytes()) == json.loads(value)
    print("Verified the physical start, 114 accepted births, solo flip, signed input sets and the recorded sensitivity at 107.")
