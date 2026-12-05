"""Generate two blind accepted births, followed by exact unpinned readings, on each fixed stream."""

import argparse
from collections import Counter
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Cadical195


FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name
OLD = "REUSE-QUARTET-25-20261205-001"
PAID_PATH = Path(OLD) / (OLD + "-E001_one_birth")
OLDER = "REPEAT-FREE-USE-20261204-001"
SAMPLER_PATH = Path(OLDER) / (OLDER + "-E001_independent_history")
NEG = "REUSE-JOINT-23-20261204-001"
NEG_PATH = Path(NEG) / (NEG + "-E001_later_free_use")
SEEDS = tuple(range(202612050363000, 202612050363100))
SCHEMA = ["raw_draw", "absolute_accepted_position", "held_pair", "third", "sorted_proposal", "verdict", "gate_reason"]
START_SHA = "e17b4261618c0bf430769f9fb113d5ab60c84cbd3e6097baf9284e92d08f3b21"


def load(name, path):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


archive = load("_two_births_archive", ROOT / "experiments" / PAID_PATH / "gates/menu.py")
reading = load("_two_births_reading", ROOT / "experiments" / PAID_PATH / "readings/reader.py")
sampler = load("_two_births_sampler", ROOT / "experiments" / SAMPLER_PATH / "growth/history_growth.py")
registered = sampler.registered
growth = registered.old.load_growth()
digest, ref, read, store = archive.digest, archive.ref, archive.read, archive.store
Q = reading.Q
FORBIDDEN = set(reading.OLD_MISSING)
TARGET = tuple(word for word in reading.WORDS if word not in FORBIDDEN)


@cache
def matched():
    return load("_two_births_matched", FAMILY / "matched.py")


@cache
def source():
    base, prefix = archive.previous.source()
    assert len(base) == 32 and len(prefix) == 23 and prefix[-1] == (5, 24, 30)
    assert base[13] == (3, 14, 22) and digest(base + prefix) == START_SHA
    assert sampler.kernels() == read(archive.previous.HISTORY)["sources"]
    return base, prefix


def check_inputs():
    contract = read(FAMILY / "contract.json")
    assert contract["status"] == "Frozen" and tuple(contract["upper_seeds"]) == SEEDS
    assert contract["births_per_seed"] == 2 and contract["existing_third_probability"] == .9
    for name, expected in contract["input_sha256"].items():
        assert sha256((ROOT / name).read_bytes()).hexdigest() == expected, name
    return ref(FAMILY / "contract.json")


def aliases(stage, knot):
    base, _ = source()
    result = []
    for pair in combinations(knot, 2):
        donors = []
        for index, law in enumerate(stage):
            if all(name in law for name in pair):
                starting = index < len(base)
                donors.append({"origin": "start" if starting else "birth", "index": index if starting else index - len(base) + 1,
                               "knot": list(law)})
        if donors:
            result.append({"held_pair": list(pair), "third": next(v for v in knot if v not in pair),
                           "donors": donors})
    return result


def trace_history(index, seed):
    """The historical generator receives only the physical stage, seed and two-birth cap."""
    base, prefix = source()
    births, raw = registered.play(base, prefix, seed, 25, [], lambda *_: False)
    added = births[len(prefix):]
    assert len(added) == 2 and raw[-1][5] == "accepted"
    assert [(row[1], tuple(row[4])) for row in raw if row[5] == "accepted"] == list(zip((24, 25), added))
    return {"history_index": index, "seed": seed, "counts": registered.counts(raw), "rows": raw,
            "raw_sha256": digest(raw), "suffix": added, "endpoint_sha256": digest(base + births)}


class Certificates:
    """Share proof objects only when the complete ordered stage and the offered knot agree."""

    def __init__(self):
        self.proofs = {}
        self.readers = {}
        self.gate_type = archive.previous.gate_type()

    def add(self, stage, knot, expected):
        stage_sha = digest(stage)
        key = stage_sha + "/" + "-".join(map(str, knot))
        if key not in self.proofs:
            if stage_sha not in self.readers:
                self.readers[stage_sha] = self.gate_type(stage)
            gate = self.readers[stage_sha]
            proof = gate.check(knot)
            assert gate.verify(knot, proof)["passes"] == expected
            self.proofs[key] = proof
        assert self.proofs[key]["passes"] == expected
        return key

    def accepted_rows(self, raw):
        base, prefix = source()
        stage = base + prefix
        observed, refs = [], []
        for draw, birth, pair, third, offered, verdict, reason in raw:
            knot = tuple(offered)
            assert birth == 24 + len(observed) and tuple(sorted((*pair, third))) == knot
            assert any(all(v in law for v in pair) for law in stage)
            assert 0 <= third <= max(map(max, stage)) + 1
            repeated = third in pair or knot in stage
            assert repeated == (verdict == "repeat")
            if repeated:
                assert reason is None
                refs.append(None)
                continue
            assert verdict in ("accepted", "rejected")
            ok = verdict == "accepted"
            key = self.add(stage, knot, ok)
            refs.append(key)
            if ok:
                donors = aliases(stage, knot)
                drawn = next(row for row in donors if row["held_pair"] == pair)
                assert drawn["third"] == third
                observed.append({"birth": birth, "raw_draw": draw, "held_pair": pair, "third": third,
                                 "knot": offered, "aliases": donors, "verdict": verdict, "gate_reason": reason,
                                 "fresh": third > max(map(max, stage)), "gate_key": key})
                stage += (knot,)
        assert len(observed) == 2
        return observed, refs


