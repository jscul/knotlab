"""Identify the exact original inputs on which birth 348 removed an allowed state."""

from itertools import product
import json

from pysat.solvers import Glucose4

from all_bindings import HISTORY
from all_supports import ANCHORS, OUT, FULL, origins, save


def stages(data, age, omitted=()):
    return data["base"] + [law for i, law in enumerate(data["births"][:age], 1) if i not in omitted]


def formula(laws):
    for law in laws:
        pos = [i + 1 for i in law]
        yield pos
        yield [-i for i in pos]


def pins(word):
    return [i + 1 if word & (1 << i) else -i - 1 for i in range(27)]


def port_word(bits):
    h, a, b = bits
    return 4*h + 2*a + b


def sign_mask(solver, w):
    return sum(1 << s for s in (0,1) if solver.solve(assumptions=pins(w) + [31 if s else -31]))


def read_ports(stage, word, source_sign):
    raw, read = [], set()
    with Glucose4(bootstrap_with=formula(stage)) as sat:
        for bits in product((0, 1), repeat=3):
            extra = [v + 1 if b else -v - 1 for v, b in zip((30,44,74), bits)]
            if sat.solve(assumptions=pins(word) + extra):
                raw.append(port_word(bits))
                read.add(port_word((source_sign, bits[1], bits[2])))
    return {"physical_triples": raw, "intact_reading_triples": sorted(read)}


def main():
    h = json.loads(HISTORY.read_bytes())
    tables = json.loads((OUT / "all_bindings.json").read_bytes())
    selected = tables["supports"][tables["rank_one_based_selected"] - 1]
    support = selected["pin_mask"]
    changed = {w for w, _, _, _ in tables["selected_original_words_losing_a_triple"]}
    first_stage = next(i for i, k in enumerate(h["births"], 1) if 30 in k)
    assert first_stage <= 197 and len(changed) == 2
    origin_before, origin_after, later = (origins(stages(h,a)) for a in (197,198,347))
    newly_fixed = {w for w in origin_before if origin_before[w] == 3 and origin_after.get(w) in (1,2)}
    bins = []
    for sign, a in enumerate(ANCHORS):
        inside = lambda w: not (w ^ a) & support
        fixed_here = sorted(filter(inside,newly_fixed))
        bins.append({"sign": sign, "originals_in_bin_198": sum(map(inside,origin_after)),
                     "originals_in_bin_347": sum(map(inside,later)), "newly_fixed_at_198":fixed_here,
                     "of_these_still_feasible_at_347": [w for w in fixed_here if w in later],
                     "lost_a_triple_at_348": sorted(filter(inside, changed))})
    assert len(newly_fixed) == 54
    tracked = sorted(set(ANCHORS) | changed)
    signs_by_age = {w: [] for w in tracked}
    for age in range(first_stage, 199):
        with Glucose4(bootstrap_with=formula(stages(h,age))) as sat:
            for w in tracked:
                signs_by_age[w].append(sign_mask(sat,w))
    evidence = []
    for w in tracked:
        history = signs_by_age[w]
        assert all(m in (1, 2, 3) for m in history)
        assert all(not b & ~a for a, b in zip(history,history[1:]))
        first_fixed = next(first_stage + i for i, m in enumerate(history) if m in (1,2))
        source_sign = next(i for i,a in enumerate(ANCHORS) if not (w ^ a) & support)
        k = h["births"][first_fixed-1]
        direct = [i for i, law in enumerate(h["births"][:198], 1) if 30 in law and
                  all(v < 27 and (w >> v) & 1 == 1 - source_sign for v in law if v != 30)]
        omit = list(dict.fromkeys((198,first_fixed)))
        outcomes = []
        for removed in [None, *omit]:
            read = [read_ports(stages(h,a,() if removed is None else (removed,)),w,source_sign)
                    for a in (347,348)]
            outcomes.append({"omitted_single_grown_birth":removed,"before_348":read[0],"after_348":read[1]})
        evidence.append({"original_word":w,"hex":f"0x{w:07x}","belongs_to_original_anchor_pair":w in ANCHORS,
                         "holder_sign_at_198":source_sign,"first_determined_age":first_fixed,
                         "first_determining_law":k,"direct_three_name_laws_by_198_forcing_this_value":direct,
                         "holder_masks_at_197_198":[origin_before[w],origin_after[w]],"uses":outcomes})
    r={"post_selection_diagnostic":"Identify original inputs actually changed at the registered use and compare them with the newly determined inputs at 198. The earliest value on an affected input and omission of that earlier law were examined after identifying it.",
       "upper_record_sha256":tables["terminal_sha256"],"source_valid_retained_names":selected["pins"],
       "fixed_at_198_on_all_original_inputs":len(newly_fixed),"fixed_at_198_and_lost_triple_at_348_in_selected_bins":sorted(newly_fixed & changed),
       "bin_census":bins,"signed_originals":evidence,
       "first_age_test":"Checked both holder signs on each fixed full input at every age from the introduction of 30 through 198. Each leave-one-law counterfactual retains all later actual laws. The reference sign is supplied by the fixed intact 198 reading on that bin; the physical holder in the ablated stage is free."}
    save(OUT / "origin_overlap.json",r)
    print(json.dumps(bins))
    for e in evidence:
        print(e["hex"],e["first_determined_age"],e["direct_three_name_laws_by_198_forcing_this_value"],e["uses"])


if __name__ == "__main__":
    main()
