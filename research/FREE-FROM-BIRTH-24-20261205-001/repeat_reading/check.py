"""Retrospective matched control for the reading made by the recorded repeat."""

from contextlib import ExitStack
import gzip
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
from subprocess import check_output


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
FAMILY = f"{TICKET}-E001_free"
SEAL = "c35ee4534c1badeaa9ecb8d5e8bd1fcae1f826d7"
STREAM = f"artifacts/{TICKET}/{FAMILY}/streams/stream-6"
K, USE = 46, 58
REPEAT, PAYER, THIRD = (4, 13, 29), (13, 29), 4
USE_KNOT, USE_PAYER = (6, 15, 44), (6, 15)
R, T = (3, 4, 29, 25), (3, 4, 44, 25)
WORDS = ("0110", "1001")


def load_reader():
    path = Path(f"experiments/{TICKET}/{FAMILY}/reading.py")
    sealed = check_output(["git", "show", f"{SEAL}:{path.as_posix()}"], cwd=ROOT)
    if (ROOT / path).read_bytes() != sealed:
        raise ValueError("The historical source reader differs from its seal")
    spec = spec_from_file_location("repeat_as_receiving_reading", ROOT / path)
    result = module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


reading = load_reader()
source, transfer = reading.source, reading.transfer
read, require, Arm = source.read, source.require, source.Arm
Q, Q_WORDS = reading.Q, reading.Q_WORDS
CONFIG = {"R": R, "R_words": WORDS, "Q": Q, "Q_words": Q_WORDS}


def saved_prefix():
    donor, formation, origin_refs = reading._closed_prefix()
    repeat, repeat_ref = source.request.recorded(SEAL, f"{STREAM}/K.json")
    later, later_ref = source.request.recorded(SEAL, f"{STREAM}/N.json")
    measured, measured_ref = source.request.recorded(SEAL, f"{STREAM}/source.json.gz")
    stop = USE - reading.M
    suffix, events = later["births"][:stop], later["accepted_events"][:stop]
    require(repeat["terminal_absolute_birth"] == K and repeat["births"] == suffix[:K - reading.M]
            and repeat["accepted_events"] == events[:K - reading.M] and later["group"] == 6,
            "The repeat checkpoint does not belong to the same physical continuation")
    base = read.laws_of(donor["base"])
    stage = base + read.laws_of(formation["births"])
    require(read.stamp(stage) == reading.STAGE_SHA256 == later["whole_source_stage"], "The saved prefix has a different donor")
    offer_at = {}
    stages = {reading.M: stage}
    accepted_raw = [row for row in later["raw"][:events[-1]["raw_draw"]] if row[5] == "accepted"]
    for age, (law, event, raw) in enumerate(zip(suffix, events, accepted_raw, strict=True), reading.M + 1):
        law = tuple(law)
        chosen = source.validate_accepted(stage, law, stage + (law,), event, age)
        require(raw[:6] == [event["raw_draw"], event["local_birth"], list(chosen), event["third"], list(law), "accepted"],
                "A recorded accepted event disagrees with its raw proposal")
        stage += (law,)
        stages[age], offer_at[age] = stage, event
    require(stages[K][-1] == REPEAT and tuple(offer_at[K]["held_pair"]) == PAYER and offer_at[K]["third"] == THIRD
            and stages[USE][-1] == USE_KNOT and tuple(offer_at[USE]["held_pair"]) == USE_PAYER
            and read.stamp(stages[K]) == repeat["stage_sha256"] and measured["N"] is None,
            "The saved repeat, use, or registered disposition differs")
    selected, = [loss for loss in measured["N_attempts"] if loss["birth"] == USE and tuple(loss["axes"]) == T]
    return base, stages, offer_at, selected, (*origin_refs, repeat_ref, later_ref, measured_ref)


