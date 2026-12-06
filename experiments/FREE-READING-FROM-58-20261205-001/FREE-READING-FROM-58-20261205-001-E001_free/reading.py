"""Read the fixed birth-58 comparison at each accepted birth of a new continuation."""

from contextlib import ExitStack
from copy import deepcopy
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from subprocess import check_output


ROOT = Path(__file__).resolve().parents[3]
OLD = "FREE-FROM-BIRTH-24-20261205-001"
METHOD = "ONE-READING-AFTER-46-20261205-001"
OLD_SEAL = "0408e5ca0902bee45e9ebd83af0bdee48f8135af"
METHOD_SEAL = "cbc4bea80e9ab4d0e4f4deaca4ac8e6234efa93d"
TAPE = f"artifacts/{OLD}/{OLD}-E001_free/streams/stream-6/N.json"
PREPARATION = f"research/{METHOD}/source58/result.json"
MARK, ANCESTRAL_K, G = 58, 46, 44
R, Q = (3, 4, G, 25), (3, 4, 18, 25)
WORDS = ("0110", "1001")
LAW, PAYER = (6, 15, G), (6, 15)
STAGE_SHA256 = "712d99bc2925968fca1e04cba39224b4024c3158a4975f31645f1df57c70f00f"


def sealed(seal, path):
    raw = check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)
    return raw, {"seal": seal, "path": path, "sha256": sha256(raw).hexdigest()}


def inherited(name, ticket, seal):
    path = f"experiments/{ticket}/{ticket}-E001_free/reading.py"
    raw, reference = sealed(seal, path)
    file = ROOT / path
    if file.read_bytes() != raw:
        raise ValueError(f"The inherited reader differs from its sealed version: {path}")
    spec = spec_from_file_location(name, file)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, reference


engine, ENGINE_REFERENCE = inherited("b387_signed_reader", METHOD, METHOD_SEAL)
ancestor, ANCESTOR_REFERENCE = inherited("b387_inherited_chronology", OLD, OLD_SEAL)
read, require, transfer = engine.read, engine.require, ancestor.transfer
GOVERNING_SEVEN = engine.PRIMARY
OLDER_DIAGNOSTICS = engine.DIAGNOSTIC
ALL_ELEVEN = (*GOVERNING_SEVEN, *OLDER_DIAGNOSTICS)


@cache
def _archived_prefix():
    donor, formation, references = ancestor._closed_prefix()
    raw, reference = sealed(OLD_SEAL, TAPE)
    text = raw.decode("ascii")
    offset = len(formation["births"])
    array_prefix = transfer.prior.array_prefix
    suffix = array_prefix(text, "births", MARK - offset)
    suffix_events = array_prefix(text, "accepted_events", MARK - offset)
    base = read.laws_of(donor["base"])
    births = read.laws_of(formation["births"] + suffix)
    events = tuple(formation["accepted_events"] + suffix_events)
    require(len(births) == len(events) == MARK and read.stamp(base + births) == STAGE_SHA256
            and births[-1] == LAW and tuple(events[-1]["held_pair"]) == PAYER and events[-1]["third"] == G,
            "The sealed physical prefix does not end at the fixed birth-58 comparison")
    return base, births, events, (*references, reference, ENGINE_REFERENCE, ANCESTOR_REFERENCE)


def archived_prefix():
    """Retrieve just the immutable inputs through 58 for provenance and replay."""
    base, births, events, references = _archived_prefix()
    return {"base": base, "births": births, "events": deepcopy(events), "stage": base + births,
            "references": deepcopy(references)}


def _confirmed_prefix(base, births, events):
    old_base, old_births, old_events, _ = _archived_prefix()
    require(read.laws_of(base) == old_base and read.laws_of(births) == old_births and len(events) == MARK,
            "The supplied fork differs from the sealed physical history through birth 58")
    ancestor._event_contract(events, old_events)


def _states(stage, axes, width):
    with ExitStack() as stack:
        solver = read.Projection(stack, stage, (1 << width) - 1)
        return tuple(read.listed(read.table_mask(solver.table(axes))))


