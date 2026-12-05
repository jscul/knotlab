"""Resume the one registered free stream from birth 23, with no observer lookahead."""

import argparse
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
import random
import re
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
FAMILY = HERE.parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name / "growth"
OLD = "REPEAT-FREE-USE-20261204-001"
OLD_FAMILY = Path(OLD) / (OLD + "-E001_independent_history")
OLD_PROGRAM = ROOT / "experiments" / OLD_FAMILY / "growth/history_growth.py"
ORIGIN = ROOT / "artifacts" / OLD_FAMILY / "growth/history.json"
ORIGIN_SHA = "d31d7caa8bd595c99853b52a4e17e0719c725b74fc3dc6ad301e94206d45451c"
ORIGIN_SEAL = "8e7b0dc56a014e5ccb82543681983cabec91cb13"
STAGE_SHA = "e17b4261618c0bf430769f9fb113d5ab60c84cbd3e6097baf9284e92d08f3b21"
SEED = 202612041100000
START, CAP = 23, 623

_spec = spec_from_file_location("_sealed_repeat_free_use_history", OLD_PROGRAM)
old = module_from_spec(_spec)
# One sealed dependency imports its own earlier module called "continuation".
# Let that import resolve at its historical path even when this driver was
# itself imported by the same short name.
_short = sys.modules.get("continuation")
_restore_current = getattr(_short, "__file__", None) == __file__
if _restore_current:
    del sys.modules["continuation"]
try:
    _spec.loader.exec_module(old)
finally:
    if _restore_current:
        sys.modules["continuation"] = _short
native, prior, files = old.registered, old.prior, old.files


@cache
def _ancestor():
    assert files.file_hash(ORIGIN) == ORIGIN_SHA
    record = native.get(ORIGIN)
    authority = record["authority"]
    base, locked = old.frozen_source(authority["frozen"], authority["donor_seal"])
    assert locked == authority and record["seed"] == SEED
    refs = [record[k] for k in ("raw_trace", "refusals")] + record["sources"]
    old.seal(ORIGIN_SEAL, [ORIGIN, OLD_PROGRAM, *(ROOT / ref["file"] for ref in refs)])
    assert all(files.file_hash(ROOT / ref["file"]) == ref["sha256"] for ref in refs)
    _, births, raw, rejects = old.restored(ORIGIN, authority, base)
    assert len(births) == START and len(raw) == 52 and len(rejects) == 24
    assert files.digest(base + births) == STAGE_SHA and births[-1] == (5, 24, 30)
    assert raw[-1][:6] == [52, 23, [5, 24], 30, [5, 24, 30], "accepted"]
    actual = old.checkpoint_state(base, SEED, births, raw, rejects)
    assert files.digest(actual) == files.digest(record["checkpoint_state"])
    return base, births, raw, rejects, actual


def source():
    """Return immutable ancestor rosters and a fresh copy of the completed RNG/gate receipt."""
    base, births, _, _, state = _ancestor()
    return base, births, {"seal": ORIGIN_SEAL, "record": native.path_ref(ORIGIN), "seed": SEED,
                          "stage_sha256": STAGE_SHA, "checkpoint_state": json.loads(files.encode(state))}


def design(frozen):
    contract = FAMILY / "contract.json"
    declaration = ROOT / "research" / FAMILY.parent.name / "preregistration.md"
    old.seal(frozen, (contract, declaration))
    d = native.get(contract)
    assert d["status"] == "Frozen"
    for name, digest in d.get("input_sha256", {}).items():
        assert files.file_hash(ROOT / name) == digest
    return {"commit": frozen, "preregistration": native.path_ref(declaration), "contract": native.path_ref(contract)}


def bank_state(bank):
    return {"bit_generator": bank.rng.bit_generator.state, "last_repaired_stage_length": bank.prefix,
            "witness_array_shape": list(bank.states.shape), "witness_array_dtype": str(bank.states.dtype),
            "witness_array_sha256": sha256(bank.states.tobytes(order="C")).hexdigest()}


