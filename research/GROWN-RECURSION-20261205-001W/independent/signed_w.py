"""Independently score W's real next uses and the six exact paid histories."""

from itertools import product
from pathlib import Path
import sys

from pysat.solvers import Glucose4


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EPIC = "GROWN-RECURSION-20261205-001"
sys.path.insert(0, str(ROOT / "research" / f"{EPIC}S" / "independent"))
from replay_s import early_mark
from source_s import qual_source
from grown_census import CANONICAL, LOWER_WIDTH, cnf, history, pins, scan
from grown_controls import (complete_siblings, complement, literal, orientations, originals, payment_row,
                            read_map, remove, same_original_mate, signed)
from grown_inputs import digest, require


ROLES = ("physical", "omit_41", "fresh_true_41", "fresh_null_41", "omit_D", "omit_J")
RESTORES = ("omit_41", "fresh_null_41", "omit_D", "omit_J")


def names(values, shift):
    return read_map(values, *shift) if shift is not None else tuple(values)


def table(stage, axes):
    with Glucose4(bootstrap_with=cnf(stage)) as board:
        half = [w for w in CANONICAL if board.solve(assumptions=pins(axes, w))]
    return tuple(half + [complement(w) for w in reversed(half)])


def established(base, events, birth, axes, expected_signs, holder, lower):
    """Build the registered lower, introducing and true/neutral comparisons on the mark alone."""
    physical, born = history(base, events[:birth], digest)
    marked = next(r for r in scan(base, events[:birth], digest)["losses"]["older_16_to_14"]
                  if r["birth"] == birth and r["axes"] == axes)
    require(marked["words"] == expected_signs, "The distinct registered source words do not occur at this actual birth")
    registered = early_mark(physical, base, marked)
    options = qual_source(base, events[:birth], physical, registered)
    paid, = [row for row in options if row["holder"] == holder and row["status"] == "paid_first_mark_no_later_claim"]
    selected, = [row for row in paid["lower_options"] if row["lower_index"] == lower and row["status"] == "paid_first_mark_no_later_claim"]
    matched = selected["matched_first_mark"]
    pivot = matched["private"][0]
    ledger = dict(zip(ROLES, ((physical, None), (physical[:-1], None), (matched["true_stage"], (pivot, 2)),
                            (matched["neutral_stage"], (pivot, 2)), (remove(physical, (lower,)), None),
                            (paid["registered_two_write_J"]["stage"], (holder, 1))), strict=True))
    return {"birth": birth, "axes": axes, "signs": expected_signs, "holder": holder, "lower_index": lower,
            "D": base[lower], "born": born, "mark": registered, "paid": paid, "layout": ledger}


def choose_order(panel):
    return panel["holder_birth"], panel["holder"], panel["slot"]