def _role_records(stage, cuts, rosters):
    names = {"physical": "actual physical history", "bare_K": "literal omission of marked birth 58",
             "fresh_true": "birth 58 retained with the matched fresh pair",
             "fresh_null": "birth 58 replaced by the matched private knot",
             "requested_intact": "matched intact partner of the selected lower request",
             "omit_D": "paid lower omission with selected request",
             "omit_J": "paid omission of the birth introducing distinction 28",
             "intact": "unmodified older paid reference", "omit_M": "older source omission",
             "omit_K": "older repeat omission at birth 46", "omit_M_K": "older source and repeat omission"}
    return {name: {"role": names[name], "governing_seven": name in GOVERNING_SEVEN,
                   "required_for_all_eleven_stop": True,
                   "older_mediation_diagnostic": name in OLDER_DIAGNOSTICS,
                   "omitted_ordered_indices": cuts[name], "omitted_physical_knots": tuple(stage[i] for i in cuts[name]),
                   "same_fork_roster_and_map_as": [other for other in ALL_ELEVEN if other != name and
                                                   all(rosters[other][k] == rosters[name][k]
                                                       for k in ("roster", "shifts", "private_bits"))]}
            for name in ALL_ELEVEN}


@cache
def _fixed_origin():
    base, births, events, refs = _archived_prefix()
    inherited_state = ancestor.start(base, births[:ancestor.M], events[:ancestor.M])
    stage = inherited_state.stage
    for age, (law, offer) in enumerate(zip(births[ancestor.M:], events[ancestor.M:], strict=True), ancestor.M + 1):
        stage += (law,)
        inherited_state.observe(age, law, stage, offer=offer)
    request = inherited_state.request_seen
    require(inherited_state.stage == stage == base + births and inherited_state.K["birth"] == ANCESTRAL_K
            and inherited_state.N is None and request["birth"] == 26 and tuple(request["payer"]) == (13, 21)
            and request["both_shadows_paid_actual"], "The inherited repeat or first lower-payment request changed")
    offer = events[-1]
    configuration = inherited_state._new_source(MARK, LAW, PAYER, G, G, 2, R, WORDS)
    raw, preparation_ref = sealed(METHOD_SEAL, PREPARATION)
    preparation = json.loads(raw)["evidence"]
    require(json.loads(json.dumps(configuration)) == preparation["source"] and tuple(configuration["Q"]) == Q,
            "The marked and older readings differ from the sealed preparation")
    payments, shadows = inherited_state._at_N_payments(MARK)
    require(payments["passes"], "An ancestral arm did not use the physical pair at birth 58")
    local = transfer.prepare_local(base, births, configuration, offer)
    require(local["passes"] and json.loads(json.dumps(local["selection"])) == preparation["preparation"],
            "The matched comparison did not reproduce its sealed first legal fresh pair")
    arms = {"physical": engine.Arm("physical", stage, (), ()).export(),
            **{name: arm.export() for name, arm in inherited_state._paid_layouts(shadows).items()},
            **local["layouts"]}
    cuts = transfer.cut_indices(base, configuration)
    cuts["requested_intact"] = ()
    # The inherited generic scorer uses bare_K for omission of its immediate mark.
    arms["bare_K"] = arms.pop("omit_51")
    cuts["bare_K"] = cuts.pop("omit_51")
    require(len(ALL_ELEVEN) == 11 and set(arms) == set(cuts) == set(ALL_ELEVEN), "One of the fixed eleven arms is missing")
    arms = {name: arms[name] for name in ALL_ELEVEN}
    book = engine.source.old_gates.GateBook()
    for name, layout in arms.items():
        arm = engine.Arm(name, layout["roster"], layout["shifts"], layout["private_bits"])
        literal = engine.source.paired.erased(stage, cuts[name])
        layout["gate_at_fork"] = book.check(arm.stage)
        layout["projection_at_fork"] = transfer.layout_proof(arm, stage, literal)
        require(layout["gate_at_fork"]["passes"], "A fixed arm is unlawful at birth 58")
    width = configuration["width"]
    before, after = _states(stage[:-1], R, width), _states(stage, R, width)
    require((before, after) == (tuple(preparation["real_R_words"]["before"]), tuple(preparation["real_R_words"]["after"])),
            "The exact marked relation differs from its known 16-to-14 change")
    canonical = transfer.score.native.verified(after, 2)
    require(canonical["is_knot"], "The marked relation fails the finite knot test")
    return {"birth": MARK, "stage": stage, "configuration": configuration, "cuts": cuts, "paid": arms,
            "primary_paid": ALL_ELEVEN, "source_references": (*refs, preparation_ref),
            "control_roles": _role_records(stage, cuts, arms), "actual_mark_offer": offer,
            "local_preparation": {"selection": local["selection"], "attempts": local["attempts"],
                                  "eligible_count": local["eligible_count"]},
            "inherited_D_request": request, "inherited_paid_at_mark": payments,
            "R_words_at_mark": {"before": before, "after": after, "canonical": canonical}}


