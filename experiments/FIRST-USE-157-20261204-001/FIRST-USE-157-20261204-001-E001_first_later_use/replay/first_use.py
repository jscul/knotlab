"""Replay the twelve sealed originals at the first archived later use of 157."""
from collections import Counter
from contextlib import closing
from itertools import combinations, islice
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Cadical195, Minisat22

import prefix
import source


FROZEN = "b36b762c92dc11b2a06cf4a7f384bc1c90b76045"
REFUSALS_SHA = "bb4b11afcd25ad8e0631d0534f7282b6d2447e0810fd88312e2e716f152bbe7c"
SAT = prefix.prior.S
WORDS = tuple(f"{i:03b}" for i in range(8))
COMPLEMENT = str.maketrans("01", "10")


def source_recovery(rows, base, births):
    """Recheck the preceding study's literal states, including the intervention there."""
    summary = source.PREVIOUS / "combined.json"
    intervention = source.PREVIOUS / "static_omission.json"
    source.seal(source.SEAL, (summary, intervention))
    assert source.read(summary)["static_omission"] == source.ref(intervention)
    earlier = source.read(intervention)
    released = {r["word"]: r for r in earlier["rows"] if r["released"]}
    lower = source.read(source.EVIDENCE)["complete_source_rows_in_numerical_order"]
    lower = {r["original"]: r for r in lower}
    prior_stage = base + births[:source.START]
    omission_index = len(base) + 198 - 1
    assert prior_stage[omission_index] == tuple(earlier["omitted_knot"])
    assert prior_stage[-1] == (21, 30, source.HOLDER)
    changed = prior_stage[:omission_index] + prior_stage[omission_index+1:]
    checked = 0
    for r in rows:
        word, t = r["original"], r["sign_157"]
        old = released[word]
        assert old["licensed_sign"] == 1-t
        before = lower[word]["exact_396_states"]
        after = lower[word]["exact_397_states"]
        assert {bits[-1] for bits in before} == {"0", "1"}
        assert {bits[-1] for bits in after} == {str(t)}
        for stage, values in ((prior_stage[:-1], before), (prior_stage, after)):
            for bits, value in values.items():
                state = int(value, 16)
                assert state & source.ORIGINAL_MASK == word
                assert all(SAT.allows(state, k) for k in stage)
                assert [state >> n & 1 for n in (30,21,157)] == list(map(int,bits))
        restored = old["by_roster"]["omitted_actual397"]["equal"][str(t)]
        assert restored["sat"]
        state = int(restored["actual_hex"], 16)
        assert state & source.ORIGINAL_MASK == word and state >> source.HOLDER & 1 == 1-t
        assert all(SAT.allows(state, k) for k in changed)
        assert not SAT.allows(state, prior_stage[omission_index])
        checked += 1
    assert checked == len(released) == len(rows)
    return {"previous_retained_source_intervention": source.ref(intervention),
            "rechecked_both_396_signs_fixed_397_sign_and_recovered_opposite_157": checked}


