"""Replay the two private forks on the sole physical case in the frozen supplemental plan."""

import argparse
from functools import cache
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TICKET = HERE.name
FAMILY = Path(TICKET) / (TICKET + "-E001_starting_knot")
DATA = ROOT / "artifacts" / FAMILY
CODE = ROOT / "experiments" / FAMILY
ORIGINAL = "controls/rank-148-00111-b25-s29.json.gz"
CASES = "readings/rank-148.json.gz"
OFFER = "gates/rank-148.json.gz"
M = (15, 19, 27)
SIGNS = ("00111", "11000")
REVISIONS = {
    "stopped_case": "999c58d8497ff585a3e684cc6b5a6d3df476c244",
    "supplemental_plan": "4960259eb60f6d69e0ff42171a4d614c2e3e30d3",
}
SOURCES = {
    HERE / "control_replay_plan.md": "f40b756e550261f1d3190833438a037f936a48e04a9a803cc7efe9b54f7d8282",
    CODE / "control.py": "44e3505745a7320c839a2692c42841bcc901176b75489e1740c1b39090d6f704",
    CODE / "control_history.py": "988c40800417a50f778b20217119fb6881274f385ab3e00832d0be854cc9661d",
    DATA / "start.json.gz": "18e53e3790e9d961fb49856820e94bde23aef2fa768d026ae537d009a16a4adf",
    DATA / "result.json": "3a9a9e643b6150e30f9b758bff29297fc577cb02854491dcbb7d7d13d6be7ee0",
    DATA / ORIGINAL: "0a819880b9fb1bb1db579f812d257ceca86c208a2d3b0a92104d341cad923c94",
    DATA / OFFER: "b091c7f4b6f7a3e51edcb30791235be743c15ce3b521d14eecf009d11c52663a",
    DATA / CASES: "2272f3d886090e8915023b42b6f48ceb979b1bac27f4cd9b843b9383dd9e9bec",
}


def require(test, reason):
    if not test:
        raise ValueError(reason)


def read_json(name):
    body = (DATA / name).read_bytes()
    return json.loads(gzip.decompress(body) if name.endswith(".gz") else body)


@cache
def producer():
    spec = spec_from_file_location("_sealed_two_hidden_control", CODE / "control.py")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def replay_positive(stage, proof):
    """Check literal states by ordinary integer column intersections without invoking a SAT solver."""
    m = producer()
    cert = proof["certificate"]
    names = tuple(cert["names"])
    require(tuple(range(len(names))) == names and set(names) == set().union(*stage), "wrong certificate names")
    require(m.digest(stage) == cert["stage_sha256"] and m.digest(cert["models"]) == cert["models_sha256"],
            "model certificate digest mismatch")
    models = [int(s, 16) for s in cert["models"]]
    require(models and len(set(models)) == cert["model_count"] == len(models), "invalid model count")
    require(all(0 <= s < 1 << len(names) and all(m.fits(s, law) for law in stage) for s in models),
            "cover includes an illegal full state")
    columns = [sum(((s >> n) & 1) << i for i, s in enumerate(models)) for n in names]
    full = (1 << len(models)) - 1
    held = set(stage)
    for a, b, c in combinations(names, 3):
        x, y, z = columns[a], columns[b], columns[c]
        # Every valid NAE state can be complemented. Each expression includes both signs.
        same = (x & y & z) | ((~x & ~y & ~z) & full)
        one = ((~x & ~y & z) | (x & y & ~z)) & full
        two = ((~x & y & ~z) | (x & ~y & z)) & full
        three = ((~x & y & z) | (x & ~y & ~z)) & full
        require(bool(same) == ((a, b, c) not in held) and one and two and three,
                f"incomplete whole-stage cover on {(a,b,c)}")