def walk(base, prefix, known, ancestor_state, cap, observer):
    """Run the native proposer once, checking both its live RNGs before the first new draw."""
    if not len(prefix) < cap <= CAP:
        raise ValueError("expected a nonempty extension inside the 623-birth horizon")
    observed = []
    draws = native.Draws(base, SEED)
    decision = None
    resumed = False
    with prior.inspect_bank() as banks, prior.stream_refusals.instrument(native.old, 0, len(prefix) + 1) as capture:
        engine = native.old.load_growth()
        held_type = engine.Held

        class ResumeHeld(held_type):
            def draw(self, weighting, probability_existing, rng):
                nonlocal resumed
                if not resumed and len(observed) == len(prefix):
                    assert len(banks) == 1 and tuple(self.knots) == base + prefix
                    assert draws.raw == known and self.n == max(map(max, self.knots)) + 1
                    assert rng.getstate() == draws.rng.getstate()
                    assert files.digest(rng.getstate()) == ancestor_state["rng_state_sha256"]
                    assert bank_state(banks[0]) == ancestor_state["gate_bank"]
                    resumed = True
                return super().draw(weighting, probability_existing, rng)

        engine.Held = ResumeHeld

        def receive(batch, accepted, reason):
            nonlocal decision
            knot, = batch
            birth = len(observed) + 1
            begin = len(draws.raw)
            draws.add(birth, knot, accepted, reason)
            if birth <= len(prefix):
                assert draws.raw[begin:] == known[begin:len(draws.raw)]
            else:
                assert resumed
            if not accepted:
                return
            observed.append(knot)
            if birth <= len(prefix):
                assert knot == prefix[birth - 1]
                return
            reply = observer(birth, knot, base + tuple(observed), offer=old.offer_fields(draws.raw[-1]))
            if reply is None or reply is False:
                return
            if not isinstance(reply, dict) or not reply:
                raise ValueError("return None/False to continue or a nonempty decision dictionary to stop")
            decision = json.loads(files.encode(reply))
            raise native.Marked

        try:
            generated, counts = engine.generate(base, "pair", 1, 0.9, SEED, cap, trace=receive)
        except native.Marked:
            assert decision is not None
        else:
            assert list(generated) == observed and len(observed) == cap
            assert not counts["failed_intermediate_prefixes"]
            assert all(counts[key] == value for key, value in native.counts(draws.raw).items())
    assert resumed and draws.raw[:len(known)] == known and draws.raw[-1][5] == "accepted"
    segment = draws.raw[len(known):]
    return tuple(observed), draws.raw, capture.attach_positions(segment), decision


def payment_replay(stage, state, rows, terminal):
    """Restore only the published proposal RNG and reconstruct every paid pair and repeat."""
    rng = random.Random()
    version, data, gauss = state["rng_state"]
    rng.setstate((version, tuple(data), gauss))
    held = set(stage)
    sponsors = {p for t in stage for p in combinations(t, 2)}
    pool = sorted(sponsors)
    width = 1 + max(map(max, stage))
    accepted = state["at_birth"]
    first = state["at_raw_draw"] + 1
    for raw_number, (index, birth, pair, third, proposed, verdict, reason) in enumerate(rows, first):
        chosen = rng.choice(pool)
        third_draw = rng.randrange(width) if rng.random() < 0.9 else width
        knot = tuple(sorted((*chosen, third_draw)))
        assert (index, birth, tuple(pair), third, tuple(proposed)) == (raw_number, accepted + 1, chosen, third_draw, knot)
        repeat = third_draw in chosen or knot in held
        assert (verdict == "repeat") == repeat and (reason is None) == repeat
        if verdict == "accepted":
            held.add(knot)
            sponsors.update(combinations(knot, 2))
            pool = sorted(sponsors)
            width = max(width, 1 + knot[-1])
            accepted += 1
        else:
            assert verdict in ("repeat", "rejected")
    assert accepted == terminal["at_birth"] and files.digest(rng.getstate()) == terminal["rng_state_sha256"]
    return {"raw_draws_replayed": len(rows), "first_raw_draw": first, "last_raw_draw": rows[-1][0],
            "terminal_accepted_birth": accepted, "terminal_sponsor_pairs": len(pool), "terminal_names": width}


