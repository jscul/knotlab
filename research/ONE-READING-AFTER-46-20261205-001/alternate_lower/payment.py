"""Replay exact gates and payments for the single lower omission through birth 77."""

import argparse
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
import subprocess

from pysat.solvers import Minisat22


ROOT = Path(__file__).resolve().parents[3]
SCOPE = "ONE-READING-AFTER-46-20261205-001"
RAW = "f65e70a10d694aef47c40fed98da8658ddb66b1d"
ORIGIN = "0408e5ca0902bee45e9ebd83af0bdee48f8135af"
TAPE = f"artifacts/{SCOPE}/{SCOPE}-E001_free/streams/stream-5/physical.json"
INDEX, SOURCE, END = 21, 24, 77
LOWER = (3,13,25)
PREFIX_VERIFIER = ("experiments/REUSE-JOINT-23-20261204-001/"
                   "REUSE-JOINT-23-20261204-001-E001_later_free_use/growth/prefix_proof.py")
COVER_VERIFIER = ("experiments/FRESH-SPONSOR-446-20261204-001/"
                  "FRESH-SPONSOR-446-20261204-001-E001_fresh_sponsor/gate/coverage.py")
LOWER_PREPARER = ("experiments/PROSPECTIVE-LOWER-REUSE-20261205-001/"
                  "PROSPECTIVE-LOWER-REUSE-20261205-001-E001_fresh_growth/control.py")
SOURCE_ORDER = ("experiments/FROM-UNSELECTED-LAYERS-20261205-001/"
                "FROM-UNSELECTED-LAYERS-20261205-001-E001_free/source.py")


def need(condition, detail):
    if not condition:
        raise ValueError(detail)


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def sealed(path, revision, refs, expected=None):
    blob = subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)
    hashed = sha256(blob).hexdigest()
    need(expected is None or expected == hashed, f"Sealed input differs for {path}")
    refs[path] = {"revision": revision, "sha256": hashed}
    return blob


def input_history(refs):
    suffix = json.loads(sealed(TAPE, RAW, refs))
    origin = suffix["origin"]
    older = origin["parent"]
    donor, formed = (json.loads(sealed(older[key]["path"], older["seal"], refs, older[key]["sha256"]))
                     for key in ("donor","formation"))
    k_ref = origin["repeat_tape"]
    repeat = json.loads(sealed(k_ref["path"],ORIGIN,refs,k_ref["sha256"]))
    base = tuple(map(tuple,donor["base"]))
    births = tuple(map(tuple,formed["births"][:24]+repeat["births"][:22]+suffix["births"][:END-46]))
    events = formed["accepted_events"][:24]+repeat["accepted_events"][:22]+suffix["accepted_events"][:END-46]
    need(suffix["group"] == 5 and origin["seal"] == ORIGIN and origin["stream"] == 6
         and suffix["birth_offset"] == repeat["terminal_absolute_birth"] == origin["birth"] == 46
         and len(base) == 34 and base[INDEX] == LOWER and len(births) == len(events) == END
         and births[23] == (8,21,28) and births[45] == (4,13,29) and births[-1] == (25,29,50)
         and digest(base+births[:24]) == older["stage_sha256"] == repeat["whole_source_stage"]
         and digest(base+births[:46]) == origin["stage_sha256"] == repeat["stage_sha256"] == suffix["whole_source_stage"],
         "The assembled actual history differs from its three sealed phases")
    need(events[71]["held_pair"] == [1,48] and events[71]["third"] == 50 and events[71]["gate_reason"] == "fresh"
         and events[-1]["held_pair"] == [25,29], "The target or holder introduction differs")
    return base,births,events


def clauses(roster):
    return [c for knot in roster for c in (tuple(n+1 for n in knot),tuple(-n-1 for n in knot))]


def model(solver):
    return sum(1 << (v-1) for v in solver.get_model() if v > 0)


