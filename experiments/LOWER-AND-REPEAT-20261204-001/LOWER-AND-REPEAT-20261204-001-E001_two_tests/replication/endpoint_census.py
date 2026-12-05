"""Post-selection count of signed full original inputs at the sealed births 197 and 198."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Cadical195, Glucose3, Glucose4

import prospective as reads


HERE = Path(__file__).resolve().parent
FAMILY = HERE.parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name / "replication"
HISTORY = OUT / "followup.json"
OUTPUT = OUT / "endpoint_census.json"
SOURCE_SHA = "ab256c6415f8364be2fba11608ec1a1f4cc4f60756ac1da01f58c4f901c61511"
LABELS = ("absent", "fixed_0", "fixed_1", "open")


def compact(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def words_with_blocking(stage, holder, limit=None):
    """Block only the 27 original bits and the holder. A final UNSAT establishes coverage."""
    result = {}
    projected = [*range(reads.N_ORIGINAL), holder]
    signed = 0
    with Glucose3(bootstrap_with=reads.clauses(stage)) as sat:
        while sat.solve():
            model = set(sat.get_model())
            w = sum(1 << v for v in range(reads.N_ORIGINAL) if v+1 in model)
            sign = int(holder+1 in model)
            existing = result.get(w, 0)
            assert not existing & (1 << sign)
            result[w] = existing | (1 << sign)
            signed += 1
            if signed == limit:
                return result, signed, False
            sat.add_clause([-v-1 if v+1 in model else v+1 for v in projected])
    return result, signed, True


def verify_pins(stage, holder, pre_words, expected):
    """Re-solve each full original with each sign. Post-infeasible words are included."""
    with Cadical195(bootstrap_with=reads.clauses(stage)) as sat:
        for w in pre_words:
            fixed = reads.pins(w)
            mask = sum(1 << s for s in (0,1) if sat.solve(assumptions=[*fixed, reads.literal(holder,s)]))
            assert mask == expected.get(w,0)
            assert expected.get(reads.ORIGINAL_MASK ^ w,0) == ((mask & 1) << 1 | (mask & 2) >> 1)
    return 2*len(pre_words)


def opposite_twin(stage, holder):
    """Rename every grown distinction of one copy, sharing only the original 27."""
    width = 1 + max(map(max,stage))

    def rename(name):
        return name if name < reads.N_ORIGINAL else name + width - reads.N_ORIGINAL

    right_stage = [tuple(map(rename,k)) for k in stage]
    formula = list(reads.clauses(stage)) + list(reads.clauses(right_stage))
    formula += [[reads.literal(holder,0)], [reads.literal(rename(holder),1)]]
    with Glucose4(bootstrap_with=formula) as sat:
        if not sat.solve():
            return {"globally_determined":True, "verified_unsat_drup":reads.checked_unsat(formula)}
        model = set(sat.get_model())
    left = sum(1 << i for i in range(width) if i+1 in model)
    right = sum(1 << i for i in range(width) if rename(i)+1 in model)
    common = left & reads.ORIGINAL_MASK
    assert common == right & reads.ORIGINAL_MASK
    assert not (left >> holder) & 1 and (right >> holder) & 1
    assert all(reads.allows(state,knot) for state in (left,right) for knot in stage)
    return {"globally_determined":False, "sat":True, "width":width, "common_original_input":f"0x{common:07x}",
            "holder_zero_state":hex(left), "holder_one_state":hex(right),
            "differing_names":[n for n in range(width) if (left^right) & (1 << n)]}


def totals(mapping):
    by_mask = Counter(mapping.values())
    return {"feasible_full_originals":len(mapping), "signed_original_outputs":sum(m.bit_count() for m in mapping.values()),
            "fixed_0":by_mask[1], "fixed_1":by_mask[2], "fixed_total":by_mask[1]+by_mask[2], "open":by_mask[3]}


def census():
    source = HISTORY.read_bytes()
    assert sha256(source).hexdigest() == SOURCE_SHA
    h = json.loads(source)
    assert h["terminal_birth"] == h["first_resolution"] == 198 and h["holder"] == 30
    assert h["trigger_knot"] == h["births"][-1] == [11,55,58]
    base = tuple(map(tuple,h["base"]))
    final = base + tuple(map(tuple,h["births"]))
    assert sha256(compact(final)).hexdigest() == h["stage_sha256"]
    stages = {"197":final[:-1], "198":final}
    timings = {"pilot_first_256_signed_projections_s":{}, "exhaustive_projection_s":{}, "literal_pins_s":{}}
    for birth,stage in stages.items():
        clock = perf_counter()
        _, n, complete = words_with_blocking(stage,h["holder"],256)
        assert n == 256 and not complete
        timings["pilot_first_256_signed_projections_s"][birth] = round(perf_counter()-clock,6)
    masks, global_checks = {}, {}
    for birth,stage in stages.items():
        global_checks[birth] = opposite_twin(stage,h["holder"])
        clock = perf_counter()
        mapping, n, exhausted = words_with_blocking(stage,h["holder"])
        assert exhausted and n == sum(m.bit_count() for m in mapping.values())
        timings["exhaustive_projection_s"][birth] = round(perf_counter()-clock,6)
        masks[birth] = mapping
    before, after = masks["197"], masks["198"]
    assert after.keys() <= before.keys()
    words = sorted(before)
    pin_checks = {}
    for birth,stage in stages.items():
        clock = perf_counter()
        pin_checks[birth] = verify_pins(stage,h["holder"],words,masks[birth])
        timings["literal_pins_s"][birth] = round(perf_counter()-clock,6)
        twin = global_checks[birth]
        assert twin["globally_determined"] == (3 not in masks[birth].values())
        if not twin["globally_determined"]:
            assert masks[birth][int(twin["common_original_input"],16)] == 3
    rows = [[w,before[w],after.get(w,0)] for w in words]
    assert all(post & ~pre == 0 for _,pre,post in rows)
    transitions = Counter((pre,post) for _,pre,post in rows)
    changed = [[f"0x{w:07x}",LABELS[pre],LABELS[post]] for w,pre,post in rows if pre != post]
    matrix = {LABELS[pre]:{LABELS[post]:transitions[pre,post] for post in range(4)} for pre in (1,2,3)}
    selected = [[f"0x{w:07x}",before[w],after.get(w,0)] for w in h["targets"]]
    assert [r[1:] for r in selected] == [[3,1],[3,2]]
    return {
        "evidence_role":"Post-selection endpoint census on the immutable free history",
        "source_history":str(HISTORY.relative_to(ROOT)), "source_sha256":SOURCE_SHA,
        "terminal_stage_sha256":h["stage_sha256"], "source_seal":"0880501f5ab72b1f157b62edba58d87a89214f80",
        "holder":h["holder"], "trigger":h["trigger_knot"], "selected_targets_before_after":selected,
        "originals":list(range(reads.N_ORIGINAL)), "all_input_space":1 << reads.N_ORIGINAL,
        "mask_rule":dict(enumerate(LABELS)), "baseline_for_transitions":"Every complete original input feasible at 197",
        "methods":{"projection":"Glucose3 blocks only the original input and holder, through UNSAT, independently for each roster.",
                   "secondary_check":"CaDiCaL checks both signs on every pre-feasible original input at both stages. Every mask is checked against its literal complement.",
                   "global_check":"Two independent completions share only the 27 original distinctions. Opposite signs are fixed on the two copies and each returned assignment is checked on all original laws."},
        "by_birth":{k:totals(v) for k,v in masks.items()}, "pre_to_post_counts":matrix,
        "formerly_open_newly_fixed":transitions[3,1]+transitions[3,2],
        "disappeared_original_inputs":len(before)-len(after),
        "disappeared_by_prior_mask":{LABELS[pre]:transitions[pre,0] for pre in (1,2,3)},
        "signed_cases_lost":sum(m.bit_count() for m in before.values())-sum(m.bit_count() for m in after.values()),
        "original_words_changed":len(changed), "changed_words":[["original_hex","before","after"],*changed],
        "ordered_projection_sha256":sha256(compact(rows)).hexdigest(),
        "ordered_projection_encoding":"Compact ASCII JSON array of [original integer, before mask, after mask], all feasible birth-197 originals in ascending numerical order.",
        "global_twin":global_checks, "literal_signed_checks_by_birth":pin_checks,
        "producer_sha256":sha256(Path(__file__).read_bytes()).hexdigest()
    }, timings


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("run","verify"))
    mode = parser.parse_args().mode
    data, timings = census()
    data = json.loads(compact(data))
    if mode == "run" and not OUTPUT.exists():
        with OUTPUT.open("xb") as out:
            out.write(compact({"observations":data,"resource_seconds":timings})+b"\n")
    assert json.loads(OUTPUT.read_bytes())["observations"] == data
    print(json.dumps({k:data[k] for k in ("by_birth","formerly_open_newly_fixed","disappeared_original_inputs",
                                           "pre_to_post_counts","ordered_projection_sha256","global_twin")}),flush=True)
    print(json.dumps(timings),flush=True)
