"""Produce and verify the selected free prefix and the separately sealed continuation."""
import argparse
from contextlib import contextmanager
from hashlib import sha256
import json
from pathlib import Path
import random
import sys
from time import perf_counter

import numpy as np
import prospective as reads

HERE = Path(__file__).resolve().parent
FAMILY = HERE.parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name / "replication"
DESIGN = "31889e8a619d14081424a01756a69ed834e4c408"
PAIR = ROOT / "research/PAIR-GROW-20261203-001"
ARCHIVE = PAIR / "out/h2_P6_r0_pair_s_k0_R20_11.json"
ARCHIVE_SHA = "a7cdb2721704fdd54cb45cc4324ea4f837ae9b9e9f08370de29b15afdcf72a00"
OLD = "FREE-FIX-JOINT-126-20261204-001"
PREVIOUS = ROOT / "experiments" / OLD / (OLD + "-E001_first_resolution")
sys.path.insert(0, str(PREVIOUS))
import stream as previous
import stream_refusals

registered = previous.registered
files = previous.twins
CHECKPOINTS = (150, 300, 450, 600)
SEEDS = tuple(202612040900000 + i for i in range(8))


def rel(path):
    return str(path.relative_to(ROOT))


def write(name, data):
    return registered.dump(OUT / name, data)


def source_refs():
    used = [HERE / "run.py", HERE / "prospective.py", ARCHIVE, PAIR / "pairgrow.py", PAIR / "out/iso_h2.json",
            Path(registered.__file__), Path(stream_refusals.__file__), previous.prior.old.REFEREE,
            previous.prior.old.twins.origin.PREVIOUS / "growth.py",
            previous.prior.old.twins.origin.PREVIOUS / "gate_words.cpp", FAMILY / "contract.json",
            ROOT / "research" / FAMILY.parent.name / "preregistration.md"]
    return {rel(p):files.file_hash(p) for p in used}


def regenerate_start():
    sys.path.insert(0, str(PAIR))
    # The free stream and the lower-layer experiment each have a different
    # historical module named grow. Reproduce the lower run's own imports.
    cached = sys.modules.pop("grow", None)
    try:
        import pairgrow as pg
    finally:
        if cached is not None:
            sys.modules["grow"] = cached
    assert Path(pg.G.__file__).resolve() == ROOT / "research/CHECK-ABOVE-20261203-001/grow.py"

    assert files.file_hash(ARCHIVE) == ARCHIVE_SHA
    data = registered.get(ARCHIVE)
    assert data["argv"] == ["2","P6","0","pair","s","k0","20","30","11"]
    layers = pg.load_layers(2, "P6", 0)
    upper = layers[1]
    words = pg.A.nae_states(9, pg.A.P6)
    units = pg.components(upper)
    pools = [pg.unit_pool(unit, 2, "pair") for unit in units]
    rng, nrng = random.Random(11), np.random.default_rng(11)
    regenerated = []
    for i in (0, 1):
        model = pg.Layer(2, upper, units, pools, "k0", words)
        full, log, done, _ = pg.grow_layer(model, rng, nrng, "s", 20)
        grown = pg.read(model, full, layers, words)
        thin = pg.thin(model, full, rng, upper)
        read = pg.read(model, thin, layers, words)
        entry = {"run":i, "finished":done, "units":log, "knots list":full, "grown":grown,
                 "thinned list":thin, "thinned":read}
        serial = json.loads(json.dumps(entry))
        assert all(data["rows"][i][k] == v for k,v in serial.items())
        regenerated.append({"run":i,"full_knots":len(full),"strict_knots":len(thin),"ordered_stage_sha256":files.digest(thin)})
    iso = registered.get(PAIR / "out/iso_h2.json")
    ids = ["out/h2_P6_r0_pair_s_k0_R20_1.json#0", "out/h2_P6_r0_pair_s_k0_R20_11.json#0",
           "out/h2_P6_r0_pair_s_k0_R20_11.json#1"]
    assert all([tag] in iso["classes"] for tag in ids)
    assert done and read["strict"] and read["gate"] and read["knots needed at the top"] == len(thin) == 33
    assert {x for k in thin for x in k} == set(range(27))
    return {"source":registered.path_ref(ARCHIVE), "archive_run":1, "generator_seed":11,
            "source_argv":data["argv"], "stream_replay_through_row":regenerated,
            "selected_base":thin, "base_sha256":files.digest(thin), "selected_archived_read":read,
            "isomorphism_catalogue":registered.path_ref(PAIR / "out/iso_h2.json"),
            "distinct_singleton_classes":ids, "prior_source_start_knots":32}


@contextmanager
def inspect_bank():
    loader = registered.old.load_growth
    module = loader()
    real = module.ModelBank
    banks = []

    class GateBank(real):
        def __init__(self, seed, states=None, prefix=0):
            super().__init__(seed, states, prefix)
            if seed == 8431:
                banks.append(self)

    module.ModelBank = GateBank
    registered.old.load_growth = lambda:module
    try:
        yield banks
    finally:
        registered.old.load_growth = loader


def reconstruct(base, seed, raw):
    shadow = registered.Draws(base, seed)
    for row in raw:
        if row[5] != "repeat":
            shadow.add(row[1], tuple(row[4]), row[5] == "accepted", row[6])
    assert shadow.raw == raw and raw[-1][5] == "accepted"
    return shadow.rng.getstate()