class Reader(engine.Reader):
    """Use the inherited signed checks and require all eleven exact-payer histories."""

    def __init__(self, origin):
        require(set(origin["paid"]) == set(origin["primary_paid"]) == set(ALL_ELEVEN),
                "The all-eleven reader needs every fixed exact-payer arm")
        super().__init__(origin)
        self.control_roles = deepcopy(origin.get("control_roles", {}))
        self.counts.update(dict.fromkeys(("all_eleven_paid_births", "governing_seven_paid_births", "governing_seven_paid_and_source_sign_births",
                                           "governing_seven_complete", "governing_seven_only_complete"), 0))
        self.sign_counts.update(dict.fromkeys(("all_eleven_paid", "governing_seven_paid", "governing_seven_complete",
                                               "governing_seven_only_complete"), 0))
        for slot in self.fork["slots"].values():
            sectors = slot["source_sectors"]
            lower = set(sectors["omit_D"]["retained_patterns"])
            introducing = set(sectors["omit_J"]["retained_patterns"])
            slot["common_patterns_by_immediate_sign"] = {
                word: sorted(set(sectors["bare_K"]["by_sign"][word]) & set(sectors["fresh_null"]["by_sign"][word])
                             & lower & introducing) for word in self.settings["R_words"]}

    def _score(self, birth, before, after, law, payer, panel, canonical, previous, current, solver, common_paid):
        result = super()._score(birth, before, after, law, payer, panel, canonical, previous, current, solver, common_paid)
        seven = all(current["paid"][name] is not None for name in GOVERNING_SEVEN)
        for sign in result["signed"].values():
            gates = sign["gates"]
            complete = gates["pure_logical"] and seven
            gates.update(governing_seven_paid=seven, all_eleven_paid=common_paid,
                         governing_seven_complete=complete, governing_seven_only_complete=complete and not common_paid)
            self.sign_counts.update(governing_seven_paid=seven, all_eleven_paid=common_paid, governing_seven_complete=complete,
                                    governing_seven_only_complete=complete and not common_paid)
        complete = result["gates"]["pure_logical"] and seven
        result["gates"].update(governing_seven_paid=seven, all_eleven_paid=common_paid,
                               governing_seven_complete=complete, governing_seven_only_complete=complete and not common_paid)
        self.counts.update(governing_seven_complete=complete, governing_seven_only_complete=complete and not common_paid)
        return result

    def observe(self, birth, knot, full_stage_after, *, offer):
        source_before = self.source_before
        decision = super().observe(birth, knot, full_stage_after, offer=offer)
        seven = all(self.steps[-1]["arms"][name]["passes"] for name in GOVERNING_SEVEN)
        prefix = self.panel_prefixes[-1]
        prefix.update(source_signs_open_before=source_before, governing_seven_paid=seven,
                      all_eleven_paid=prefix["all_primary_paid"])
        self.counts.update(all_eleven_paid_births=prefix["all_eleven_paid"], governing_seven_paid_births=seven,
                           governing_seven_paid_and_source_sign_births=seven and all(prefix["source_signs_open"].values()))
        if decision is not None:
            require(seven, "The all-eleven stop passed without the governing seven")
            decision.update(governing_seven_paid=True, all_eleven_paid=True)
        return decision

    def receipts(self):
        result = super().receipts()
        result.update(governing_seven_roles=GOVERNING_SEVEN, older_mediation_diagnostic_roles=OLDER_DIAGNOSTICS,
                      control_roles=deepcopy(self.control_roles))
        return result


def start(base, births, events):
    """Authenticate all 58 physical events and attach the frozen control rosters."""
    _confirmed_prefix(base, births, events)
    return Reader(_fixed_origin())


def fork_certificate():
    """Expose the fixed source, exact name maps, overlap and all funded roles at 58."""
    origin = _fixed_origin()
    reader = Reader(origin)
    return deepcopy({key: value for key, value in origin.items() if key != "stage"} | {
        "fork_stage_sha256": reader.fork_stage_sha256, "overlap": reader.fork,
        "governing_seven": GOVERNING_SEVEN, "all_eleven": ALL_ELEVEN, "new_draws": 0})
