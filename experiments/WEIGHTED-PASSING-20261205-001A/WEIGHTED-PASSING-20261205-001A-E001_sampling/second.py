"""Enroll the first actual passing-up and read its next paid use on the same trajectory."""

from copy import copy, deepcopy
from functools import lru_cache
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from subprocess import check_output
from types import SimpleNamespace

from novelty import allowed_after, classify


ROOT = Path(__file__).resolve().parents[3]
M = "GROWN-RECURSION-20261205-001M"
M_CODE = "880a150c711e605a725c035267923d4379689e69"
M_READER = f"experiments/{M}/{M}-E001_continue/reading.py"
ADDED = {"bare_R": "bare_first_use", "fresh_true": "fresh_true_first_use", "fresh_null": "fresh_null_first_use"}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


@lru_cache(maxsize=1)
def native():
    path = ROOT / M_READER
    frozen = check_output(["git", "show", f"{M_CODE}:{M_READER}"], cwd=ROOT)
    require(frozen == path.read_bytes(), "The registered successive signed reader differs from its inherited seal")
    definition = spec_from_file_location("weighted_passing_m_signed_reader", path)
    reader = module_from_spec(definition)
    definition.loader.exec_module(reader)
    return reader


def _keys(row):
    return (row["birth"], tuple(row["knot"]), tuple(row["payer"]), row["holder"], row["holder_birth"],
            row["slot"], tuple(row["axes"]), tuple(sorted(row["words"])))


def _layout_context(reader, selected):
    first = reader.spec
    r_axes, r_signs = tuple(first["axes"]), tuple(first["missing"])
    g, h = first["holder"], selected["holder"]
    current = tuple(selected["axes"])
    require(len(current) == len(set(current)) == 4 and g != h and g in current and h in current
            and g in r_axes and h not in r_axes and sum(v < 27 for v in current) == 2
            and current == r_axes[:selected["slot"]] + (h,) + r_axes[selected["slot"] + 1:],
            "The actual first passing-up does not replace one original distinction and retain the older grown holder")
    earliest = tuple(first["relations"]["omit_D"])
    require(earliest == tuple(first["relations"]["omit_J"]) and all(v < 27 for v in earliest),
            "The original lower and introducing comparisons have different ancestral readings")
    routes = {"bare_first_use": {"axes": current, "holder": h, "birth": selected["birth"]},
              "bare_R": {"axes": r_axes, "holder": g, "birth": reader.start},
              "omit_D": {"axes": earliest, "holder": None}, "omit_J": {"axes": earliest, "holder": None}}
    aligned = {}
    for w in selected["words"]:
        evidence = selected["signed"][w]
        older = evidence["source_R_word"]
        require(older in r_signs and all(evidence["checks"].values()), "The first paid passing-up loses an exact older signed word")
        ancestor = first["aligned"][older]
        require(ancestor["bare_R"] == ancestor["fresh_null"] == older and ancestor["omit_D"] == ancestor["omit_J"],
                "The inherited signed choices are not the fixed R/Q correspondence")
        for label, want in ancestor.items():
            restored = evidence["restorations"][label]
            require(restored["exclusive"] and restored["source_sign"] == want,
                    "The first actual result and its prior R, D or introducing sign differ")
        aligned[w] = {"bare_first_use": w, "bare_R": older, "omit_D": ancestor["omit_D"], "omit_J": ancestor["omit_J"]}
    q_signs = tuple(row["omit_D"] for row in first["aligned"].values())
    comparison = ({"reference": "original_reading", "allowed_words": allowed_after(q_signs)},
                  {"reference": "higher_reading", "allowed_words": allowed_after(r_signs)},
                  {"reference": "first_passing_up", "allowed_words": allowed_after(selected["words"])})
    return earliest, routes, aligned, comparison