def prepare_repeat(before, marked, book):
    """Apply the registered local construction with the marked write equal to K itself."""
    p = source.width(before)
    q = p + 1
    require(source.width(marked) == p and book.check(before)["passes"], "The repeat needs its lawful all-old prefix")
    protected = set(Q + R + reading.D + reading.J_KNOT + reading.M_KNOT + REPEAT)
    eligible = sorted({pair for k in before for pair in combinations(k, 2) if pair[-1] < 27 and protected.isdisjoint(pair)})
    tried = []
    for rank, (a, b) in enumerate(eligible, 1):
        written = before
        attempt = {"rank": rank, "anchors": (a, b), "setup": [], "arms": {}}
        tried.append(attempt)
        for n, law, pair in ((p, (a, b, p), (a, b)), (q, (a, p, q), (a, p))):
            row = transfer.deep.paid_step(book, written, law, n, pair, "introduce_private_name")
            attempt["setup"].append(row)
            if not row["passes"]:
                break
            written += (law,)
        if len(written) != len(before) + 2:
            continue
        null = (THIRD, p, q)
        for name, law, pair in (("fresh_true", REPEAT, PAYER), ("fresh_null", null, (p, q))):
            attempt["arms"][name] = transfer.deep.paid_step(book, written, law, q + 1, pair, name)
        if not all(row["passes"] for row in attempt["arms"].values()):
            continue
        shifts, bits = ((p, 2),), ((p, a, 1), (q, THIRD, 1))
        arms = {"physical": Arm("physical", marked, (), ()), "bare_K": Arm("bare_K", before, (), ()),
                "fresh_true": Arm("fresh_true", written + (REPEAT,), shifts, bits),
                "fresh_null": Arm("fresh_null", written + (null,), shifts, bits)}
        private_before = Arm("private_before", written, shifts, bits)
        proofs = {role: transfer.layout_proof(arm, marked, marked if role in ("physical", "fresh_true") else before)
                  for role, arm in arms.items()}
        return arms, private_before, {"eligible_anchors": len(eligible), "attempts": tried,
                                      "choice": {"rank": rank, "anchors": (a, b), "private_names": (p, q),
                                                 "true": REPEAT, "null": null, "actual_third": THIRD},
                                      "source_projections": proofs,
                                      "common_private_before_projection": transfer.layout_proof(private_before, before, before)}
    raise ValueError("Every private pair refused in the nominated closed comparison")


def clone_reached(arms):
    return {name: Arm(name, **arm.export()) if arm.first_failure is None else None for name, arm in arms.items()}


def replay_suffix(arms, stages, offers, book):
    steps = []
    endpoints = {K: clone_reached(arms)}
    for age in range(K + 1, USE + 1):
        stage, event = stages[age], offers[age]
        payer, law = tuple(event["held_pair"]), stage[-1]
        n = source.width(stages[age - 1])
        rows = {}
        for name, arm in arms.items():
            row = arm.retain(book, age, law, payer, n, require_drawn=True)
            if row is None:
                row = {"passes": False, "reason": "already_stopped", "first_refusal": arm.first_failure}
            else:
                require(row["drawn_used"] == row["passes"] and row["mapped_drawn"] == arm.names(payer),
                        "A retained step uses a substituted pair")
            rows[name] = row
        require(rows["physical"]["passes"] and rows["physical"]["gate"]["ordered_stage_sha256"] == event["stage_sha256"],
                "The actual paid stage differs from its saved event")
        steps.append({"birth": age, "actual_knot": law, "actual_payer": payer, "arms": rows})
        if age in (USE - 1, USE):
            endpoints[age] = clone_reached(arms)
    return endpoints, steps, {name: arm.first_failure for name, arm in arms.items()}


def proof_snapshot(base, stage, arms):
    m, k, j = (len(base) + b - 1 for b in (reading.M, K, reading.J))
    indices = {"physical": (), "bare_K": (k,), "fresh_true": (), "fresh_null": (k,),
               "omit_M": (m,), "omit_M_K": (m, k), "omit_D": (reading.D_INDEX,), "omit_J": (j,)}
    raw = {name: source.paired.erased(stage, indices[name]) for name in indices}
    return {"width": source.width(stage), "raw": raw,
            "paid": {name: arms[name].stage if arms.get(name) is not None else None for name in raw},
            "maps": {name: {"shifts": arms[name].shifts, "private_bits": arms[name].private_bits,
                            "private_names": tuple(v for v, _, _ in arms[name].private_bits)}
                     if arms.get(name) is not None else {"shifts": (), "private_bits": (), "private_names": ()} for name in raw},
            "omissions": {name: tuple(stage[idx] for idx in cut) for name, cut in indices.items()}}


def exact_siblings(before, after, axes):
    with ExitStack() as stack:
        size = (1 << source.width(after)) - 1
        pre, post = (read.Projection(stack, stage, size) for stage in (before, after))
        start, end = read.table_mask(pre.table(axes)), read.table_mask(post.table(axes))
    canonical = read.quartet_shape(end)
    native = transfer.score.native.verified(tuple(read.listed(end)), 2)
    require(start == read.FULL and end.bit_count() == 14 and tuple(read.listed(start ^ end)) == WORDS
            and canonical["is_knot"] and native["is_knot"],
            "The nominated signed reading is not the recorded 16-to-14 loss")
    cohorts = [transfer.score.cohort(before, after, size, axes, word, 2, axes[2]) for word in WORDS]
    return {"axes": axes, "before_mask": start, "after_mask": end, "canonical": canonical, "native_check": native, "cohorts": cohorts,
            "all_originals_keep_sibling": all(row["all_survive"] for row in cohorts)}


