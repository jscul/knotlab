"""Exact finite replay of the registered alternating two-write rules."""

from argparse import ArgumentParser
from collections import Counter
from contextlib import ExitStack
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import resource
from subprocess import check_output
from time import perf_counter
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
ROOT, TICKET = HERE.parents[2], HERE.parent.name
PREFIX = "GROWN-RECURSION-20261205-001"
H_SEAL = "ec3aea5c0ea58d8fd3afae83da7ff7229ae88aa0"
I_SEAL = "f65c305929f2dd6817129c06769202d6f6cff8ac"
I_REFEREE = "b97c22714f9bca3ce21ad3002ac3813fc74168d2"
M_SEAL = "880a150c711e605a725c035267923d4379689e69"
H_FORK = Path("research", PREFIX + "H", "calibration/fork.json.gz")
I_RESULT = Path("artifacts", PREFIX + "I", f"{PREFIX}I-E001_next_grown", "census.json.gz")
I_REVIEW = Path("research", PREFIX + "I", "independent/issued_referee.json")
START = 66
RUNG_COUNT = 4
PARTNERS = tuple(product((4, 20, 26), (44, 45, 46)))
SLOT = 1
SOURCE_66 = "ef506606b92987f932353c295e58d811503b568b0040a1833a4dc646d1011d80"
ARCHIVE_LAWS = ((1, 47, 48), (44, 47, 48))
ARCHIVE_PAYERS = ((1, 47), (47, 48))
DESIGN = "2252150c8a7d38fd121e7d581e6925153ae6ccdf"
PLAN = Path("proofs", TICKET, f"{TICKET}-P001_alternating", "plan.md")


def frozen(revision, relative):
    blob = check_output(["git", "show", f"{revision}:{relative.as_posix()}"], cwd=ROOT)
    return blob, {"seal": revision, "path": relative.as_posix(), "sha256": sha256(blob).hexdigest()}


def archive(revision, relative):
    blob, ref = frozen(revision, relative)
    return json.loads(gzip.decompress(blob) if relative.suffix == ".gz" else blob), ref


def bootstrap(letter, family, name, seal):
    ticket = PREFIX + letter
    relative = Path("experiments", ticket, f"{ticket}-E001_{family}", name + ".py")
    path = ROOT / relative
    raw, _ = frozen(seal, relative)
    if path.read_bytes() != raw:
        raise ValueError(f"The inherited implementation differs from its seal: {relative}")
    spec = spec_from_file_location(f"o_{letter}_{name}", path)
    loaded = module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


m = bootstrap("M", "continue", "reading", M_SEAL)
third = m.third
engine, sat, read, require = m.engine, m.sat, m.read, m.require


def laws(rows):
    return read.laws_of(rows)


def json_value(value):
    return json.loads(json.dumps(value))


def transfer_rows(stage, cuts, routes):
    return {role: m.without(stage, cuts[role]) for role in routes}


def chronological_step(stage, arms, cuts, gate, age, law, pair):
    """Test a specified spelling on every enrolled roster at its own next write."""
    scope = SimpleNamespace(stage=stage, arms=arms, book=gate)
    checks = engine.Reader._pay(scope, age, law, pair)
    passed = all(row["passes"] for row in checks.values())
    for row in checks.values():
        if "drawn_used" in row:
            row["specified_payer_used"] = row.pop("drawn_used")
            require(row["specified_payer_used"] == row["passes"], "A synthetic spelling substituted a payer")
    if passed:
        after = stage + (law,)
        sat.verify_maps(after, cuts, arms, engine.source.width(after))
        require(checks["physical"]["gate"]["ordered_stage_sha256"] == sat.stamp(after), "Physical gate checked a different write")
    return {"birth": age, "knot": law, "specified_payer": pair, "third": next(iter(set(law) - set(pair))),
            "passes": passed, "physical_passes": checks["physical"]["passes"], "checks": checks, "observed_draw": False}


