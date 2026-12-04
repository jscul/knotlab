"""Check the recorded neighboring readiness stages without growing a new history."""

from hashlib import sha256
from itertools import combinations
from importlib.util import module_from_spec, spec_from_file_location
import json
from time import perf_counter

from replay import HERE, ROOT, HOLDER, INPUTS, JOIN, SOURCE_SHA, Twin, digest, load_source, output_mask, projected_originals, valid


EXPECTED = ROOT / "artifacts/LAST-HOLDER-CHANGE-20261204-001/LAST-HOLDER-CHANGE-20261204-001-E001_determining_birth/timing/summary.json"


def pairs_by_input(stage, add_law=False):
    excluded = ("000", "111") if add_law else ()
    received = {}
    with Twin(stage, excluded, excluded) as query:
        while query.solver.solve():
            a, b = query.model()
            inputs = a & ((1 << len(INPUTS)) - 1)
            if inputs in received or (add_law and not (valid(a, (JOIN,)) and valid(b, (JOIN,)))):
                raise ValueError("An ambiguity witness repeated a blocked original word or violates the hypothetical knot")
            received[inputs] = [hex(a), hex(b)]
            query.solver.add_clause(tuple(-(x + 1) if inputs & (1 << x) else x + 1 for x in INPUTS))
    return dict(sorted(received.items()))


def same_companion(stage, companion):
    with Twin(stage) as model:
        a, b = model.zero(companion), model.one(companion)
        model.solver.append_formula(((a, -b), (-a, b)))
        if not model.solver.solve():
            return None
        answer = model.model()
        if any((answer[0] ^ answer[1]) & (1 << x) for x in (*INPUTS, companion)):
            raise ValueError("An agreeing-companion witness did not preserve its fixed bits")
        return [hex(x) for x in answer]


def registered(stage):
    file = (ROOT / "experiments/SECOND-BINDING-20261203-001"
            / "SECOND-BINDING-20261203-001-E001_free_continuations/referee.py")
    spec = spec_from_file_location("prior_independent_registered_gate", file)
    referee = module_from_spec(spec)
    spec.loader.exec_module(referee)
    return referee.endpoint_gate(stage)


def withdrawal_panels(base, births):
    source = EXPECTED.with_name("two_knots.json")
    study = json.loads(source.read_bytes())
    influence = births[335]
    if tuple(study["enabling_birth"]) != influence or tuple(study["determining_birth"]) != JOIN:
        raise ValueError("The reported two-law panels use different raw births")
    proven = {}
    variants = {"neither": (), "336": (influence,), "364": (JOIN,), "both": (influence, JOIN)}
    for cutoff in (335, 363):
        unchanged = base + tuple(k for i, k in enumerate(births[:cutoff], 1) if i != 336)
        available = {name: {word: output_mask(local) for word, local in projected_originals(unchanged + used).items()}
                     for name, used in variants.items()}
        baseline = available["neither"]
        for mode, observed in available.items():
            if any(word not in baseline or value & ~baseline[word] for word, value in observed.items()):
                raise ValueError("An additional law expanded the two-law diagnostic's projected input/outcome table")
            counter = {"possible_original_inputs": len(observed), "ambiguous_original_inputs": sorted(word for word, v in observed.items() if v == 3),
                       "surviving_ambiguous_count": sum(v == baseline[word] == 3 for word, v in observed.items()),
                       "formerly_ambiguous_resolved": sum(baseline[word] == 3 and v != 3 for word, v in observed.items()),
                       "formerly_ambiguous_lost": sum(v == 3 and word not in observed for word, v in baseline.items()),
                       "formerly_unique_lost": sum(v in (1, 2) and word not in observed for word, v in baseline.items())}
            key = f"{cutoff}_{mode}"
            recorded = study["panels"][key]
            if any(recorded[k] != val for k, val in counter.items()):
                raise ValueError("The two-law control differs from independent projection-blocking counts")
            if "stage_passes_registered_gate" in recorded:
                gate = registered(unchanged + variants[mode])["passes"]
                if gate != recorded["stage_passes_registered_gate"]:
                    raise ValueError("A 335 two-law trial does not pass its claimed stage gate")
                counter["stage_passes_registered_gate"] = gate
            proven[key] = counter
    return {"reported_panels_sha256": sha256(source.read_bytes()).hexdigest(), "independent_panels": proven}


