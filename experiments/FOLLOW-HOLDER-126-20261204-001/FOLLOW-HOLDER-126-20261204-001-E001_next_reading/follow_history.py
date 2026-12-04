"""Continue the actual offer stream from birth 274 and follow its fresh name 126."""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
import importlib.util
from itertools import combinations
import json
from pathlib import Path
import random
import sys
from time import perf_counter

from pysat.solvers import Cadical195

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "growth"
PREVIOUS = "PROSPECTIVE-HOLDER-20261204-001"
PREV = Path(PREVIOUS) / (PREVIOUS + "-E001_first_determination")
SELECTED = ROOT / "artifacts" / PREV / "selection/selected.json"
FIRST = ROOT / "artifacts" / PREV / "continuation/first_use.json"
SELECTED_SHA = "1f00a5a220dbb63f7e7e7d2657acb8da745e6b08ad29678380e28ce2ed43ccbf"
FIRST_SHA = "bbf0430942ac382839ecd7347e5c5b6d24b5f263d3416fbb516ae6dfa513a3f1"
PREV_EXPERIMENT = ROOT / "experiments" / PREV
sys.path.insert(0, str(PREV_EXPERIMENT))
import selection as twins
from continuation import load_growth

REFEREE = ROOT / "experiments/SECOND-BINDING-20261203-001/SECOND-BINDING-20261203-001-E001_free_continuations/referee.py"
BASE_PREFIX, INTRO, CAP = 274, 275, 875
HOLDER, SEED, LOW = 126, 202612040700000, (1 << 27) - 1
FIRST_REJECTION = (11, 19, 74)
NEWBORN = (3, 27, 126)


def source():
    assert twins.file_hash(SELECTED) == SELECTED_SHA and twins.file_hash(FIRST) == FIRST_SHA
    selected, first = (json.loads(p.read_bytes()) for p in (SELECTED, FIRST))
    base = tuple(map(tuple, selected["base"]))
    prefix = tuple(map(tuple, selected["births"]))
    assert len(base) == 32 and len(prefix) == BASE_PREFIX and twins.digest(base) == selected["base_sha256"]
    assert selected["history_index"] == 25 and selected["seed"] == 202612040600025 and selected["holder"] == 27
    assert twins.digest(base + prefix) == selected["prefix_stage_sha256"]
    assert max(map(max, base + prefix)) == 125 and max(map(max, base)) == 26
    assert tuple(map(tuple, first["base"])) == base and tuple(map(tuple, first["births"])) == prefix + (NEWBORN,)
    assert first["use"] == INTRO and first["selection_sha256"] == SELECTED_SHA and first["continuation_seed"] == SEED
    return base, prefix, first


class StopAtUse(Exception):
    pass


class Follow:
    def __init__(self, base, prefix):
        self.base, self.prefix = base, prefix
        self.n = 1 + max(map(max, base + prefix))
        self.suffix = []
        self.proposals = []
        self.stages = []
        self.incidences = []
        self.determined_at = self.use = None
        self.sat = Cadical195(bootstrap_with=[c for k in base + prefix for c in twins.knot_clauses(k)])
        self.sat.add_clause([-twins.left(HOLDER)])
        self.sat.add_clause([twins.right(HOLDER)])

    def observe(self, batch, ok, reason):
        assert len(batch) == 1
        knot, = batch
        birth = BASE_PREFIX + len(self.suffix) + 1
        self.proposals.append([birth, list(knot), ok, reason])
        if not ok:
            return
        self.suffix.append(knot)
        self.n = max(self.n, knot[-1] + 1)
        assert birth != INTRO or knot == NEWBORN
        for clause in twins.knot_clauses(knot):
            self.sat.add_clause(clause)
        earlier = self.determined_at
        pair = None
        if earlier is None:
            if self.sat.solve():
                positive = set(self.sat.get_model())
                pair = [sum(1 << v for v in range(self.n) if side(v) in positive)
                        for side in (twins.left, twins.right)]
                assert not (pair[0] ^ pair[1]) & LOW
                assert not (pair[0] >> HOLDER) & 1 and (pair[1] >> HOLDER) & 1
            else:
                self.determined_at = birth
        self.stages.append([birth, self.n, [hex(x) for x in pair] if pair else None])
        if HOLDER in knot:
            if birth == INTRO:
                role = "introduced"
            elif earlier is not None:
                role = "first incidence strictly after determination"
                self.use = birth
            elif self.determined_at == birth:
                role = "incidence at first determining birth"
            else:
                role = "incidence while undetermined"
            self.incidences.append({"birth": birth, "knot": list(knot), "role": role,
                                    "determined_before": earlier is not None, "determined_after": self.determined_at is not None})
            if self.use is not None:
                raise StopAtUse


