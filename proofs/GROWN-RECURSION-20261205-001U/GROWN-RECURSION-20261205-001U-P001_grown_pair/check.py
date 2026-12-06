"""Check the four fixed subhistories of the observed birth-58 transfer."""

from argparse import ArgumentParser
from collections import Counter
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from pathlib import Path
import os
import resource
from subprocess import check_output
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREFIX = "GROWN-RECURSION-20261205-001"
SOURCE = Path("research", PREFIX + "T", "calibration/science_source.py")
SOURCE_SEAL = "e87207de6a03f44e0b1b66416309f61d26861a13"
READER = Path("experiments", PREFIX + "M", PREFIX + "M-E001_continue", "reading.py")
READER_SEAL = "9275c95c5332b90255f395e26fe80e6f66269961"
PLAN = "ef7b570d09926e1da7f5895a6795eee9e2d611fd"
CALIBRATION = ROOT / "research" / (PREFIX + "U") / "calibration.json"
R = (28, 29, 32, 35)
R_WORDS = ("0100", "1011")
TARGETS = ((29, (28, 32, 35, 45), ("0000", "1111")),
           (35, (28, 29, 32, 45), ("0101", "1010")))
EARLIER_ROLES = ("physical", "omit_D", "omit_J", "omit_54", "fresh_true_54", "fresh_null_54")
LATER_ROLES = ("omit_58", "fresh_true_58", "fresh_null_58")
OLD_RETURN_ROLES = ("omit_D", "omit_J", "omit_54", "fresh_null_54")
CASES = ((), (55,), (57,), (55, 57))
ALPHABET = tuple(f"{value:04b}" for value in range(16))


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def bind(path, seal):
    raw = check_output(["git", "show", f"{seal}:{path.as_posix()}"], cwd=ROOT)
    require(raw == (ROOT / path).read_bytes(), f"An inherited input changed: {path}")
    return {"path": str(path), "seal": seal, "sha256": sha256(raw).hexdigest()}


