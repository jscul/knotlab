"""Calibrate chronological enrollment and source-liveness distinctions on closed archives only."""

import argparse
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import subprocess

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CLOSED = "88163bc145aa49aa12335aebba10b022aa859aa3"
WINDOWS_SEAL = "b0532cfeeceda5b346c14f76332eba23f3329cbe"
DEMAND_SEAL = "26ae6d9941b86ff7fbf46e8e8e016c25e1862bd6"
STOP_114 = "893320812319eeeca43a27f781730c11c1330d80"
OLD = "FREE-TWO-GENERATION-20261205-001"
SOURCE_PATH = Path("research") / OLD / "calibration/source.py"
PHYSICAL_PATH = Path("artifacts") / OLD / (OLD + "-E001_free") / "physical/group-1.json"
T = (58, 1, 45, 10)
SIGNS = ("0111", "1000")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sealed(revision, path, refs):
    payload = subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)
    refs[str(path)] = {"revision": revision, "sha256": sha256(payload).hexdigest()}
    return payload


def data(revision, path, refs):
    payload = sealed(revision, path, refs)
    return json.loads(gzip.decompress(payload) if str(path).endswith(".gz") else payload)


def methods(refs):
    real = ROOT / SOURCE_PATH
    require(real.read_bytes() == sealed(CLOSED, SOURCE_PATH, refs), "archive solver changed")
    spec = spec_from_file_location("historical_signed_solver", real)
    source = module_from_spec(spec)
    spec.loader.exec_module(source)
    return source


def shape(source, stages, quartet, target_word):
    row = {}
    for name, stage in stages.items():
        conditions = source.pins(quartet, target_word)
        arm = {}
        for mode, extra in (("raw", ()), ("R", source.forbid(source.R, source.R_BAD)),
                            ("Q", source.forbid(source.Q, source.Q_BAD))):
            cohort = source.projected(stage, conditions, extra)
            arm[mode] = {hex(u): hex(cohort[u]) for u in sorted(cohort)}
        require(set(arm["R"]) <= set(arm["raw"]) and set(arm["Q"]) <= set(arm["raw"]), "restoring filter expanded")
        row[name] = arm
    return row


def flag_pair(panel):
    def exclusive(arm, filters):
        return bool(panel[arm]["raw"]) and all(not panel[arm][f] for f in filters)
    local = exclusive("immediate", ("R",))
    ancestral = all(not panel[k]["raw"] for k in ("M", "K")) and all(
        exclusive(k, ("R", "Q")) for k in ("MK", "D", "J"))
    return {"immediate": local, "ancestral": ancestral}