def replay_raw(start, proposals):
    """Independent raw proposal sampler checked against every nonrepeat gate decision."""
    rng = random.Random(SEED)
    existing = set(start)
    pairs = {p for knot in start for p in combinations(knot, 2)}
    pool = sorted(pairs)
    n = 1 + max(map(max, start))
    stream = []
    totals = Counter()
    per_accepted = []
    for birth, wanted, ok, reason in proposals:
        while True:
            pair = rng.choice(pool)
            third = rng.randrange(n) if rng.random() < 0.9 else n
            knot = tuple(sorted((*pair, third)))
            totals["raw_offers"] += 1
            if third in pair or knot in existing:
                totals["repeat_offers"] += 1
                stream.append([len(stream)+1, birth, list(pair), third, list(knot), "repeat", None])
                continue
            break
        assert list(knot) == wanted
        totals["batch_attempts"] += 1
        outcome = "accepted" if ok else "rejected"
        stream.append([len(stream)+1, birth, list(pair), third, wanted, outcome, reason])
        if ok:
            totals["accepted_births"] += 1
            totals["accepted_batches"] += 1
            totals["accepted_" + reason] += 1
            existing.add(knot)
            pairs.update(combinations(knot,2))
            pool = sorted(pairs)
            n = max(n, knot[-1]+1)
            per_accepted.append([birth, len(stream)])
        else:
            totals["rejected_batches"] += 1
            totals["rejected_offers"] += 1
            totals["rejected_" + reason] += 1
    required = ("raw_offers", "repeat_offers", "batch_attempts", "accepted_births", "accepted_batches",
                "accepted_fresh", "accepted_word_scan", "rejected_batches", "rejected_offers",
                "rejected_three_held_laws", "rejected_word_scan")
    assert per_accepted and per_accepted[-1][1] == len(stream)
    return stream, {k: totals[k] for k in required}, per_accepted


def run_stream(limit):
    base, prefix, first = source()
    growth = load_growth()
    watch = Follow(base, prefix)
    counts = None
    try:
        try:
            births, counts = growth.generate(base + prefix, "pair", 1, 0.9, SEED, limit, trace=watch.observe)
        except StopAtUse:
            assert watch.use == len(prefix) + len(watch.suffix)
        else:
            assert list(births) == watch.suffix and len(births) == limit
            assert not counts["failed_intermediate_prefixes"]
    finally:
        watch.sat.delete()
    stream, observed_counts, positions = replay_raw(base + prefix, watch.proposals)
    if counts is not None:
        assert all(counts[k] == v for k,v in observed_counts.items())
    assert stream[0][4:] == [list(FIRST_REJECTION), "rejected", "three_held_laws"]
    assert stream[1][4:] == [list(NEWBORN), "accepted", "fresh"] and positions[0] == [INTRO,2]
    assert first["registered_counts"]["raw_offers"] == positions[0][1] == 2
    assert watch.stages[0][2] is not None
    return watch, stream, observed_counts, positions


def gate_receipt(base, births):
    spec = importlib.util.spec_from_file_location("_follow_independent_prefix_gate", REFEREE)
    ref = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    endpoint = ref.endpoint_gate(base+births)
    assert endpoint["passes"]
    prefixes = ref.certified_prefixes(base, births, endpoint)
    offers = ref.offer_replay(base,births)
    assert not prefixes["failures"] and not offers["failures"] and prefixes["prefixes_certified"] == len(births)
    return {"endpoint": endpoint, "prefixes": prefixes, "held_pair_support": offers}