def terminal_cover(roster):
    """Provide a SAT completion for each uncovered word modulo global complement."""
    names = tuple(sorted({n for knot in roster for n in knot}))
    need(names == tuple(range(len(names))),"The stored proof uses positional bits on a contiguous roster")
    written = set(roster)
    columns = [0]*len(names)
    witnesses = []
    with Minisat22(bootstrap_with=clauses(roster)) as sat:
        for a,b,c in combinations(names,3):
            for word in range(1 if (a,b,c) in written else 0,4):
                ab,ac = columns[a]^columns[b],columns[a]^columns[c]
                bits_b = ab if word & 2 else ~ab
                bits_c = ac if word & 1 else ~ac
                if bits_b & bits_c & ((1 << len(witnesses))-1):
                    continue
                pin = [-a-1,b+1 if word & 2 else -b-1,c+1 if word & 1 else -c-1]
                need(sat.solve(assumptions=pin),f"Actual gate lacks {word:03b} on {(a,b,c)}")
                state = model(sat)
                flag = 1 << len(witnesses)
                for n in names:
                    if state & (1 << n):
                        columns[n] |= flag
                witnesses.append(state)
    full = (1 << len(names))-1
    rows = [hex(n) for n in sorted({min(state,full^state) for state in witnesses})]
    return {"format":"nae-gate-model-cover-v1","passes":True,"names":list(names),"stage_sha256":digest(roster),
            "models":rows,"model_count":len(rows),"models_sha256":digest(rows),"sat_calls":len(witnesses)}


def certify(base,births,refs):
    issued = terminal_cover(base+births)
    known = {n for law in base for n in law}
    before = []
    with Minisat22(bootstrap_with=clauses(base)) as sat:
        for age,knot in enumerate(births,1):
            if known.issuperset(knot):
                need(sat.solve(assumptions=[-n-1 for n in knot]),f"Actual prefix lacks the equal word before {age}")
                before.append([age,hex(model(sat))])
            known.update(knot)
            sat.append_formula(clauses((knot,)))
    receipt = {"format":"nae-accepted-prefix-model-cover-v1","base_sha256":digest(base),"births_sha256":digest(births),
               "prefixes_certified":len(births)+1,"terminal":issued,"before_equal_zero":before,"before_equal_zero_sha256":digest(before)}
    for path in (PREFIX_VERIFIER,COVER_VERIFIER):
        need((ROOT/path).read_bytes() == sealed(path,RAW,refs),"The frozen gate verifier changed")
    spec = spec_from_file_location("_alternate_lower_prefix_checker",ROOT/PREFIX_VERIFIER)
    checker = module_from_spec(spec)
    spec.loader.exec_module(checker)
    verified = checker.verify(base,births,receipt)

    # Deleting a single law keeps every true witness for every required old
    # word. It adds only the two equal-word obligations on the erased triple.
    cut = base[:INDEX]+base[INDEX+1:]+births
    need({n for law in base[:INDEX]+base[INDEX+1:] for n in law} == set(range(27)),"The erased roster loses an original name")
    with Minisat22(bootstrap_with=clauses(cut)) as sat:
        need(sat.solve(assumptions=[-n-1 for n in LOWER]),"The deleted roster lacks the erased triple's equal word")
        zero = model(sat)
    erased_mask = sum(1 << n for n in LOWER)
    law_masks = [sum(1 << n for n in law) for law in cut]
    need(zero & erased_mask == 0 and all(zero & law not in (0,law) for law in law_masks),"The equal-word witness does not replay")
    return {"actual":verified,"actual_certificate":receipt,
            "omit_index_21":{"prefixes_certified":len(births)+1,"terminal_sha256":digest(cut),
                             "terminal_complete_equal_000_witness":hex(zero),"erased_axes":LOWER,
                             "verification":"Actual cover witnesses persist in every corresponding cut. The terminal equal witness and its complement satisfy every earlier cut, covering the only newly required words."}}


def donor_table(indexed,pairs):
    return {p:[i for i,knot in indexed if set(p).issubset(knot)] for p in pairs}


