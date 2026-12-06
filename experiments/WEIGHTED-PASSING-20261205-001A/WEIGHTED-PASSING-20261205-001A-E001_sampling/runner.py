"""Calibrate or run the registered independent weighted particle families."""

from argparse import ArgumentParser
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from fractions import Fraction
from functools import cache
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
import resource
from subprocess import PIPE, STDOUT, check_output, run as launch_process
import sys
from tempfile import NamedTemporaryFile
from time import perf_counter

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import sampler
import smc
import stages


ROOT = HERE.parents[2]
TICKET = HERE.parent.name
RESEARCH = Path("research") / TICKET
ARTIFACTS = ROOT / "artifacts" / TICKET / HERE.name
SOURCE = Path("experiments", stages.Q, f"{stages.Q}-E001_weighting", "physical.py")
Q_DONORS = "6b95f14a5cb0f56db8aac657922b59f1aa87fc54"
LIMITS = dict(zip(smc.PHASES, ((64, 512), (64, 512), (47, 512), (47, 512)), strict=True))
CODE = ("runner.py", "sampler.py", "smc.py", "stages.py", "second.py", "novelty.py")
WORKERS_PER_ARM = 6
ROOTS_PER_ARM = 128
PILOT_RECEIPTS = {
    "defensive": "7c4b029709da1dfbb2e0ee6f211b756bb9d7b8f35bc73f30fa900efa64767c7c",
    "stratified": "f19c1669366c9261e896596822231d53b326e3ff9ad41f5a712a9105ef408937",
}
require = sampler.require


def encode(value):
    return json.dumps(value, separators=(",", ":"), allow_nan=False).encode()


def archive(seal, relative):
    blob = check_output(["git", "show", f"{seal}:{relative.as_posix()}"], cwd=ROOT)
    return (json.loads(gzip.decompress(blob) if relative.suffix == ".gz" else blob),
            {"seal": seal, "path": relative.as_posix(), "sha256": sha256(blob).hexdigest()})


def bound(seal, relative):
    blob = check_output(["git", "show", f"{seal}:{relative.as_posix()}"], cwd=ROOT)
    require((ROOT / relative).read_bytes() == blob, f"A frozen study file changed: {relative}")
    return {"seal": seal, "path": relative.as_posix(), "sha256": sha256(blob).hexdigest()}


def issue(path, value):
    body = encode(value) + b"\n"
    if path.suffix == ".gz":
        body = gzip.compress(body, mtime=0)
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}.") as temporary:
        temporary.write(body)
        temporary.flush()
        os.fsync(temporary.fileno())
        os.link(temporary.name, path)
    return sha256(body).hexdigest()


def limits(index=0):
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    resource.setrlimit(resource.RLIMIT_AS, (min(v for v in (soft, hard, 3 * 1024**3) if v >= 0), hard))
    cpus = sorted(os.sched_getaffinity(0))
    os.sched_setaffinity(0, {cpus[index % len(cpus)]})


def current_implementation():
    return {name: sha256((HERE / name).read_bytes()).hexdigest() for name in CODE}


@cache
def lower_inputs():
    bound(stages.Q_CODE, SOURCE)
    spec = spec_from_file_location("weighted_defensive_lower", ROOT / SOURCE)
    q = module_from_spec(spec)
    spec.loader.exec_module(q)
    historical, pointers = [], []
    for group in range(8):
        relative = Path("artifacts", stages.Q, f"{stages.Q}-E001_weighting", "donors", f"group-{group}.json")
        record, ref = archive(Q_DONORS, relative)
        require(record["group"] == group and record["outcome"] == "selected", "The fixed historical Q exclusion roster differs")
        base = q.checked_donor(record, record["authority"])
        historical.append((str(relative), base))
        pointers.append(ref)
    require(len(q.archive_layers()[0]) + len(historical) == 235, "The independent root exclusion frame changed")
    return q, tuple(historical), pointers


def select_lower(seeds):
    q, historical, pointers = lower_inputs()
    generator = q.registered().donor_engine()
    attempts = []
    for seed in seeds:
        attempt = generator._attempt(seed)
        attempts.append(attempt)
        if not attempt["qualified"]:
            continue
        base = tuple(map(tuple, attempt["record"]["thinned list"]))
        comparison = q.compare_archive(base, historical)
        attempt["fixed_historical_comparison"] = comparison
        if comparison["inequivalent"]:
            return base, {"status": "enrolled", "selected_seed": seed, "attempts": attempts,
                          "fixed_historical_exclusions": 235, "last_eight_references": pointers}
    return None, {"status": "exhausted", "attempts": attempts, "fixed_historical_exclusions": 235,
                  "last_eight_references": pointers}