def checked_states(stage, pair):
    n = max(map(max, stage)) + 1
    zero, one = (int(s,16) for s in pair)
    assert max(zero.bit_length(), one.bit_length()) <= n and not (zero ^ one) & LOW
    assert not (zero >> HOLDER) & 1 and (one >> HOLDER) & 1
    assert all(twins.obeys(state, knot) for state in (zero, one) for knot in stage)
    return {"states_hex": pair, "holder_values": [0,1], "original_hex": hex(zero & LOW), "names": n,
            "knots": len(stage), "stage_sha256": twins.digest(stage)}


def evidence_stages(base, births, stages, det, use):
    by_birth = {i: pair for i, width, pair in stages}
    selected = {INTRO, len(births)}
    if det is not None:
        selected.update((det - 1,det))
    if use is not None:
        selected.update((use-1,use))
    found = {}
    for i in sorted(selected):
        stage = base + births[:i]
        if by_birth[i] is not None:
            found[str(i)] = {"opposition": True, **checked_states(stage, by_birth[i])}
        else:
            pair = twins.nonempty(stage)
            found[str(i)] = {"opposition": False, "complementary_states_hex": pair,
                             "holder_values": [(int(x,16) >> HOLDER) & 1 for x in pair],
                             "names": max(map(max,stage)) + 1, "knots": len(stage), "stage_sha256": twins.digest(stage)}
    return found


def signed_stages(base, births, stages, det):
    assert [row[0] for row in stages] == list(range(INTRO,len(births)+1))
    for i, width, pair in stages:
        stage = base + births[:i]
        assert width == 1+max(map(max,stage)) and (pair is None) == (det is not None and i >= det)
        if pair is not None:
            checked_states(stage,pair)


def protocol_hashes():
    paths = [SELECTED, FIRST, HERE / "contract.json", HERE / "follow_history.py", PREV_EXPERIMENT / "selection.py",
             PREV_EXPERIMENT / "continuation.py", twins.origin.PREVIOUS / "growth.py",
             twins.origin.PREVIOUS / "gate_words.cpp", REFEREE]
    return {str(p.relative_to(ROOT)): twins.file_hash(p) for p in paths}


def produce():
    assert json.loads((HERE / "contract.json").read_bytes())["status"] == "Frozen"
    watch, stream, counts, positions = run_stream(CAP-BASE_PREFIX)
    base, prefix, first = source()
    births = prefix + tuple(watch.suffix)
    terminal = len(births)
    det, use = watch.determined_at, watch.use
    assert terminal == (use if use is not None else CAP)
    assert use is None or det is not None and use > det
    signed_stages(base,births,watch.stages,det)
    raw = {"schema": ["raw_draw", "next_absolute_birth", "sampled_held_pair", "sampled_third", "sorted_offer",
                      "verdict", "gate_reason"], "seed": SEED, "raw_offers": stream,
           "nonrepeat_schema": ["next_absolute_birth","offer","accepted","gate_reason"],
           "nonrepeat": watch.proposals, "nonrepeat_sha256": twins.digest(watch.proposals),
           "accepted_draw_positions": positions}
    stage_data = {"schema": ["absolute_birth","names","opposite_complete_states_hex_or_null"],
                  "stages": watch.stages, "state_bits": "raw name i is bit i, first state holder 0 and second holder 1"}
    rp, sp = OUT / "offers.json.gz", OUT / "prefix_states.json.gz"
    raw_sha = twins.immutable(rp,raw,compress=True)
    state_sha = twins.immutable(sp,stage_data,compress=True)
    proof = twins.rerun_unsat(base+births[:det],HOLDER) if det is not None else None
    before_counts = first["registered_counts"]
    record = {
        "case":"history-25", "base":base,"births":births,"holder":HOLDER,"holder_birth":INTRO,
        "determined_at":det,"determining_knot":None if det is None else births[det-1],
        "use":use,"using_knot":None if use is None else births[use-1],"terminal_birth":terminal,
        "seed":SEED,"continuation_seed":SEED,"selection_seed":202612040600025,
        "selection_sha256":SELECTED_SHA,"sealed_birth275_sha256":FIRST_SHA,
        "weighting":"held pair","old_third_probability":0.9,"cadence":1,"fixed_originals":list(range(27)),
        "windows":{"inherited_original_prefix":[1,BASE_PREFIX],"same_stream_replayed_at":INTRO,
                   "registered_additional_window":[INTRO+1,CAP],"observed_additional_window":[INTRO+1,terminal],
                   "additional_accepted_births":terminal-INTRO,"open_from":INTRO,"open_through":(det-1 if det else terminal)},
        "incidences":watch.incidences,"registered_counts":counts,
        "counts_after_replayed_birth275":{k:v-before_counts[k] for k,v in counts.items()},
        "decisive_stages":evidence_stages(base,births,watch.stages,det,use),"determination_proof":proof,
        "base_sha256":twins.digest(base),"births_sha256":twins.digest(births),"stage_sha256":twins.digest(base+births),
        "stream_births_sha256":twins.digest(watch.suffix),"nonrepeat_offers_sha256":raw["nonrepeat_sha256"],
        "raw_offers":str(rp.relative_to(ROOT)),"raw_offers_file_sha256":raw_sha,
        "prefix_evidence":str(sp.relative_to(ROOT)),"prefix_evidence_sha256":state_sha,
        "source_hashes":protocol_hashes(),"lawful_prefixes":gate_receipt(base,births),
        "method":"Each accepted birth through the first determination was queried with two independently completed states sharing precisely the 27 original names. An opposing pair directly excludes determination. An exclusion persists after more laws. At each decisive stage both holder signs are exhibited."}
    return record