def main():
    started = perf_counter()
    base, pre, _ = load_source()
    claim = json.loads(EXPECTED.read_text())
    births = pre[len(base):]
    picks = {}
    for t, with_offer in ((266, False), (267, False), (335, True), (336, False), (336, True), (363, False)):
        stage = base + births[:t]
        rows = pairs_by_input(stage, with_offer)
        key = f"after_{t}_with_364_{int(with_offer)}"
        expected = claim["single_copy_checks"].get(key)
        if expected and (expected["count"] != len(rows) or expected["originals"] != list(rows)):
            raise ValueError("An independent ambiguity-word count or list differs")
        picks[key] = {"actual_prefix_sha256": digest(stage), "count": len(rows), "originals_and_raw_pairs": rows}
    final = list(picks["after_363_with_364_0"]["originals_and_raw_pairs"])
    least = claim["same_knot_would_settle_the_holder"]
    if (len(final) != 8 or list(picks["after_267_with_364_0"]["originals_and_raw_pairs"]) != final
            or picks["after_266_with_364_0"]["count"] <= 8 or picks["after_335_with_364_1"]["count"] != 2
            or picks["after_336_with_364_1"]["count"] != 0 or (least["last_pair"], least["first_no_pair"]) != (335, 336)
            or list(births[335]) != least["actual_birth"]):
        raise ValueError("The immediate readiness or final ambiguity-support transition differs")
    act = base + births[:336]
    same_pair_laws = [(i, knot) for i, knot in enumerate(births[:336], 1) if len(set(knot) & set(JOIN)) >= 2]
    if (any(set(knot) & set(JOIN) == set(JOIN) for knot in act) or not same_pair_laws
            or [[i, list(k)] for i, k in same_pair_laws] != claim["held_pair_support"]
            or same_pair_laws[0][0] != claim["first_held_pair_available"]):
        raise ValueError("The determining offer's first held support does not match the actual births")
    exact_gate = registered(act + (JOIN,))
    if not exact_gate["passes"] or claim["earliest_legal_offer_that_would_determine"] != 337:
        raise ValueError("The candidate determining offer is not a legal next offer at prefix 336")
    companions = {}
    for key, note in claim["companions_required_in_all_opposing_pairs"].items():
        x, lo, hi = int(key), note["last_pair"], note["first_no_pair"]
        prior = same_companion(base + births[:lo], x)
        later = same_companion(base + births[:hi], x)
        if not prior or later or hi != lo + 1 or list(births[hi - 1]) != note["actual_birth"]:
            raise ValueError("A compulsory companion arises at a different birth")
        companions[x] = {"last_agreeing_pair_exists_after": lo, "first_required_after": hi, "actual_knot": births[hi - 1],
                         "prior_example": prior}
    result = {"source_sha256": SOURCE_SHA, "timing_input_sha256": sha256(EXPECTED.read_bytes()).hexdigest(),
              "holder": HOLDER, "hypothetical_knot": JOIN, "after_336_whole_gate": exact_gate,
              "fixed_input_projection": picks, "held_pair_sources_through_336": same_pair_laws,
              "possible_legal_determining_use_at_337": True, "when_changes_become_compulsory": companions,
              "two_law_withdrawals": withdrawal_panels(base, births),
              "seconds": round(perf_counter() - started, 6)}
    (HERE / "timing.json").write_text(json.dumps(result, indent=2) + "\n")
    print({"counts": {name: row["count"] for name, row in picks.items()}, "next_offer_legal": True,
           "compulsory_changes": {x: r["first_required_after"] for x, r in companions.items()}, "seconds": result["seconds"]})


if __name__ == "__main__":
    main()
