"""Independent pre-continuation calibration on physical birth 51 and finite synthetic controls."""

import argparse
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import subprocess

from pysat.solvers import Glucose4


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = "PAIRED-SOURCE-GROWTH-20261205-001"
BUNDLE = Path("artifacts") / OLD / (OLD + "-E001_free")
SEAL = "55734fa180593362cf7ee8ef0c31ce4f3a72f5ad"
POSITIONS = tuple(range(27))
FULL = (1 << 27) - 1
Q = (0, 3, 8, 15)
R = (0, 3, 32, 15)
Q_EXCLUDED = ("0000", "1111")
R_EXCLUDED = ("0010", "1101")
ALL_WORDS = tuple("".join(row) for row in product("01", repeat=4))


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def read_blob(category):
    p = BUNDLE / category / "group-1.json"
    data = subprocess.check_output(["git", "show", f"{SEAL}:{p}"], cwd=ROOT)
    return json.loads(data), {"revision": SEAL, "path": str(p), "sha256": sha256(data).hexdigest()}


def compact_hash(o):
    return sha256(json.dumps(o, separators=(",", ":")).encode()).hexdigest()


def pins(axes, w):
    return [v + 1 if b == "1" else -v - 1 for v, b in zip(axes, w, strict=True)]


def bits(mask, axes):
    return "".join(str(mask >> i & 1) for i in axes)


def mirror(w):
    return "".join(str(1 - int(v)) for v in w)


def forbids(axes, words):
    return [tuple(-lit for lit in pins(axes, word)) for word in words]


def cnf(laws):
    return [tuple(d * (v + 1) for v in k) for k in laws for d in (-1, 1)]


def checked_model(oracle, given, laws, extra=()):
    if not oracle.solve(assumptions=given):
        return None
    s = sum(1 << (n - 1) for n in oracle.get_model() if n > 0)
    check(all(0 < sum(s >> a & 1 for a in k) < 3 for k in laws), "state violates a physical knot")
    true_lit = lambda lit: (s >> (abs(lit) - 1) & 1) == (lit > 0)
    check(all(true_lit(i) for i in given) and all(any(map(true_lit, cl)) for cl in extra), "wrong pins or signed filter")
    return s


def table(laws, axes, words, extra=()):
    with Glucose4(bootstrap_with=cnf(laws) + list(extra)) as oracle:
        return {w: hex(s) for w in words if (s := checked_model(oracle, pins(axes, w), laws, extra)) is not None}


def originals(laws, axes, w):
    states = {}
    given = pins(axes, w)
    with Glucose4(bootstrap_with=cnf(laws)) as oracle:
        while (s := checked_model(oracle, given, laws)) is not None:
            u = s & FULL
            check(u not in states, "the original projection was counted twice")
            states[u] = s
            oracle.add_clause([-lit for lit in pins(POSITIONS, bits(u, POSITIONS))])
    return states