def table(stage, axes):
    masks = reading.laws_masks(stage)
    width = max(map(max, stage)) + 1
    result = {}
    with Cadical195(bootstrap_with=growth.clauses(stage)) as solver:
        for word in reading.WORDS:
            if solver.solve(assumptions=reading.PRIOR.indicators(axes, word)):
                model = solver.get_model()
                assert set(range(1, width + 1)) <= {abs(li) for li in model}
                value = sum(1 << (li - 1) for li in model if 0 < li <= width)
                assert reading.checked(value, masks) and reading.PRIOR.bits(value, axes) == word
                result[word] = hex(value)
    assert list(result) == sorted(word.translate(reading.FLIP) for word in result)
    return result


@cache
def start_table():
    base, prefix = source()
    answer = table(base + prefix, Q)
    assert tuple(answer) == reading.WORDS
    return answer


@cache
def reference_states():
    """The intact 21-birth source relates to the actual stage only on its three shared names."""
    return reading.Reader().reference_states


class ActualReader(reading.Reader):
    """Use the inherited real intervention tests after the accepted first law of this history."""

    def __init__(self, first):
        self.base, old_births = source()
        self.births = old_births + (tuple(first["knot"]),)
        self.reference = self.base + old_births[:21]
        self.stage = self.base + self.births
        assert not first["fresh"] and set().union(*self.stage) == set(reading.REAL)
        self.cuts = {"birth24": self.stage[:-1], "lower13": self.base[:13] + self.base[14:] + self.births}
        self.held = {pair for law in self.stage for pair in combinations(law, 2)}
        self.reference_states = reference_states()
        self.pre = {}
        with Cadical195(bootstrap_with=reading.clauses(self.stage)) as solver:
            masks = reading.laws_masks(self.stage)
            for _, _, axes in reading.AXES:
                self.pre[axes] = reading.projection(solver, axes, masks)

    def candidate_offer(self, nominee, gate):
        law, _, choices = super().candidate_offer(nominee, gate)
        drawn = {key: nominee[key] for key in ("birth", "held_pair", "third", "knot", "raw_draw", "verdict")}
        assert any(row["held_pair"] == drawn["held_pair"] and row["third"] == drawn["third"] for row in choices)
        return law, drawn, choices

    def fresh_readings(self, second):
        knot = tuple(second["knot"])
        assert second["fresh"] and second["third"] == 31
        panels = []
        for holder, slot, axes in reading.AXES:
            baseline = self.pre[axes]
            after = table(self.stage + (knot,), axes)
            assert list(baseline) == list(after)
            # Also construct a full extension of each stored pre-birth word via the actual paying pair.
            for val in baseline.values():
                extension = val | ((1 - ((val >> second["held_pair"][0]) & 1)) << second["third"])
                assert reading.checked(extension, reading.laws_masks(self.stage + (knot,)))
            panels.append({"holder": holder, "replaced_slot": slot, "axes": axes,
                           "before_mask": reading.occupancy_mask(baseline), "after_mask": reading.occupancy_mask(after),
                           "after_states": after, "classification": "still_free" if len(baseline) == 16 else "before_not_free"})
        counts = Counter(row["classification"] for row in panels)
        return {"counts": {"readings": len(panels), "before_free": counts["still_free"], **counts, "new_knot": 0},
                "readings": panels, "candidates": [], "fresh_extension_checked": True}