def payments(base,births,events):
    rows = []
    failures = []
    for age,(knot,event) in enumerate(zip(births,events,strict=True),1):
        stage = base+births[:age-1]
        drawn = tuple(event["held_pair"])
        menu = tuple(combinations(knot,2))
        true_donors = donor_table(tuple(enumerate(stage)),menu)
        need(event.get("absolute_birth",event["birth"]) == age and tuple(event["knot"]) == knot
             and event["verdict"] == "accepted" and event["stage_sha256"] == digest(stage+(knot,))
             and drawn in menu and true_donors[drawn] == event["payer_roster_indices"] and true_donors[drawn],
             "The actual accepted draw lacks its recorded earlier donors")
        cut_donors = {p:[i for i in ds if i != INDEX] for p,ds in true_donors.items()}
        drawn_present = bool(cut_donors[drawn])
        alias = [p for p,ds in cut_donors.items() if ds and p != drawn]
        status = "static_after_refusal" if failures else "paid" if drawn_present else "first_refusal"
        row = {"birth":age,"knot":knot,"drawn_pair":drawn,"actual_drawn_donors_in_intact_order":true_donors[drawn],
               "cut_drawn_donors_in_intact_order":cut_donors[drawn],"cut_other_held_pairs":alias,"cut_chronology":status}
        if not drawn_present:
            failures.append({**row,"all_pair_donors_in_cut_in_intact_order":[[p,cut_donors[p]] for p in menu]})
        rows.append(row)
    unavailable, = failures
    need(unavailable["birth"] == 32 and unavailable["actual_drawn_donors_in_intact_order"] == [INDEX]
         and unavailable["cut_other_held_pairs"] == [],"Wrong unavoidable funding barrier")
    need(rows[45]["cut_drawn_donors_in_intact_order"] == rows[76]["cut_drawn_donors_in_intact_order"] == [len(base)+31],
         "A later payer has a donor other than the unpaid birth")
    return {"actual_paid_births":len(rows),"strict_cut_last_paid":31,"all_lost_actual_payers":failures,
            "alternative_payers_last_possible_birth":31,"required_substitutions_before_obstruction":0,
            "later_static_payer_from_32":{"46":rows[45],"77":rows[76]},"rows":rows}


def source_boundary(base,births,refs):
    relevant = tuple(combinations(LOWER,2))
    rows = {}
    for age in (SOURCE-1,SOURCE):
        intact = tuple(enumerate(base+births[:age]))
        true_donors = donor_table(intact,relevant)
        cut_donors = donor_table(tuple((i,k) for i,k in intact if i != INDEX),relevant)
        need(all(true_donors[p] == [INDEX] and not cut_donors[p] for p in relevant),"A sibling lower pair can repay at M")
        rows[age] = [{"pair":p,"true_donors":true_donors[p],"cut_donors":cut_donors[p]} for p in relevant]
    prep = sealed(LOWER_PREPARER,RAW,refs).decode()
    enroll = sealed(SOURCE_ORDER,RAW,refs).decode()
    need('"D_has_no_paying_pair_before_M" if not repay["passes"]' in prep
         and 'if chronology["status"] != "funded_pre_M":' in prep
         and enroll.index('if not baseline["passes"]:') < enroll.index('self.prepared, self.shadows = request_shadows(comparison)'),
         "The frozen preparation order changed")
    return {"before_and_through_M_lower_pairs":rows,"inherited_baseline_status":"D_has_no_paying_pair_before_M",
            "source_pair_supplement_reached":False}


def run():
    refs = {}
    base,births,events = input_history(refs)
    return {"raw_seal":RAW,"origin_seal":ORIGIN,"stream_index":5,"through_birth":END,"erased_starting_index":INDEX,
            "erased_knot":LOWER,"archive":refs,"payments":payments(base,births,events),
            "pre_M_source_boundary":source_boundary(base,births,refs),"gates":certify(base,births,refs)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    opts = parser.parse_args()
    data = (json.dumps(run(),sort_keys=True,separators=(",", ":"))+"\n").encode("ascii")
    if opts.write:
        path = Path(__file__).with_suffix(".json")
        if path.exists():
            need(path.read_bytes() == data,"The saved payment replay differs")
        else:
            with path.open("xb") as out:
                out.write(data)
    print(f"Alternate-lower payment receipt SHA-256 {sha256(data).hexdigest()}")