def load(label, path):
    spec = spec_from_file_location(label, ROOT / path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@cache
def inputs():
    refs = (bind((HERE / "plan.md").relative_to(ROOT), PLAN), bind(SOURCE, SOURCE_SEAL), bind(READER, READER_SEAL))
    source, reader = load("u_archived_t_source", SOURCE), load("u_archived_m_readings", READER)
    origin = source.origin()
    require(origin["birth"] == 58 and origin["R"] == R and origin["R_words"] == R_WORDS
            and tuple(origin["layouts"]) == EARLIER_ROLES + LATER_ROLES,
            "The original reading or paid comparisons differ from the sealed start")
    expect = {55: ((10, 21, 44), (10, 21)), 56: ((35, 36, 45), (35, 36)),
              57: ((7, 12, 39), (7, 39)), 58: ((29, 35, 45), (35, 45))}
    require(all((tuple(origin["births"][age - 1]), tuple(origin["events"][age - 1]["held_pair"])) == row
                for age, row in expect.items()), "The four fixed real spellings changed")
    return source, reader, origin, refs


def retain(origin, skipped):
    """Keep physical identities and chronological original payers under the canonical name map."""
    base, past = origin["base"], origin["births"][:54]
    roster = base + past
    original_roster = roster
    mapping = {k: k for law in roster for k in law}
    translated, absent = [], []
    for age in range(55, 59):
        old = origin["events"][age-1]
        law, payer, third = tuple(old["knot"]), tuple(old["held_pair"]), old["third"]
        fresh = set(law) - {name for row in original_roster for name in row}
        original_roster += (law,)
        if age in skipped:
            absent.append({"archived_age": age, "archived_knot": law, "fresh_identity_removed": sorted(fresh)})
            continue
        for new in fresh:
            mapping[new] = len(mapping)
        require(all(name in mapping for name in law), f"Birth {age} uses a real distinction removed with a prior write")
        mapped = tuple(mapping[v] for v in law)
        actual_pair = tuple(mapping[v] for v in payer)
        require(mapped == tuple(sorted((*actual_pair, mapping[third]))), "Canonical relabelling changes the physical payer spelling")
        translated.append({"archived_age": age, "compact_age": len(roster) - len(base) + 1,
                           "archived_knot": law, "archived_payer": payer, "knot": mapped, "held_pair": actual_pair, "third": mapping[third]})
        roster += (mapped,)
    require(tuple(mapping[v] for v in sorted(mapping)) == tuple(range(len(mapping))), "The resulting physical name clock is not canonical")
    return roster, mapping, translated, absent


def new_write(arm, law, pair, event, book, *, private=False):
    """Check the specified payer and all actual whole-stage word obligations before issuing a row."""
    roster = arm.stage
    written = {v for row in roster for v in row}
    pair = tuple(pair)
    row = {"archived_age": event["archived_age"], "compact_age": event["compact_age"],
           "kind": "private" if private else "retained", "knot": law, "payer": pair,
           "before_sha256": digest(roster), "donors": [i for i, item in enumerate(roster) if set(pair) < set(item)]}
    if len(set(law)) != 3 or law in roster or not set(pair) < set(law) or not set(law) - written <= {len(written)}:
        row.update(passes=False, reason="syntax_or_name_clock")
    elif not row["donors"]:
        row.update(passes=False, reason="actual_pair_unavailable",
                   other_pairs=[p for p in combinations(law, 2) if any(set(p) < set(k) for k in roster)])
    else:
        gate = book.check(roster + (law,))
        row.update(passes=gate["passes"], reason=None if gate["passes"] else "whole_stage_word_missing", gate=gate)
        if row["passes"]:
            arm.stage += (law,)
    return row


def opening_roles(reader, origin, rows, book):
    old_arms = reader.engine._arms(origin["layouts"])
    # Those six already certified histories retain all four actual suffix laws.
    arms, receipts = {}, {}
    for label in EARLIER_ROLES:
        arm = old_arms[label]
        require(arm.stage[-4:] == tuple(arm.names(k) for k in origin["births"][54:58]),
                "The archived role's terminal four real writes are in a different order")
        arm.stage = arm.stage[:-4]
        arms[label] = arm
        records = []
        for event in rows:
            result = new_write(arm, arm.names(event["knot"]), arm.names(event["held_pair"]), event, book)
            records.append(result)
            if not result["passes"]:
                break
        receipts[label] = {"passes": len(records) == len(rows) and all(row["passes"] for row in records),
                           "through_54_certified_by": "sealed_T_source", "rows": records,
                           "terminal_stage_sha256": digest(arm.stage),
                           "first_failure": next((row for row in records if not row["passes"]), None)}
    return arms, receipts


def receiving_roles(source, reader, origin, stage, rows, names, book):
    """Prepare the b58 bare/true/neutral comparisons on this route's prefix alone."""
    base, births = origin["base"], stage[len(origin["base"]):]
    events = origin["events"][:54] + tuple(rows)
    close = rows[-1]
    lower = set(base[source.D_INDEX])
    earlier = set(births[source.J - 1]) | set(births[53]) | set(R)
    excluded = lower | earlier | {names[45]} | set(close["knot"])
    fork = source.fork(base, births, events, close["compact_age"], excluded)
    before = stage[:-1]
    Arm = reader.engine.Arm
    arms = {"omit_58": Arm("omit_58", before, (), ())}
    report = {"omit_58": {"passes": True, "skip_is_current_closing": True, "terminal_stage_sha256": digest(before)}}
    for role in LATER_ROLES[1:]:
        arm = Arm(role, before, fork["shifts"], fork["private_bits"])
        arms[role] = arm
        records = []
        for law, payer in fork["preparation"]:
            records.append(new_write(arm, law, payer, close, book, private=True))
            if not records[-1]["passes"]:
                break
        if len(records) == 2 and all(row["passes"] for row in records):
            if role == "fresh_true_58":
                records.append(new_write(arm, close["knot"], close["held_pair"], close, book))
            else:
                records.append(new_write(arm, *fork["neutral"], close, book, private=True))
        report[role] = {"passes": len(records) == 3 and all(row["passes"] for row in records), "rows": records,
                        "terminal_stage_sha256": digest(arm.stage),
                        "first_failure": next((row for row in records if not row["passes"]), None)}
    return arms, report, fork


def check_lifts(reader, arms, payments, signed, axes):
    """Give complete raw and paid states and verify the identical measured bits."""
    output = {}

    def lift(role, state, expected):
        arm = arms[role]
        value = int(state, 16)
        paid = arm.lift(value)
        require(reader.third.transfer.deep.law_holds(paid, arm.stage)
                and reader.read.bits(paid, arm.names(axes)) == expected
                and reader.read.bits(paid, arm.names(range(27))) == reader.read.bits(value, range(27)),
                f"A full real witness fails its constructive projection lift in {role}")
        return {"raw_state_hex": state, "paid_state_hex": hex(paid)}

    for word, sign in signed.items():
        modes = {"old_cuts": {}, "newest_optional": {}, "intact_siblings": {}}
        for role, cut in sign["restorations"].items():
            if role not in arms or not payments[role]["passes"]:
                continue
            modes["old_cuts"][role] = {u: lift(role, witness["state"], word) for u, witness in cut["originals"].items()}
        for item in sign["intact_siblings"]["rows"]:
            u = item["original_input"]
            for role in ("omit_58", "fresh_null_58"):
                if role in arms and payments[role]["passes"]:
                    modes["newest_optional"].setdefault(role, {})[u] = lift(role, item["before"], word)
            if item["after_sibling"] is not None:
                for role in ("physical", "fresh_true_54", "fresh_true_58"):
                    if role in arms and payments[role]["passes"]:
                        expected = sign["intact_siblings"]["sibling"]
                        modes["intact_siblings"].setdefault(role, {})[u] = lift(role, item["after_sibling"], expected)
        output[word] = modes
    return output


def four_words(source, laws, axes):
    with source.solver(laws) as board:
        return tuple(source.words_at(board, axes))


def score_target(source, reader, stage, cuts, names, axes0, retire, wanted, arms, payments):
    axes = tuple(names[v] for v in axes0)
    before, after = four_words(source, stage[:-1], axes), four_words(source, stage, axes)
    lost = tuple(w for w in before if w not in after)
    canonical = 0 < len(after) < 16 and all(len({w[:i] + w[i+1:] for w in after}) == 8 for i in range(4))
    shape = {"archived_axes": axes0, "axes": axes, "fixed_target_words": wanted, "retired": retire,
             "before": before, "after": after, "lost": lost, "canonical_K1_K3": canonical, "signed": {}, "lifts": {}}
    exact = len(before) == 16 and len(after) == 14 and lost == wanted and canonical
    if not all(w in before for w in wanted):
        return {**shape, "signed_primary_pass": False, "fully_qualified": False, "first_reading_failure": "lost_word_already_missing_before_close"}
    slot = R.index(retire)
    reading_order = reader.replace(R, slot, names[45])
    permute = tuple(axes.index(v) for v in reading_order)
    converted = tuple("".join(w[i] for i in permute) for w in wanted)
    routes = {role: {"axes": R, "holder": 28} for role in OLD_RETURN_ROLES}
    alignment = {word: dict.fromkeys(routes, word) for word in R_WORDS}
    literal = {role: reader.without(stage, cuts[role]) for role in routes}
    signed0 = reader.read_signed(stage[:-1], stage, literal, routes, alignment, R_WORDS, reading_order, converted, slot)
    signed = {word: signed0[moved] for word, moved in zip(wanted, converted, strict=True)}
    tests = {"complete_exact_reading": exact,
             "both_source_signs_align": all(sign["checks"]["aligned"] for sign in signed.values()),
             "all_same_original_siblings": all(sign["checks"]["all_original_siblings"] for sign in signed.values())}
    tests.update({f"{role}_both_exclusive": all(sign["restorations"][role]["only_aligned"] for sign in signed.values())
                  for role in OLD_RETURN_ROLES})
    tests["old54_both_fixed_original_source28_mates"] = all(sign["fixed_mates"][role]["count"] > 0
                                                            for sign in signed.values() for role in ("omit_54", "fresh_null_54"))
    first = next((k for k, ok in tests.items() if not ok), None)
    analytic = exact and first is None
    # The literal signed rows use the source-order reading with one position replaced.
    shape.update(signed_order=reading_order, signed_words_by_target=dict(zip(wanted, converted, strict=True)), signed=signed,
                 gates=tests, signed_primary_pass=analytic, first_reading_failure=first,
                 fully_qualified=analytic and all(payments[role]["passes"] for role in EARLIER_ROLES))
    if exact and all(payments[role]["passes"] for role in EARLIER_ROLES):
        translated = {}
        for word, row in signed.items():
            if reading_order != axes:
                item = dict(row)
                sibling = row["intact_siblings"]["sibling"]
                item["intact_siblings"] = {**row["intact_siblings"], "sibling": "".join(sibling[reading_order.index(v)] for v in axes)}
            else:
                item = row
            translated[word] = item
        shape["lifts"] = check_lifts(reader, arms, payments, translated, axes)
    return shape


def run_case(source, reader, origin, skipped, book):
    started = perf_counter()
    stage, names, rows, absent = retain(origin, skipped)
    arms, payments = opening_roles(reader, origin, rows, book)
    cuts = {label: tuple(origin["cuts"][label]) for label in EARLIER_ROLES}
    cuts.update(omit_58=(len(stage)-1,), fresh_true_58=(), fresh_null_58=(len(stage)-1,))
    extra, fork = {}, None
    if payments["physical"]["passes"]:
        new, extra, fork = receiving_roles(source, reader, origin, stage, rows, names, book)
        arms.update(new)
        payments.update(extra)
    else:
        payments.update({role: {"passes": False, "reached": False, "reason": "physical_prefix_refused"} for role in LATER_ROLES})
    live = {role: arm for role, arm in arms.items() if payments[role]["passes"]}
    if live:
        reader.sat.verify_maps(stage, {role: cuts[role] for role in live}, live, len(names))
    readings = [score_target(source, reader, stage, cuts, names, ax, retired, words, arms, payments)
                for retired, ax, words in TARGETS]
    failures = [(record["first_failure"]["archived_age"], role, record["first_failure"])
                for role, record in payments.items() if role in EARLIER_ROLES and record.get("first_failure")]
    first = min(failures, default=None, key=lambda item: (item[0], EARLIER_ROLES.index(item[1])))
    return {"omitted_actual_ages": skipped, "removed": absent, "physical_name_map": names, "retained_spellings": rows,
            "wholly_grown_writes": all(min(row["knot"]) >= 27 for row in rows),
            "physical_stage_sha256": digest(stage), "every_older_role_paid": all(payments[role]["passes"] for role in EARLIER_ROLES),
            "payment_and_gate": payments, "first_chronological_failure": first, "readings": readings,
            "matched_newest_enrollment": {"passes": bool(extra) and all(row["passes"] for row in extra.values()), "fork": fork},
            "complete_paid_layouts": {role: arm.export() for role, arm in live.items()},
            "seconds": perf_counter() - started}


def plain_summary(report):
    return {"omitted_actual_ages": report["omitted_actual_ages"], "writes": len(report["retained_spellings"]),
            "whole_grown": report["wholly_grown_writes"], "paid": {k:r["passes"] for k,r in report["payment_and_gate"].items()},
            "first_chronological_failure": report["first_chronological_failure"],
            "targets": [{"retired": row["retired"], "axes": row["axes"], "word_counts": [len(row["before"]), len(row["after"])],
                         "lost": row["lost"], "qualified": row["fully_qualified"], "first_failure": row["first_reading_failure"],
                         "sign_counts": {w: {"siblings": r["intact_siblings"]["signed_counts"],
                                            "restores": {k:v["count"] for k,v in r["restorations"].items()},
                                            "fixed_mates": {k:v["count"] for k,v in r["fixed_mates"].items()}}
                                         for w, r in row["signed"].items()}}
                        for row in report["readings"]],
            "matched_newest": report["matched_newest_enrollment"]["passes"], "seconds": report["seconds"]}


def limit():
    resource.setrlimit(resource.RLIMIT_AS, (3 * 1024**3, 3 * 1024**3))
    cpus = os.sched_getaffinity(0)
    os.sched_setaffinity(0, {min(cpus)})


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("calibration", "four"))
    args = cli.parse_args()
    started = perf_counter()
    limit()
    source, reader, origin, refs = inputs()
    code = sha256(Path(__file__).read_bytes()).hexdigest()
    book = reader.sat.gate_book()
    if args.mode == "calibration":
        initial = run_case(source, reader, origin, (), book)
        require(all(initial["payment_and_gate"][key]["passes"] for key in EARLIER_ROLES + LATER_ROLES)
                and all(tuple(layout["roster"]) == tuple(origin["layouts"][key]["roster"])
                        for key, layout in initial["complete_paid_layouts"].items()), "The full unchanged nine paid histories do not match T")
        result = {"references": refs, "implementation_sha256": code, "original_case": plain_summary(initial),
                  "estimate_four_seconds_at_original_case_rate": 4 * initial["seconds"],
                  "seconds": perf_counter() - started, "new_raw_draws": 0}
        dest = CALIBRATION
    else:
        calibration = json.loads(CALIBRATION.read_bytes())
        require(calibration["implementation_sha256"] == code and all(calibration["original_case"]["paid"].values()),
                "The exact implementation must first replay the unchanged original confirmation")
        reports = []
        for omitted in CASES:
            report = run_case(source, reader, origin, omitted, book)
            reports.append(report)
            print(json.dumps(plain_summary(report), separators=(",", ":")), flush=True)
        result = {"references": refs, "implementation_sha256": code, "new_raw_draws": 0, "cases": reports,
                  "summaries": [plain_summary(report) for report in reports], "seconds": perf_counter() - started,
                  "max_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
        dest = HERE / "result.json"
    with dest.open("xb") as handle:
        handle.write((json.dumps(result, separators=(",", ":")) + "\n").encode("ascii"))
    print(json.dumps({k: v for k, v in result.items() if k != "cases"}, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