def same_target(source, refs):
    base, parent, _ = source.source_inputs(refs)
    upper = data(STOP_114, PHYSICAL_PATH, refs)
    require(upper["whole_source_stage"] == source.digest(base + parent) and upper["terminal_absolute_birth"] == 114
            and len(upper["births"]) == 15, "different historical suffix")
    births = parent + tuple(map(tuple, upper["births"]))
    ix = source.cut_indices(base, 99, 18, 22, 4, 13)
    cases = {}
    for age in range(106, 115):
        stages = source.rosters(base, births[:age], ix)
        require(source.digest(stages["intact"]) == upper["accepted_events"][age - 100]["stage_sha256"],
                "historical prefix mismatch")
        physical = source.full_table(stages["intact"], T)
        if age == 106:
            require(physical == list(source.WORDS), "different pre-formation target")
            continue
        require(sorted(set(source.WORDS) - set(physical)) == list(SIGNS), "target changed its lost pair")
        signs = {w: shape(source, stages, T, w) for w in SIGNS}
        counts = {}
        for arm in stages:
            counts[arm] = {}
            for reading in ("raw", "R", "Q"):
                lo, hi = [signs[w][arm][reading] for w in SIGNS]
                require({hex(source.ORIGINAL_MASK ^ int(u, 16)) for u in lo} == hi.keys(), "unequal complementary support")
                counts[arm][reading] = len(lo)
        flags = flag_pair(signs[SIGNS[0]])
        require(flags == flag_pair(signs[SIGNS[1]]) == {"immediate": True, "ancestral": age >= 110}, "wrong age of exclusivity")
        saved = {}
        for w, stage_rows in signs.items():
            a = stage_rows["MK"]
            require(a["R"].keys() == a["Q"].keys(), "a distinct bypass used another original")
            saved[w] = {u: {"state": s, "R_word": source.word(int(s, 16), source.R),
                            "Q_word": source.word(int(s, 16), source.Q),
                            "later_birth_110_word": source.word(int(s, 16), births[109])}
                        for u, s in a["R"].items()}
            if age < 110:
                require(len(saved[w]) == 1 and next(iter(saved[w].values()))["later_birth_110_word"] in ("000", "111"),
                        "archived erasure differs")
        cases[age] = {"knot": births[age - 1], "intact_target_words": physical, "projected_count_per_sign": counts,
                      "possible_exclusive_reuse_on_this_prior_target": flags, "joint_cut_bypass_witnesses": saved}
    require(births[106] == (7, 21, 58) and births[109] == (0, 3, 7) and not set(births[109]) & set(T),
            "the persistence example is not on the archived knots")
    require(cases[109]["projected_count_per_sign"]["MK"] == {"raw": 17, "R": 1, "Q": 1}
            and cases[110]["projected_count_per_sign"]["MK"] == {"raw": 16, "R": 0, "Q": 0}, "wrong number of bypasses")
    originals = {}
    for w in SIGNS:
        u_hex, = cases[109]["joint_cut_bypass_witnesses"][w]
        u = int(u_hex, 16)
        query = source.pins(source.O, source.word(u, source.O))
        history = {}
        for age in (109, 110):
            stage = source.rosters(base, births[:age], ix)["MK"]
            with Minisat22(bootstrap_with=source.cnf(stage)) as solver:
                s = source.state(solver, query, stage)
                history[age] = None if s is None else hex(s)
        require(history[109] is not None and history[110] is None, "the complete bypass input survived")
        originals[w] = {"original": u_hex, "any_completion_in_joint_cut": history,
                        "original_on_three_lower_operands": source.word(u, births[109])}
    final_stages = source.rosters(base, births, ix)
    winning_t = (60, 1, 45, 10)
    winning = {}
    for w in ("0000", "1111"):
        panel = shape(source, final_stages, winning_t, w)
        require(flag_pair(panel) == {"immediate": True, "ancestral": True}, "actual later fresh target lacks both generations")
        winning[w] = {arm: len(values["raw"]) for arm, values in panel.items()}
    return {"history": upper["seed"], "formed_at": 107, "target": T, "words": SIGNS, "prefixes": cases,
            "excluded_original_inputs": originals, "new_direct_winner_at_114": {"target": winning_t, "restored_originals": winning}}


def historical_opportunities(refs):
    windows = data(WINDOWS_SEAL, "research/PAIRED-SOURCE-GROWTH-20261205-001/availability/counts.json", refs)
    prospective = windows["prospective"]
    columns = ("births", "direct_16_to_14_readings", "direct_every_input_survives_readings",
               "every_raw_cut_gate_and_every_input_survives_readings", "direct_readings")
    rows = {name: {k: row[k] for k in columns} for name, row in prospective["post_K"].items()
            if name in ("all_reached", "all_three_source_omissions", "all_three_all_six_and_actual_pair")}
    require([rows[name]["births"] for name in ("all_reached", "all_three_source_omissions", "all_three_all_six_and_actual_pair")]
            == [384, 82, 10], "wrong opportunity partition")
    demand = data(DEMAND_SEAL, "research/REQUEST-AND-FURTHER-USE-20261205-001/independent_request/later_replay.json.gz", refs)
    require(demand["M"] == 22 and demand["K"] == 30 and demand["N"] == 51
            and demand["request"]["birth"] == 41 and demand["request"]["drawn_pair"] == [9, 22]
            and not demand["request"]["unsupplemented_raw_D_donors"]
            and not demand["matched_D"]["first_failure"] and not demand["matched_intact"]["first_failure"],
            "old selected D comparison differs")
    return {"earlier_layer_study": {"eight_layers_four_K": prospective["K_snapshots"], "post_K": rows},
            "older_b51_request": {k: demand[k] for k in ("M", "K", "N", "request", "status", "original_D_first_failure")}}


def run():
    refs = {}
    source = methods(refs)
    return {"scope": "archived reference studies only", "historical_exposure": historical_opportunities(refs),
            "historical_same_target": same_target(source, refs), "sources": refs}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    options = parser.parse_args()
    result = run()
    encoded = json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n"
    if options.write:
        file = HERE / "eligibility.json"
        if file.exists():
            require(file.read_text() == encoded, "existing calibration receipt differs")
        else:
            file.write_text(encoded)
    print("Verified the archived opportunity counts and one completely erased bypass per sign at 110.")
