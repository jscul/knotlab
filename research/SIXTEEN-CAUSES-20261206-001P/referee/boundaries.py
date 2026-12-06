"""Direct quantified proper projections, standalone source cofactors, and the unpayable removal."""

from hashlib import sha256
from itertools import combinations
from time import process_time
import gzip
import json

from pysat.solvers import Cadical195
from replay import (HERE, PACK, FORMATION, admitted, cnf, endpoint_products, face_clauses, older,
                    on_complete_original, physical_prefixes, pins, table, word_states, words)


def certify_past(intact, stages):
    """A complete terminal triple table, plus equal-sign witnesses before later existing-name births."""
    active = sorted({x for k in intact for x in k})
    written = set(intact)
    queries = 0
    triples = 0
    with Cadical195(bootstrap_with=cnf(intact)) as board:
        for k in combinations(active, 3):
            a, b, c = [v+1 for v in k]
            tests = [[-a, -b, c], [-a, b, -c], [-a, b, c]]
            if k not in written:
                tests.append([-a, -b, -c])
            triples += 1
            for q in tests:
                assert board.solve(assumptions=q)
            queries += len(tests)
    bridges = []
    for before, after in zip(stages[:-1], stages[1:], strict=True):
        k = after[-1]
        if set(k) <= {v for r in before for v in r}:
            witness = word_states(before, pins(k, "000"))
            assert witness is not None and admitted(witness, before)
            bridges.append({"triple": k, "all_zero_support_before_its_own_birth": hex(witness)})
    return {"number_of_terminal_triples": triples, "terminal_sign_queries":queries,
            "all_zero_before_later_existing_name_writes":bridges,"prefixes":len(stages)}


def main():
    started = process_time()
    signed = json.loads(gzip.decompress(PACK.read_bytes()))
    growth = json.loads(FORMATION.read_bytes())
    snap, = [v for v in growth["snapshots"] if "thinned" in v["target_sizes"]]
    base = tuple(map(tuple, snap["roster"]))
    w = signed["results"][0]["top"]["winner"]
    p = w["proposal"]
    q = tuple(p["axes"])
    tape = tuple(map(older.canonical, p["tape"]))
    stages, donors = physical_prefixes(base, tape)
    proper = {}
    for age in (23, 24):
        proper[age] = {v: (1 << (len(q)-1))-len(table(stages[age], tuple(x for x in q if x != v))) for v in q}
        assert all(c == 1024 for c in proper[age].values())
    certified = {"full_top": certify_past(stages[-1], stages)}
    for idx, level in enumerate(w["both_paid_parents"]):
        past, _ = physical_prefixes(base, tuple(map(older.canonical, level["physical_parent"]["moves"])))
        certified[f"standalone_parent_{idx+1}"] = certify_past(past[-1], past)
    old, after = table(stages[23],q), table(stages[24],q)
    new = sorted(set(after) - set(old))
    assert len(new) == 2 and len(old) == 2
    indices = [[i for i in range(len(q)) if (old[0][i] == new[0][i]) == same] for same in (False,True)]
    groups = [[q[i] for i in group] for group in indices]
    assert groups[0] == p["parents"][1]["axes"][:-1]
    for word in words(len(q)):
        signed_values = [int(a != b) for a,b in zip(word,old[0],strict=True)]
        both_groups_constant = all(len({signed_values[i] for i in group}) == 1 for group in indices)
        assert (word in after) == both_groups_constant
    right = base + stages[22][len(base)+11:]
    bare = stages[22] + (stages[24][-1],)
    actual_payer = set(tape[23][0])
    pre_bare_payers = [row for row in stages[22] if actual_payer <= set(row)]
    assert not pre_bare_payers and donors[23]["rows"] == [stages[23][-1]]
    sources = {}
    standalone_left_then_prep = stages[11] + (stages[23][-1],)
    assert any(set(tape[22][0]) <= set(row) for row in stages[11])
    for target in (*old,*new):
        fixed = pins(q[:-1], target[:-1])
        source_values = {"original_9": endpoint_products(base, fixed, (9,)),
                         "L_alone_9_87": endpoint_products(stages[11], fixed, (9,87)),
                         "R_alone_9_94": endpoint_products(right, fixed, (9,94)),
                         "LR_both_9_87_94": endpoint_products(stages[22], fixed, (9,87,94)),
                         "bare_final_after_removing_preparation_returns": word_states(bare,pins(q,target)) is not None}
        if target in old:
            source_values["left_and_preparation_without_right_semantic_return"] = word_states(standalone_left_then_prep,pins(q,target)) is not None
            source_values["that_return_and_intact_prefix22_on_same_full_original"] = on_complete_original(
                signed["n"], [(stages[22], fixed), (standalone_left_then_prep, pins(q,target))])
        sources[target] = source_values
    parent = p["parents"]
    old_as_a_reading = {"axes":q,"losses":old}
    reinstated = {}
    for label, (dd, bb) in w["raw"]["interventions"].items():
        erased = base[dd] if dd is not None else stages[bb][-1]
        stage = tuple(k for k in stages[24] if k != erased)
        for new_target in new:
            r = word_states(stage,pins(q,new_target))
            with_old = word_states(stage,pins(q,new_target),face_clauses(old_as_a_reading))
            assert r is not None and with_old is not None
            reinstated[f"{label}/{new_target}"] = hex(with_old)
    both_parents_reinstalled = {}
    for label, (dd, bb) in w["raw"]["interventions"].items():
        erased = base[dd] if dd is not None else stages[bb][-1]
        for age in (23,24):
            cut = tuple(k for k in stages[age] if k != erased)
            intact_readings = face_clauses(parent[0])+face_clauses(parent[1])
            for word in old:
                bare_restore = word_states(cut,pins(q,word))
                restored = word_states(cut,pins(q,word),intact_readings)
                assert (bare_restore is None) == (restored is None)
                both_parents_reinstalled[f"{age}/{label}/{word}"] = hex(restored) if restored is not None else None
    return {"direct_proper_count_by_forgotten_name":proper,"native_gate":certified,"two_independent_inputs":sources,
            "normalized_constant_groups_checked_on_all_words":groups,
            "inherited_measured_pair_reimposed_on_new_word":reinstated,
            "old_word_after_reinstalling_both_projected_parent_readings":both_parents_reinstalled,
            "uncosted_final_after_prep_erasure":{"actual_payer": sorted(actual_payer), "eligible_donors":pre_bare_payers,
                "only_donor_in_intact":donors[23]["rows"],"eleven_name_missing_if_kept_illegally":table(bare,q)},
            "receipt_sha256":sha256(PACK.read_bytes()).hexdigest(),"cpu_s":round(process_time()-started,3)}


if __name__ == "__main__":
    result = main()
    (HERE / "boundaries.json").write_text(json.dumps(result,indent=2)+"\n")
    print(result["cpu_s"],"CPU s")