def chronology(z):
    base, births, raw = z["base"], z["births"], z["raw"]
    written = set(base)
    names = {n for k in base for n in k}
    pairs = {p for k in base for p in combinations(k,2)}
    accepted = []
    for i, (num, age, pair, third, knot, verdict, reason) in enumerate(raw,1):
        assert i == num and age == len(accepted)+1 and tuple(pair) in pairs
        assert 0 <= third <= len(names) and knot == sorted((*pair, third))
        k = tuple(knot)
        repeated = third in pair or k in written
        assert (verdict == "repeat") == repeated
        if verdict == "accepted":
            assert k == births[len(accepted)] and len(k) == len(set(k)) == 3
            accepted.append(k)
            written.add(k)
            names.update(k)
            pairs.update(combinations(k,2))
    assert tuple(accepted) == births and names == set(range(len(names)))
    suffix_cert = (source.ROOT / z["raw_ref"]["file"]).with_name("phase1_refusals.json.gz")
    origin = prefix.prior
    source.seal(origin.CLOCK_SEAL, (origin.CLOCK, suffix_cert))
    assert source.ref(origin.CLOCK)["sha256"] == origin.CLOCK_SHA
    assert source.ref(suffix_cert)["sha256"] == REFUSALS_SHA
    suffix_count = sum(r[1] > 198 and r[5] == "rejected" for r in raw)
    with closing(prefix.rows_until(suffix_cert,"records")) as records:
        suffix_refusals = list(islice(records,suffix_count))
    first_refusals = z["first_setup_trace"]["refusals"]
    early_refusals = origin.referenced(z["source_198"]["refusals"])["records"]
    rejected = first_refusals + early_refusals + suffix_refusals
    verified = origin.prior.stream_refusals.verify_words(base,raw,rejected)
    late = z["late"]
    endpoint = len(births)
    selected = z["target"]
    gated_ages = (endpoint-1, endpoint) if selected else (endpoint,)
    gate = {str(n): origin.prior.previous.lawful(base,births[:n]) for n in gated_ages}
    late_germane_refused = {r[0] for r in z["germane"] if r[5] == "rejected"}
    result = {
        "sealed_chronology": source.ref(origin.CLOCK), "chronology_seal": origin.CLOCK_SEAL,
        "raw_source": z["raw_ref"], "refusal_source": source.ref(suffix_cert),
        "ordered_raw_through_endpoint_sha256": source.digest(raw),
        "complete_stage_sha256": source.digest(base + births),
        "accepted_through": endpoint, "base_knot_count":len(base), "seed":z["first_setup_trace"]["seed"],
        "selected":selected, "cap":source.CAP, "last_raw_row":raw[-1],
        "post_397_raw_range":[late[0][0],late[-1][0]],
        "post_397_raw_verdicts":dict(Counter(r[5] for r in late)),
        "accepted_between_source_and_endpoint_excluding_endpoint":endpoint-source.START-1,
        "all_germane_post_397_raw_rows_through_stop":z["germane"],
        "all_germane_post_397_refusal_certificates":[r for r in rejected if r["raw_draw"] in late_germane_refused],
        "all_raw_verdicts":dict(Counter(r[5] for r in raw)),
        "all_refusal_words_replayed":verified, "exact_gates_and_prefix_checks":gate,
    }
    if selected:
        pair = set(raw[-1][2])
        law = raw[-1][4]
        before = base + births[:-1]
        result["sponsors_of_the_actual_drawn_pair"] = [
            {"base_index":i, "knot":k} if i<len(base) else {"birth":i-len(base)+1, "knot":k}
            for i,k in enumerate(before) if pair.issubset(k)]
        assert result["sponsors_of_the_actual_drawn_pair"]
        result["prior_appearances"] = {
            str(v):{"original":v<27, "starting_knot_indices":[i for i,k in enumerate(base) if v in k],
                    "births":[[i,k] for i,k in enumerate(births[:-1],1) if v in k]} for v in law}
        result["preexisting_at_use"] = [v for v in law if any(v in k for k in before)]
        result["fresh_at_use"] = [v for v in law if v not in result["preexisting_at_use"]]
    return result


def exact_panel(stage, axes, words):
    """Pair full-state witnesses with a literal negative query for every missing word."""
    held_width = max(map(max,stage)) + 1
    width = max(held_width, max(axes)+1)
    cnf = list(SAT.clauses(stage))
    if width > held_width:
        assert width == held_width+1
        # Allocate the fresh identifier as a genuinely free bit in the before comparison.
        cnf.append([width,-width])
    panels = {}
    with Cadical195(bootstrap_with=cnf) as sat, Minisat22(bootstrap_with=cnf) as replay:
        for w in [None, *words]:
            fixed = [] if w is None else SAT.pins(w)
            models = {}
            excluded = []
            for bits in WORDS:
                assumptions = fixed + [SAT.literal(v,int(s)) for v,s in zip(axes,bits,strict=True)]
                present = sat.solve(assumptions=assumptions)
                assert present == replay.solve(assumptions=assumptions)
                if not present:
                    excluded.append(bits)
                    continue
                state = SAT.packed(sat,width)
                assert all(SAT.allows(state,k) for k in stage)
                assert w is None or state & source.ORIGINAL_MASK == w
                assert all(state >> v & 1 == int(b) for v,b in zip(axes,bits))
                models[bits] = hex(state)
            assert sat.solve(assumptions=fixed) == bool(models)
            panels[w] = {"full_state_hex_by_word":models,"unsatisfiable_words":excluded}
    for w in words:
        opposite = w ^ source.ORIGINAL_MASK
        models = panels[w]["full_state_hex_by_word"]
        complementary_models = panels[opposite]["full_state_hex_by_word"]
        assert {b.translate(COMPLEMENT) for b in models} == set(complementary_models)
        for b,m in models.items():
            v = (1<<width)-1 ^ int(m,16)
            assert v & source.ORIGINAL_MASK == opposite and all(SAT.allows(v,k) for k in stage)
            assert all(v >> x & 1 == int(s) for x,s in zip(axes,b.translate(COMPLEMENT)))
    return panels, {"ordered_stage_sha256":source.digest(stage),"cnf_sha256":source.digest(cnf),
                    "held_names":held_width,"comparison_width":width,
                    "queries_per_backend":8*(len(words)+1),
                    "models":"Hexadecimal assignments with name 0 least significant; before a fresh use the next bit would be a free extension.",
                    "negatives":"Pin all 27 original bits, when supplied, plus all three axis bits. Both CaDiCaL 1.9.5 and MiniSat 2.2 rejected every listed word."}


def marginals(codes):
    return [sorted({int(s[i]) for s in codes}) for i in range(3)]