def verify_saved():
    path = OUT/"history.json"
    data = json.loads(path.read_bytes())
    base, inherited, first = source()
    births = tuple(map(tuple,data["births"]))
    assert tuple(map(tuple,data["base"])) == base and births[:BASE_PREFIX] == inherited and births[BASE_PREFIX] == NEWBORN
    assert data["source_hashes"] == protocol_hashes() and data["seed"] == SEED and data["holder"] == HOLDER
    assert data["stage_sha256"] == twins.digest(base+births) and data["births_sha256"] == twins.digest(births)
    raw_path, states_path = ROOT/data["raw_offers"], ROOT/data["prefix_evidence"]
    assert twins.file_hash(raw_path) == data["raw_offers_file_sha256"] and twins.file_hash(states_path) == data["prefix_evidence_sha256"]
    raw, rows = (json.loads(gzip.decompress(p.read_bytes())) for p in (raw_path,states_path))
    stream, counts, positions = replay_raw(base+inherited, raw["nonrepeat"])
    assert stream == raw["raw_offers"] and counts == data["registered_counts"] and positions == raw["accepted_draw_positions"]
    assert data["nonrepeat_offers_sha256"] == twins.digest(raw["nonrepeat"])
    assert [tuple(r[4]) for r in stream if r[5] == "accepted"] == list(births[BASE_PREFIX:])
    det, use = data["determined_at"], data["use"]
    stages = rows["stages"]
    signed_stages(base,births,stages,det)
    assert data["decisive_stages"] == evidence_stages(base,births,stages,det,use)
    if det is not None:
        assert data["determination_proof"] == twins.rerun_unsat(base+births[:det],HOLDER)
    else:
        assert data["determination_proof"] is None
    touches = [i for i,k in enumerate(births,1) if HOLDER in k]
    assert touches == [r["birth"] for r in data["incidences"]] and touches[0] == INTRO
    assert use == next((i for i in touches if det is not None and i > det),None)
    assert len(births) == (CAP if use is None else use)
    assert data["lawful_prefixes"]["prefixes"]["prefixes_certified"] == len(births)
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("pilot","run","verify"))
    mode = parser.parse_args().mode
    if mode == "pilot":
        start = perf_counter()
        watch, proposals, stats, positions = run_stream(1)
        first = checked_states(watch.base + watch.prefix + tuple(watch.suffix), watch.stages[0][2])
        print(json.dumps({"offers":proposals,"counts":stats,"no_birth_after":INTRO,"opposition":first,
                          "seconds":round(perf_counter()-start,6)}))
    else:
        if mode == "run":
            twins.immutable(OUT / "history.json", produce())
        data = verify_saved()
        print(json.dumps({k:data[k] for k in ("holder","determined_at","use","terminal_birth","incidences","registered_counts","births_sha256")}))