class SecondUse:
    """Keep inherited chronology, certified readouts and that branch's native gate book."""

    def __init__(self, reader, enrollment):
        self._reader = reader
        self.enrollment = enrollment
        self.novelty = None

    @property
    def age(self):
        return self._reader.age

    @property
    def stage(self):
        return self._reader.stage

    @property
    def born(self):
        return self._reader.born

    @property
    def decision(self):
        return self._reader.decision

    def menu(self):
        return self._reader.menu()

    def permanent_zero(self):
        """Read irreversible conditions already observed on this branch without opening a menu."""
        reader = self._reader
        if reader.first_paid_failure is not None:
            return {"already_unpaid": list(reader.first_paid_failure["arms"]), "first_paid_failure": reader.first_paid_failure}
        if all(slot in reader.first_lost_slot for slot in reader.slots):
            return {"every_slot_has_an_irrevocable_source_sign_loss": True,
                    "slot_failures": {i: reader.first_lost_slot[i]["failed_signs"] for i in reader.slots}}
        return None

    def observe(self, age, knot, stage, *, offer):
        chosen = self._reader.observe(age, knot, stage, offer=offer)
        if chosen is not None:
            self.novelty = classify(chosen["axes"], allowed_after(chosen["words"]), self.enrollment["ancestral_type_comparison"],
                                    complete_prior_comparison=True, birth=age)
        return chosen

    def receipts(self):
        return self._reader.receipts() | {"first_passing_up_enrollment": self.enrollment, "second_passing_up_novelty": self.novelty}

    def clone(self):
        """Fork current history without sharing mutable counters, ages, arm steps or receipt maps."""
        original = self._reader
        reader = copy(original)
        reader.events = list(original.events)
        reader.born = original.born.copy()
        reader.steps = list(original.steps)
        reader.losses = list(original.losses)
        reader.first_lost_slot = original.first_lost_slot.copy()
        reader.arms = {name: copy(arm) for name, arm in original.arms.items()}
        for name, arm in reader.arms.items():
            arm.steps = list(original.arms[name].steps)
        reader.book = copy(original.book)
        reader.book.proofs = original.book.proofs.copy()
        fork = type(self)(reader, self.enrollment)
        fork.novelty = self.novelty
        return fork


