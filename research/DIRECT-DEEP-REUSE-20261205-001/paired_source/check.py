"""Check the frozen four funded source comparisons on the seventh physical history."""

from contextlib import ExitStack
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
FAMILY = ROOT / "experiments" / TICKET / (TICKET + "-E001_direct")
spec = spec_from_file_location("direct_use_study", FAMILY / "job.py")
study = module_from_spec(spec)
spec.loader.exec_module(study)
deep = study.previous.deep
read = deep.read
control = deep.paid
original = study.original
need = original.require

RAW_SEAL = "fc18fbfec51c7dc89f395eb28b792bc6d3f6120f"
PLAN_SEAL = "32312ed84cfb738a9b17678e741aab1692418fa5"
Q = (0, 1, 6, 10)
R = (0, 1, 45, 10)
TARGET_SIGNS = ("0111", "1000")


def panels(stage, axes, quartet, forbidden):
    result = {}
    exclusions = [tuple(-lit for lit in read.literals(quartet, w)) for w in forbidden]
    for setting, extra in (("free", ()), ("reinstate_Q", exclusions)):
        with ExitStack() as stack:
            probe = read.Projection(stack, stage, deep.names_mask(stage), extra)
            result[setting] = {
                label: {w: hex(v) for w in read.WORDS if (v := probe.read(names, w)) is not None}
                for label, names in (("target", axes), ("source", quartet)) if names is not None
            }
    return result


def originals(stage, axes, sign):
    examples = {}
    with ExitStack() as stack:
        probe = read.Projection(stack, stage, deep.names_mask(stage))
        while (state := probe.read(axes, sign)) is not None:
            key = state & read.ORIGINAL_MASK
            need(key not in examples, "Duplicate projected original input")
            examples[key] = state
            probe.sat.add_clause([-lit for lit in read.literals(read.ORIGINALS, read.bits(state, read.ORIGINALS))])
    return examples


def paid_step(age, physical, drawn, recorded, branch, stage, cfg, book):
    mapped = cfg.map(physical)
    fixed = tuple(recorded["arms"][branch]["funding"]["chosen"])
    held = control.funding(stage, mapped, max(map(max, stage)) + 1, fixed)
    gate = book.check(stage + (mapped,))
    payers = [row["held_pair"] for row in held["aliases"]]
    need(mapped == tuple(recorded["mapped_knot"]), "Changed paid name mapping")
    return {"birth": age, "physical_knot": physical, "mapped_knot": mapped,
            "drawn": drawn, "mapped_drawn": cfg.map(drawn), "fixed_payer": fixed,
            "fixed_payer_held": fixed in payers, "drawn_payer_held": cfg.map(drawn) in payers,
            "drawn_payer_used": cfg.map(drawn) == fixed and fixed in payers,
            "aliases": held["aliases"], "gate": gate, "passes": fixed in payers and gate["passes"]}


def read_snapshot(raw, stage, cfg, forbidden):
    target = R if max(R) <= max(map(max, raw)) else None
    ordinary = panels(raw, target, Q, forbidden)
    paid = panels(stage, cfg.map(R) if target else None, cfg.map(Q), forbidden)
    for mode in ordinary:
        for label in ordinary[mode]:
            axes = Q if label == "source" else R
            dyad = ordinary[mode][label]
            need(dyad.keys() == paid[mode][label].keys(), "Paid and real projections differ")
            for sign, state in dyad.items():
                full = cfg.lift(int(state, 16))
                need(deep.law_holds(full, stage) and read.bits(full, cfg.map(axes)) == sign
                     and (mode == "free" or read.bits(full, cfg.map(Q)) not in forbidden),
                     "A raw table witness has no constructive lift")
    return {"raw": ordinary, "paid": paid}


def endpoint_inputs(raw_pre, raw_post, paid_pre, paid_post, cfg, forbidden):
    answer = {}
    for sign in TARGET_SIGNS:
        sibling = sign[:2] + sign[2].translate(read.FLIP) + sign[3:]
        before = originals(raw_pre, R, sign)
        kept = originals(raw_post, R, sign)
        flipped = originals(raw_post, R, sibling)
        for stage, names, word, expected in (
            (paid_pre, cfg.map(R), sign, before), (paid_post, cfg.map(R), sign, kept),
            (paid_post, cfg.map(R), sibling, flipped)
        ):
            need(originals(stage, names, word).keys() == expected.keys(), "Paid original inputs differ")
        restricted = [v for v in kept if read.bits(v, Q) not in forbidden]
        examples = []
        for key, state in sorted(kept.items()):
            full = cfg.lift(state)
            moved = (state & ((1 << cfg.boundary) - 1)) | ((state >> cfg.boundary) << (cfg.boundary + cfg.extra))
            lifts = [moved | (bits << cfg.boundary) for bits in range(1 << cfg.extra)]
            accepted = [lift for lift in lifts if deep.law_holds(lift, paid_post)]
            need(full in accepted, "Restored full state failed its private lift")
            examples.append({"original_hex": hex(key), "physical_hex": hex(state), "constructive_hex": hex(full),
                             "Q_word": read.bits(state, Q), "private_extensions": list(map(hex, accepted))})
        answer[sign] = {"before": len(before), "after_same": len(kept), "after_sibling_on_original": len(before.keys() & flipped.keys()),
                        "after_same_with_Q": len(restricted), "before_originals": list(map(hex, sorted(before))),
                        "restored": examples}
    return answer


