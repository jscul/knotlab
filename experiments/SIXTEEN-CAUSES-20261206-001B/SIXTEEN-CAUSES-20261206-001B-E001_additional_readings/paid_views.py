"""Reuse the physical matched histories only after exact alternative signed cuts."""

import json
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

from causes import agrees
from views import FLIP


ROOT = Path(__file__).resolve().parents[3]
C = ROOT / "experiments/GROWN-LOWER-SUPPLY-20261206-001C/GROWN-LOWER-SUPPLY-20261206-001C-E001_paid_top"
sys.path.insert(0, str(C))
from paid_top import controls, held_pairs, lift, rename, run
from readout import top_raw, transfer_fixed_original


def read(state, axes):
    return "".join(str(state >> n & 1) for n in axes)


def move_rows(record):
    return tuple(tuple(row["knot"]) for row in record)


class MatchedArchive:
    def __init__(self, history):
        self.history = history
        self.paid = history.winner["paid"]
        self.literal = {name: tuple(tuple(row) for row in item["stage"])
                        for name, item in self.paid["literal"].items()}
        self.anchors = set()
        self.endpoints = []
        for label, fork in self.paid["final_forks"].items():
            endpoint = self.literal[label]
            self.add(f"final/{label}", endpoint[:-1], fork, endpoint, endpoint[:-1],
                     (label, True), (label, False))
        for label, fork in self.paid["earlier_forks"].items():
            lower, birth = history.cuts[label]
            if lower is None:
                prefix = history.base + history.actual[:birth - 1]
            else:
                prefix = history.base[:lower] + history.base[lower + 1:]
            recovered = self.add(f"earlier/{label}", prefix, fork, self.literal["intact"], self.literal[label],
                                 ("intact", True), (label, True))
            for arm, endpoint in recovered.items():
                outer = self.paid["nested_forks"][label + "_" + arm]
                source = "intact" if arm == "true" else label
                self.add(f"nested/{label}_{arm}", endpoint[:-1], outer, endpoint, endpoint[:-1],
                         (source, True), (source, False), earlier=(fork,))
        assert len(self.endpoints) == 82

    def add(self, label, prefix, fork, true, fresh, true_state, fresh_state, *, earlier=()):
        p, q = fork["private"]
        a, b = fork["anchor"]
        anchor, third = fork["lift_opposite_real_names"]
        self.anchors.update((a, b))
        assert a == anchor and q == p + 1
        sponsors = move_rows(fork["sponsors"])
        assert sponsors == (tuple(sorted((a, b, p))), tuple(sorted((a, p, q))))
        output = {}
        for arm, expected, witness in (("true", true, true_state), ("fresh", fresh, fresh_state)):
            physical = prefix + sponsors + move_rows(fork["arms"][arm]["trace"])
            have = tuple(row for row in physical if p not in row and q not in row)
            assert sorted(have) == sorted(rename(row, p) for row in expected)
            private_uses = tuple(row for row in physical if p in row or q in row)
            private_extra = () if arm == "true" else (tuple(sorted((p, q, third))),)
            assert private_uses == sponsors + private_extra
            output[arm] = physical
            self.endpoints.append((f"{label}/{arm}", physical, (*earlier, fork), witness))
        return output

    def verify(self, axes, signs):
        conflicts = sorted(set(axes) & self.anchors)
        if conflicts:
            return {"status": "alternate_measurement_intersects_recorded_anchor",
                    "conflicting_original_anchors": conflicts}
        checked = []
        for label, roster, lifts, (role, after) in self.endpoints:
            for event in signs:
                if role == "intact":
                    state = event["after_sibling"] if after else event["before"]
                    word = event["sibling_word"] if after else event["word"]
                else:
                    state = event["cuts"][role]["crossed"]
                    word = event["word"]
                old = int(state, 16)
                translated = old
                encoded = axes
                for fork in lifts:
                    translated = lift(translated, fork)
                    encoded = rename(encoded, fork["private"][0])
                assert agrees(roster, translated) and read(translated, encoded) == word
                assert (translated ^ old) & ((1 << self.history.n) - 1) == 0
                checked.append((label, word, hex(translated)))
        hashed = sha256(json.dumps(checked, separators=(",", ":")).encode()).hexdigest()
        return {"status": "exact_paid_eight_on_alternate_measurement", "matched_endpoints": 82,
                "signed_lifts_checked": len(checked), "lift_witnesses_sha256": hashed,
                "full_decoded_tables_via_private_extension": True}