def original_case():
    for path, expected in SOURCES.items():
        require(sha256(path.read_bytes()).hexdigest() == expected, f"changed sealed source {path}")
    m = producer()
    start, issued = read_json("start.json.gz"), read_json("result.json")
    record, offer = read_json(ORIGINAL), read_json(OFFER)
    finalists = read_json(CASES)["finalists"]
    require(len(finalists) == 1 and issued["stop"] == "first_controlled_case" and issued["last_rank"] == 148,
            "expected a unique stopped physical case")
    case, row = finalists[0], offer["offer"]
    base, births = tuple(map(tuple, start["base"])), tuple(map(tuple, start["births"]))
    intact = base + births
    paid = tuple(row["aliases"][0]["held_pair"])
    require(len(row["aliases"]) == 1 and paid == (15, 19) and row["rank"] == case["rank"] == record["rank"] == 148
            and tuple(row["knot"]) == M and (case["word"], case["complement"]) == SIGNS
            and case["earlier_birth"] == 25 and case["starting_index"] == 29
            and births[24] == (5, 27, 30) and base[29] == (6, 15, 19), "wrong case or removal")
    actual, axes, signs, witnesses = m.primary_states(intact, row, case)
    require(actual == M and signs == SIGNS and tuple(record["visible"]) == axes, "signed states failed")
    require(offer["gate"]["passes"] and record["passes"], "wrong physical or original control result")
    replay_positive(intact + (M,), offer["gate"])
    run = record["attempts"][0]
    require(len(record["attempts"]) == 1 and (run["retained_partner"], run["original_companion"]) == (15, 6),
            "different original template")
    stage = intact
    for i, event in enumerate(run["steps"]):
        knot = tuple(event["law"])
        proof = record["selection"]["gate_proofs"][event["gate_key"]]
        require(event["passes"] and m.payment(stage, knot, event["payment"]["held_pair"]) == event["payment"]
                and tuple(proof["knot"]) == knot and m.digest(stage) == proof["base_sha256"], "original receipt changed")
        replay_positive(stage + (knot,), proof)
        if i < 4:
            stage += (knot,)
    # Rebuild the full raw payment chronology and whole-stage evidence on the three actual histories.
    physical = m.Control(base, births)
    chrono = physical._histories(M, 25, 29, witnesses, paid)
    require(json.loads(json.dumps(chrono)) == record["chronology"], "original chronology differed on replay")
    histories, context = {}, {}
    for label, stage, origin in (
        ("intact", intact, "omit_M"),
        ("omit_earlier", base + births[:24] + births[25:], "omit_earlier"),
        ("omit_starting", base[:29] + base[30:] + births, "omit_starting"),
    ):
        hist = chrono[label]
        require(hist["gates_pass"] and hist["chronological_with_alternate_payers"], "illegal raw history")
        changes = [{"birth": r["birth"], "knot": r["knot"], "previous_payer": r["funding"]["recorded"]["payer"],
                    "alternative_payers": r["funding"]["other_legal_payers"]}
                   for r in hist["rows"] if r["funding"] and not r["funding"]["original_payer_legal"]]
        final = hist["rows"][-1]["funding"]
        require(final["original_payer_legal"], "the earlier real payer for M disappeared")
        donors = next(a["donors"] for a in final["aliases"] if a["held_pair"] == list(paid))
        histories[label] = {"pre_sponsor_stage_sha256": m.digest(stage), "retained_gates_pass": hist["gates_pass"],
                            "chronological_with_available_payers": True, "different_historical_payments": changes,
                            "final_real_payer": paid, "final_real_donors": donors}
        context[label] = (stage, witnesses[origin])
    expected_change = [{"birth": 3, "knot": [8, 15, 19], "previous_payer": [15, 19], "alternative_payers": [[8, 15]]}]
    require(histories["omit_starting"]["different_historical_payments"] == expected_change
            and not histories["intact"]["different_historical_payments"]
            and not histories["omit_earlier"]["different_historical_payments"], "wrong cut chronology")
    old_status = {k: v["all_have_some_payer"] for k, v in record["selection"]["inner_omissions"].items()}
    require(old_status == {"omit_earlier": True, "omit_starting": False}, "incorrect original comparison")
    return axes, paid, context, histories, {
        "retained_partner": 15, "companion": 6, "intact_six_stage_gate_covers_replayed": True,
        "each_paid_step_growable_after_omission": old_status,
        "lost_first_source": {"context": "omit_starting", "law": [6, 15, 31], "pair": [6, 15],
                              "sole_intact_donor": [6, 15, 19]},
        "new_target_words_in_substituted_cuts": record["selection"]["new_target_words_on_substituted_cut"],
    }


