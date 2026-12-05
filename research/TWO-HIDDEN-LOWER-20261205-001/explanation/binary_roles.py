"""All abstract background pair masks. No physical offer, candidate or gate input."""
from collections import Counter
from itertools import combinations, product
import json
from hashlib import sha256
from pathlib import Path


HERE = Path(__file__).resolve().parent
OUTER = tuple("".join(row) for row in product("01", repeat=5))
PAIRS = tuple("".join(row) for row in product("01", repeat=2))
MASKS = [frozenset(p for i,p in enumerate(PAIRS) if bits & (1 << i)) for bits in range(16)]


def upper(word):
    v0,v10,x,a,b = word
    j = {p for p in PAIRS if len({p[0],p[1],x}) == 2}
    l = {p for p in PAIRS if len({v0,v10,p[1]}) == 2}
    m = {p for p in PAIRS if len({a,b,p[0]}) == 2}
    return j,l,m


def rectangle(pairs):
    return {p[0] + q[1] for p in pairs for q in pairs}


def classify():
    bare_forbidden = {w for w in OUTER if not frozenset.intersection(*(frozenset(v) for v in upper(w)))}
    assert bare_forbidden == {"00100", "11011"}
    kinds = {}
    totals = Counter()
    for w in OUTER:
        v0,v10,x,a,b = w
        y = str(1 - int(x))
        j,l,m = upper(w)
        for bg in MASKS:
            no_m = bg & j & l
            if not no_m or bg & j & l & m:
                continue
            no_j, no_l = bg & l & m, bg & j & m
            for widened in MASKS:
                if not bg < widened or not widened & j & l & m or not (no_j or no_l):
                    continue
                assert bool(no_j) != bool(no_l)
                assert len(widened & j & l & m) == 1
                if no_j:
                    name = "J"
                    assert a == b == y and v0 != v10 and len(l) == 4
                    assert x+x in bg and x+y not in bg and x+y in widened
                    assert any(p.startswith(y) for p in no_m)
                    correlated = bool(rectangle(bg) & j & l & m)
                    assert correlated == ({p[1] for p in bg} == {"0","1"})
                    forgotten = 0 if v0 == x else 1
                else:
                    name = "L"
                    assert set(w) == {x} and m <= j and l <= j
                    assert {x+y,y+x} <= bg and y+y not in bg and y+y in widened
                    correlated = bool(rectangle(bg) & j & l & m)
                    assert correlated
                    forgotten = 2
                sibling = w[:forgotten] + str(1 - int(w[forgotten])) + w[forgotten + 1:]
                assert w not in bare_forbidden and sibling in bare_forbidden
                assert no_m and widened & j & l & m
                kind = kinds.setdefault(w, {"necessary_earlier": name, "outer_position_to_forget": forgotten,
                                            "still_forbidden_sibling_under_bare_upper_laws": sibling,
                                            "example_per_background_class": {}})
                label = "product_of_background_marginals_restores" if correlated else "one_background_marginal_already_excludes"
                totals[(name,label)] += 1
                example = {"background_pairs": sorted(bg), "after_removing_lower": sorted(widened),
                           "without_M": sorted(no_m), "without_earlier": sorted(no_j or no_l),
                           "without_lower": sorted(widened & j & l & m)}
                kind["example_per_background_class"].setdefault(label, example)
    assert len(kinds) == 6
    return {"outer_order": ["0","10","5","a","b"], "hidden_pair_order": [27,30],
            "outer_assignments": 32, "background_subset_and_widening_pairs_per_outer_word": 81,
            "bare_upper_forbidden": sorted(bare_forbidden),
            "all_permitting_outer_words": kinds,
            "abstract_mask_counts_with_no_sampling_interpretation": {
                f"{k[0]}: {k[1]}": v for k,v in sorted(totals.items())}}


def repeated_roles(kinds):
    # 1 and 2 stand only for distinct original names outside {0,10,5}.
    report = []
    for a,b in combinations((0,10,5,1,2), 2):
        roles = (0,10,5,a,b)
        visible = tuple(dict.fromkeys(roles))
        compatible = {}
        for vals in product("01", repeat=len(visible)):
            at = dict(zip(visible, vals))
            w = "".join(at[i] for i in roles)
            compatible["".join(vals)] = w
        impossible_without_background = {k for k,w in compatible.items() if not set.intersection(*upper(w))}
        analyses = []
        for physical, w in compatible.items():
            if w not in kinds:
                continue
            sibling = kinds[w]["still_forbidden_sibling_under_bare_upper_laws"]
            physical_siblings = [k for k in impossible_without_background
                                 if sum(v != t for v,t in zip(k,physical)) == 1]
            if 5 in (a,b):
                assert kinds[w]["necessary_earlier"] == "L" and not impossible_without_background
            else:
                assert len(physical_siblings) == 1 and compatible[physical_siblings[0]] == sibling
            newly_missing_size = len(visible) - int(bool(physical_siblings))
            eligible = newly_missing_size >= 4
            if eligible:
                assert set((a,b)).isdisjoint((0,10))
                assert len(visible) == (4 if 5 in (a,b) else 5)
            analyses.append({"physical_word": physical,"logical_role_word":w,
                             "earlier_needed": kinds[w]["necessary_earlier"],
                             "forced_sibling_with_one_visible_bit_changed": physical_siblings,
                             "faithful_triple_gate_can_allow_this_new_exclusion": eligible})
        report.append({"roles_0_10_5_a_b":roles,"distinct_visible":visible,"cases":analyses})
    return report


if __name__ == "__main__":
    result = classify()
    data = json.dumps(result, indent=2) + "\n"
    p = HERE / "binary_roles.json"
    if p.exists():
        assert p.read_text() == data
    else:
        p.write_text(data)
    print(sha256(data.encode()).hexdigest())
    repeated = json.dumps(repeated_roles(result["all_permitting_outer_words"]), indent=2) + "\n"
    p = HERE / "repeated_names.json"
    if p.exists():
        assert p.read_text() == repeated
    else:
        p.write_text(repeated)
    print(sha256(repeated.encode()).hexdigest())