def run():
    group = 6
    locked = HERE.parent / "near_99" / "selection.json"
    original.check_seal(PLAN_SEAL, (HERE / "plan.md", locked))
    files = [study.path(k, group, compressed) for k, compressed in
             (("donors", False), ("enrollment", False), ("source-control", True), ("later", False), ("later-readings", True))]
    original.check_seal(RAW_SEAL, tuple(files))
    donor, enrollment, source_book, physical, later = map(original.read, files)
    base = tuple(map(tuple, donor["base"]))
    source = source_book["source"]
    neutral = study.previous.Paid(base, enrollment["births"], source, enrollment["accepted_events"])
    frozen = neutral.prepare(False)
    need(frozen["passes"] and original.encode(frozen["selection"]) == original.encode(enrollment["decision"]["baseline"]),
         "Different source payment selected")
    cfg = neutral.setups["baseline"]
    M = source["source_birth"]
    K = original.read(locked)["choice"]["birth"]
    end = 99
    forbidden = tuple(source["old_excluded"])
    laws = tuple(map(tuple, physical["births"]))
    need((M, K) == (18, 22) and laws[K-1] == (6, 13, 21) and laws[end-1] == (11, 42, 45)
         and tuple(source["quartet"]) == Q and forbidden == ("0101", "1010"), "Unexpected frozen case")
    ledger = {row["birth"]: row["baseline"] for row in later["paid"]["accepted_suffix"]}
    book = control.GateBook()
    report = {}
    endpoint_stages = {}
    for branch in ("actual", "omit_M"):
        for omit_K in (False, True):
            arm = branch + ("_without_22" if omit_K else "_with_22")
            stage = cfg.paid[branch]
            raw = neutral.raw[branch]
            snapshots = {}
            history = []
            summary = report[arm] = {"branch": branch, "omit_K": omit_K, "suffix": history, "panels": snapshots}
            for age in range(M+1, end+1):
                law = laws[age-1]
                event = physical["accepted_events"][age-1]
                if omit_K and age == K:
                    history.append({"birth": age, "omitted": True})
                    need(max(law) <= max(map(max, raw)), "Omitting K would change the name clock")
                else:
                    row = paid_step(age, law, tuple(event["held_pair"]), ledger[age], branch, stage, cfg, book)
                    history.append(row)
                    if not row["passes"]:
                        summary["first_failure"] = row
                        break
                    if not omit_K:
                        need(row["gate"] == ledger[age]["arms"][branch]["gate"], "An unchanged arm diverged")
                    raw += (law,)
                    stage += (cfg.map(law),)
                if age in (K-1, K, end-1, end):
                    snapshots[age] = read_snapshot(raw, stage, cfg, forbidden)
                if age == end-1:
                    raw_before, paid_before = raw, stage
                if age == end:
                    need(history[-1]["drawn_payer_used"], "Final paid write used another pair")
                    summary["endpoint_inputs"] = endpoint_inputs(raw_before, raw, paid_before, stage, cfg, forbidden)
                    endpoint_stages[arm] = (paid_before, stage)
            summary["last_verified_birth"] = summary.get("first_failure", {"birth": end+1})["birth"] - 1
    joint = report["omit_M_without_22"]
    if "endpoint_inputs" in joint:
        for sign, row in joint["endpoint_inputs"].items():
            intact = set(report["actual_with_22"]["endpoint_inputs"][sign]["before_originals"])
            for witness in row["restored"]:
                real = int(witness["physical_hex"], 16)
                need(witness["original_hex"] not in intact and witness["Q_word"] in forbidden
                     and not deep.law_holds(real, (laws[M-1],)) and not deep.law_holds(real, (laws[K-1],)),
                     "Unexpected restoring original or erased-law value")
                low_mask = (1 << cfg.boundary) - 1
                real_part = (real & low_mask) | ((real >> cfg.boundary) << (cfg.boundary + cfg.extra))
                extensions = [real_part | (bits << cfg.boundary) for bits in range(1 << cfg.extra)]
                for other, stages in endpoint_stages.items():
                    if other != "omit_M_without_22":
                        for stage in stages:
                            need(not any(deep.law_holds(value, stage) for value in extensions),
                                 "A restored complete state can extend after either erased law is reinstated")
    return {"plan_seal": PLAN_SEAL, "raw_seal": RAW_SEAL, "source_template": frozen["selection"],
            "private_lift": cfg.source_proof, "M": M, "K": K, "N": end, "Q": Q, "target": R,
            "source_signs": forbidden, "target_signs": TARGET_SIGNS, "comparisons": report,
            "certificates": book.proofs}


if __name__ == "__main__":
    result = run()
    out = HERE / "receipt.json.gz"
    if out.exists():
        need(original.encode(original.read(out)) == original.encode(result), "Existing receipt differs")
    else:
        study.write(out, result)
    for name, arm in result["comparisons"].items():
        failure = arm.get("first_failure", {})
        print(name, arm["last_verified_birth"], "failure", failure.get("birth"), "payer", failure.get("fixed_payer"),
              "aliases", [r["held_pair"] for r in failure.get("aliases", ())], "gate", failure.get("gate", {}).get("passes"),
              "inputs", [(r["before"], r["after_same"], r["after_sibling_on_original"])
                         for r in arm.get("endpoint_inputs", {}).values()])