def trajectory(base, seed, cap, known, callback, capture_from, finish_bank=False):
    with inspect_bank() as banks:
        with stream_refusals.instrument(registered.old, 0, capture_from) as observer:
            births, raw = registered.play(base, (), seed, cap, known, callback)
    refusals = observer.attach_positions([row for row in raw if row[1] >= capture_from])
    assert len(banks) == 1
    bank = None
    if finish_bank:
        assert len(births) == cap
        b = banks[0]
        bank = {"bit_generator":b.rng.bit_generator.state, "last_repaired_stage_length":b.prefix,
                "witness_array_shape":list(b.states.shape), "witness_array_dtype":str(b.states.dtype),
                "witness_array_sha256":sha256(b.states.tobytes(order="C")).hexdigest()}
    return births,raw,refusals,bank


def setup():
    start = regenerate_start()
    write("origin.json", start)
    base = tuple(map(tuple, start["selected_base"]))
    history_entries, rankings = [], []
    for i, seed in enumerate(SEEDS):
        walked = []
        ranks = []

        def inspect(birth, knot):
            walked.append(knot)
            if birth not in CHECKPOINTS:
                return False
            receipt = reads.choose(base + tuple(walked))
            ranks.append({"birth":birth, "stage_sha256":files.digest(base+tuple(walked)), **receipt})
            return receipt["selected"] is not None

        born,raw,refused,_ = trajectory(base, seed, CHECKPOINTS[-1], [], inspect, 1)
        assert list(born) == walked
        offered = registered.compact_log(seed, 0, [], 0, raw)
        offered["refusals"] = refused
        offered["independent_refusal_replay"] = stream_refusals.verify_words(base, raw, refused)
        offered["history_index"] = i
        history_entries.append(offered)
        rankings.append({"history_index":i, "seed":seed, "ranked_checkpoints":ranks})
        pick = ranks[-1]["selected"]
        if pick is not None:
            break

    condition = pick is not None
    checkpoint = None
    if condition:
        # Finish the generator's accepted bookkeeping through exactly this birth.
        # This second pass produces no subsequent offer and checks every earlier draw.
        sealed, repeated_raw, _, gate_state = trajectory(base, seed, len(born), raw, lambda *_:False, len(born)+1, True)
        assert sealed == born and repeated_raw == raw
        rng_state = reconstruct(base, seed, raw)
        checkpoint = {"history_index":i, "seed":seed, "holder":pick["holder"], "targets":pick["words"],
                      "birth":len(born), "rng_state":rng_state, "rng_state_sha256":files.digest(rng_state),
                      "gate_state":gate_state, "gate_state_sha256":files.digest(gate_state),
                      "last_raw_draw":len(raw), "last_accepted_knot":born[-1],
                      "individual_prefixes":previous.lawful(base, born)}
    write("setup_trace.json.gz", {"columns":history_entries[0]["schema"], "histories":history_entries})
    record = {"frozen_design":DESIGN, "outcome":"selected" if condition else "no_eligible_setup",
              "origin":registered.path_ref(OUT/"origin.json"), "raw_traces":registered.path_ref(OUT/"setup_trace.json.gz"),
              "sources":source_refs(), "base":base, "births":born if condition else None,
              "stage_sha256":files.digest(base+born) if condition else None, "selected":checkpoint,
              "rankings":rankings, "seeds_examined":len(rankings),
              "actual_ranked_checkpoints":sum(len(row["ranked_checkpoints"]) for row in rankings),
              "raw_draws_across_setup_streams":sum(x["counts"]["raw_offers"] for x in history_entries)}
    write("setup.json",record)
    return {"outcome":record["outcome"],"sha256":files.file_hash(OUT/"setup.json"), "terminal_setup_birth":len(born),
            "seed":seed, "holder":pick["holder"] if condition else None, "words":pick["words"] if condition else None}


def pilot():
    name = "FOUR-FROM-A-GROWN-LAYER-20261204-001"
    fixture = ROOT / "artifacts" / name / (name+"-E001_independent_start") / "growth/selection.json"
    doc = registered.get(fixture)
    base, births = (tuple(map(tuple, doc[key])) for key in ("base","births"))
    timing = {"same_weighting_growth":[], "rank_selectors":[], "growth_fixture":registered.path_ref(fixture)}
    for n in (150, 600):
        ts = perf_counter()
        got, raw, refused, _ = trajectory(base, doc["seed"], n, [], lambda *_:False, 1)
        assert got == births[:n]
        timing["same_weighting_growth"].append({"births":n,"raw_draws":len(raw),"captured_refusals":len(refused),
                                               "seconds":round(perf_counter()-ts,4)})
    old_hist = previous.HISTORY
    old = registered.get(old_hist)
    oldbase, run = (tuple(map(tuple, old[key])) for key in ("base","births"))
    timing["previous_outcome_fixture"] = registered.path_ref(old_hist)
    for n in CHECKPOINTS:
        ts = perf_counter()
        ranked = reads.choose(oldbase+run[:n])
        timing["rank_selectors"].append({"births":n,"ranked_keys":ranked["ranked_keys_checked"],
                                        "seconds":round(perf_counter()-ts,4)})
    ts = perf_counter()
    watch = reads.SignedReader(oldbase+run[:2031], 2031, 126, old["targets"])
    for n in range(2032,2036):
        watch.append(n,run[n-1])
    assert watch.outcome == "resolved"
    watch.close()
    timing["four_signed_checks_on_five_stages_seconds"] = round(perf_counter()-ts,4)
    ts = perf_counter()
    near = reads.closest_accepted(oldbase, run[:1500], 1476, 126, old["targets"])
    assert near["scored_accepts"] == 24
    timing["all_port_words_four_signed_bins_24_accepts_seconds"] = round(perf_counter()-ts,4)
    return timing


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("setup","pilot"))
    which = parser.parse_args().mode
    began = perf_counter()
    result = setup() if which == "setup" else pilot()
    print(json.dumps({"mode":which, **result, "wall_seconds":round(perf_counter()-began,4)}), flush=True)
