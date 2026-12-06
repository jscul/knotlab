"""Run balanced fresh suffixes above the two already drawn J sources."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
import gzip
import json
from pathlib import Path
import resource
from subprocess import check_output
from time import perf_counter

import marks


HERE, ROOT = marks.HERE, marks.ROOT
TICKET = HERE.parent.name
PREREG = Path("research") / TICKET / "preregistration.md"
SEEDS = PREREG.with_name("seeds.json")
CONTRACT = HERE.relative_to(ROOT) / "contract.json"
OUTPUT = ROOT / "artifacts" / TICKET / HERE.name
REPLICATES = 8
CAP = 47
require = marks.require


def read(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def write(path, value):
    marks.j_job.write(path, value)


def rational(x):
    return [x.numerator, x.denominator]


def authorize(design, code):
    """Bind all ordered seeds without initializing a generator."""
    require(design and code and design != code, "The separately frozen design and code are required")
    check_output(["git", "merge-base", "--is-ancestor", marks.J_HISTORY, design], cwd=ROOT)
    check_output(["git", "merge-base", "--is-ancestor", design, code], cwd=ROOT)
    binding = {}
    for label, name in (("design", PREREG), ("seeds", SEEDS), ("contract", CONTRACT)):
        raw, reference = marks.file_record(design, name)
        require((ROOT / name).read_bytes() == raw == marks.file_record(code, name)[0],
                f"The sealed suffix study {label} changed")
        binding[label] = reference
    files = []
    for name in ("marks.py", "runner.py"):
        path = HERE / name
        raw, reference = marks.file_record(code, path.relative_to(ROOT))
        require(path.read_bytes() == raw, f"An executing suffix adapter differs from its seal: {name}")
        files.append(reference)
    binding["code"] = files
    settings = json.loads(marks.file_record(design, SEEDS)[0])
    rows = settings["streams"]
    require(settings["schema_version"] == 1
            and [(row["replicate"], row["source_group"]) for row in rows]
            == [(rep, group) for rep in range(REPLICATES) for group in marks.GROUPS], "The seed frame is not the fixed balanced order")
    new = [row["seed"] for row in rows]
    old_file = marks.ROOT / "research" / marks.J / "seeds.json"
    old, _ = marks.sealed_json(marks.J_HISTORY, old_file.relative_to(ROOT))
    earlier = {seed for group in old["groups"] for seed in (*group["lower_seeds"], group["upper_seed"])}
    require(all(type(seed) is int and seed >= 0 for seed in new)
            and len(new) == len(set(new)) == REPLICATES * len(marks.GROUPS) and not set(new) & earlier,
            "New suffix seeds must be nonnegative exact integers distinct from each other and from J")
    return rows, binding


class Suffix:
    """Stop at a primary or an absorbing obstruction without counting an undrawn menu."""

    def __init__(self, reader):
        self.reader = reader
        self.start, self.cap = reader.start, reader.start + CAP
        self.menus = marks.j_job.Menus("use", marks.j_physical.registered(), reader, self.cap)
        self.closing = None
        self.stop_reason = self.check_closure()

    def check_closure(self):
        entry = self.menus.entries.get(self.reader.age + 1)
        if entry is None or not entry["menu"].get("permanent_zero"):
            return None
        require(not entry["menu"]["qualified"] and entry["menu"]["exact_raw_mass"] == [0, 1],
                "An absorbing refusal carries a positive offer mass")
        self.closing = self.menus.entries.pop(self.reader.age + 1)
        del self.menus.choices[self.reader.age + 1]
        return {"phase": "permanent_loss", "birth": self.reader.age, "closure": self.closing["menu"]["permanent_zero"]}

    def accept(self, age, knot, stage, *, offer):
        require(self.stop_reason is None, "A new offer was opened after a terminal stop")
        decision = self.menus.observe(age, knot, stage, offer=offer)
        self.stop_reason = decision if decision is not None else self.check_closure()
        return self.stop_reason

    def exposure(self, tape):
        if tape is None:
            abs_end, raw, raw_hash = self.start, [], marks.digest([])
        else:
            abs_end = self.start + tape["terminal_birth"]
            raw = [[draw, self.start + local, *suffix] for draw, local, *suffix in tape["raw"]]
            raw_hash = tape["raw_sha256"]
            require(tape["starting_accepted_position"] == 0 and tape["raw_sha256"] == marks.digest(tape["raw"])
                    and tape["stage_sha256"] == marks.digest(self.reader.stage)
                    and [event["birth"] for event in tape["absolute_accepted_events"]] == list(range(self.start + 1, abs_end + 1)),
                    "The fresh seed-local proposal history did not align with the absolute chronology")
        require(abs_end == self.reader.age and ((self.stop_reason is None and abs_end == self.cap)
                or self.stop_reason["birth"] == abs_end), "The physical tape and receiving stop have different clocks")
        view = {"raw": raw, "raw_sha256": raw_hash, "terminal_birth": abs_end, "phase_start_birth": self.start}
        result = self.menus.receipt(view)
        result.update(window_start_birth=self.start, terminal_absolute_birth=abs_end,
                      absorbing_screen_without_draw=self.closing, proposal_clock="seed-local, raw-to-menu links also retain absolute age")
        return result


def draw(group, seed, reader, controls):
    """Generate a new Markov suffix at R, without replaying or advancing the old RNG."""
    engine = marks.j_physical.registered()
    events = []

    def observe(local, law, stage, *, offer):
        event = marks.event_at(offer, reader.start, local)
        events.append(event)
        return controls.accept(event["birth"], law, stage, offer=event)

    if controls.stop_reason is not None:
        return None
    tape = engine._stream(reader.stage, seed, CAP, observe)
    require(tape["terminal_birth"] == len(events) and tape["decision"] == marks.normalized(controls.stop_reason)
            and tape["whole_source_stage"] == marks.archived(group)["reference"]["stage_sha256"],
            "The fresh physical observer disagrees with its actual starting and terminal stages")
    tape.update(birth_offset=reader.start, terminal_absolute_birth=reader.start + tape["terminal_birth"],
                absolute_accepted_events=events, predecessor_rng_reused=False)
    return tape


def verify_unchanged_source(directory, group):
    item = marks.archived(group)
    path = directory / "sources" / f"group-{group}.json.gz"
    if path.exists():
        saved = read(path)
        require(saved["reference"] == item["reference"] and saved["origin"] == marks.normalized(item["origin"])
                and saved["strict_history_at_R"] == marks.normalized(item["strict_history_at_R"]),
                "A repeated suffix uses different real or paid source contents")
    else:
        write(path, item)
    return path.relative_to(directory).as_posix(), item


def winner_sensitivity(source, receiving):
    """Keep the legacy selected predicate and the additional strict reading distinct."""
    winner = next(row for row in receiving.losses if row["birth"] == receiving.decision["birth"]
                  and row["slot"] == receiving.decision["slot"] and row["holder"] == receiving.decision["holder"] and row["complete"])
    required = tuple(receiving.spec["roles"])
    require(all(step["arms"][role]["passes"] and step["arms"][role]["drawn_used"]
                for step in receiving.steps for role in required),
            "A winning suffix substituted a payer on a retained real write")
    return {"accepted_registered_J_predicate": True, "fixed_old_route": source["origin"]["configuration"]["frozen_D_route"],
            "retained_post_R_exact": True, "pre_R_exact_sensitivity": source["strict_history_at_R"],
            "strict_full_history_on_same_frozen_comparisons": source["strict_history_at_R"]["all_exact"],
            "prechosen_historical_reference_alternates": source["historical_reference_alternates"],
            "additional_older_semantic_sensitivity": winner["additional_older_sensitivity"],
            "available_older_cut_roles": list(winner["additional_older_sensitivity"])}


def run_case(schedule, serial, binding, directory):
    began = perf_counter()
    group, seed = schedule["source_group"], schedule["seed"]
    path = directory / "suffixes" / f"rep-{schedule['replicate']}-group-{group}"
    require(not path.exists(), "This exact suffix already has a source or proposal file")
    source_path, source = verify_unchanged_source(directory, group)
    reader = marks.enroll(group)
    suffix = Suffix(reader)
    tape = draw(group, seed, reader, suffix)
    receipts = reader.receipts()
    exposure = suffix.exposure(tape)
    decision = suffix.stop_reason
    phase = decision["phase"] if decision else None
    status = ("menu_audit_error" if exposure["disagreements"] or phase == "menu_audit_error" else
              "provisional_primary" if phase == "use" else "permanent_loss" if phase == "permanent_loss" else "accepted_cap")
    require((decision is None) == (status == "accepted_cap") or status == "menu_audit_error",
            "The proposed stop does not have a corresponding closure or observed mark")
    if tape is not None:
        write(path / "physical.json.gz", tape)
    write(path / "menus.json.gz", exposure)
    write(path / "readings.json.gz", receipts)
    if status == "provisional_primary":
        write(path / "winner-funding-sensitivity.json", winner_sensitivity(source, reader))
    result = {"rank": serial, "replicate": schedule["replicate"], "source_group": group, "seed": seed,
              "source": source_path, "source_stage_sha256": source["reference"]["stage_sha256"], "start": source["birth"],
              "end": reader.age, "new_seed_used": tape is not None, "accepted_births": reader.age - source["birth"],
              "raw_offers": 0 if tape is None else len(tape["raw"]), "status": status, "decision": decision,
              "opportunity": exposure["totals"], "receiving_arms": tuple(reader.arms), "authority": binding,
              "seconds": perf_counter() - began}
    write(path / "stop.json", result)
    return result


def summarize(rows, roster, directory, why):
    def fold(group):
        results = rows if group is None else [r for r in rows if r["source_group"] == group]
        counts = Counter()
        stage_mass, raw_mass = Fraction(), Fraction()
        for row in results:
            counts.update({k: v for k, v in row["opportunity"].items() if type(v) is int})
            stage_mass += Fraction(*row["opportunity"]["sum_exact_raw_mass_across_stages"])
            raw_mass += Fraction(*row["opportunity"]["sum_exact_raw_mass_across_draws"])
        return {"suffixes_opened": len(results), "new_seeds_used": sum(row["new_seed_used"] for row in results),
                "stopping_dispositions": dict(Counter(row["status"] for row in results)), **counts,
                "sum_exact_raw_mass_across_stages": rational(stage_mass), "sum_exact_raw_mass_across_draws": rational(raw_mass)}
    out = {"stop_reason": why, "count_registered": len(roster), "count_opened": len(rows), "reached": rows,
           "unopened": [{k: row[k] for k in ("replicate", "source_group")} for row in roster[len(rows):]],
           "totals": fold(None), "by_source_group": {group: fold(group) for group in marks.GROUPS}}
    path = directory / "progress.json"
    scratch = directory / ".progress.pending.json"
    write(scratch, out)
    scratch.replace(path)
    return out


def run(design, code, directory, through_rank):
    rows, binding = authorize(design, code)
    require(0 <= through_rank < len(rows), "An execution prefix must end at a registered position")
    prior_stops = list(directory.glob("suffixes/*/stop.json"))
    require(all(read(path)["rank"] <= through_rank for path in prior_stops),
            "An ordered continuation cannot omit a previously reached suffix")
    directory.mkdir(parents=True, exist_ok=True)
    binding_path = directory / "binding.json"
    if binding_path.exists():
        require(read(binding_path) == binding, "A resumed study supplied different sealed authority")
    else:
        write(binding_path, binding)
    # Authenticate both sources before any independent suffix RNG is opened.
    for group in marks.GROUPS:
        verify_unchanged_source(directory, group)
    results = []
    for serial, row in enumerate(rows[:through_rank + 1]):
        path = directory / "suffixes" / f"rep-{row['replicate']}-group-{row['source_group']}" / "stop.json"
        if path.exists():
            result = read(path)
            require(result["rank"] == serial and result["authority"] == binding
                    and all(result[k] == row[k] for k in ("seed", "source_group", "replicate")),
                    "An earlier ordered case has a different outcome or authority")
        else:
            result = run_case(row, serial, binding, directory)
        results.append(result)
        end = result["status"]
        terminal = ("awaiting_independent_primary_verification" if end == "provisional_primary" else
                    "menu_audit_error" if end == "menu_audit_error" else "all_registered_suffixes_spent"
                    if len(results) == len(rows) else "registered_order")
        progress = summarize(results, rows, directory, terminal)
        print(json.dumps({k: result[k] for k in ("rank", "replicate", "source_group", "start", "end",
                                              "accepted_births", "raw_offers", "status", "opportunity", "seconds")}), flush=True)
        if end in ("provisional_primary", "menu_audit_error"):
            return progress
    if len(results) != len(rows):
        return summarize(results, rows, directory, "authorized_ordered_prefix")
    return progress


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--design-seal", required=True)
    parser.add_argument("--code-seal", required=True)
    parser.add_argument("--through-rank", type=int, default=15, help="Zero-based final rank for an explicitly bounded launch.")
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_AS, (3 * 1024**3, 3 * 1024**3))
    run(args.design_seal, args.code_seal, args.output, args.through_rank)


if __name__ == "__main__":
    main()