class RuleHistory:
    """One of the nine fixed histories, reset to the common immutable source."""

    def __init__(self, fork, gate=None):
        self.origin = fork
        self.stage, self.base = laws(fork["stage"]), laws(fork["base"])
        self.age, self.axes, self.words = fork["birth"], tuple(fork["axes"]), tuple(fork["words"])
        self.cuts = {role: tuple(indices) for role, indices in fork["cuts"].items()}
        self.routes = {role: {**row, "axes": tuple(row["axes"])} for role, row in fork["routes"].items()}
        self.aligned = fork["alignment"]
        self.neutral = dict(fork["neutral_roles"])
        self.arms = engine._arms(fork["layouts"])
        self.book = sat.gate_book() if gate is None else gate
        self.old_configuration = fork["old_configuration"]

    def append(self, knot, payer):
        step = chronological_step(self.stage, self.arms, self.cuts, self.book, self.age + 1, knot, payer)
        if step["passes"]:
            self.stage += (knot,)
            self.age += 1
        return step

    def prepare(self, chosen_axes, chosen_words, signed, law, payer):
        """Use the unchanged existing true/neutral template and first passing anchors."""
        new = f"omit_{self.age}"
        positive, neutral = f"fresh_true_{self.age}", f"fresh_null_{self.age}"
        require(new not in self.cuts, "A marked age already has these controls")
        source = {**self.old_configuration, "birth": self.age, "R": chosen_axes, "R_words": chosen_words,
                  "N": law, "N_payer": payer, "N_third": next(iter(set(law) - set(payer)))}
        before = self.stage[:-1]
        offer = {"birth": self.age, "held_pair": list(payer), "third": source["N_third"], "knot": list(law),
                 "verdict": "accepted", "payer_roster_indices": [i for i, old in enumerate(before) if set(payer) < set(old)],
                 "stage_sha256": sat.stamp(self.stage), "origin": "finite_rule", "raw_draw": None}
        prep = third.transfer.prepare_local(self.base, self.stage[len(self.base):], source,
                                            offer)
        result = {"source_birth": self.age, "new_roles": (new, positive, neutral), "preparation": prep}
        if not prep["passes"]:
            return result
        index = len(self.stage) - 1
        names = {"omit_51": new, "fresh_true": positive, "fresh_null": neutral}
        arms = engine._arms({names[role]: layout for role, layout in prep["layouts"].items()})
        self.arms.update(arms)
        self.cuts.update({new: (index,), positive: (), neutral: (index,)})
        self.neutral[neutral] = new
        self.routes = {new: {"axes": chosen_axes, "holder": chosen_axes[SLOT], "birth": self.age}, **self.routes}
        self.aligned = {word: {new: word, **self.aligned[detail["source_word"]]} for word, detail in signed.items()}
        self.axes, self.words = chosen_axes, chosen_words
        sat.verify_maps(self.stage, self.cuts, self.arms, engine.source.width(self.stage))
        result["stage_sha256_by_new_role"] = {role: sat.stamp(arm.stage) for role, arm in arms.items()}
        return result

    def verify_after(self, before, word_axes, expected):
        after, raw = self.stage, transfer_rows(self.stage, self.cuts, self.routes)
        with ExitStack() as stack:
            earlier, intact = (sat.solver(stack, laws) for laws in (before, after))
            pre, post = sat.whole_mask(earlier, word_axes), sat.whole_mask(intact, word_axes)
        words = tuple(read.listed(pre & ~post))
        if pre != read.FULL or post.bit_count() != 14 or words != expected:
            return {"passes": False, "exact_reading": False, "axes": word_axes,
                    "allowed_before": tuple(read.listed(pre)), "allowed_after": tuple(read.listed(post)),
                    "newly_lost": words, "expected_loss": expected}
        canonical = third.transfer.score.native.verified(tuple(read.listed(post)), SLOT)
        require(canonical["is_knot"], "An exact complementary loss failed K1–K3")
        signed = m.read_signed(before, after, raw, self.routes, self.aligned, self.words, word_axes, words, SLOT)
        failures = {word: [name for name, value in detail["checks"].items() if not value] for word, detail in signed.items()}
        require(all(detail["source_word"] is not None for detail in signed.values()), "Equal retained values did not align")
        optional = {"bare_K_fixed_original_mate"}
        primary_failure = {word: [name for name in rows if name not in optional] for word, rows in failures.items()}
        no_mates_failure = {word: [name for name in rows if not name.endswith("_fixed_original_mate")]
                            for word, rows in primary_failure.items()}
        all_misses = set().union(*map(set, primary_failure.values()))
        mates_that_alone_block = sorted(name for name in all_misses if name.endswith("_fixed_original_mate") and all_misses == {name})
        sent = {"passes": not any(primary_failure.values()), "exact_reading": True, "axes": word_axes,
                "newly_lost": words, "canonical": canonical, "signed": signed, "primary_failures": primary_failure,
                "strict_all_mates_pass": not any(failures.values()), "all_failures": failures,
                "literal_and_siblings_without_mates_pass": not any(no_mates_failure.values()),
                "passes_if_one_required_mate_removed": mates_that_alone_block}
        return sent

    def paid_lifts(self, signed):
        """Each literal witness in a bare or matched neutral role has a full paid lift."""
        out = {}
        for role, arm in self.arms.items():
            projection = third.transfer.layout_proof(arm, self.stage, m.without(self.stage, self.cuts[role]))
            literal = self.neutral.get(role, role)
            lifts = {}
            for word, detail in signed.items():
                if literal not in self.routes:
                    continue
                lifts[word] = {}
                for original, row in detail["restorations"][literal]["originals"].items():
                    value = arm.lift(int(row["state"], 16))
                    require(third.transfer.deep.law_holds(value, arm.stage), "A complete literal restoration has no matching paid lift")
                    lifts[word][original] = hex(value)
            out[role] = {"projection": projection, "paid_models": lifts}
        return out

    def export(self, references):
        return {"birth": self.age, "stage": self.stage, "base": self.base, "stage_sha256": sat.stamp(self.stage),
                "axes": self.axes, "words": self.words, "cuts": self.cuts, "routes": self.routes, "alignment": self.aligned,
                "neutral_roles": self.neutral, "layouts": {role: arm.export() for role, arm in self.arms.items()},
                "old_configuration": self.old_configuration, "references": references}