def origin():
    donor, donor_ref = read_blob("donors")
    stored, history_ref = read_blob("later")
    base = tuple(map(tuple, donor["base"]))
    # No previously observed post-origin suffix is used to choose a reading or a control.
    births = tuple(map(tuple, stored["births"][:51]))
    offers = stored["accepted_events"][:51]
    del stored
    prefix = base + births
    check(all(o["stage_sha256"] == compact_hash(base + births[:n]) for n, o in enumerate(offers, 1)), "physical prefix hash differs")
    check(offers[-1]["stage_sha256"] == "e56856a375d7d8fa5fbc4ff708de8021e73bcc1fd040cd4cdf57670ebdb6374a", "origin at 51")
    check(base[5] == (2, 9, 22) and [births[i-1] for i in (16, 22, 30, 51)] ==
          [(7, 15, 30), (13, 23, 30), (12, 23, 30), (7, 19, 32)], "physical source identities")
    check(offers[-1]["held_pair"] == [7, 19] and offers[-1]["third"] == 32, "the settling holder is the separately offered third")
    check(max(map(max, prefix)) + 1 == max(map(max, prefix[:-1])) + 1 == 40, "wrong physical fresh clock")
    incidence = [i for i, law in enumerate(births, 1) if 32 in law]
    check(incidence == [24, 25, 51], "holder origin and previous uses")
    sources = {str(pair): [i for i, k in enumerate(prefix[:-1]) if set(pair) <= set(k)] for pair in combinations(births[-1], 2)}
    check(sources["(7, 19)"] and not sources["(7, 32)"] and not sources["(19, 32)"], "which real pairs birth 51 introduced")
    offsets = {"intact50": {len(prefix) - 1}, "intact51": set(), "omit_M": {len(base) + 21}, "omit_K": {len(base) + 29},
               "omit_M_K": {len(base) + 21, len(base) + 29}, "omit_D": {5}, "omit_J": {len(base) + 15}}
    stages = {name: tuple(k for i, k in enumerate(prefix) if i not in omit) for name, omit in offsets.items()}
    source_masks = {}
    old_filter = forbids(Q, Q_EXCLUDED)
    new_filter = forbids(R, R_EXCLUDED)
    for name, laws in stages.items():
        signs = table(laws, R, R_EXCLUDED)
        reimposed_old = table(laws, R, R_EXCLUDED, old_filter)
        source_masks[name] = {"stage_sha256": compact_hash(laws), "R_signed_models": signs,
                              "R_signed_models_after_reimposing_old_Q": reimposed_old,
                              "Q_signed_models": table(laws, Q, Q_EXCLUDED)}
        expected = name in ("intact50", "omit_M_K", "omit_D", "omit_J")
        check(len(signs) == 2 * expected, "R losses in source logic")
        check(set(reimposed_old) == (set(R_EXCLUDED) if name == "intact50" else set()), "old-Q ancestry at 51")
        check(not table(laws, R, R_EXCLUDED, new_filter), "incorrect signed R filter")
    post = table(prefix, R, ALL_WORDS)
    check(len(table(stages["intact50"], R, ALL_WORDS)) == 16 and set(ALL_WORDS) - set(post) == set(R_EXCLUDED), "R format")
    check(all(len({w[:i]+w[i+1:] for w in post}) == 8 for i in range(4)), "proper quartet projection")
    sorted_forbidden = sorted(set(ALL_WORDS) - set(table(prefix, sorted(R), ALL_WORDS)))
    check(sorted_forbidden == ["0001", "1110"], "sorting axes must permute both words")
    signatures = {}
    by_word = {}
    for word in R_EXCLUDED:
        sibling = word[:2] + mirror(word[2]) + word[3:]
        before = originals(stages["intact50"], R, word)
        after = set(originals(stages["intact51"], R, sibling))
        cut_words = {}
        for arm in ("omit_M_K", "omit_D", "omit_J"):
            states = originals(stages[arm], R, word)
            qbit = int(word[0])
            check(len(states) == 20 and all((u >> 8 & 1) == qbit for u in states), "wrong ancestral cohort")
            check(before.keys().isdisjoint(states), "an ancestry restoration belonged to an intact cohort")
            check(all(bits(s, Q) == Q_EXCLUDED[qbit] for s in states.values()), "ancestral restoration used an allowed old word")
            u, s = next(iter(states.items()))
            cut_words[arm] = {"count": len(states), "set_sha256": compact_hash(sorted(states)), "original_hex": hex(u),
                              "full_state": hex(s), "original_8": (u >> 8) & 1, "Q": bits(s, Q)}
        check(len(before) == 14 and before.keys() <= after, "intact same-input sibling survival")
        check(all((u >> 8 & 1) == 1 - int(word[0]) for u in before), "intact original is compatible with forbidden old Q")
        by_word[word] = set(before)
        signatures[word] = {"before_count": len(before), "after_sibling_on_identical_originals": len(before.keys() & after),
                            "intact_support_sha256": compact_hash(sorted(before)), "intact_original_8": 1-int(word[0]),
                            "after_each_separate_ancestral_cut": cut_words}
    check({FULL ^ u for u in by_word[R_EXCLUDED[0]]} == by_word[R_EXCLUDED[1]], "original support complement mismatch")
    return {"donor": donor_ref, "physical_history": history_ref, "last_referenced_birth": 51,
            "source_order": R, "source_forbidden": R_EXCLUDED, "numerically_sorted_axes": sorted(R),
            "numerically_sorted_forbidden": sorted_forbidden, "old_source_order": Q, "old_source_forbidden": Q_EXCLUDED,
            "base_knots": len(base), "real_name_count": 40, "holder32_incidence_through_source": incidence,
            "physical51_pre_payer_roster_indices": sources, "physical51_payer": offers[-1]["held_pair"],
            "stage_readings": source_masks, "signed_originals": signatures}