def prepare(base, births, events, first_reader, decision, *, retirement="original_slots"):
    """Enroll only the authenticated first actual primary result of the native J Receiver.

    The default scope replaces either remaining original distinction and retains both
    older grown holders. A frozen design can instead request all four retirements,
    using the H joint old/incoming-holder reversal whenever an older holder leaves.
    In either case the incoming holder must have been introduced after this first use
    and before its own closing write, and occur in the actual closing knot.
    """
    m = native()
    base, births = m.read.laws_of(base), m.read.laws_of(births)
    events = tuple(events)
    age = len(births)
    stage = base + births
    require(set(v for law in base for v in law) == set(range(27)) and age > first_reader.start
            and stage == first_reader.stage and age == len(events) == first_reader.age == decision["birth"]
            and first_reader.decision is not None and _keys(first_reader.decision) == _keys(decision),
            "The second phase needs the current first qualifying actual accepted result and its full real history")
    first = next((r for r in first_reader.losses if r["complete"]), None)
    require(first is not None and _keys(first) == _keys(decision) and first["all_paid"],
            "The chosen first passing-up is absent, later, or unpaid")
    event = events[-1]
    require(type(event["raw_draw"]) is int and event["raw_draw"] > 0 and event.get("drawn", True) is not False
            and event.get("origin") != "licensed_alternate", "An unoffered write cannot enroll the same trajectory")
    payer = m.engine.source.validate_accepted(stage[:-1], births[-1], stage, event, age)
    intro = decision["holder_birth"]
    require(first_reader.start < intro < age, "The first passing-up holder did not already grow after the higher mark")
    intro_stage = stage[:len(base) + intro]
    intro_offer = events[intro - 1]
    m.engine.source.validate_accepted(intro_stage[:-1], intro_stage[-1], intro_stage, intro_offer, intro)
    require(payer == tuple(decision["payer"]) and births[-1] == tuple(decision["knot"])
            and decision["holder"] == intro_offer["third"] == intro_stage[-1][-1] == m.engine.source.width(intro_stage[:-1])
            and all(arm.first_failure is None for arm in first_reader.arms.values()),
            "A selected payer, real introducing birth or inherited paid role differs from the actual tape")
    original_axes, routes, aligned_words, comparisons = _layout_context(first_reader, first)
    cuts = {role: tuple(indices) for role, indices in first_reader.cuts.items()}
    inherited_paid = {role: arm.export() for role, arm in first_reader.arms.items()}
    require(set(inherited_paid) == set(cuts) and not set(ADDED.values()) & cuts.keys()
            and len(cuts["omit_D"]) == 1 and 0 <= cuts["omit_D"][0] < len(base)
            and cuts["fresh_null"] == cuts["bare_R"] == (len(base) + first_reader.start - 1,),
            "The registered fixed lower, higher and initial omission histories changed")
    before = stage[:-1]
    context = SimpleNamespace(stage=before, width=m.engine.source.width(before), pairs=m.prior.held(before), Q=original_axes, cuts=cuts)
    prepared = m.prior.local_fork(context, births[-1], payer, first, m.sat.gate_book(), full=True)
    axes = tuple(first["axes"])
    originals = tuple(i for i, name in enumerate(axes) if name < 27)
    scopes = {"original_slots": originals, "all_slots": tuple(range(4))}
    require(retirement in scopes, "The continuation has no declared retirement scope")
    eligible = scopes[retirement]
    enrollment = {"marked_first_use": deepcopy(decision), "exact_actual_offer": deepcopy(event),
                  "original_lower_index": cuts["omit_D"][0], "original_lower_knot": base[cuts["omit_D"][0]],
                  "earliest_source_axes": original_axes, "routes": routes, "alignment": aligned_words,
                  "ancestral_type_comparison": comparisons, "first_local_payment": prepared,
                  "first_passing_up_novelty": classify(axes, allowed_after(first["words"]), comparisons[:2],
                                                      complete_prior_comparison=True, birth=age),
                  "retirement_scope": retirement, "eligible_retirement_slots": eligible,
                  "eligible_retirement_names": tuple(axes[i] for i in eligible),
                  "incoming_holder": "actual introduction strictly after first use and before the closing offer",
                  "stage_sha256": m.sat.stamp(stage)}
    if not prepared["passes"]:
        return {"passes": False, "status": "first_use_cannot_enroll", "enrollment": enrollment, "reader": None}
    position = len(stage) - 1
    cuts.update({ADDED["bare_R"]: (position,), ADDED["fresh_true"]: (), ADDED["fresh_null"]: (position,)})
    inherited_paid.update({ADDED[k]: v for k, v in prepared["layouts"].items()})
    origin = {"birth": age, "phase": m.RUNGS[2], "base": base, "births": births, "events": events, "stage": stage,
              "stage_sha256": enrollment["stage_sha256"], "mark": first, "axes": axes, "words": tuple(first["words"]),
              "youngest": first["holder"], "root_Q": original_axes, "original_basis": tuple(range(27)),
              "routes": routes, "alignment": aligned_words, "neutral_roles": {"fresh_null": "bare_R", ADDED["fresh_null"]: ADDED["bare_R"]},
              "context_role": first_reader.cuts, "cuts": cuts, "layouts": inherited_paid,
              "past_all_exact": getattr(first_reader, "past_all_exact", None), "ancestry_payment_exception": None}
    chronological = m.Reader(origin)
    chronological.slots = eligible
    return {"passes": True, "status": "enrolled_second_use", "enrollment": enrollment,
            "reader": SecondUse(chronological, enrollment)}