def observe(index, offers, proofs):
    base, prefix = source()
    first, second = offers
    histories = (base + prefix + (tuple(first["knot"]),), base + prefix + tuple(tuple(row["knot"]) for row in offers))
    q1, q2 = (table(stage, Q) for stage in histories)
    q0 = start_table()
    assert set(q2) <= set(q1) <= set(q0)
    if first["fresh"]:
        assert list(q1) == list(q0)
    if second["fresh"]:
        assert list(q2) == list(q1)
    first_formed = tuple(q1) == TARGET
    row = {"history_index": index, "q24": q1, "q25": q2, "q24_stage_sha256": digest(histories[0]),
           "q25_stage_sha256": digest(histories[1]), "formed_at_first": first_formed,
           "formed_only_at_second": not first_formed and tuple(q2) == TARGET, "new_readings": None,
           "raw_strict_losses": None, "paid_checks": [], "qualified": False}
    if not first_formed:
        row["second_reading_status"] = "first_formation_absent"
        return row
    checks = reading.row_checks(q1)
    assert all(checks[k] for k in ("K1", "K2", "K3")) and not first["fresh"]
    row["source_canonical"] = reading.canonical(tuple(q1), 0)
    reader = ActualReader(first)
    nominee = {**second, "rank": index + 1}
    case = reader.fresh_readings(second) if second["fresh"] else reader.score_arm(nominee, proofs[second["gate_key"]])
    assert len(case["readings"]) == 12
    row.update({"second_reading_status": "scored_twelve", "counts": case["counts"], "second_readings": case["readings"],
                "new_readings": case["counts"]["new_knot"], "raw_strict_losses": len(case["candidates"])})
    for candidate in case["candidates"]:
        assert not first["fresh"] and not second["fresh"]
        paid = matched().check(first, second, candidate)
        row["paid_checks"].append({"axes": candidate["axes"], "lost": candidate["lost_by_bin"],
                                   "actual": candidate, "matched": paid})
        if paid["passes"]:
            row["qualified"] = True
            break
    return row


def summarize(histories, observations):
    assert len(histories) == len(observations) == len(SEEDS)
    totals = Counter()
    for history in histories:
        totals.update(history["counts"])
    costs = {"raw_proposals": totals["raw_offers"], "syntax_redraws": totals["repeat_offers"],
             "gate_rejections": totals["rejected_offers"], "accepted_births": totals["accepted_births"]}
    assert costs["raw_proposals"] == costs["syntax_redraws"] + costs["gate_rejections"] + costs["accepted_births"]
    assert costs["accepted_births"] == 200
    got = [row for row in observations if row["formed_at_first"]]
    paid_trials = [attempt["matched"] for row in got for attempt in row["paid_checks"]]
    return {
        "histories": len(histories), "two_accepted_each": all(len(row["accepted"]) == 2 for row in histories),
        "source_quartet_order": Q, "target_excludes": sorted(FORBIDDEN), "draw_counts": dict(totals), **costs,
        "old_or_fresh_by_position": {str(j + 24): dict(Counter("fresh" if row["accepted"][j]["fresh"] else "old" for row in histories)) for j in (0, 1)},
        "first_q_missing_histogram": dict(Counter(",".join(w for w in reading.WORDS if w not in row["q24"]) or "none" for row in observations)),
        "second_q_missing_histogram": dict(Counter(",".join(w for w in reading.WORDS if w not in row["q25"]) or "none" for row in observations)),
        "exact_first_formations": len(got), "formation_indices": [row["history_index"] for row in got],
        "late_only_formations": sum(row["formed_only_at_second"] for row in observations),
        "late_only_indices": [row["history_index"] for row in observations if row["formed_only_at_second"]],
        "conditional_histories_assessed": len(got), "conditional_readings_assessed": 12 * len(got),
        "histories_with_any_new_reading_after_first_formation": sum(bool(row["new_readings"]) for row in got),
        "histories_with_strict_both_real_cuts": sum(bool(row["raw_strict_losses"]) for row in got),
        "histories_entering_paid_comparison": sum(bool(row["paid_checks"]) for row in got),
        "paid_candidate_stop_counts": dict(Counter(attempt["stop"] for attempt in paid_trials)),
        "paid_first_chronologies_passed": sum(attempt["first"]["passes"] for attempt in paid_trials),
        "paid_second_chronologies_passed": sum(attempt["second"].get("passes", False) for attempt in paid_trials),
        "paid_complete_state_switches_assessed": sum(attempt["semantic"] is not None for attempt in paid_trials),
        "qualified_histories": sum(row["qualified"] for row in observations),
        "qualified_indices": [row["history_index"] for row in observations if row["qualified"]],
    }