def synthetic_siblings(require_old_holder_on_shift=False):
    # Deliberately a finite observation fixture. The source relation is supplied; this is not a growth claim.
    names = ["i", "j", "o", "retained_grown", "new_holder", "P", "S"]
    samples = []
    for st in product(range(2), repeat=len(names)):
        i, j, o, r, h, p, s = st
        axes = (i, j, r, h)
        lose = axes in ((0, 0, 0, 1), (1, 1, 1, 0))
        all_hidden_change = (i, j, o, r) in ((0, 0, 0, 0), (1, 1, 1, 1))
        forbid_reversal_on_shift = require_old_holder_on_shift and (i, j, o, r, h) in (
            (0, 0, 0, 1, 0), (1, 1, 1, 0, 1))
        select_equal_operands = lose or all_hidden_change or forbid_reversal_on_shift
        pre_permits = (p == s == h) if select_equal_operands else (p != s)
        if pre_permits:
            samples.append(st)
    a = samples
    b = [st for st in a if len(set(st[4:7])) == 2]
    read = lambda st: "".join(str(st[i]) for i in (0, 1, 3, 4))
    check({tuple(1-v for v in st) for st in a} == set(a) and len({read(s) for s in a}) == 16 and
          set(ALL_WORDS)-{read(s) for s in b} == {"0001", "1110"}, "synthetic canonical direct loss")
    counts = {}
    for w in ("0001", "1110"):
        sibling = w[:3] + mirror(w[-1])
        u0 = {s[:3] for s in a if read(s) == w}
        weak = {s[:3] for s in b if s[4] == int(sibling[-1])} & u0
        right = {s[:3] for s in b if read(s) == sibling} & u0
        same_input = {s[:3] for s in b} & u0
        check((len(u0), len(weak), len(right), len(same_input)) ==
              (2, 1 if require_old_holder_on_shift else 2, 1, 2), "synthetic signed input classifications differ")
        shifted, = same_input - right
        shifted_h = sorted({s[4] for s in b if s[:3] == shifted})
        counts[w] = {"support": len(u0), "wrong_original_and_holder_only": len(weak), "correct_full_target_sibling": len(right),
                     "surviving_original_inputs": len(same_input), "genuinely_erased": len(u0 - same_input),
                     "original_requiring_retained_grown_change": shifted, "new_holder_values_after_shift": shifted_h,
                     "full_before": next(s for s in a if s[:3] == shifted and read(s) == w),
                     "full_after_with_retained_grown_changed": next(s for s in b if s[:3] == shifted)}
    return {"name_order": names, "added_NAE": ["new_holder", "P", "S"], "signed_results": counts}


def synthetic_private():
    # a,b unlike 7,19,h. The existing payer (a,b) and the physical payer (u,v) are supplied.
    a,b,u,v,h,p,q = range(7)
    compare = {"first_sponsor": [(a,b,p)], "both_sponsors": [(a,b,p),(a,p,q)],
               "physical_after_sponsors": [(a,b,p),(a,p,q),(u,v,h)], "neutral_after_sponsors": [(a,b,p),(a,p,q),(p,q,h)]}
    records = {}
    all_signs = set(product(range(2), repeat=3))
    for kind, laws in compare.items():
        table = [s for s in product(range(2), repeat=7) if all(len({s[i] for i in k}) == 2 for k in laws)]
        old = product(range(2), repeat=5)
        for x in old:
            extension = x + (1-x[a],1-x[h])
            allowed = len({x[u], x[v], x[h]}) == 2 if kind == "physical_after_sponsors" else True
            check((extension in table) == allowed, "one fixed private lift failed")
        for triple in combinations(range(7), 3):
            expected = (all_signs-{(0,0,0),(1,1,1)}) if any(set(k)==set(triple) for k in laws) else all_signs
            check({tuple(s[i] for i in triple) for s in table} == expected, "unwritten generic triple loses a word")
        records[kind] = {"full_states": len(table), "real_projection": len({x[:5] for x in table}), "triples_tested": 35}
    return {"abstract_name_order": ["a","b","actual_operand_7","actual_operand_19","real_32","private_p","private_q"],
            "source_payers_supplied": [["a","b"],["u","v"]], "generic_gates": records, "second_sponsor_and_neutral_share": ["p","q"],
            "formula": "p=1-a and q=1-h extend every real state before and after neutralization."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="refresh the saved calibration")
    args = parser.parse_args()
    output = {"classification": "Pre-continuation archived and synthetic tests. No new physical draws or new payment arms scored.",
              "physical_source": origin(), "wrong_same_input_test": synthetic_siblings(),
              "surviving_original_with_only_the_old_holder_sign": synthetic_siblings(True),
              "abstract_paid_null": synthetic_private()}
    dst = HERE / "source_reading.json"
    encoded = json.dumps(output, indent=2) + "\n"
    if dst.exists() and not args.write:
        check(dst.read_text() == encoded, "calibration changed")
    else:
        dst.write_text(encoded)
    print("Source 51, both signed cohorts, both generic forks and a weak-sibling counterexample verified.")


if __name__ == "__main__":
    main()
