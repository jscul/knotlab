"""Source-bound introducing-birth erasure and a separately paid control."""

from contextlib import ExitStack
from functools import lru_cache
import gzip
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import subprocess
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = "PROSPECTIVE-LOWER-REUSE-20261205-001"
PARENT_FAMILY = f"{PARENT}-E001_fresh_growth"
SEALED_PARENT = "205ebdbc6c475c4e595f9eeefed7f463042c886f"


def parent_module(name):
    path = ROOT / "experiments" / PARENT / PARENT_FAMILY / f"{name}.py"
    spec = spec_from_file_location(f"_paid_deep_{name}", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


read = parent_module("reader")
paid = parent_module("control")
require = read.require


def mapped(names, founder):
    """Leave the old names fixed and reserve founder, founder + 1 privately."""
    return tuple(name + 2 if name >= founder else name for name in names)


def roster(physical, index):
    return physical[:index] + physical[index + 1:]


def names_mask(stage):
    return read.law_mask(set().union(*stage))


def law_holds(state, laws):
    return all(read.allows(state, read.law_mask(law)) for law in laws)


@lru_cache(maxsize=4096)
def source_cut(base, births, founder_index, quartet, missing):
    stage = base + births
    deleted = roster(stage, founder_index)
    with ExitStack() as stack:
        raw = read.Projection(stack, deleted, names_mask(stage))
        witnesses = tuple(raw.read(quartet, sign) for sign in missing)
    require((witnesses[0] is None) == (witnesses[1] is None), "The introducing cut lost complement symmetry")
    for state in witnesses:
        require(state is None or (law_holds(state, deleted) and not law_holds(state, (stage[founder_index],))),
                "A source witness does not satisfy the literal introducing cut")
    return witnesses


def formation(base, births, source, offers):
    """Issue each earlier introduction of a grown member of the nominated B370 source."""
    base, births = read.laws_of(base), read.laws_of(births)
    require(len(births) == source["source_birth"] and births[-1] == tuple(source["source_knot"]),
            "The supplied actual prefix does not end at the nominated source")
    if max(births[-1]) < len(read.ORIGINALS):
        return []
    pairs = paid.offer_pairs(births, offers)
    require(source["before_mask"] == read.FULL and source["after_mask"].bit_count() == 14
            and read.quartet_shape(source["after_mask"])["is_knot"],
            "The nominated source is not a new canonical four-name relation")
    quartet, missing = tuple(source["quartet"]), tuple(source["old_excluded"])
    require(tuple(sorted(quartet)) == quartet and len(set(quartet)) == 4
            and set(quartet) <= set(read.ORIGINALS)
            and tuple(read.listed(read.FULL ^ source["after_mask"])) == missing
            and missing[0].translate(read.FLIP) == missing[1], "Unexpected original source values")
    stage = base + births
    ordinary_cuts = {"omit_M": (len(stage) - 1, source["omit_source_witnesses"]),
                     "omit_starting": (source["starting_index"], source["omit_lower_witnesses"])}
    for index, witnesses in ordinary_cuts.values():
        require(len(witnesses) == 2, "A registered source cut did not issue both complete states")
        erased = stage[index]
        remainder = roster(stage, index)
        for value, witness in zip(missing, witnesses, strict=True):
            state = int(witness["actual_state_hex"], 16)
            require(read.bits(state, quartet) == value and law_holds(state, remainder)
                    and not law_holds(state, (erased,)), "A source M/D witness fails its literal single cut")
    founders = []
    for g in births[-1]:
        if g in read.ORIGINALS:
            continue
        index = next(i for i, law in enumerate(births) if g in law)
        if index == len(births) - 1:
            continue
        introduction = births[index]
        require(g == max(map(max, base + births[:index])) + 1
                and set(introduction) == set(pairs[index]) | {g} and g not in pairs[index],
                "The recorded first occurrence is not the actual fresh introduction")
        source_states = source_cut(base, births, len(base) + index, quartet, missing)
        founders.append({
            "g": g, "founder_birth": index + 1, "founder_stage_index": len(base) + index,
            "founder_knot": list(introduction), "founder_payer": list(pairs[index]),
            "source_birth": len(births), "source_knot": list(births[-1]),
            "quartet": list(quartet), "old_excluded": list(missing), "starting_index": source["starting_index"],
            "source_M_D_signs": {cut: witnesses for cut, (_, witnesses) in ordinary_cuts.items()},
            "raw_passes": all(state is not None for state in source_states),
            "raw_source_signs": [
                {"word": sign, "restores": state is not None,
                 "witness": read.witness(state, quartet)}
                for sign, state in zip(missing, source_states, strict=True)
            ],
        })
    return sorted(founders, key=lambda item: (item["founder_birth"], item["g"]))


def template(a, b, c, g):
    r, p, private_g = g, g + 1, g + 2
    laws = ((a, c, r), (b, c, p), (a, r, private_g), (b, p, private_g))
    payers = ((a, c), (b, c), (a, r), (b, p))
    return (tuple(map(paid.knot, laws)), tuple(tuple(sorted(pair)) for pair in payers))


def lift(state, a, b, g):
    old = state & ((1 << g) - 1)
    real_new = (state >> g) << (g + 2)
    r = 1 - ((state >> a) & 1)
    p = 1 - ((state >> b) & 1)
    return old | real_new | (r << g) | (p << (g + 1))


def real_projection(state, g):
    return (state & ((1 << g) - 1)) | (state >> (g + 2)) << g


def public_pairs(physical, funding, g):
    paid_pairs = {alias["held_pair"] for alias in funding["aliases"]}
    return [alias["held_pair"] for alias in physical["aliases"]
            if mapped(alias["held_pair"], g) in paid_pairs]


def paid_step(gates, stage, law, width, intended, role):
    funding = paid.funding(stage, law, width, intended)
    result = {"role": role, "knot": law, "intended_payer": intended, "funding": funding,
              "before_sha256": read.stamp(stage)}
    if funding["chosen"] != intended:
        return {**result, "passes": False, "status": "specified_pair_unavailable"}
    gate = gates.check(stage + (law,))
    return {**result, "passes": gate["passes"], "status": "paid" if gate["passes"] else "whole_stage_gate_failed",
            "gate": gate}


@lru_cache(maxsize=24)
def funded_prefix(base, births, pairs, founder_index):
    prefix = base + births[:founder_index]
    j = births[founder_index]
    g = max(j)
    a, b = pairs[founder_index]
    matching = [law for law in prefix if {a, b} < set(law)]
    companions = sorted({next(v for v in donor if v not in (a, b)) for donor in matching})
    require(companions, "The recorded founder pair has no prior payer")
    gates = paid.GateBook()
    alternatives = []
    for c in companions:
        knots, payers = template(a, b, c, g)
        present, width = prefix, g
        attempt = {"companion": c, "donor": tuple(sorted((a, b, c))), "template": knots,
                   "inserted_steps": [], "retained_steps": []}
        alternatives.append(attempt)
        for law, pair, role in zip(knots, payers, ("introduce_r", "introduce_p", "introduce_g", "restore_second_pair"),
                                   strict=True):
            event = paid_step(gates, present, law, width, pair, role)
            attempt["inserted_steps"].append(event)
            if not event["passes"]:
                break
            present += (law,)
            width += int(max(law) == width)
        if not event["passes"]:
            attempt.update(status="inserted_step_failed", failure=event)
            continue
        selection = {"a": a, "b": b, "companion": c, "r": g, "p": g + 1,
                     "mapped_g": g + 2, "template": knots}
        physical = prefix + (j,)
        real_width = g + 1
        for index in range(founder_index + 1, len(births)):
            law, pair = births[index], pairs[index]
            actual = paid.funding(physical, law, real_width, pair)
            require(actual["chosen"] == pair, "An actual retained payer failed on its physical prefix")
            event = paid_step(gates, present, mapped(law, g), width, mapped(pair, g), "retain_real")
            shared = public_pairs(actual, event["funding"], g)
            require(set(shared) == {entry["held_pair"] for entry in actual["aliases"]},
                    "The completed private template changed real payer eligibility")
            event = {**event, "birth": index + 1, "real_knot": law,
                     "real_payer": pair, "common_public_pairs": shared}
            attempt["retained_steps"].append(event)
            if not event["passes"]:
                break
            present += (mapped(law, g),)
            physical += (law,)
            width += int(max(mapped(law, g)) == width)
            real_width += int(max(law) == real_width)
        if not event["passes"]:
            attempt.update(status="retained_real_step_failed", failure=event)
            return {"passes": False, "status": "locked_companion_failed_before_M",
                    "attempts": alternatives, "selection": selection, "first_retained_failure": event,
                    "paid_stage": None}, gates
        require(real_width + 2 == width, "The private and real birth clocks drifted")
        attempt["status"] = "funded_through_M"
        return {"passes": True, "status": "funded_through_M", "attempts": alternatives,
                "selection": selection, "paid_stage": present}, gates
    return {"passes": False, "status": "no_companion_passed_four_inserts", "attempts": alternatives,
            "selection": None, "paid_stage": None}, gates


class Deep:
    """Lock one introducing cut at M and score later actual observations only."""

    def __init__(self, base, births, source, offers, founder):
        self.base, self.births = read.laws_of(base), read.laws_of(births)
        self.pairs = paid.offer_pairs(self.births, offers)
        require(founder in formation(self.base, self.births, source, self.pairs),
                "The founder was not issued for this source")
        self.founder = founder
        self.g = founder["g"]
        self.index = founder["founder_birth"] - 1
        self.erase = founder["founder_stage_index"]
        self.stage = self.base + self.births
        self.width = max(map(max, self.stage)) + 1
        self.Q = tuple(source["quartet"])
        self.forbidden = tuple(source["old_excluded"])
        self.reimpose = [[-lit for lit in read.literals(self.Q, word)] for word in self.forbidden]
        self.summary = None
        self.paid_stage = None
        self.gates = None
        self.steps = []
        self.uses = {}
        self.first_paid_failure = None

    def _raw_funding(self):
        reduced = self.base + self.births[:self.index]
        width = self.g + 1
        changes = []
        for i in range(self.index + 1, len(self.births)):
            law, pair = self.births[i], self.pairs[i]
            available = paid.funding(reduced, law, width, pair)
            if available["chosen"] != pair:
                changes.append({"birth": i + 1, "knot": law, "actual_pair": pair, **available})
            reduced += (law,)
            width += int(max(law) == width)
        return {"changed_payers": changes,
                "first_unpayable": next((event for event in changes if not event["passes"]), None)}

    def lock(self):
        """Lock the first lawful four-write insert and replay that choice to M."""
        if self.summary is not None:
            return self.summary
        self.summary = {"founder": self.founder, "raw_chronology": self._raw_funding(),
                        "passes": False, "status": "no_raw_source_restoration", "selection": None}
        if not self.founder["raw_passes"]:
            return self.summary
        result, self.gates = funded_prefix(self.base, self.births, self.pairs, self.index)
        self.summary.update({key: val for key, val in result.items() if key != "paid_stage"})
        self.paid_stage = result["paid_stage"]
        if not result["passes"]:
            return self.summary
        cut = roster(self.stage, self.erase)
        self.summary["source_paid_equivalence"] = self._compare(cut, self.paid_stage, self.Q)
        self.summary["signed_source_J_switches"] = {
            row["word"]: self._fixed_switch(row["witness"]["actual_state_hex"])
            for row in self.founder["raw_source_signs"]
        }
        return self.summary

    def _compare(self, raw_stage, private_stage, axes, *, sign_words=()):
        """Check a paid projection directly and lift every allowed sampled real word."""
        a, b = self.founder["founder_payer"]
        private_axes = mapped(axes, self.g)
        with ExitStack() as stack:
            raw = read.Projection(stack, raw_stage, names_mask(raw_stage))
            private = read.Projection(stack, private_stage, names_mask(private_stage))
            actual, paid_table = raw.table(axes), private.table(private_axes)
            raw_mask, paid_mask = read.table_mask(actual), read.table_mask(paid_table)
            require(raw_mask == paid_mask, "The paid introducing cut changed the literal-cut projection")
            words = {}
            for value, state, paid_state in zip(read.WORDS, actual, paid_table, strict=True):
                if state is None:
                    continue
                lifted = lift(state, a, b, self.g)
                require(read.bits(lifted, private_axes) == value and law_holds(lifted, private_stage)
                        and law_holds(real_projection(paid_state, self.g), raw_stage),
                        "A literal state failed its paid lift or a paid state failed its literal projection")
                words[value] = {"raw": hex(state), "paid": hex(paid_state), "lifted": hex(lifted)}
            result = {"axes": axes, "paid_axes": private_axes, "raw_mask": raw_mask, "paid_mask": paid_mask,
                      "allowed_witnesses": words}
            if sign_words:
                repaired = read.Projection(stack, private_stage, names_mask(private_stage),
                                           [[-lit for lit in read.literals(mapped(self.Q, self.g), w)]
                                            for w in self.forbidden])
                bypass = {word: repaired.read(private_axes, word) for word in sign_words}
                require(all(state is None for state in bypass.values()),
                        "The paid introducing cut admits a route around the source restriction")
                result["paid_Q_reimposed"] = {word: "UNSAT" for word in sign_words}
            return result

    def advance(self, knot, offer):
        """Advance once, and check every retained paid write with its actual chronology."""
        self.lock()
        law = paid.knot(knot)
        birth = len(self.births) + len(self.steps) + 1
        require(not isinstance(offer, dict) or offer.get("birth", birth) == birth,
                "The introducing control received an out-of-order real birth")
        if isinstance(offer, dict) and offer.get("stage_sha256"):
            require(offer["stage_sha256"] == read.stamp(self.stage + (law,)),
                    "The issued physical prefix differs from the introducing comparison")
        pair, = paid.offer_pairs((law,), (offer,))
        actual = paid.funding(self.stage, law, self.width, pair)
        cut = roster(self.stage, self.erase)
        bare = paid.funding(cut, law, self.width, pair)
        require(actual["chosen"] == pair, "The issued real payer is absent from the actual prefix")
        step = {"birth": birth, "knot": law, "physical_drawn_payer": pair,
                "actual_funding": actual, "bare_J_omission_funding": bare,
                "paid": None, "common_public_pairs": []}
        if self.paid_stage is not None and self.first_paid_failure is None:
            mapped_law = mapped(law, self.g)
            payment = paid_step(self.gates, self.paid_stage, mapped_law, self.width + 2,
                                mapped(pair, self.g), "retain_real")
            common = public_pairs(actual, payment["funding"], self.g)
            require(set(common) == {row["held_pair"] for row in actual["aliases"]},
                    "The completed introducing comparison changed real payer eligibility")
            step.update(paid=payment, common_public_pairs=common)
            if payment["passes"]:
                self.paid_stage += (mapped_law,)
            else:
                self.first_paid_failure = step
        self.stage += (law,)
        self.width += int(max(law) == self.width)
        self.steps.append(step)
        return step

    def _fixed_switch(self, raw_hex):
        real = int(raw_hex, 16)
        a, b = self.founder["founder_payer"]
        canonical = lift(real, a, b, self.g)
        extensions = [canonical ^ (r << self.g) ^ (p << (self.g + 1))
                      for r, p in product((0, 1), repeat=2)]
        off = [hex(state) for state in extensions if law_holds(state, self.paid_stage)]
        on = [state for state in extensions
              if law_holds(real_projection(state, self.g), (self.stage[self.erase],))]
        require(hex(canonical) in off and not on, "A fixed-real-state introducing switch failed")
        return {"real": hex(real), "paid_restorations": off, "with_J": [],
                "old_quartet_word": read.bits(real, self.Q)}

    def test(self, loss, baseline_paid=None):
        """Read the third cut. Credit paid reuse only with the earlier M/D receipt."""
        require(self.steps, "There is no later accepted birth")
        step = self.steps[-1]
        axes = tuple(loss["axes"])
        word, complement = loss["word"], loss["complement"]
        signs = (word, complement)
        slot = loss["replaced_slot"]
        require(loss["birth"] == step["birth"] and tuple(loss["knot"]) == step["knot"]
                and len(axes) == 4 and axes[:slot] + axes[slot + 1:] == self.Q[:slot] + self.Q[slot + 1:]
                and axes[slot] == loss["holder"] and word.translate(read.FLIP) == complement,
                "The nominated signed target differs from the current actual birth or source")
        require(loss["source_birth"] == len(self.births) and loss["starting_index"] == self.founder["starting_index"]
                and tuple(loss["old_excluded"]) == self.forbidden
                and all(loss["before_mask"] & (1 << int(w, 2)) and not loss["after_mask"] & (1 << int(w, 2))
                        for w in signs), "The nominated words are not new losses on the enrolled source")
        key = (step["birth"], axes, word)
        raw_stage = roster(self.stage, self.erase)
        if key not in self.uses:
            named = names_mask(self.stage)
            with ExitStack() as stack:
                raw = read.Projection(stack, raw_stage, named)
                blocked = read.Projection(stack, raw_stage, named, self.reimpose)
                rows = [read.cut_view(raw, blocked, axes, val, self.Q, self.forbidden, self.stage[self.erase])
                        for val in signs]
            restored = all(row["restores"] for row in rows)
            bypass = any(row["still_possible_with_Q_reimposed"] for row in rows)
            earlier = {"omit_source", "omit_lower"} <= set(loss["old_quartet_only_cuts"])
            fixed = loss["original_supports"]
            same_input = (len(fixed) == 2 and [item["word"] for item in fixed] == list(signs)
                          and all(item["after_sibling_on_same_original"] for item in fixed))
            raw_positive = self.founder["raw_passes"] and restored and not bypass and earlier and same_input
            if raw_positive:
                for item in fixed:
                    values = item["example_surviving_original"]
                    before = int(values["before_lost"]["actual_state_hex"], 16)
                    after = int(values["after_sibling"]["actual_state_hex"], 16)
                    require((before ^ after) & read.ORIGINAL_MASK == 0
                            and read.bits(before, axes) == item["word"]
                            and read.bits(after, axes) == item["sibling_word"]
                            and law_holds(before, self.stage[:-1]) and law_holds(after, self.stage),
                            "The signed same-original-input examples fail the actual before/after laws")
            status = ("J_does_not_restore" if not restored else "J_restores_with_bypass" if bypass else
                      "M_or_D_not_exclusive" if not earlier else "no_same_original_input_on_each_sign" if not same_input else
                      "source_J_does_not_restore" if not self.founder["raw_passes"] else "raw_three_cut_reuse")
            self.uses[key] = {
                "birth": step["birth"], "knot": step["knot"], "axes": axes, "word": word, "complement": complement,
                "g": self.g, "founder_birth": self.founder["founder_birth"], "holder": loss["holder"],
                "J_raw_signs": rows, "J_restores_both": restored, "J_Q_bypass": bypass,
                "J_Q_exclusive": restored and not bypass, "M_D_Q_exclusive": earlier,
                "same_original_input_both_signs": same_input, "original_supports": fixed,
                "offer_contains_holder": loss["offer_contains_holder"], "exact_16_to_14": loss["exact_16_to_14"],
                "every_supporting_original_survives": loss["every_supporting_original_survives"],
                "raw_passes": raw_positive, "J_paid_matched": False, "passes": False,
                "status": status, "raw_status": status,
            }
        result = self.uses[key]
        if not result["raw_passes"]:
            return result
        if not result["J_paid_matched"] and self.first_paid_failure is None and self.summary["passes"]:
            require(self.paid_stage is not None, "A paid J receipt has no private chronology")
            prior_axes = self._compare(raw_stage[:-1], self.paid_stage[:-1], axes)
            after_axes = self._compare(raw_stage, self.paid_stage, axes, sign_words=signs)
            restored = {row["word"]: self._fixed_switch(row["restored"]["actual_state_hex"])
                        for row in result["J_raw_signs"]}
            result.update(J_paid_matched=True, private_before=prior_axes, private_after=after_axes,
                          signed_complete_states=restored)
        if baseline_paid is None:
            return result
        if not baseline_paid["passes"]:
            result["status"] = "earlier_paid_arms_failed"
            return result
        require(baseline_paid["birth"] == step["birth"] and tuple(baseline_paid["axes"]) == axes
                and tuple(baseline_paid["signs"]) == signs, "The paid M/D receipt is from another signed use")
        if not result["J_paid_matched"]:
            result["status"] = "paid_J_chronology_failed"
            return result
        common_payer = tuple(baseline_paid["common_payer"])
        if common_payer not in step["common_public_pairs"]:
            result["status"] = "no_common_J_payer"
            return result
        result.update(passes=True, status="paid_three_cut_reuse", common_payer=common_payer,
                      mapped_common_payer=mapped(common_payer, self.g))
        return result

    def receipts(self):
        """Return the selected attempt, actual clock, reached gates and all measured losses."""
        self.lock()
        used_keys = set()
        for attempt in self.summary.get("attempts", ()):
            for step in attempt["inserted_steps"] + attempt["retained_steps"]:
                if "gate" in step:
                    used_keys.add(step["gate"]["gate_key"])
        for step in self.steps:
            if step["paid"] and "gate" in step["paid"]:
                used_keys.add(step["paid"]["gate"]["gate_key"])
        return {
            "source": self.summary, "accepted_suffix": self.steps, "uses": list(self.uses.values()),
            "first_paid_failure": self.first_paid_failure,
            "gate_proofs": {key: self.gates.proofs[key] for key in sorted(used_keys)},
        }


def archived(path):
    address = f"{SEALED_PARENT}:artifacts/{PARENT}/{PARENT_FAMILY}/{path}"
    raw = subprocess.check_output(["git", "show", address], cwd=ROOT)
    return json.loads(gzip.decompress(raw) if path.endswith(".gz") else raw)


def calibrate():
    """Check known archived states, the local lift, and companion-lock order."""
    from unittest.mock import patch

    toy = ((0, 1, 2),)
    knots, pairs = template(0, 1, 2, 3)
    gates = paid.GateBook()
    stage, width = toy, 3
    for law, pair in zip(knots, pairs, strict=True):
        step = paid_step(gates, stage, law, width, pair, "calibration")
        require(step["passes"], "A donor-containing template prefix failed its whole-stage gate")
        stage += (law,)
        width += int(max(law) == width)
    real_states = {state for state in range(16) if law_holds(state, toy)}
    require({real_projection(state, 3) for state in range(64) if law_holds(state, stage)} == real_states
            and all(law_holds(lift(state, 0, 1, 3), stage) for state in real_states),
            "The registered toy lost a physical state")
    majority = toy + ((0, 1, 3), (0, 3, 4), (1, 3, 4))
    bad = gates.check(majority)
    require(not bad["passes"] and bad["missing_triple"] == [2, 3, 4]
            and bad["missing_word"] == "011", "The simpler comparand needs its actual payer donor")

    # This injected veto tests selection order, independently of SAT backend behavior.
    class GateVeto:
        def check(self, stage):
            passes = len(stage) != 7 or (0, 2, 4) not in stage
            return {"passes": passes}

    with patch.object(paid, "GateBook", GateVeto):
        vetoed, _ = funded_prefix(((0, 1, 2), (0, 1, 3)), ((0, 1, 4), (0, 2, 4)), ((0, 1), (0, 4)), 0)
    require(not vetoed["passes"] and vetoed["selection"]["companion"] == 2
            and vetoed["first_retained_failure"]["birth"] == 2 and len(vetoed["attempts"]) == 1,
            "A retained failure reopened the already selected donor companion")

    prior = json.loads(read.ARCHIVE_RESULT.read_bytes())["witness"]
    old_base, old_births = read.laws_of(prior["base"]), read.laws_of(prior["births"])
    require(old_births[3] == (0, 9, 27) and old_births[26] == (15, 19, 27)
            and source_cut(old_base, old_births[:27], len(old_base) + 3,
                           (5, 10, 15, 19), ("0111", "1000")) == (None, None),
            "Known archived introducing cut no longer supplies a negative")

    source_archive = archived("source-control/group-0.json.gz")
    growth = archived("later/group-0.json")
    base, births = read.laws_of(source_archive["source"]["base"]), read.laws_of(growth["births"])
    offers = growth["accepted_events"]
    start_time = perf_counter()
    with read.Reader(base) as reader:
        for i, knot in enumerate(births[:35], 1):
            sources = reader.source_candidates(i, knot, base + births[:i], offer=offers[i - 1])
        source, = [row for row in sources if row["quartet"] == [5, 6, 21, 26] and row["starting_index"] == 16]
        founder, = formation(base, births[:35], source, offers[:35])
        require(founder["raw_passes"] and founder["founder_birth"] == 21 and founder["g"] == 32,
                "Known archived introducing source was not recovered")
        reader.select_source(source)
        control = Deep(base, births[:35], source, offers[:35], founder)
        require(control.lock()["passes"] and control.summary["selection"]["companion"] == 29,
                "The archived introducing arm failed to enroll")
        for i in range(36, 45):
            knot = births[i - 1]
            control.advance(knot, offers[i - 1])
            reports = reader.read_later(i, knot, base + births[:i], offer=offers[i - 1])
        loss, = [row for row in reports["losses"] if row["axes"] == [38, 6, 21, 26] and row["word"] == "0010"]
        raw = control.test(loss)
        require(raw["raw_passes"] and raw["J_paid_matched"]
                and all(row["before_lost"] == row["after_sibling_on_same_original"] == 215
                        for row in raw["original_supports"]),
                "Known archived three-cut use or its paid J comparison was lost")
        earlier = paid.Control(base, births[:35], source, offers[:35]).prepare()
        require(not earlier["passes"] and earlier["status"] == "unpayable_retained_birth_before_source",
                "The archival reading's earlier paid failure was not reproduced")
        end = control.test(loss, earlier)
        require(not end["passes"] and end["status"] == "earlier_paid_arms_failed",
                "A standalone paid J comparison became a joint paid claim")
    return {
        "local_lift_states": len(real_states), "one_helper_missing_triple": bad["missing_triple"],
        "one_helper_missing_word": bad["missing_word"],
        "lock_veto_retained_birth": vetoed["first_retained_failure"]["birth"],
        "lock_veto_attempted_companions": [trial["companion"] for trial in vetoed["attempts"]],
        "archive_negative": {"founder_birth": 4, "source_birth": 27, "restored_both": False},
        "archive_raw_positive": {"source_birth": 35, "founder_birth": 21, "use": 44,
                                 "axes": list(raw["axes"]), "target_losses": [raw["word"], raw["complement"]],
                                 "same_input_counts": [row["after_sibling_on_same_original"] for row in raw["original_supports"]],
                                 "J_paid_matched": raw["J_paid_matched"], "joint_paid_passes": end["passes"],
                                 "M_D_status": earlier["status"]},
        "seconds": perf_counter() - start_time,
    }


if __name__ == "__main__":
    print(json.dumps(calibrate(), indent=2))