def novelty_grade(phase, participant, mark):
    if phase not in ("use", "passing"):
        return None
    from novelty import allowed_after, classify
    readings = []
    for row in participant.marks[:-1]:
        entry = row["decision"]
        axes = entry.get("axes", entry.get("Q"))
        words = entry.get("words", entry.get("Q_words"))
        if axes and words:
            readings.append({"reference": f"{row['phase']}@{entry['birth']}", "axes": axes,
                             "allowed_words": allowed_after(words), "birth": entry["birth"]})
    return classify(mark["axes"], allowed_after(mark["words"]), readings, birth=mark["birth"], complete_prior_comparison=False)


def run_family(case, configuration, output):
    bias, index, assignment = case["bias"], case["family"], case["assignment"]
    limits(index % WORKERS_PER_ARM + WORKERS_PER_ARM * smc.BIASES.index(bias))
    dest = output / "families" / bias / f"root-{index}.json.gz"
    require(not dest.exists(), "Existing independent family evidence reserves this root")
    started = perf_counter()
    canonical_base, lower = select_lower(assignment["lower_seeds"])
    lower_seconds = perf_counter() - started
    if canonical_base:
        body = smc.family(lambda: stages.Participant(canonical_base, initial_menu="unmeasured"), bias, assignment["upper_seed"],
                          limits=configuration["limits"], populations=configuration["populations"],
                          budget=configuration["guidance"], grade=novelty_grade)
    else:
        body = {"bias": bias, "family_seed": assignment["upper_seed"], "ledger": [],
                "phases": {phase: {"first_hit_mass": [0, 1], "ready_next_mass": [0, 1], "raw_offers": 0,
                                   "accepted_births": 0, "first_hits": 0, "starts": 0, "terminals": {"lower_exhausted": 1},
                                   "terminal_mass_by_reason": {"lower_exhausted": [1, 1]}}
                           for phase in smc.PHASES}}
    result = {"family": index, "assignment": assignment, "lower": lower, "real_start": canonical_base,
              "registration": configuration["authority"], "seconds": perf_counter() - started, "lower_seconds": lower_seconds,
              "cpu": next(iter(os.sched_getaffinity(0))), **body,
              "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    return {"family": index, "bias": bias, "lower": lower["status"], "phases": result["phases"], "seconds": result["seconds"],
            "receipt_sha256": issue(dest, result)}


GUIDANCE = {"initial_panel_size": 8, "initial_stride": 2, "initial_max_panels": 16, "later_max_menu_sites": 12}
PILOT_POPULATIONS = (1, 2, 2, 2)
POPULATIONS = (1, 2, 3, 8)


def pilot_assignment(bias):
    """Separate deterministic labels for the two authorized, excluded pilot families."""
    def number(label):
        payload = f"Prespatial Labs/{TICKET}/noninferential-timing-v1/{bias}/{label}".encode()
        return int.from_bytes(sha256(payload).digest()[:8], "big") >> 4

    return {"family": 0, "lower_seeds": [number(f"lower/{i}") for i in range(8)], "upper_seed": number("upper")}


def pilot(bias, output):
    record = {"authority": {"kind": "timing_only_outcomes_excluded_from_inference", "code_at_start": current_implementation()},
              "limits": LIMITS, "guidance": GUIDANCE, "populations": PILOT_POPULATIONS}
    case = {"bias": bias, "family": 0, "assignment": pilot_assignment(bias)}
    result = run_family(case, record, output / "pilot")
    print(json.dumps(result, separators=(",", ":")), flush=True)