class Gates:
    def __init__(self):
        self.readers = {}
        self.proofs = {}

    def check(self, stage, law, pair, step):
        m = producer()
        funding = m.payment(stage, law, pair)
        out = {"step": step, "before_sha256": m.digest(stage), "law": law, "payment": funding,
               "after_sha256": m.digest(stage + (law,))}
        if not funding["passes"]:
            return {**out, "passes": False, "failure": {"kind": "payment", "reason": funding["reason"]}}
        key = out["before_sha256"] + "/" + "-".join(map(str, law))
        if key not in self.proofs:
            if stage not in self.readers:
                self.readers[stage] = m.old.gate_class()(stage)
            reader = self.readers[stage]
            proof = reader.check(law)
            require(reader.verify(law, proof)["passes"] == proof["passes"], "gate verification failed")
            if proof["passes"]:
                replay_positive(stage + (law,), proof)
            self.proofs[key] = proof
        proof = self.proofs[key]
        failure = None if proof["passes"] else {"kind": "whole_stage", "missing_triple": proof["missing_triple"],
                                               "missing_word": proof["missing_word"]}
        return {**out, "passes": proof["passes"], "gate_key": key, "failure": failure}

    def fork(self, stage, t, c, real_payer):
        m = producer()
        laws = m.laws_for(t, c)
        events = []
        for label, law, pair in zip(("introduce_r", "introduce_p", "introduce_q", "attach_27"), laws[:4],
                                    ((t, c), (c, m.R), (m.R, m.P), (m.P, m.Q)), strict=True):
            step = self.check(stage, law, pair, label)
            events.append(step)
            if not step["passes"]:
                return {"passes": False, "events": events}
            stage += (law,)
        require([k for k in stage if m.P in k and m.Q in k] == list(laws[2:4]),
                "the claimed private pair was not used twice")
        events += [self.check(stage, M, real_payer, "actual_M"),
                   self.check(stage, laws[-1], (27, m.Q), "private_M")]
        require(events[-1]["before_sha256"] == events[-2]["before_sha256"], "fork prefix differs")
        return {"passes": all(e["passes"] for e in events), "events": events}


def outer_table(stage, axes):
    m = producer()
    table = {}
    with Minisat22(bootstrap_with=m.formula(stage)) as solver:
        for w in SIGNS:
            sat = solver.solve(assumptions=m.pins(axes, w))
            state = sum(1 << (v - 1) for v in solver.get_model() if v > 0) if sat else None
            if sat:
                require(m.word(state, axes) == w and all(m.fits(state, k) for k in stage),
                        "wrong signed outer-state witness")
            table[w] = {"possible": sat, "state_hex": hex(state) if sat else None}
    return table