class Receiver:
    def __init__(self, source):
        self.source = source
        self.layouts = dict(source["layout"])
        self.age = source["birth"]
        self.born = dict(source["born"])
        self.history, self.first_stop = [], None
        self.core = {"first_unpaid": {}, "first_source_word_lost": {}}
        require(not self.obstructions(), "The enrolled paid source starts blocked")

    def obstructions(self):
        axes, signs = self.source["axes"], self.source["signs"]
        at = {}
        for label in RESTORES:
            roster, shift = self.layouts[label]
            models = literal(roster, names(axes, shift), signs)
            missing = tuple(w for w in signs if models[w] is None)
            if missing:
                self.core["first_source_word_lost"].setdefault(label, {"birth": self.age, "missing": missing})
                at[label] = missing
        # An older aligned word itself is necessary regardless of which of its
        # places is retired. Constraint additions cannot reintroduce it.
        failures = self.core["first_unpaid"]
        return None if not (failures or at) else {"unpaid_roles": sorted(failures), "source_words_closed": at,
                                                  "all_four_slots_irreversible": True}

    def exact(self, before, after, layouts, axes, missing, h, retired):
        earlier, older_words, old_h = (self.source[k] for k in ("axes", "signs", "holder"))
        aligned = orientations(axes, missing, earlier, older_words)
        require(len(aligned) <= 1, "Three retained distinctions cannot match both complementary earlier words")
        if not aligned:
            return {"status": "retained_sign_mismatch", "complete_literal_controls": False}
        alignment = aligned[0]
        returned = {}
        for label in RESTORES:
            stage, shift = layouts[label]
            returned[label] = signed(stage, names(axes, shift), missing, names(earlier, shift), alignment)
        survivors = complete_siblings(before, after, axes, missing, h)
        mate = same_original_mate(before, after, layouts["omit_41"][0], axes, missing, earlier, alignment, old_h, h)
        sets = {}
        for label, (stage, shift) in layouts.items():
            sets[label] = {w: sorted(originals(stage, pins(names(axes, shift), w))) for w in missing}
        same_private = all(sets["omit_41"][w] == sets["fresh_null_41"][w] and not sets["fresh_true_41"][w] for w in missing)
        require(same_private, "The paid private layout changes an exact logical original projection")
        strict = all(r["exclusive"] for role in returned.values() for r in role.values())
        all_siblings = all(r["passes"] for r in survivors.values())
        fixed = all(r["passes"] for r in mate.values())
        return {"status": "signed_sibling_and_original_mate" if strict and all_siblings and fixed else "literal_or_fixed_original_failure",
                "retired_earlier_holder": retired == old_h, "alignment": alignment, "logical_signed_returns": returned,
                "closed_when_named_ancestor_is_reimposed": strict, "complete_original_siblings": survivors, "fixed_original_mate": mate,
                "originals_by_comparison": {r: {w: [hex(o) for o in controls[w]] for w in missing} for r, controls in sets.items()},
                "true_neutral_projections": same_private, "all_siblings_preserved": all_siblings, "source_mate_each_sign": fixed,
                "complete_literal_controls": strict and all_siblings and fixed and same_private}

    def advance(self, event):
        birth, law, payer = event["birth"], tuple(event["knot"]), tuple(event["held_pair"])
        require(self.first_stop is None and birth == self.age + 1, "An oldest unpaid or qualifying stage has already stopped")
        before = self.layouts["physical"][0]
        after = before + (law,)
        require(digest(after) == event["stage_sha256"], "The actual W observer appends a different accepted knot")
        paid, append = {}, {}
        for label, (roster, shift) in self.layouts.items():
            mapped_law, mapped_payer = names(law, shift), names(payer, shift)
            row = payment_row(roster, mapped_law, mapped_payer, birth)
            paid[label] = row
            append[label] = (roster + (mapped_law,), shift)
            if not row["passes"]:
                self.core["first_unpaid"][label] = row
        require(paid["physical"]["passes"], "A recorded physical acceptance fails the independent native gate")
        holders = [v for v in law if self.born.get(v, 0) > self.source["birth"]]
        panels, everything_paid = [], all(c["passes"] for c in paid.values())
        for h, i in product(holders, range(4)):
            slots = self.source["axes"]
            axes = tuple(sorted((*[v for j, v in enumerate(slots) if j != i], h)))
            left, right = table(before, axes), table(after, axes)
            require(set(right) <= set(left), "An actually accepted knot opens an old-name word")
            lost = tuple(sorted(set(left) - set(right)))
            exact = len(left) == 16 and len(right) == 14
            report = {"axes": axes, "holder": h, "holder_birth": self.born[h], "retired": slots[i], "slot": i,
                      "before": left, "after": right, "lost": lost, "exact_16_to_14": exact, "complete": False}
            if exact:
                require(lost[1] == complement(lost[0]) and all(len({w[:j] + w[j+1:] for w in right}) == 8 for j in range(4)),
                        "A nominated two-sign change lacks the finite knot properties")
                review = self.exact(before, after, append, axes, lost, h, slots[i])
                report.update(controls=review, complete=review["complete_literal_controls"] and everything_paid)
            panels.append(report)
        self.age, self.layouts = birth, append
        new_name = event["third"] if event["third"] not in self.born and event["third"] >= LOWER_WIDTH else None
        if new_name is not None:
            self.born[new_name] = birth
        permanent = self.obstructions()
        positive = sorted((r for r in panels if r["complete"]), key=choose_order)
        if positive or permanent:
            self.first_stop = {"birth": birth, "raw_draw": event["raw_draw"], "status": "complete_actual_use" if positive else "irreversible",
                               "qualified_ties": positive, "permanent": permanent}
        out = {"birth": birth, "actual_payer": payer, "knot": law, "raw_draw": event["raw_draw"], "third": event["third"],
               "actual_original_participants": [v for v in law if v < LOWER_WIDTH], "introduced_real": new_name, "paid": paid,
               "all_six_paid": everything_paid, "panels": panels, "terminal_decision": self.first_stop}
        self.history.append(out)
        return out