def configuration(design, code):
    require(design and code, "The paired production design and complete code must both be sealed")
    check_output(["git", "merge-base", "--is-ancestor", design, code], cwd=ROOT)
    seed_path = RESEARCH / "seeds.json"
    declaration = (RESEARCH / "preregistration.md", seed_path, HERE.relative_to(ROOT) / "contract.json")
    authority = {"design": [bound(design, path) for path in declaration],
                 "code": [bound(code, HERE.relative_to(ROOT) / name) for name in CODE]}
    for path in declaration:
        bound(code, path)
    schedule, _ = archive(design, seed_path)
    require(schedule["schema_version"] == 1 and set(schedule["arms"]) == set(smc.BIASES)
            and set(schedule["limits"]) == set(smc.PHASES), "The frozen seed and clock schema is incomplete")
    clocks = {phase: tuple(schedule["limits"][phase]) for phase in smc.PHASES}
    require(clocks == LIMITS and tuple(schedule["populations"]) == POPULATIONS and schedule["guidance"] == GUIDANCE,
            "The registered clocks, populations or guide budget differ from the production limits")
    roots = {bias: schedule["arms"][bias] for bias in smc.BIASES}
    require(all(len(rows) == ROOTS_PER_ARM for rows in roots.values()),
            "The frozen guide cohorts require 128 independent lower root families each")
    numbers = []
    for rows in roots.values():
        for index, row in enumerate(rows):
            require(type(row["family"]) is int and row["family"] == index and len(row["lower_seeds"]) == 8,
                    "A family lacks its complete ordered lower seed group")
            numbers.extend(row["lower_seeds"])
            numbers.append(row["upper_seed"])
    noninferential = set()
    pilots = []
    for bias in smc.BIASES:
        pilot = ARTIFACTS / "pilot" / "families" / bias / "root-0.json.gz"
        blob = pilot.read_bytes()
        checksum = sha256(blob).hexdigest()
        require(checksum == PILOT_RECEIPTS[bias], "The separately issued timing pilot changed")
        saved = json.loads(gzip.decompress(blob))
        prior = pilot_assignment(bias)
        require(saved["assignment"] == prior and saved["registration"]["kind"] == "timing_only_outcomes_excluded_from_inference",
                "A pilot was mixed with the inferential seed bank")
        pilots.append({"bias": bias, "path": str(pilot.relative_to(ROOT)), "sha256": checksum})
        noninferential.update((*prior["lower_seeds"], prior["upper_seed"]))
    require(all(type(s) is int and 0 <= s < 1 << 64 for s in numbers)
            and len(set(numbers)) == len(numbers) and set(numbers).isdisjoint(noninferential),
            "Pilot/family independence or seed disjointness failed")
    return {"limits": clocks, "populations": schedule["populations"], "guidance": schedule["guidance"],
            "arms": roots, "authority": {**authority, "excluded_timing_pilots": pilots}}


def aggregate(config, output):
    outcomes = {}
    all_families = []
    for bias, entries in config["arms"].items():
        families = []
        for index, assignment in enumerate(entries):
            path = output / "families" / bias / f"root-{index}.json.gz"
            row = json.loads(gzip.decompress(path.read_bytes()))
            require(row["assignment"] == assignment and row["bias"] == bias and row["family"] == index
                    and row["registration"] == config["authority"],
                    "A family summary detaches from the frozen scope or includes an unregistered trajectory")
            families.append(row)
            all_families.append({"bias": bias, "family": index, "path": str(path),
                                 "sha256": sha256(path.read_bytes()).hexdigest(),
                                 "lower_disposition": row["lower"]["status"], "seconds": row["seconds"]})
        eligible = [row for row in families if row["lower"]["status"] == "enrolled"]
        joint_alpha = 0.05 / (len(smc.PHASES) * len(smc.BIASES))
        outcomes[bias] = {"assigned": len(families), "enrolled": len(eligible),
                          "per_lower_enrollment_attempt": smc.assessments(families, bias),
                          "conditional_on_lower_enrollment": smc.assessments(eligible, bias) if eligible else None,
                          "simultaneous_per_lower_attempt": smc.assessments(families, bias, joint_alpha),
                          "simultaneous_conditional_on_enrollment": smc.assessments(eligible, bias, joint_alpha) if eligible else None,
                          "native_work": {}, "online_novelty_provisional": {}}
        for phase in smc.PHASES:
            trials = [row["phases"][phase] for row in families]
            counts = {key: sum(x[key] for x in trials) for key in ("raw_offers", "accepted_births", "first_hits", "starts")}
            clocks = Counter()
            for row in trials:
                for reason, mass in row.get("terminal_mass_by_reason", {}).items():
                    clocks[reason] += Fraction(*mass)
            outcomes[bias]["native_work"][phase] = counts | {
                "mean_mass_stopping_by_reason_per_attempt": {reason: sampler.encoded(mass / len(families)) for reason, mass in clocks.items()}}
            if phase not in ("use", "passing"):
                continue
            grades = {"verified_new": Fraction(), "verified_repetition": Fraction(), "unclassified": Fraction()}
            for row in families:
                for hit in row["ledger"]:
                    if hit["kind"] != "first_hit" or hit["phase"] != phase:
                        continue
                    status = (hit.get("novelty") or {}).get("status")
                    category = ("verified_new" if status in ("distinct_relation", "binding_independently_grown_parts")
                                else "verified_repetition" if status == "reexpression" else "unclassified")
                    grades[category] += Fraction(*hit["mass"])
            require(sum(grades.values()) == sum(Fraction(*row["first_hit_mass"]) for row in trials),
                    "First-hit novelty masses are not an exhaustive disjoint partition")
            outcomes[bias]["online_novelty_provisional"][phase] = {k: sampler.encoded(v / len(families)) for k, v in grades.items()}
    result = {"event_order": smc.PHASES, "first_hit_tie_broken_route": True, "authority": config["authority"],
              "marginal_alpha": 0.05, "simultaneous_alpha_per_endpoint": joint_alpha,
              "configured_caps": config["limits"], "populations": config["populations"], "guide_budget": config["guidance"],
              "arms": outcomes, "families": all_families}
    issue(output / "summary.json", result)
    return {k: v for k, v in result.items() if k not in ("families", "authority")}


