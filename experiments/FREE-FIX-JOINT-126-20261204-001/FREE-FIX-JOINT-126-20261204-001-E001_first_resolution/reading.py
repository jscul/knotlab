"""A complete original-input reading at the sealed free history's first target change or cap."""

import argparse
import gzip
from hashlib import sha256
import importlib.util
import json
from pathlib import Path

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "reading"
PAST_ID = "FIX-JOINT-126-20261204-001"
PAST = ROOT / "experiments" / PAST_ID / (PAST_ID + "-E001_one_birth")
HYPOTHETICAL = ROOT / "artifacts" / PAST_ID / PAST.name / "projection/word_masks.json.gz"
HYPOTHETICAL_SHA = "4de06ca5d2f3df29e2b4ec5b0bfc563fb7d75d229ac17317f3f4993e14fdcd52"
TARGETS = (0x000affd, 0x7ff5002)
HOLDER, BASELINE = 126, 1476
LABELS = ("absent", "only_0", "only_1", "both")


def load_module(name, expected):
    path = PAST / name
    assert sha256(path.read_bytes()).hexdigest() == expected
    spec = importlib.util.spec_from_file_location("archived_" + path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_once(path, value):
    packed = json.dumps(value, indent=None if path.suffix == ".gz" else 2,
                        separators=(",", ":") if path.suffix == ".gz" else None).encode() + b"\n"
    if path.suffix == ".gz":
        packed = gzip.compress(packed, mtime=0)
    if path.exists():
        if path.read_bytes() != packed:
            raise ValueError(f"Reading replay differs from {path}")
    else:
        with path.open("xb") as target:
            target.write(packed)
    return sha256(packed).hexdigest()


def fixed_signs(stage, projection):
    result = {}
    with Minisat22(bootstrap_with=projection.clause_rows(stage)) as solver:
        for word in TARGETS:
            signs = {}
            for bit in (0, 1):
                pins = projection.input_pins(word) + [HOLDER + 1 if bit else -HOLDER - 1]
                if solver.solve(assumptions=pins):
                    state = sum(1 << (v - 1) for v in solver.get_model() if v > 0)
                    assert (state & projection.LOW) == word and ((state >> HOLDER) & 1) == bit
                    assert projection.satisfies(state, stage)
                    signs[str(bit)] = hex(state)
            result[f"0x{word:07x}"] = signs
    return result


def changed_between(before, after):
    return [{"original_hex": f"0x{word:07x}", "before": before[word], "after": after[word]}
            for word in sorted(before) if before[word] != after[word]]


def comparison(actual, counterfactual):
    common = sorted(word for word in actual if actual[word] and counterfactual[word])
    agree = sum(actual[word] == counterfactual[word] for word in actual)
    return {"target_sign_masks_actual": [actual[w] for w in TARGETS],
            "target_sign_masks_counterfactual": [counterfactual[w] for w in TARGETS],
            "same_reading_on_both_targets": all(actual[w] == counterfactual[w] for w in TARGETS),
            "same_domain_and_reading_on_all_826": agree == len(actual),
            "identical_masks_on_826": agree, "common_feasible_inputs": len(common),
            "different_sign_sets_on_common_feasible_inputs": sum(actual[w] != counterfactual[w] for w in common),
            "only_in_counterfactual_domain": sum(bool(counterfactual[w]) and not actual[w] for w in actual),
            "only_in_actual_domain": sum(bool(actual[w]) and not counterfactual[w] for w in actual)}


def run(history_path, sealed_sha):
    history_raw = history_path.read_bytes()
    assert sha256(history_raw).hexdigest() == sealed_sha
    h = json.loads(history_raw)
    p = load_module("projection.py", "0962bbcd93430a1149a5928f253e1d22216e0a91ee7adb58d076cc9c1c0252ee")
    port_reader = load_module("projection_ports.py", "28c15cab58f05e43e62503d6cfe54b56bd4ef208dace947e0c53517a95d0ca4c")
    old_stage, old_masks = p.sources()
    base, births = tuple(map(tuple, h["base"])), tuple(map(tuple, h["births"]))
    assert len(base) == 32 and base + births[:BASELINE] == old_stage and len(births) > BASELINE
    assert h["start_birth"] == BASELINE and h["terminal_birth"] == len(births) <= BASELINE + 600
    hypothetical_raw = HYPOTHETICAL.read_bytes()
    assert sha256(hypothetical_raw).hexdigest() == HYPOTHETICAL_SHA
    prior = json.loads(gzip.decompress(hypothetical_raw))
    assert {w: a for w, a, _ in prior} == old_masks and len(prior) == 826
    cf = {w: b for w, _, b in prior}
    assert [cf[w] for w in TARGETS] == [1, 2]

    last = len(births)
    last_stage = base + births
    at_end = p.projection(last_stage, old_masks)
    final_target = [at_end[w] for w in TARGETS]
    if final_target == [3, 3]:
        event = None
        result = "no target change by cap"
        assert last == BASELINE + 600 and h["first_resolution"] is None and h["first_erasure"] is None
    else:
        event = last
        assert final_target in ([1, 2], [2, 1], [0, 0]), "Unexpected target complement behaviour"
        result = "both target inputs erased" if final_target == [0, 0] else "both targets resolved on surviving inputs"
        expected_name = "first_erasure" if final_target == [0, 0] else "first_resolution"
        assert h[expected_name] == last and tuple(h["stopping_knot"]) == births[last - 1]
    stages = {BASELINE: old_masks}
    if event is not None and event - 1 != BASELINE:
        stages[event - 1] = p.projection(base + births[:event - 1], old_masks)
    stages[last] = at_end
    if event is not None:
        # Feasible opposite values immediately before the final birth imply
        # opposite values at every preceding prefix by projecting that same pair.
        assert all(stages[event - 1][w] == 3 for w in TARGETS), "History did not end at the first target change"
    model_certificates, global_status = {}, {}
    for end, masks in stages.items():
        stage = base + births[:end]
        signed = fixed_signs(stage, p)
        for w in TARGETS:
            assert sum(1 << int(bit) for bit in signed[f"0x{w:07x}"]) == masks[w]
        model_certificates[end] = signed
        global_status[end] = p.global_reading(stage)
        assert global_status[end]["globally_determined"] == (3 not in masks.values())
    OUT.mkdir(parents=True, exist_ok=True)
    stage_keys = list(stages)
    words = [[w, *[stages[b][w] for b in stage_keys], cf[w]] for w in sorted(old_masks)]
    ledger_hash = write_once(OUT / "word_masks.json.gz", words)
    transitions = []
    for earlier, later in zip(stage_keys, stage_keys[1:]):
        before, after = stages[earlier], stages[later]
        transitions.append({"before": earlier, "after": later, "changes": p.describe(before, after),
                            "changed_original_words": changed_between(before, after)})
    conditional = None
    if event is not None:
        before = base + births[:event - 1]
        law = births[event - 1]
        by_target = port_reader.analyze(before, law, TARGETS, HOLDER)
        raw_before = p.unrestricted_ports(before, law)
        raw_after = p.unrestricted_ports(before + (law,), law)
        assert tuple(raw_before) == port_reader.WORDS and tuple(raw_after) == port_reader.WORDS[1:-1]
        for row, word in zip(by_target, TARGETS, strict=True):
            assert row["pre_holder_signs"] == [0, 1] and sum(1 << bit for bit in row["post_holder_signs"]) == at_end[word]
        conditional = {"birth": event, "actual_knot": law, "raw_before": raw_before, "raw_after": raw_after,
                       "conditional_tables_and_states": by_target}
    controls = {"first_global_determination_in_window": last if global_status[last]["globally_determined"] else None,
                "actual_later_eligible_use_in_observed_window": None, "actual_lower_releases": None,
                "matched_private_lower_releases": None,
                "reason": ("The observation ends at first global determination, with no subsequent birth."
                           if global_status[last]["globally_determined"] else "126 still varies on a fixed surviving original input.")}
    summary = {"history_source": str(history_path.resolve().relative_to(ROOT)), "history_sha256": sealed_sha,
               "baseline_history_sha256": p.HISTORY_SHA, "counterfactual_masks_sha256": HYPOTHETICAL_SHA,
               "outcome": result, "trigger_birth": event, "terminal_birth": last,
               "target_words_hex": [f"0x{w:07x}" for w in TARGETS],
               "mask_convention": {str(i): s for i, s in enumerate(LABELS)},
               "ledger": {"file": "word_masks.json.gz", "sha256": ledger_hash, "rows": len(words),
                          "columns": ["original_word_int", *[f"actual_birth_{b}" for b in stage_keys], "counterfactual_1477"]},
               "counts_at_each_stage": {b: p.distribution(m) for b, m in stages.items()},
               "transitions": transitions, "baseline_to_terminal": p.describe(old_masks, at_end),
               "both_target_signs_checked_at_each_stage": model_certificates,
               "global_determination": global_status, "actual_trigger": conditional,
               "counterfactual_comparison": comparison(at_end, cf), "lower_controls": controls}
    write_once(OUT / "summary.json", summary)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sealed_history", type=Path)
    parser.add_argument("--sha256", required=True)
    args = parser.parse_args()
    r = run(args.sealed_history, args.sha256)
    print(r["outcome"], r["trigger_birth"], r["counts_at_each_stage"][r["terminal_birth"]])