def source_66():
    """Replay only sealed, independently checked I steps on twenty inherited arms."""
    earlier, h_ref = archive(H_SEAL, H_FORK)
    census, i_ref = archive(I_SEAL, I_RESULT)
    reviewed, review_ref = archive(I_REFEREE, I_REVIEW)
    require(census["summary"]["qualified_spellings"] == 6 and census["summary"]["new_draws"] == reviewed["new_draws"] == 0
            and len(reviewed["qualified_paths"]) == 6 and reviewed["qualified_paths"][0]["birth66_knot"] == list(ARCHIVE_LAWS[1]),
            "Use the complete sealed I source with its independent review")
    intro = next(row for row in census["all_donors"] if row["witnesses"])
    winner = intro["witnesses"][0]
    require(tuple(intro["introduction"]["offer"]["knot"]) == ARCHIVE_LAWS[0]
            and tuple(winner["offer"]["knot"]) == ARCHIVE_LAWS[1]
            and winner["offer"]["stage_sha256"] == SOURCE_66, "A later I source was substituted")
    old = earlier["origin"]
    cfg = old["configuration"]
    role_names = {"omit_64": "W", "omit_second": "T", "omit_mark": "S", "bare_K": "R", "omit_D": "Q", "omit_J": "Q"}
    people = {"W": (47, 64), "T": (46, 62), "S": (45, 60), "R": (44, 58), "Q": (None, 24)}
    routes = {role: {"axes": tuple(cfg[tag]), "holder": people[tag][0], "birth": people[tag][1]} for role, tag in role_names.items()}
    aligned = {word: {role: item[tag] for role, tag in role_names.items()} for word, item in cfg["alignment"].items()}
    nec = third.receiving.first._fixed_origin()["configuration"]
    context = RuleHistory({"stage": old["stage"], "base": old["base"], "birth": 64, "axes": cfg["W"], "words": cfg["W_words"],
                           "cuts": old["cuts"], "layouts": old["layouts"], "routes": routes, "alignment": aligned,
                           "neutral_roles": {"fresh_null": "bare_K", "fresh_null_mark": "omit_mark",
                                             "fresh_null_second": "omit_second", "fresh_null_64": "omit_64"},
                           "old_configuration": nec})
    notes = []
    for law, payer in zip(ARCHIVE_LAWS, ARCHIVE_PAYERS, strict=True):
        started = perf_counter()
        before = context.stage
        issued = context.append(law, payer)
        require(issued["passes"], "A prior certified I step lost physical or comparison payment")
        issued["seconds"] = perf_counter() - started
        notes.append(issued)
    called = perf_counter()
    require(sat.stamp(context.stage) == SOURCE_66, "The certified birth-66 roster differs")
    read66 = context.verify_after(before, (45, 48, 44, 46), ("0000", "1111"))
    require(read66["passes"] and read66["strict_all_mates_pass"], "The previous I signed evidence changed")
    witness, = winner["signed_readings"]
    for word, earlier_signed in witness["signed"].items():
        later_signed = read66["signed"][word]
        require(earlier_signed["intact_siblings"]["cohort"] == later_signed["intact_siblings"]["cohort"]
                and all(row["originals"].keys() == later_signed["restorations"][role]["originals"].keys()
                        for role, row in earlier_signed["restorations"].items()), "An archived original set changed")
    prep = context.prepare(read66["axes"], read66["newly_lost"], read66["signed"], ARCHIVE_LAWS[1], ARCHIVE_PAYERS[1])
    require(prep["preparation"]["passes"] and prep["preparation"]["selection"]["anchors"] == (0, 10)
            and len(context.arms) == 23, "The promised b66 local matched fork is unavailable")
    return context.export((h_ref, i_ref, review_ref)), {"b65_b66": notes, "archived_reading": read66, "new_source_fork": prep,
                                                       "signed_and_fork_seconds": perf_counter() - called}


