"""Resume the sealed replication prefix and stop before the next offer after its first outcome."""
import argparse
import json
import subprocess
from time import perf_counter

from pysat.solvers import Minisat22

import causal
import prospective as reads
import run

SEAL = "e0b0119c9640ee13c6216be3ec5e1f49cc4a8329"
SELECTED_SHA = "b40710839ed5e643cd654b56659d1f2e5445a76df57dd7c8624ad05d50c0e286"


def bound_selection():
    for path in (run.OUT/"setup.json", run.OUT/"setup_trace.json.gz", run.OUT/"origin.json", run.OUT/"pilot.json",
                 run.HERE/"run.py", run.HERE/"prospective.py", run.HERE/"causal.py"):
        committed = subprocess.check_output(["git", "show", f"{SEAL}:{run.rel(path)}"], cwd=run.ROOT)
        assert committed == path.read_bytes()
    assert run.files.file_hash(run.OUT/"setup.json") == SELECTED_SHA
    selection = run.registered.get(run.OUT/"setup.json")
    assert selection["sources"] == run.source_refs() and selection["outcome"] == "selected"
    chosen = selection["selected"]
    base, prefix = (tuple(map(tuple, selection[key])) for key in ("base", "births"))
    assert run.files.digest(base+prefix) == selection["stage_sha256"] and len(prefix) == chosen["birth"]
    log = run.registered.check_ref(selection["raw_traces"])["histories"][-1]
    raw = log["rows"]
    assert log["seed"] == chosen["seed"] and len(raw) == chosen["last_raw_draw"]
    state = run.reconstruct(base, chosen["seed"], raw)
    assert run.files.digest(state) == chosen["rng_state_sha256"] == run.files.digest(chosen["rng_state"])
    replay, known_raw, _, gate = run.trajectory(base, chosen["seed"], len(prefix), raw, lambda *_:False,
                                                len(prefix)+1, True)
    assert replay == prefix and known_raw == raw and gate == chosen["gate_state"]
    assert run.files.digest(gate) == chosen["gate_state_sha256"]
    return chosen,base,prefix,raw


def check_rows(base, births, selected, rows, holder, words):
    start = len(selected)
    assert [row["birth"] for row in rows] == list(range(start, len(births)+1))
    stage = list(base+selected)
    prior_masks = [3, 3]
    terminal_unsat = []
    with Minisat22(bootstrap_with=reads.clauses(stage)) as sat:
        for index, row in enumerate(rows):
            if index:
                law = births[row["birth"]-1]
                stage.append(law)
                for clause in reads.clauses((law,)):
                    sat.add_clause(clause)
            width = max(map(max, stage))+1
            assert row["width"] == width and prior_masks == [3, 3]
            now = []
            for w, side in zip(words,row["signed_states"],strict=True):
                mask = 0
                for sign, encoded in enumerate(side):
                    pins = [*reads.pins(w), reads.literal(holder, sign)]
                    assert sat.solve(assumptions=pins) == (encoded is not None)
                    if encoded is None:
                        assert row is rows[-1]
                        cnf = list(reads.clauses(stage)) + [[v] for v in pins]
                        terminal_unsat.append({"input":w, "holder_sign":sign, "cnf_sha256":run.files.digest(cnf),
                                               "unsat_drup":reads.checked_unsat(cnf)})
                        continue
                    v = int(encoded,16)
                    assert v.bit_length() <= width and v & reads.ORIGINAL_MASK == w and (v >> holder) & 1 == sign
                    assert all(reads.allows(v,law) for law in stage)
                    mask |= 1 << sign
                now.append(mask)
            assert now == row["masks"]
            prior_masks = now
    return terminal_unsat


def replay_without_future(record, known_raw):
    base, births = (tuple(map(tuple, record[key])) for key in ("base","births"))
    start = record["starting_accepted_birth"]
    assert len(births) == record["terminal_birth"] and run.files.digest(base+births) == record["stage_sha256"]
    trace = run.registered.check_log(record["new_offers"])
    new_raw = trace["rows"]
    complete = known_raw + new_raw
    assert new_raw[-1][5] == "accepted" and new_raw[-1][1] == len(births)
    assert births == tuple(tuple(row[4]) for row in complete if row[5] == "accepted")
    run.reconstruct(base, record["seed"], complete)
    certs = run.registered.check_ref(record["refusals"])
    assert certs["independent_word_replay"] == run.stream_refusals.verify_words(base+births[:start], new_raw, certs["records"])
    rows = run.registered.check_ref(record["target_states"])["rows"]
    assert record["terminal_sign_exclusions"] == check_rows(base,births,births[:start],rows,record["holder"],record["targets"])
    assert rows[-2]["masks"] == [3,3] and record["terminal_masks"] == rows[-1]["masks"]
    assert record["new_counts"] == run.registered.counts(new_raw)
    if record["outcome"] == "cap_open":
        assert rows[-1]["masks"] == [3,3] and len(births) == start + 600
    elif record["outcome"] == "resolved":
        assert rows[-1]["masks"] in ([1,2], [2,1])
    else:
        assert record["outcome"] == "erased" and rows[-1]["masks"] == [0,0]