def signed_source(history, axes, word):
    proposal = history.proposal | {"axes": axes, "losses": (word, word.translate(FLIP)),
                                   "sign": int(word[-1])}
    frozen_shared = [name for name in history.first if
                     all(name in old["axes"] for old in history.direct)]
    shared_name, = frozen_shared
    old_first = history.first_table["newly_excluded"][0]
    shared_bit = int(old_first[history.first.index(shared_name)]) ^ (
        int(old_first[-1]) ^ int(word[-1])
    )
    return top_raw(history.n, history.base, proposal, (shared_name, shared_bit))


def native_sibling(history, axes, words):
    signed = []
    for word in words:
        check = transfer_fixed_original(history.n, history.before, history.after, axes, word, history.newest)
        signed.append(check | {"word": word})
    return signed


def grade_eight(history, axes, pair, archive):
    if not pair["all_archived_eight"]:
        return {"status": "one_or_more_archived_lower_returns_absent"}
    if not pair["both_literal_parent_returns"]:
        return {"status": "one_or_both_actual_parent_returns_absent"}
    if set(axes) & set(history.proposal["outputs"]):
        return {"status": "crossed_parent_output_itself_measured"}
    raw = signed_source(history, axes, pair["words"][0])
    if not raw["passes"]:
        return {"status": "alternate_fails_registered_ancestry", "reason": raw["stage"],
                "first_cut": raw.get("failed_cut")}
    if archive[0] is None:
        archive[0] = MatchedArchive(history)
    return archive[0].verify(axes, raw["signs"]) | {"signed": [
        {"word": row["word"], "before": row["before"], "after_sibling": row["after_sibling"],
         "sibling_original": row["original"], "sibling_word": row["sibling_word"],
         "intact_four_to_three": row["distinct_fixed_original_four_to_three"]}
        for row in raw["signs"]
    ]}


def rematch_eight(history, axes, pair):
    raw = signed_source(history, axes, pair["words"][0])
    assert raw["passes"]
    tape = tuple((tuple(payer), third, fresh) for payer, third, fresh in history.proposal["tape"])
    return controls(history.n, history.base, tape, axes, raw["signs"], raw["interventions"])


def matched_literal_cuts(history, axes, pair):
    """Price each restoring lower row independently, with the actual tape held fixed."""
    words = tuple(pair["words"])
    tape = tuple((tuple(payer), third, fresh) for payer, third, fresh in history.proposal["tape"])
    signed = native_sibling(history, axes, words)
    rows = []
    for cut in pair["literal_original_returns"]:
        i = cut["lower_index"]
        chronology = run(history.base, tape, cut=(i, None))
        label = f"lower_{i}"
        row = {"lower_index": i, "actual_payer_and_typed_chronology": chronology["passes"]}
        if not chronology["passes"]:
            rows.append(row | {"first_refusal": chronology["first_refusal"]})
            continue
        row["literal_ternary_gate_throughout"] = True
        old = history.base[i]
        remaining = held_pairs(history.base[:i] + history.base[i + 1:])
        payers = [pair for pair in combinations(old, 2) if pair in remaining]
        row["original_reinstallation_payers"] = payers
        if not payers:
            rows.append(row | {"matched_paid": False, "reason": "earlier_reinstallation_no_held_pair"})
            continue
        if not all(s["passes"] for s in signed):
            rows.append(row | {"matched_paid": False, "reason": "fixed_complete_original_sibling_missing"})
            continue
        given = [s | {"after_sibling": s["after"], "cuts": {label: {"crossed": state}}}
                 for s, state in zip(signed, cut["witnesses"], strict=True)]
        scored = controls(history.n, history.base, tape, axes, given, {label: (i, None)})
        if scored["passes"]:
            row |= {"matched_paid": True, "literal_and_nested_decoded_tables": scored["decoded_table_comparisons"],
                    "control_anchor": scored["earlier_forks"][label]["anchor"]}
        else:
            row |= {"matched_paid": False, "reason": scored["stage"], "failed_role": scored["failed_role"]}
        rows.append(row)
    return {"signed_fixed_original_siblings": signed, "by_cut": rows,
            "literal_chronology_count": sum(r["actual_payer_and_typed_chronology"] for r in rows),
            "matched_paid_count": sum(r.get("matched_paid", False) for r in rows)}