def failure_at(step, at):
    """Extract the decisive gate word or unavailable exact payer without a fallback."""
    blocked = {}
    for role, detail in step["checks"].items():
        if detail["passes"]:
            continue
        gate = detail.get("gate") or {}
        blocked[role] = {"reason": detail.get("reason", detail.get("gate_reason")), "required_payer": detail.get("required_payer"),
                         "held_alternates": detail.get("alternatives", detail.get("fallback")), "missing_triple": gate.get("missing_triple"),
                         "missing_word": gate.get("missing_word"), "gate_sha256": gate.get("ordered_stage_sha256")}
    return {"at": at, "birth": step["birth"], "knot": step["knot"], "specified_payer": step["specified_payer"], "roles": blocked}


def preparation_failure(prep):
    record = prep["preparation"]
    failed = []
    for attempt in record["attempts"]:
        steps = [*attempt["writes"], *attempt["forks"].values()]
        for step in steps:
            if not step["passes"]:
                gate = step.get("gate", {})
                failed.append({"rank": attempt["rank"], "anchors": attempt["anchors"], "step": step.get("stage", step.get("phase")),
                               "reason": step.get("reason"), "knot": step.get("knot"), "required_payer": step.get("required_payer", step.get("payer")),
                               "missing_triple": gate.get("missing_triple"), "missing_word": gate.get("missing_word")})
    return {"at": "new_local_fork", "birth": prep["source_birth"], "roles": prep["new_roles"],
            "status": record["status"], "eligible_anchors": record["eligible_count"], "failures": failed}


def apply_rule(origin, rule, gate):
    began = perf_counter()
    branch = RuleHistory(origin, gate=gate)
    steps, stopped, complete = [], None, 0
    for rung in range(1, RUNG_COUNT + 1):
        warm = perf_counter()
        u, v = branch.axes[SLOT], engine.source.width(branch.stage)
        partner = rule[(rung - 1) % 2]
        introduction, closing = tuple(sorted((1, u, v))), tuple(sorted((partner, u, v)))
        r = {"rung": rung, "retiring": u, "incoming": v, "closing_partner": partner, "source_age": branch.age,
             "introduction": branch.append(introduction, (1, u))}
        steps.append(r)
        if not r["introduction"]["passes"]:
            stopped = failure_at(r["introduction"], "introduction")
            break
        before = branch.stage
        r["closing"] = branch.append(closing, (u, v))
        if not r["closing"]["passes"]:
            stopped = failure_at(r["closing"], "closing")
            break
        axes = m.replace(branch.axes, SLOT, v)
        expected = ("0100", "1011") if rung % 2 else ("0000", "1111")
        semantics = branch.verify_after(before, axes, expected)
        r["reading"] = semantics
        if not semantics["passes"]:
            stopped = {"at": "reading" if not semantics["exact_reading"] else "signed_or_fixed_original",
                       "birth": branch.age, "knot": closing, "specified_payer": (u, v), **semantics}
            break
        r["literal_to_paid"] = branch.paid_lifts(semantics["signed"])
        complete += 1
        prep = branch.prepare(axes, expected, semantics["signed"], closing, (u, v))
        r["new_source_fork"] = prep
        if not prep["preparation"]["passes"]:
            stopped = preparation_failure(prep)
            break
        r["seconds"] = perf_counter() - warm
    result = {"partners_in_order": rule, "transfers_reached": complete, "ending_birth": branch.age,
              "all_four_and_enrolled": stopped is None and complete == RUNG_COUNT,
              "steps": steps, "first_failure": stopped, "seconds": perf_counter() - began,
              "issued_end_stage_sha256": sat.stamp(branch.stage), "frozen_paid_roles": tuple(branch.arms)}
    if stopped is None:
        result["end_origin"] = branch.export(origin["references"])
    return result