def observations(context, axes, t, c):
    m = producer()
    laws = m.laws_for(t, c)
    result = {}
    for label, (stage, fixed) in context.items():
        prefix = stage + laws[:4]
        arms = {"before": prefix, "actual_M": prefix + (M,), "substitute": prefix + (laws[-1],)}
        signed = {name: outer_table(roster, axes) for name, roster in arms.items()}
        exact = {}
        for w, real in zip(SIGNS, fixed, strict=True):
            require(m.word(real, axes) == w and all(m.fits(real, k) for k in stage), "wrong sealed old state")
            lifts = m.old_witness(real, t, c, M)
            for name, roster in arms.items():
                # Fix all 31 real distinctions; only the three fresh distinctions range.
                observed = []
                for mask in range(8):
                    state = real | mask << 31
                    if all(m.fits(state, k) for k in roster):
                        observed.append(state)
                require(set(observed) == {int(s, 16) for s in lifts[name]}, "fixed-real extensions differ")
                wanted = label != "intact" or name != "actual_M"
                require(signed[name][w]["possible"] == bool(observed) == wanted, "signed comparison failed")
            require(lifts["q_before"] == [0, 1]
                    and (label != "intact" or lifts["q_after_substitute"] == [1 - (real >> 27 & 1)]),
                    "private signs failed on the same full state")
            exact[w] = lifts
        result[label] = {"outer_words_and_complete_witnesses": signed, "original_full_state_lifts": exact}
    return {"contexts": result, "universal_local_extension": m.local_projection(),
            "all_real_states_lift_before_for_each_q": "r=1-c, p=1-q",
            "all_real_states_lift_after_substitute": "r=1-c, q=1-real_27, p=real_27",
            "newly_restored_substitute_target_words": {"omit_earlier": [], "omit_starting": []}}


def run():
    axes, paid, context, histories, original = original_case()
    m = producer()
    original_stage = context["intact"][0]
    held = set(pair for law in original_stage for pair in combinations(law, 2))
    ordered = [(t, c) for t in M[:2] for c in range(27) if c not in axes and tuple(sorted((t, c))) in held]
    gates = Gates()
    attempts = []
    selection = None
    for t, c in ordered:
        first = m.laws_for(t, c)[0]
        preflight = {label: m.payment(stage, first, (t, c)) for label, (stage, _) in context.items()}
        row = {"retained_partner": t, "companion": c, "first_payments": preflight}
        attempts.append(row)
        if not all(f["passes"] for f in preflight.values()):
            row["status"] = "first_source_unfunded_in_a_cut"
            continue
        branches = {label: gates.fork(stage, t, c, paid) for label, (stage, _) in context.items()}
        row["branches"] = branches
        if not all(b["passes"] for b in branches.values()):
            row["status"] = "paid_prefix_or_fork_failed"
            continue
        row["status"] = "passed"
        selection = {"retained_partner": t, "replaced_partner": next(v for v in M[:2] if v != t),
                     "companion": c, "sponsors_and_substitute": m.laws_for(t, c),
                     "actual_M": M, "signed_controls": observations(context, axes, t, c)}
        break
    return {"kind": "post_stop_matched_source_replay", "source_revisions": REVISIONS,
            "source_sha256": {str(p.relative_to(ROOT)): h for p, h in SOURCES.items()},
            "rank": 148, "physical_offer": M, "visible": axes, "signed_words": SIGNS,
            "physical_removals": {"omit_earlier": {"birth": 25, "law": [5, 27, 30]},
                                  "omit_starting": {"index_zero_based": 29, "law": [6, 15, 19]}},
            "original_control": original, "physical_chronology": histories,
            "eligible_source_count_before_cut_funding": len(ordered), "sources_visited": len(attempts),
            "status": "first_replayable_source" if selection else "sources_exhausted",
            "attempts": attempts, "selection": selection, "gate_proofs": gates.proofs}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="replay and compare the existing JSON without writing")
    args = parser.parse_args()
    start_time = perf_counter()
    path = HERE / "control_replay.json"
    report = run()
    encoded = (json.dumps(report, sort_keys=True, separators=(",", ":")) + "\n").encode()
    if args.verify:
        require(path.read_bytes() == encoded, "saved supplemental replay differs")
    else:
        path.write_bytes(encoded)
    selected = report["selection"]
    print(json.dumps({"status": report["status"], "attempts": report["sources_visited"],
                      "t_c": [selected["retained_partner"], selected["companion"]] if selected else None,
                      "verified": args.verify, "sha256": sha256(encoded).hexdigest(),
                      "seconds": round(perf_counter() - start_time, 4)}))