_CONFIG = None
_OUTPUT = None
_ARM = None


def setup(params):
    global _CONFIG, _OUTPUT, _ARM
    _OUTPUT = Path(params.get("output", ARTIFACTS)).resolve()
    _CONFIG = configuration(params["design"], params["code"])
    _ARM = params.get("bias")
    require(_ARM is None or _ARM in smc.BIASES, "Unknown guide direction")


def cases():
    if _CONFIG is None:
        raise ValueError("The runner must bind the frozen study before enumerating cases")
    for bias, records in _CONFIG["arms"].items():
        if _ARM is not None and _ARM != bias:
            continue
        for assignment in records:
            index = assignment["family"]
            yield f"{bias}-{index:03d}", {"bias": bias, "family": index, "assignment": assignment}


def run(case_id, payload):
    expected = (payload["bias"], payload["family"])
    require(_CONFIG is not None and case_id == f"{expected[0]}-{expected[1]:03d}"
            and payload["assignment"] == _CONFIG["arms"][expected[0]][expected[1]], "The shared runner changed a family identity")
    return run_family(payload, _CONFIG, _OUTPUT)


def cohort(config, output, *, design, code, bias=None):
    """Keep six disjoint CPU lanes per guide and check every frozen family."""
    require(len(os.sched_getaffinity(0)) >= WORKERS_PER_ARM * len(smc.BIASES),
            "The frozen production launcher needs twelve available CPUs")
    arms = (bias,) if bias else smc.BIASES
    lanes = [(arm, slot) for arm in arms for slot in range(WORKERS_PER_ARM)]
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")
    started = perf_counter()

    def lane(arm, slot):
        failures = []
        for index in range(slot, len(config["arms"][arm]), WORKERS_PER_ARM):
            path = output / "families" / arm / f"root-{index}.json.gz"
            if path.exists():
                saved = json.loads(gzip.decompress(path.read_bytes()))
                require(saved["registration"] == config["authority"] and saved["bias"] == arm and
                        saved["assignment"] == config["arms"][arm][index], "An existing family differs from the frozen assignment")
                continue
            command = (sys.executable, "-B", str(HERE / "runner.py"), "family", "--bias", arm, "--family", str(index),
                       "--design-seal", design, "--code-seal", code, "--output", str(output))
            result = launch_process(command, cwd=ROOT, env=env, stdout=PIPE, stderr=STDOUT, text=True)
            if result.returncode:
                failures.append({"bias": arm, "family": index, "exit": result.returncode, "output": result.stdout})
                print(json.dumps({"failed": failures[-1]}, separators=(",", ":")), flush=True)
            else:
                row = json.loads(result.stdout)
                print(json.dumps({"bias": arm, "family": index, "lower": row["lower"], "seconds": row["seconds"],
                                  "raw": {p: phase["raw_offers"] for p, phase in row["phases"].items()},
                                  "hits": {p: phase["first_hits"] for p, phase in row["phases"].items()},
                                  "sha256": row["receipt_sha256"]}, separators=(",", ":")), flush=True)
        return failures

    with ThreadPoolExecutor(max_workers=len(lanes)) as pool:
        tasks = [pool.submit(lane, arm, slot) for arm, slot in lanes]
        failures = [failure for task in as_completed(tasks) for failure in task.result()]
    require(not failures, f"{len(failures)} frozen families failed execution; no complete estimate issued")
    return {"arms_completed": arms, "families_per_arm": ROOTS_PER_ARM, "parallel_lanes_per_arm": WORKERS_PER_ARM,
            "production_wall_seconds": perf_counter() - started}


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("pilot", "family", "cohort", "aggregate"))
    cli.add_argument("--bias", choices=smc.BIASES)
    cli.add_argument("--family", type=int)
    cli.add_argument("--design-seal")
    cli.add_argument("--code-seal")
    cli.add_argument("--output", type=Path, default=ARTIFACTS)
    args = cli.parse_args()
    output = args.output.resolve()
    if args.action == "pilot":
        require(args.bias in smc.BIASES and args.design_seal is None and args.code_seal is None, "Only excluded pilot seeds are used here")
        pilot(args.bias, output)
        return
    cfg = configuration(args.design_seal, args.code_seal)
    if args.action == "aggregate":
        result = aggregate(cfg, output)
    elif args.action == "cohort":
        result = cohort(cfg, output, design=args.design_seal, code=args.code_seal, bias=args.bias)
    else:
        require(args.bias in smc.BIASES and args.family is not None and 0 <= args.family < len(cfg["arms"][args.bias]),
                "Choose one preregistered family")
        args_case = {"bias": args.bias, "family": args.family, "assignment": cfg["arms"][args.bias][args.family]}
        result = run_family(args_case, cfg, output)
    print(json.dumps(result, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