def run():
    authority = check_inputs()
    # Complete every registered raw stream before furnishing any pair to the reading code.
    histories = [trace_history(i, seed) for i, seed in enumerate(SEEDS)]
    assert [row["seed"] for row in histories] == list(SEEDS)
    cert = Certificates()
    for h in histories:
        h["accepted"], h["gate_keys_by_raw_draw"] = cert.accepted_rows(h["rows"])
    observations = [observe(h["history_index"], h["accepted"], cert.proofs) for h in histories]
    base, prefix = source()
    raw = store(OUT / "draws.json.gz", {"base": base, "prefix23": prefix, "stage_sha256": START_SHA,
                "raw_columns": SCHEMA, "proposal_rng": "random.Random(upper_seed)", "gate_bank_seed": 8431,
                "initial_witness_bank_seed": 87, "sampler_code_from_source_record": sampler.kernels(), "histories": histories})
    certs = store(OUT / "gate_certificates.json.gz", {"input": raw, "nonrepeat_proofs": cert.proofs})
    results = store(OUT / "readings.json.gz", {"input": raw, "q23": start_table(), "histories": observations})
    summary = summarize(histories, observations)
    result = {"contract": authority, "start_sha256": START_SHA, "draws": raw, "gate_certificates": certs,
              "readings": results, "distinct_stage_and_nonrepeat_offer_receipts": len(cert.proofs), **summary}
    store(OUT / "result.json", result)
    return result


def calibrate():
    """The chosen positive and the archived free/fresh negative are excluded from all 100 seeds."""
    start = perf_counter()
    base, prefix = source()
    old_result = read(ROOT / "artifacts" / PAID_PATH / "result.json")
    expected = old_result["winner"]
    cert = Certificates()
    # These two offers come from the old ordered searches; the aliases below are the published sponsors.
    curated = [[1, 24, [5, 22], 28, [5, 22, 28], "accepted", "ordered_fixture"],
               [2, 25, [3, 30], 24, [3, 24, 30], "accepted", "ordered_fixture"]]
    positive, _ = cert.accepted_rows(curated)
    a = observe(0, positive, cert.proofs)
    assert a["formed_at_first"] and a["qualified"] and a["paid_checks"][-1]["axes"] == tuple(expected["axes"])
    assert tuple(a["paid_checks"][-1]["lost"]) == tuple(expected["lost"])
    known_source = ROOT / "artifacts" / NEG_PATH / "growth"
    known = read(known_source / "history.json")
    previous = read(ROOT / "artifacts" / SAMPLER_PATH / "growth/history_offers.json.gz")["rows"]
    continuation = read(known_source / "history_offers.json.gz")["rows"]
    old_pair = [r for r in continuation if r[1] <= 25]
    assert tuple(map(tuple, known["births"][:23])) == prefix
    # The ongoing historical stream started before the base reached birth 23. Replay to 25, the last known draw of this fixture.
    pair_start = perf_counter()
    births, all_raw = registered.play(base, (), known["seed"], 25, previous + old_pair, lambda *_: False)
    assert all_raw == previous + old_pair and births == tuple(map(tuple, known["births"][:25]))
    replay_time = perf_counter() - pair_start
    negative, _ = cert.accepted_rows(old_pair)
    b = observe(1, negative, cert.proofs)
    assert negative[0]["fresh"] and tuple(negative[0]["knot"]) == (5, 26, 31)
    assert not b["formed_at_first"] and tuple(b["q24"]) == reading.WORDS and b["new_readings"] is None
    saved = {"chosen_source": ref(ROOT / "artifacts" / PAID_PATH / "result.json"),
             "negative_source": ref(known_source / "history_offers.json.gz"), "negative_history_seed": known["seed"],
             "q23": start_table(), "positive": {k: a[k] for k in ("formed_at_first", "new_readings", "raw_strict_losses", "qualified")},
             "positive_knot": expected["knot"], "positive_axes": expected["axes"], "positive_lost": expected["lost"],
             "matched_positive": a["paid_checks"][-1]["matched"],
             "negative": {"first": negative[0], "second": negative[1], "q24": b["q24"], "q25": b["q25"],
                          "formed_at_first": False, "historical_total_raw_replayed": len(all_raw)},
             "eligible_seed_count": 0}
    timings = {"historical_rng_replay_seconds": round(replay_time, 6), "full_calibration_seconds": round(perf_counter() - start, 6)}
    target = OUT / "calibration.json.gz"
    if not target.exists():
        store(target, {**saved, "timings": timings})
    assert digest({k: read(target)[k] for k in saved}) == digest(saved)
    return {"record": ref(target), **timings, "positive": saved["positive"], "negative_formed": b["formed_at_first"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("calibrate", "run"))
    args = parser.parse_args()
    print(json.dumps(calibrate() if args.mode == "calibrate" else run()), flush=True)
