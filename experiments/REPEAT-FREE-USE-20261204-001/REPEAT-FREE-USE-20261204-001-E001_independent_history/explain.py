"""Explain the already sealed witness, without generating or choosing a birth."""

import hashlib
import json
from itertools import product
from pathlib import Path

from pysat.solvers import Minisat22

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name
CANDIDATE = "f64ce5cf9f797b5dd715574153d6311f015de08d00aa58a26061879f948b42f6"


def clauses(knots):
    for knot in knots:
        yield [v + 1 for v in knot]
        yield [-v - 1 for v in knot]


def projections(knots, pins, partner_names, signs):
    tables = []
    with Minisat22(bootstrap_with=clauses(knots)) as solver:
        for anchor, reference_sign in signs:
            given = [(v + 1) * (1 if anchor >> v & 1 else -1) for v in pins]
            allowed = []
            for bits in product((0, 1), repeat=2):
                partner_lits = [(v + 1) * (2 * b - 1) for v, b in zip(partner_names, bits, strict=True)]
                if solver.solve(assumptions=given + partner_lits):
                    allowed.append("".join(str(b) for b in (reference_sign, *bits)))
            tables.append(allowed)
    return tables


def main():
    raw = (OUT / "readings/candidates" / (CANDIDATE + ".json")).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == CANDIDATE
    record = json.loads(raw)
    base, births = record["base"], record["births"]
    anchor_signs = list(zip(record["anchors"], record["licensed_signs"], strict=True))
    pin_names, partners = record["support"], record["ports"]
    critical_index, = record["qualifying_raw_cut_indices"]
    lower = base[critical_index]
    forced = [lower, births[1], births[20]]
    assert forced == [[3, 14, 22], [6, 14, 25], [3, 25, 30]]
    assert births[-1] == [5, 24, 30] and pin_names == [3, 6, 22] and partners == [5, 24]
    names = sorted({v for law in forced for v in law})
    signed_models = []
    for anchor, t in anchor_signs:
        models = []
        for values in product((0, 1), repeat=len(names)):
            state = dict(zip(names, values, strict=True))
            if any(state[v] != (anchor >> v & 1) for v in pin_names):
                continue
            if all(len({state[v] for v in law}) == 2 for law in forced):
                models.append([state[v] for v in (14, 25, 30)])
        x = anchor >> 3 & 1
        assert models == [[1 - x, x, 1 - x]] and t == 1 - x
        signed_models.append({"pin_word": "".join(str(anchor >> v & 1) for v in pin_names),
                              "forced_14_25_30": models[0]})
    # The intact reference sign exists and is fixed on the entire pin bin independently
    # of the cut raw system, since the copies agree only on pins.
    source = base + births[:record["source_birth"]]
    with Minisat22(bootstrap_with=clauses(source)) as solver:
        for anchor, t in anchor_signs:
            pins = [(v + 1) * (2 * (anchor >> v & 1) - 1) for v in pin_names]
            holder = (record["holder"] + 1) * (2 * t - 1)
            assert solver.solve(assumptions=pins + [holder])
            assert not solver.solve(assumptions=pins + [-holder])
    starters = {"all": base, "only_critical": [lower],
                "all_except_critical": base[:critical_index] + base[critical_index + 1:], "none": []}
    tables = {}
    expected_pre = record["selected_baseline"]["before_signed_words"]
    expected_post = record["selected_baseline"]["after_signed_words"]
    for label, roster in starters.items():
        before = projections(roster + births[:-1], pin_names, partners, anchor_signs)
        after = projections(roster + births, pin_names, partners, anchor_signs)
        assert before == expected_pre and after == (expected_post if lower in roster else expected_pre)
        tables[label] = {"before": before, "after": after}
    pair = set(record["sponsor_pair"])
    payers = [(i, law) for i, law in enumerate(base) if pair.issubset(law)]
    assert payers == [(12, [5, 12, 24])]
    assert all(pair.isdisjoint(law) for law in births[:-1]) and pair.isdisjoint(lower)
    result = {"actual_paying_pair": sorted(pair), "earlier_starting_knots_holding_pair": payers,
              "semantics": "Retained names are free coordinates in a fixed-history deletion. "
                           "The critical start alone does not fund the registered use.",
              "candidate_sha256": CANDIDATE, "role": "post-stop explanation on the fixed witness",
              "source_chain": forced, "signed_unique_intermediates": signed_models,
              "critical_start_index": critical_index, "starting_subset_endpoint_tables": tables,
              "consequence": "All 23 actual grown constraints and the intact source reference held fixed. "
                             "For any subset of the 32 actual starting constraints, the signed later binding "
                             "is present exactly when the subset contains the critical starting knot. "
                             "Every mixed word survives in the full roster; the three-link implication suffices alone. "
                             "Both equal words return with every other starting knot present, and still occur after further removals."}
    target = OUT / "explanation.json"
    target.write_text(json.dumps(result, indent=2) + "\n")
    print("Checked both bins and all four boundary rosters; critical starting knot", lower)


if __name__ == "__main__":
    main()