def _proof_module():
    spec = spec_from_file_location("_later_use_prefix_proof", HERE / "prefix_proof.py")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_until(observer, *, frozen, tag="history"):
    """Observer sees exactly births 24..stop, with the current unpinned stage and its paid pair."""
    if not re.fullmatch("[a-zA-Z0-9_-]+", tag) or tag == "pilot":
        raise ValueError("invalid checkpoint tag")
    registered_design = design(frozen)
    base, prefix, known, prior_rejects, at_23 = _ancestor()
    births, raw, rejected, decision = walk(base, prefix, known, at_23, CAP, observer)
    new = native.compact_log(SEED, 0, known, START, raw)
    terminal = old.checkpoint_state(base, SEED, births, raw, prior_rejects + rejected)
    withdrawals = prior.stream_refusals.verify_words(base + prefix, new["rows"], rejected)
    payments = payment_replay(base + prefix, at_23, new["rows"], terminal)
    completed = prior.previous.lawful(base, births)
    proof = _proof_module()
    cert = proof.issue(base, births)
    prefix_checks = proof.verify(base, births, cert)
    assert prefix_checks["births_certified"] == len(births) and prefix_checks["prefixes_certified"] == len(births) + 1
    trace_path, reject_path = OUT / f"{tag}_offers.json.gz", OUT / f"{tag}_refusals.json.gz"
    cert_path = OUT / f"{tag}_prefix_certificate.json.gz"
    native.dump(trace_path, new)
    native.dump(reject_path, {"raw_trace": native.path_ref(trace_path), "records": rejected, "checks": withdrawals})
    native.dump(cert_path, cert)
    record = {"branch": "same_registered_history_after_birth_23", "frozen": registered_design,
              "ancestor": source()[2], "seed": SEED, "weighting": "W_pair", "old_probability": 0.9, "cadence": 1,
              "base": base, "base_sha256": files.digest(base), "births": births, "births_sha256": files.digest(births),
              "stage_sha256": files.digest(base + births), "starting_accepted_position": START,
              "terminal_birth": len(births), "additional_accepted_births": len(births) - START, "hard_cap": CAP,
              "decision": decision, "stop": "observer" if decision is not None else "cap",
              "raw_trace": native.path_ref(trace_path), "refusals": native.path_ref(reject_path),
              "all_written_prefixes": native.path_ref(cert_path), "upper_raw_counts": native.counts(raw),
              "segment_counts": new["counts"], "raw_sha256": files.digest(raw), "checkpoint_state": terminal,
              "literal_prefix_checks": prefix_checks, "payment_checks": payments,
              "all_prefix_gate_and_sponsor_checks": completed,
              "sources": [native.path_ref(Path(__file__)), native.path_ref(HERE / "prefix_proof.py"),
                          native.path_ref(proof.COVERAGE), *old.kernels()]}
    path = OUT / f"{tag}.json"
    native.dump(path, record)
    return native.get(path)


