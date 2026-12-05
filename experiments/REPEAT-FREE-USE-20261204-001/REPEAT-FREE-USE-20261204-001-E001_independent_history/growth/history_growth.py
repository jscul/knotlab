"""One registered held-pair trajectory, with synchronous prefix-only observations."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
from inspect import Parameter, signature
import json
from pathlib import Path
import re
import subprocess
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
FAMILY = HERE.parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name / "growth"
ORIGIN = OUT / "origin.json"
SEED = 202612041100000
CAP = 600
PRIOR = "LOWER-AND-REPEAT-20261204-001"
PRIOR_DIR = ROOT / "experiments" / PRIOR / (PRIOR + "-E001_two_tests") / "replication"
PILOT_ID = "FOUR-FROM-A-GROWN-LAYER-20261204-001"
PILOT = ROOT / "artifacts" / PILOT_ID / (PILOT_ID + "-E001_independent_start") / "growth/selection.json"
PILOT_SHA = "fcefe92e597029de1f42e53bd889b72b1aeeb1e8b89f36cd59bde084cb1d35a9"
sys.path.insert(0, str(PRIOR_DIR))
_spec = spec_from_file_location("_repeat_free_use_archived_upper", PRIOR_DIR / "run.py")
prior = module_from_spec(_spec)
_spec.loader.exec_module(prior)
registered = prior.registered
files = prior.files


def kernels():
    free_dir = registered.old.twins.origin.PREVIOUS
    paths = (Path(__file__), PRIOR_DIR / "run.py", Path(registered.__file__),
             Path(prior.stream_refusals.__file__), Path(prior.previous.__file__),
             Path(registered.old.__file__), registered.old.REFEREE, free_dir / "growth.py",
             free_dir / "gate_words.cpp")
    return [registered.path_ref(path) for path in paths]


def seal(commit, paths):
    if not re.fullmatch("[0-9a-f]{40}", commit or ""):
        raise ValueError("expected a full Git commit for the design or donor seal")
    for path in paths:
        saved = subprocess.check_output(["git", "show", f"{commit}:{path.relative_to(ROOT)}"], cwd=ROOT)
        if path.read_bytes() != saved:
            raise ValueError(f"file differs from its Git seal: {path}")


def frozen_source(frozen, donor_seal):
    contract = FAMILY / "contract.json"
    declaration = ROOT / "research" / FAMILY.parent.name / "preregistration.md"
    seal(frozen, (contract, declaration))
    assert registered.get(contract)["status"] == "Frozen"
    seal(donor_seal, (ORIGIN,))
    origin = registered.get(ORIGIN)
    assert origin["passed"] and origin["selected_seed"] in range(202612041000000, 202612041000008)
    base = tuple(map(tuple, origin["base"]))
    assert set().union(*base) == set(range(27)) and files.digest(base) == origin["base_sha256"]
    return base, {"frozen": frozen, "contract": registered.path_ref(contract),
                  "declaration": registered.path_ref(declaration), "donor_seal": donor_seal,
                  "donor": registered.path_ref(ORIGIN), "donor_seed": origin["selected_seed"]}


def offer_fields(raw):
    draw, birth, pair, third, law, verdict, reason = raw
    return {"raw_draw": draw, "birth": birth, "held_pair": list(pair), "third": third,
            "knot": list(law), "verdict": verdict, "gate_reason": reason}


def walk(base, seed, cap, previous, known, observer):
    """The native generate() callback runs before its next raw draw, including on a failed offer."""
    if not 0 <= len(previous) < cap <= CAP:
        raise ValueError("expected a nonempty extension within the 600-birth limit")
    draws = registered.Draws(base, seed)
    accepted = []
    decision = None
    params = signature(observer).parameters
    with_offer = "offer" in params or any(p.kind == Parameter.VAR_KEYWORD for p in params.values())

    def inspect(batch, passed, reason):
        nonlocal decision
        law, = batch
        birth = len(accepted) + 1
        start = len(draws.raw)
        draws.add(birth, law, passed, reason)
        end = min(len(draws.raw), len(known))
        if start < end and draws.raw[start:end] != known[start:end]:
            raise ValueError(f"prior raw proposal differs at accepted position {birth}")
        if not passed:
            return
        accepted.append(law)
        if birth <= len(previous):
            assert law == previous[birth - 1]
            return
        fields = {"offer": offer_fields(draws.raw[-1])} if with_offer else {}
        outcome = observer(birth, law, base + tuple(accepted), **fields)
        if outcome is None or outcome is False:
            return
        if not isinstance(outcome, dict) or not outcome:
            raise ValueError("return None/False to continue or a nonempty decision dictionary to halt")
        decision = json.loads(files.encode(outcome))
        raise registered.Marked

    with prior.stream_refusals.instrument(registered.old, 0, len(previous) + 1) as capture:
        try:
            generated, counts = registered.old.load_growth().generate(base, "pair", 1, 0.9, seed, cap, trace=inspect)
        except registered.Marked:
            assert decision is not None
        else:
            assert accepted == list(generated) and len(accepted) == cap
            assert not counts["failed_intermediate_prefixes"]
            assert all(counts[k] == v for k, v in registered.counts(draws.raw).items())
    assert draws.raw[:len(known)] == known and draws.raw[-1][5] == "accepted"
    assert tuple(tuple(row[4]) for row in draws.raw if row[5] == "accepted") == tuple(accepted)
    return tuple(accepted), draws.raw, capture.attach_positions(draws.raw[len(known):]), decision


def checkpoint_state(base, seed, births, raw, rejected):
    """Finish native bookkeeping at exactly this cap and independently reconstruct its complete proposal RNG."""
    replayed, repeated, proofs, bank = prior.trajectory(base, seed, len(births), raw, lambda *_: False, 1, True)
    assert replayed == births and repeated == raw and proofs == rejected
    rng = prior.reconstruct(base, seed, raw)
    return {"at_birth": len(births), "at_raw_draw": len(raw), "rng_state": rng,
            "rng_state_sha256": files.digest(rng), "gate_bank": bank, "gate_bank_sha256": files.digest(bank)}


def restored(path, authority, base):
    """Resolve sealed trace segments, including all repeats and original rejected-word certificates."""
    path = Path(path).resolve()
    if path.parent != OUT:
        raise ValueError("checkpoint must belong to this experiment's growth directory")
    record = registered.get(path)
    assert record["authority"] == authority and record["seed"] == SEED and tuple(map(tuple, record["base"])) == base
    births = tuple(map(tuple, record["births"]))
    assert record["terminal_birth"] == len(births) <= CAP and files.digest(base + births) == record["stage_sha256"]
    if record["parent"]:
        parent = registered.check_ref(record["parent"])
        assert parent["terminal_birth"] < record["terminal_birth"]
        _, previous, raw, refusals = restored(ROOT / record["parent"]["file"], authority, base)
    else:
        previous, raw, refusals = (), [], []
    new = registered.check_log(record["raw_trace"])
    assert new["last_preceding_accepted_birth"] == len(previous) and new["raw_offset"] == len(raw)
    assert new["seed"] == SEED and new["rng_started_after_birth"] == 0
    rejected = registered.check_ref(record["refusals"])
    assert rejected["raw_trace"] == record["raw_trace"]
    raw = raw + new["rows"]
    refusals = refusals + rejected["records"]
    assert births[:len(previous)] == previous and tuple(tuple(r[4]) for r in raw if r[5] == "accepted") == births
    assert registered.counts(raw) == record["upper_raw_counts"] and files.digest(raw) == record["raw_sha256"]
    return record, births, raw, refusals


def run_until(observer, *, tag, frozen, donor_seal, checkpoint=None, checkpoint_seal=None, cap=CAP):
    """Call observer(birth,knot,stage[,offer=...]) through its first dictionary result or the cap.

    stage is an immutable ordered tuple with the accepted knot last. The actual
    offered pair, third and decision are supplied if the observer accepts the
    offer keyword. The caller may check each candidate synchronously. A resumed
    observer only receives births strictly beyond the prior checkpoint.
    """
    if not re.fullmatch("[A-Za-z0-9_-]+", tag) or tag in {"origin", "pilot"}:
        raise ValueError("expected a distinct checkpoint tag")
    base, authority = frozen_source(frozen, donor_seal)
    previous, known, old_rejected, parent = (), [], [], None
    if checkpoint is not None:
        path = Path(checkpoint).resolve()
        if checkpoint_seal:
            seal(checkpoint_seal, (path,))
        old, previous, known, old_rejected = restored(path, authority, base)
        recovered = checkpoint_state(base, SEED, previous, known, old_rejected)
        assert files.digest(recovered) == files.digest(old["checkpoint_state"])
        parent = registered.path_ref(path)
    elif checkpoint_seal:
        raise ValueError("checkpoint seal supplied without a checkpoint")
    births, raw, new_rejected, decision = walk(base, SEED, cap, previous, known, observer)
    new = registered.compact_log(SEED, 0, known, len(previous), raw)
    rejected = old_rejected + new_rejected
    state = checkpoint_state(base, SEED, births, raw, rejected)
    gate_checks = prior.previous.lawful(base, births)
    refusal_checks = prior.stream_refusals.verify_words(base + previous, new["rows"], new_rejected)
    trace_path, reject_path = OUT / f"{tag}_offers.json.gz", OUT / f"{tag}_refusals.json.gz"
    registered.dump(trace_path, new)
    registered.dump(reject_path, {"raw_trace": registered.path_ref(trace_path), "records": new_rejected,
                                 "independent_literal_checks": refusal_checks})
    record = {"branch": "one_registered_upper_history", "authority": authority, "seed": SEED,
              "weighting": "W_pair", "old_probability": 0.9, "cadence": 1, "hard_cap": CAP,
              "base": base, "base_sha256": files.digest(base), "births": births,
              "births_sha256": files.digest(births), "stage_sha256": files.digest(base + births),
              "starting_accepted_position": len(previous), "terminal_birth": len(births),
              "parent": parent, "parent_seal": checkpoint_seal, "decision": decision,
              "stop": "observer" if decision is not None else "cap", "requested_cap": cap,
              "checkpoint_state": state, "raw_sha256": files.digest(raw),
              "upper_raw_counts": registered.counts(raw), "segment_counts": new["counts"],
              "raw_trace": registered.path_ref(trace_path), "refusals": registered.path_ref(reject_path),
              "all_prefix_gate_and_sponsor_checks": gate_checks, "sources": kernels()}
    path = OUT / f"{tag}.json"
    registered.dump(path, record)
    saved, saved_births, saved_raw, saved_refusals = restored(path, authority, base)
    assert saved_births == births and saved_raw == raw and saved_refusals == rejected
    return saved


def verify(path):
    path = Path(path).resolve()
    declared = registered.get(path)["authority"]
    base, authority = frozen_source(declared["frozen"], declared["donor_seal"])
    record, births, raw, rejected = restored(path, authority, base)
    assert files.digest(checkpoint_state(base, SEED, births, raw, rejected)) == files.digest(record["checkpoint_state"])
    assert prior.previous.lawful(base, births) == record["all_prefix_gate_and_sponsor_checks"]
    checks = prior.stream_refusals.verify_words(base, raw, rejected)
    assert checks["rejections_checked"] == record["upper_raw_counts"]["rejected_offers"]
    return {"record": registered.path_ref(path), "terminal_birth": len(births), "raw": len(raw), **checks}


def pilot():
    assert files.file_hash(PILOT) == PILOT_SHA
    old = registered.get(PILOT)
    base, known = (tuple(map(tuple, old[k])) for k in ("base", "births"))
    assert old["seed"] != SEED and old["cadence"] == 1 and old["old_probability"] == 0.9
    previous, raw, old_rejections = (), [], []
    timings, cases = [], []
    for stop in (150, CAP):
        visited = []

        def check(birth, law, stage, *, offer):
            assert law == known[birth - 1] and stage == base + known[:birth]
            assert offer["birth"] == birth and tuple(offer["knot"]) == law
            assert set(offer["held_pair"]) | {offer["third"]} == set(law)
            visited.append(birth)
            return {"pilot_checkpoint": stop} if birth == stop else None

        started = perf_counter()
        births, offered, rejected, event = walk(base, old["seed"], CAP, previous, raw, check)
        generation = perf_counter() - started
        assert visited == list(range(len(previous) + 1, stop + 1))
        assert births == known[:stop] and event == {"pilot_checkpoint": stop}
        check_time = perf_counter()
        state = checkpoint_state(base, old["seed"], births, offered, old_rejections + rejected)
        prefix = prior.previous.lawful(base, births)
        refusal = prior.stream_refusals.verify_words(base + previous, offered[len(raw):], rejected)
        timings.append({"end": stop, "growth_seconds": round(generation, 5),
                        "replay_and_gate_seconds": round(perf_counter() - check_time, 5)})
        cases.append({"from": len(previous), "end": stop, "actual_observations": len(visited),
                      "counts": registered.counts(offered), "refusal_segment": refusal,
                      "raw_sha256": files.digest(offered), "stage_sha256": files.digest(base + births),
                      "proposal_rng_sha256": state["rng_state_sha256"], "gate_bank_sha256": state["gate_bank_sha256"],
                      "verified_prefixes": prefix["individual_prefixes"]["prefixes_certified"]})
        previous, raw, old_rejections = births, offered, old_rejections + rejected
    path = OUT / "pilot.json"
    observations = {"archived_history": registered.path_ref(PILOT), "source_seed": old["seed"], "cases": cases}
    if not path.exists():
        registered.dump(path, {"observations": observations, "timings": timings})
    assert registered.get(path)["observations"] == observations
    return {"record": registered.path_ref(path), "timings": timings, "actual_cases": cases}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("pilot")
    read = modes.add_parser("verify")
    read.add_argument("checkpoint", type=Path)
    args = parser.parse_args()
    print(json.dumps(pilot() if args.mode == "pilot" else verify(args.checkpoint)), flush=True)