def persist(path, record, *, exclusive):
    blob = gzip.compress(json.dumps(record, separators=(",", ":")).encode(), mtime=0)
    with path.open("xb" if exclusive else "wb") as handle:
        handle.write(blob)
    return sha256(blob).hexdigest()


def check_plan():
    body, ref = frozen(DESIGN, PLAN)
    require((ROOT / PLAN).read_bytes() == body, "The current proof plan differs from its freeze")
    require(b"At odd steps take y in (4,20,26)" in body and b"At even steps take x in (44,45,46)" in body
            and b"two periods per rule" in body, "The freeze describes a different finite rule")
    return ref


def pilot():
    began = perf_counter()
    origin, evidence = source_66()
    duration = perf_counter() - began
    measured_rung = sum(x["seconds"] for x in evidence["b65_b66"]) + evidence["signed_and_fork_seconds"]
    checksum = persist(HERE / "source66.json.gz", {"source": origin, "certificate": evidence, "new_offers": 0}, exclusive=False)
    estimate = {"source_seconds": duration, "archived_rung_seconds": measured_rung,
                "nominal_one_cpu_seconds": duration + 36 * measured_rung}
    return {"last_certified_stage": origin["birth"], "stage_sha256": origin["stage_sha256"], "paid_source_roles": len(origin["layouts"]),
            "newest_preparation": evidence["new_source_fork"]["preparation"]["selection"], "source_sha256": checksum,
            "code_sha256": sha256(Path(__file__).read_bytes()).hexdigest(), "resource_estimate": estimate, "new_offers": 0}


def finite():
    plan = check_plan()
    output = HERE / "result.json.gz"
    require(not output.exists(), "The authorized finite rule receipt already exists")
    started = perf_counter()
    origin, evidence = source_66()
    ready = perf_counter()
    gate = sat.gate_book()
    rules = []
    for rule in PARTNERS:
        result = apply_rule(origin, rule, gate)
        rules.append(result)
        failure = result["first_failure"]
        print(json.dumps({"partners": rule, "completed": result["transfers_reached"], "first_failure": None if failure is None else {
            "step": failure["at"], "birth": failure["birth"], "roles": failure.get("roles"), "strict_only_mate_removal": failure.get("passes_if_one_required_mate_removed")
        }}), flush=True)
    stops = Counter("two_complete_periods" if rule["first_failure"] is None else rule["first_failure"]["at"] for rule in rules)
    result = {"design": plan, "source": origin, "source_proof": evidence, "rules": rules, "rule_count": len(rules), "stops": dict(stops),
              "new_draws": 0, "new_source_trials": 0, "code_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
              "seconds": {"source": ready - started, "finite": perf_counter() - ready}}
    checksum = persist(output, result, exclusive=True)
    return {"source_stage_sha256": origin["stage_sha256"], "path": str(output), "sha256": checksum, "stops": dict(stops),
            "seconds": result["seconds"], "code_sha256": result["code_sha256"], "new_draws": 0}


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("pilot", "finite"))
    args = cli.parse_args()
    resource.setrlimit(resource.RLIMIT_AS, (3 * 1024 ** 3, 3 * 1024 ** 3))
    response = pilot() if args.mode == "pilot" else finite()
    if args.mode == "pilot":
        (HERE / "pilot.json").write_text(json.dumps(response, indent=2) + "\n")
    print(json.dumps(response, indent=2))


if __name__ == "__main__":
    main()