def follow():
    chosen,base,prefix,known_raw = bound_selection()
    start, seed, holder, words = len(prefix), chosen["seed"], chosen["holder"], chosen["targets"]
    cap = start + 600
    reader = reads.SignedReader(base+prefix, start, holder, words)
    ts = perf_counter()
    try:
        def stop(birth, offered):
            if birth <= start:
                assert offered == prefix[birth-1]
                return False
            return reader.append(birth,offered)

        births,raw,refused,_ = run.trajectory(base, seed, cap, known_raw, stop, start+1)
    finally:
        reader.close()
    stream_elapsed = perf_counter() - ts
    assert births[:start] == prefix and raw[:len(known_raw)] == known_raw
    outcome = reader.outcome or "cap_open"
    trace = run.registered.compact_log(seed, 0, known_raw, start, raw)
    new_raw = trace["rows"]
    # All subsequent checks use recorded laws, assignments and new raw rows only.
    run.write("followup_trace.json.gz",trace)
    counts = run.stream_refusals.verify_words(base+prefix,new_raw,refused)
    run.write("followup_refusals.json.gz", {"records":refused, "independent_word_replay":counts})
    run.write("target_states.json.gz", {"holder":holder, "targets":words, "rows":reader.rows,
                                        "mask_rule":"bit s marks that holder sign s occurs on this complete original"})
    terminal_unsat = check_rows(base,births,prefix,reader.rows,holder,words)
    trigger = None if outcome == "cap_open" else births[-1]
    if outcome == "cap_open":
        control = reads.closest_accepted(base,births,start,holder,words)
        assert control["closest_positive_mixed_count"] > 0
        name = "nearest.json"
        result = {"fewest_surviving_mixed_words":control["closest_positive_mixed_count"],
                  "earliest_birth":control["first_attainment"]["birth"]}
    else:
        control = causal.analyze(base,births,holder,words)
        control.pop("seconds")
        assert control["outcome"] == ("resolved" if outcome == "resolved" else "input_erasure")
        for row in control["candidates"]:
            row["earlier_original_names"] = [v for v in row["earlier_knot"] if v < reads.N_ORIGINAL]
            row["trigger_original_names"] = [v for v in trigger if v < reads.N_ORIGINAL]
        name = "causal.json"
        result = {"counts":control["counts"], "strict_indirect_matches":control["strict_shared_antecedents"],
                  "opposed_including_holder":[{"earlier_birth":r["earlier_birth"],"shared_name":r["shared_name"]}
                      for r in control["candidates"] if r["opposes_on_every_lost_sign"] and not r["omits_holder_from_both"]]}
    run.write(name,control)
    canonical = run.previous.lawful(base,births)
    record = {"setup_commit":SEAL, "registered_prefix":run.registered.path_ref(run.OUT/"setup.json"),
              "seed":seed,"history_index":chosen["history_index"],"holder":holder,"targets":words,
              "base":base,"births":births,"stage_sha256":run.files.digest(base+births),
              "starting_accepted_birth":start,"registered_cap":cap,"terminal_birth":len(births),
              "additional_accepted_births":len(births)-start, "outcome":outcome,"trigger_knot":trigger,
              "first_resolution":len(births) if outcome == "resolved" else None,
              "first_erasure":len(births) if outcome == "erased" else None, "terminal_masks":reader.rows[-1]["masks"],
              "new_offers":run.registered.path_ref(run.OUT/"followup_trace.json.gz"),
              "refusals":run.registered.path_ref(run.OUT/"followup_refusals.json.gz"),
              "target_states":run.registered.path_ref(run.OUT/"target_states.json.gz"),
              "control":run.registered.path_ref(run.OUT/name),"control_summary":result,"new_counts":trace["counts"],
              "verified_prefix_raw_rows":len(known_raw), "complete_seed_counts":run.registered.counts(raw),
              "terminal_sign_exclusions":terminal_unsat, "all_prefix_gates_and_sponsors":canonical,
              "source_hashes":{run.rel(p):run.files.file_hash(p) for p in (run.HERE/"follow.py",run.HERE/"causal.py")}}
    replay_without_future(record, known_raw)
    run.write("followup.json",record)
    return {"outcome":outcome,"terminal_birth":len(births),"trigger":trigger,"new_counts":trace["counts"],
            "control":result,"sha256":run.files.file_hash(run.OUT/"followup.json"),"stream_wall_s":round(stream_elapsed,4)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("run","verify"))
    mode=parser.parse_args().mode
    began=perf_counter()
    if mode == "run":
        result=follow()
    else:
        _,_,_,known=bound_selection()
        record=run.registered.get(run.OUT/"followup.json")
        replay_without_future(record,known)
        result={"outcome":record["outcome"],"terminal_birth":record["terminal_birth"]}
    print(json.dumps({**result,"wall_s":round(perf_counter()-began,4)}),flush=True)