def verify(path):
    path = Path(path).resolve()
    record = native.get(path)
    assert record["frozen"] == design(record["frozen"]["commit"])
    base, prefix, known, old_refusals, start_state = _ancestor()
    assert record["ancestor"] == source()[2]
    assert all(native.path_ref(ROOT / ref["file"]) == ref for ref in record["sources"])
    assert tuple(map(tuple, record["base"])) == base and files.digest(base) == record["base_sha256"]
    births = tuple(map(tuple, record["births"]))
    assert births[:START] == prefix and START < record["terminal_birth"] == len(births) <= CAP
    assert record["hard_cap"] == CAP and record["seed"] == SEED and record["starting_accepted_position"] == START
    assert record["additional_accepted_births"] == len(births) - START and record["births_sha256"] == files.digest(births)
    assert record["stage_sha256"] == files.digest(base + births)
    assert record["stop"] == ("observer" if record["decision"] is not None else "cap")
    assert record["decision"] is not None or len(births) == CAP
    trace = native.check_log(record["raw_trace"])
    rejected = native.check_ref(record["refusals"])
    assert rejected["raw_trace"] == record["raw_trace"] and trace["last_preceding_accepted_birth"] == START
    assert trace["raw_offset"] == len(known) and trace["seed"] == SEED and trace["rng_started_after_birth"] == 0
    raw = known + trace["rows"]
    assert files.digest(raw) == record["raw_sha256"] and record["segment_counts"] == trace["counts"]
    assert record["upper_raw_counts"] == native.counts(raw)
    assert tuple(tuple(r[4]) for r in raw if r[5] == "accepted") == births
    terminal = old.checkpoint_state(base, SEED, births, raw, old_refusals + rejected["records"])
    assert files.digest(terminal) == files.digest(record["checkpoint_state"])
    assert payment_replay(base + prefix, start_state, trace["rows"], terminal) == record["payment_checks"]
    assert prior.stream_refusals.verify_words(base + prefix, trace["rows"], rejected["records"]) == rejected["checks"]
    assert prior.previous.lawful(base, births) == record["all_prefix_gate_and_sponsor_checks"]
    cert = native.check_ref(record["all_written_prefixes"])
    assert _proof_module().verify(base, births, cert) == record["literal_prefix_checks"]
    return {"record": native.path_ref(path), "birth": len(births), "counts": trace["counts"],
            "certified_prefixes": len(births), "first_new_raw_draw": len(known) + 1}


def pilot():
    started = perf_counter()
    base, births, raw, rejected, at_23 = _ancestor()
    # Artificial pause at 19 is inside the already archived stream. It exercises
    # the live two-RNG boundary without issuing raw draw 53.
    fixed = 19
    known = [row for row in raw if row[1] <= fixed]
    known_rejects = [r for r in rejected if r["next_birth"] <= fixed]
    at_19 = old.checkpoint_state(base, SEED, births[:fixed], known, known_rejects)
    seen = []

    def observe(birth, knot, stage, *, offer):
        assert stage == base + births[:birth] and knot == births[birth - 1]
        assert offer == old.offer_fields(raw[offer["raw_draw"] - 1])
        seen.append(birth)
        return {"archived_stop": START} if birth == START else None

    got, trace, refusals, decision = walk(base, births[:fixed], known, at_19, START, observe)
    assert seen == list(range(fixed + 1, START + 1)) and got == births and trace == raw
    assert known_rejects + refusals == rejected and decision == {"archived_stop": START}
    payment = payment_replay(base + births[:fixed], at_19, raw[len(known):], at_23)
    observed = {"historical_source": native.path_ref(ORIGIN), "stage_sha256": STAGE_SHA,
                "final_birth": START, "known_raw_draws": len(raw), "known_refusals": len(rejected),
                "observed_accepted_births": seen, "replayed_checkpoint_birth": fixed,
                "known_rng_state_sha256": at_23["rng_state_sha256"], "known_gate_bank_sha256": at_23["gate_bank_sha256"],
                "gate_prefix": prior.previous.lawful(base, births), "payment": payment}
    path = OUT / "pilot.json"
    seconds = round(perf_counter() - started, 6)
    if not path.exists():
        native.dump(path, {"observations": observed, "seconds": seconds})
    assert native.get(path)["observations"] == observed
    return {"record": native.path_ref(path), "known_raw_draws": len(raw), "seconds": seconds}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    commands.add_parser("pilot")
    check = commands.add_parser("verify")
    check.add_argument("checkpoint", type=Path)
    args = parser.parse_args()
    print(json.dumps(pilot() if args.mode == "pilot" else verify(args.checkpoint)), flush=True)