def verify_paid_siblings(proof, arm_before, arm_after, real_n):
    if arm_after is None or arm_before is None:
        return None
    axes = proof["axes"]
    result = {}

    def classes(row):
        return [(entry["original_input"], entry["class"]) for entry in row["rows"]]

    for raw in proof["cohorts"]:
        mapped = transfer.score.cohort(arm_before.stage, arm_after.stage, (1 << (real_n + len(arm_after.private_bits))) - 1,
                                       arm_after.names(axes), raw["word"], 2, arm_after.names((axes[2],))[0])
        require(classes(raw) == classes(mapped), "The fixed paid true comparison changes an original sibling class")
        for entry in raw["rows"]:
            for phase, arm in (("before", arm_before), ("after", arm_after)):
                value = entry[phase]
                if value is not None:
                    physical = int(value, 16)
                    lifted = arm.lift(physical)
                    require(read.bits(lifted, arm.names(range(real_n))) == read.bits(physical, range(real_n))
                            and transfer.deep.law_holds(lifted, arm.stage), "An intact fixed-original state fails its paid lift")
        result[raw["word"]] = {"cohort": mapped["cohort"], "counts": mapped["signed_counts"], "cohorts_match": True}
    return result


def mode_presence(tables):
    return {name: {mode: [word for word in WORDS if word in views["raw"]]
                   for mode, views in arm["tables"]["target"].items()} for name, arm in tables.items()}


def run():
    base, stages, offers, observed, refs = saved_prefix()
    book = source.old_gates.GateBook()
    arms, private_before, match = prepare_repeat(stages[K - 1], stages[K], book)
    reached, history, failures = replay_suffix(arms, stages, offers, book)
    r_proof = exact_siblings(stages[K - 1], stages[K], R)
    t_proof = exact_siblings(stages[USE - 1], stages[USE], T)
    r_proof["paid_true"] = verify_paid_siblings(r_proof, private_before, reached[K]["fresh_true"], source.width(stages[K]))
    t_proof["paid_true"] = verify_paid_siblings(t_proof, reached[USE - 1]["fresh_true"], reached[USE]["fresh_true"], source.width(stages[USE]))
    panels = {}
    for label, age, axes in (("R_after_repeat", K, R), ("T_before_use", USE - 1, T), ("T_after_use", USE, T)):
        snapshot = proof_snapshot(base, stages[age], reached[age])
        tables = transfer.signed_tables(snapshot, axes, WORDS, CONFIG)
        full = {name: transfer.layout_proof(arm, stages[age], snapshot["raw"][name])
                for name, arm in reached[age].items() if arm is not None}
        panels[label] = {"birth": age, "axes": axes, "tables": tables,
                         "restricted_signs": mode_presence(tables), "complete_projection": full}
    initial = panels["R_after_repeat"]["restricted_signs"]
    require(all(not initial[name]["open"] for name in ("physical", "fresh_true"))
            and all(initial[name]["open"] == list(WORDS) for name in ("bare_K", "fresh_null")),
            "The matched repeat does not reproduce the original R switch")
    final = panels["T_after_use"]["restricted_signs"]
    require(all(not final[name]["open"] for name in ("physical", "fresh_true", "omit_M"))
            and all(final[name]["open"] == list(WORDS) and not final[name]["R_only"]
                and final[name]["Q_only"] == list(WORDS) for name in ("bare_K", "fresh_null", "omit_M_K"))
            and all(final[name]["open"] == final[name]["R_only"] == list(WORDS) and not final[name]["Q_only"]
                    for name in ("omit_D", "omit_J")),
            "The recorded local and older reinstatement contrast does not reproduce")
    for name in ("omit_M", "omit_M_K", "omit_D", "omit_J"):
        require(observed["cuts"][name]["restores"] == bool(final[name]["open"])
                and observed["cuts"][name]["only_Q"] == bool(final[name]["open"] and not final[name]["Q_only"]),
                "A literal source comparison differs from the sealed near miss")
    return {"seal": SEAL, "stream": 6, "references": refs, "physical_draws_added": 0, "through": USE,
            "registered_intermediate": None, "retrospective_intermediate": K, "Q": Q, "R": R, "T": T, "signs": WORDS,
            "repeat_offer": offers[K], "use_offer": offers[USE], "matched_preparation": match,
            "first_failures": failures, "retained_steps": history, "whole_stage_certificates": book.proofs,
            "R_siblings_at_46": r_proof, "T_siblings_at_58": t_proof, "panels": panels,
            "B383_archived_ancestral_actual_payers_at_58": observed["payments"]["actual_pair_at_endpoint"]}


if __name__ == "__main__":
    receipt = run()
    (HERE / "result.json.gz").write_bytes(gzip.compress((json.dumps(receipt, indent=2) + "\n").encode(), mtime=0))
    print(json.dumps({"matched": receipt["matched_preparation"]["choice"], "first_failures": receipt["first_failures"],
                      "R_originals": [row["signed_counts"] for row in receipt["R_siblings_at_46"]["cohorts"]],
                      "T_originals": [row["signed_counts"] for row in receipt["T_siblings_at_58"]["cohorts"]],
                      "T_after_use": receipt["panels"]["T_after_use"]["restricted_signs"]}, indent=2))