def compare(z,clock,source_rows):
    stage = z["base"] + z["births"]
    ports = sorted(set(z["raw"][-1][4])-{source.HOLDER})
    axes = (source.HOLDER,*ports)
    words = [r["original"] for r in source_rows]
    before, pre_meta = exact_panel(stage[:-1],axes,words)
    after, post_meta = exact_panel(stage,axes,words)
    unconditioned_before = list(before[None]["full_state_hex_by_word"])
    unconditioned_after = list(after[None]["full_state_hex_by_word"])
    assert unconditioned_before == list(WORDS) and unconditioned_after == list(WORDS[1:-1])
    overlap = {}
    rows = []
    totals = Counter()
    for source_row in source_rows:
        w, t = source_row["original"], source_row["sign_157"]
        pre = list(before[w]["full_state_hex_by_word"])
        post = list(after[w]["full_state_hex_by_word"])
        assert set(post) == set(pre)-{"000","111"}
        assert all(bits[0]==str(t) for bits in pre+post)
        lost = sorted(set(pre)-set(post))
        exposed = any(bits[1:]==str(t)*2 for bits in pre)
        assert exposed == bool(lost)
        if lost:
            assert lost == [str(t)*3]
            overlap[w] = t
        prior_marginals, later_marginals = marginals(pre), marginals(post)
        totals["absent_before"] += not pre
        totals["survived"] += bool(post)
        totals["erased_at_use"] += bool(pre and not post)
        totals["survived_with_loss"] += bool(lost and post)
        totals["survived_unchanged"] += bool(post and not lost)
        totals["signed_joint_words_before"] += len(pre)
        totals["signed_joint_words_after"] += len(post)
        totals["signed_joint_words_lost"] += len(lost)
        totals["whole_inputs_with_equal_word_exposed"] += exposed
        for j,port in enumerate(ports,1):
            olds, news = prior_marginals[j], later_marginals[j]
            totals[f"partner_{port}_already_fixed"] += len(olds)==1
            totals[f"partner_{port}_still_open"] += len(olds)==len(news)==2
            totals[f"partner_{port}_newly_fixed_existing"] += port not in clock["fresh_at_use"] and len(olds)==2 and len(news)==1
            totals[f"partner_{port}_fresh_born_fixed"] += port in clock["fresh_at_use"] and len(news)==1
        rows.append({"original":w,"hex":source_row["hex"],"complement":f"0x{w^source.ORIGINAL_MASK:07x}",
                     "original_named_before_198":w in (0x003a53f,0x7fc5ac0),
                     "licensed_157":t,"before":pre,"after":post,"lost":lost,
                     "before_marginals":prior_marginals,"after_marginals":later_marginals,
                     "both_partners_could_jointly_equal_licensed_157":exposed})
    state_rows = [{"original":w,"before":before[w],"after":after[w]} for w in words]
    details = source.store(source.OUT/"states.json.gz",{
        "triple_order":axes, "before_stage":pre_meta, "after_stage":post_meta,
        "unconditioned_before":before[None], "unconditioned_after":after[None],
        "complement_check":"Each opposite input was tested literally; every stored full-state complement was also checked against its whole stage.",
        "physical_tuples_by_original":state_rows})
    result = {"triple_order":axes,"fresh_at_use":clock["fresh_at_use"],"unrestricted_before":unconditioned_before,
              "unrestricted_after":unconditioned_after,"source_originals":len(words),
              "status_counts":dict(totals),"originals_and_marginals":rows,"complete_states_and_negatives":source.ref(details)}
    return result, overlap


def run():
    z = prefix.pick(FROZEN)
    clock = chronology(z)
    receipt = source.store(source.OUT/"chronology.json",clock)
    rows = source.read(source.RECORD)["selected"]
    source_check = source_recovery(rows,z["base"],z["births"])
    result = {"design":z["design"],"source":source.ref(source.RECORD),"source_replay":source_check,
              "chronology":source.ref(receipt),"selected_birth":z["target"]}
    if z["target"] is None:
        result["stop"] = "No accepted later incidence through the registered cap."
    else:
        panel, overlap = compare(z,clock,rows)
        result.update(panel)
        if overlap:
            import omit_397
            stage = z["base"] + z["births"]
            source_end = len(z["base"]) + source.START
            changed = stage[:source_end-1] + stage[source_end:]
            args = (stage[:source_end],stage[:-1],stage,changed)
            ports = panel["triple_order"][1:]
            omitted = omit_397.analyze(*args,overlap,ports)
            omitted["negative_queries_rechecked"] = omit_397.replay_unsat(*args,omitted,ports)
            intervention = source.store(source.OUT/"omitted_397.json",omitted)
            result["omission_397"] = {"status":"tested","receipts":source.ref(intervention)}
        else:
            result["omission_397"] = {"status":"inapplicable","source_originals_with_a_lost_signed_word":0,
                                      "one_bit_restoration_tested":False}
    result["producer_files"] = [source.ref(p) for p in
                                (Path(__file__),Path(prefix.__file__),Path(source.__file__))]
    return source.store(source.OUT/"primary.json",result)


if __name__ == "__main__":
    started = perf_counter()
    output = run()
    print(json.dumps({"output":source.ref(output),"seconds":round(perf_counter()-started,6)}),flush=True)
