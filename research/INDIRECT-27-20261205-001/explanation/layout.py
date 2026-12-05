"""Algebra of the four proposed private knots and donor availability in the old parent."""
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = ROOT / "research/SURVIVING-INPUT-25-20261205-001/explanation"
sys.path.insert(0, str(OLD))
from pre_use import SOURCE, SOURCE_SHA, raw_states


def mixed(s, law):
    return len({s[i] for i in law}) == 2


def private_layout():
    # a,b,q,h,27,30 are distinct. The toy contains no physical background.
    laws = ((0,1,2), (0,2,3), (2,3,4), (2,4,5))
    all_words = list(product((0,1), repeat=6))
    counts = []
    for n in range(1, 5):
        admitted = [w for w in all_words if all(mixed(w, law) for law in laws[:n])]
        names = sorted({i for law in laws[:n] for i in law})
        for triple in combinations(names, 3):
            actual = {tuple(w[i] for i in triple) for w in admitted}
            expected = {w for w in product((0,1), repeat=3) if triple not in laws[:n] or len(set(w)) == 2}
            assert actual == expected
        counts.append(len(admitted))
    allowed = {tuple(w[i] for i in (0,1,4,5)) for w in admitted}
    forbidden = {"".join(map(str,w)) for w in product((0,1), repeat=4) if w not in allowed}
    assert forbidden == {"0011", "1100"}
    for a,b,q,H,K in product((0,1), repeat=5):
        w = (a,b,q,1-q,H,K)
        if mixed(w, laws[0]):
            assert mixed(w, laws[1]) and mixed(w, laws[2])
            assert mixed(w, laws[3]) == (len({q,H,K}) == 2)
    return {"names": ["a","b","q","h","27","30"],
            "six_bit_state_counts_at_four_prefixes": counts,
            "any_unwritten_triple_restricted_in_isolated_construction": False,
            "raw_order": ["a","b","27","30"], "raw_words_without_any_extension": sorted(forbidden),
            "extension_for_both_sponsors_after_choosing_any_admissible_q": "h=1-q"}


def source_availability():
    source = SOURCE.read_bytes()
    assert sha256(source).hexdigest() == SOURCE_SHA
    data = json.loads(source)
    base = data["base"]
    prefix = base + data["births"]
    assert len(data["births"]) == 24
    pairs_by_input = {}
    for state in raw_states(prefix):
        orig = state & ((1 << 27) - 1)
        reading = (state >> 27 & 1, state >> 30 & 1)
        pairs_by_input.setdefault(orig, set()).add(reading)
    eligible = [u for u,pairs in pairs_by_input.items() if len(pairs) == 4]
    assert len(eligible) == 302
    # Old original donor pairs from the 32 starting knots only. The
    # registered placement may also permit original pairs held by older births.
    held = {tuple(sorted(pair)) for law in base for pair in combinations(law,2) if 5 not in pair}
    banned_pairs = list(combinations((v for v in range(27) if v != 5), 2))
    counts = []
    robust = []
    for u in eligible:
        x = u >> 5 & 1
        anchors = [(a,b) for a,b in held if (u>>a & 1) == (u>>b & 1) == 1-x]
        counts.append(len(anchors))
        # Every possible overlap with two other original names is included.
        # This evaluates no proposed birth or growth gate.
        robust.append(min(sum(i not in pair and j not in pair for pair in anchors) for i,j in banned_pairs))
    return {"declared_inputs_at_prior_stage": len(eligible),
            "scope": "Original paying pairs from the 32 starting knots, excluding distinction 5.",
            "available_source_pairs_min_max_across_inputs": [min(counts), max(counts)],
            "source_pairs_remaining_after_any_two_other_original_names_are_excluded_min_max_across_inputs":
                [min(robust), max(robust)]}


if __name__ == "__main__":
    receipt = {"scientific_births_evaluated_after_25": 0,
               "isolated_private_construction": private_layout(),
               "earlier_anchor_availability": source_availability()}
    data = json.dumps(receipt, indent=2) + "\n"
    path = HERE / "layout.json"
    if path.exists():
        assert path.read_text() == data
    else:
        path.write_text(data)
    print(sha256(data.encode()).hexdigest())
