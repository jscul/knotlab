"""Read direct uses of the fixed birth-46 relation on the actual chronological tape."""

from collections import Counter
from contextlib import ExitStack
from copy import deepcopy
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
from subprocess import check_output


ROOT = Path(__file__).resolve().parents[3]
PRIOR = "FREE-FROM-BIRTH-24-20261205-001"
CLOSURE = "0408e5ca0902bee45e9ebd83af0bdee48f8135af"
ARCHIVE = f"artifacts/{PRIOR}/{PRIOR}-E001_free/streams/stream-6"
MARK, G, SLOTS = 46, 29, (0, 1, 3)
STAGE_SHA256 = "559a2caaec74abb867b9374a4ae2b321952e80febce3a52e37a8deb88ee9d1c1"
PRIMARY = ("physical", "bare_K", "fresh_true", "fresh_null", "requested_intact", "omit_D", "omit_J")
DIAGNOSTIC = ("intact", "omit_M", "omit_K", "omit_M_K")
TRIPLES = tuple("".join(bits) for bits in product("01", repeat=3))
EVENT_FIELDS = ("birth", "raw_draw", "held_pair", "third", "knot", "verdict", "gate_reason", "payer_roster_indices", "stage_sha256")
SIGNED_GATES = ("all_intact_siblings", "immediate_only_R", "shared_original", "fixed_h_switch",
                "all_intact_completions_force_retained_flip", "lower_only_Q", "introducing_only_Q", "older_both_only_Q",
                "both_mediation_families", "pure_logical", "local_paid", "older_paid", "primary_paid")
TALLY_KEYS = ("physical_births", "paid_births", "watched_holder_births", "viable_source_sign_births",
              "paid_and_source_sign_births", "panels", "changed", "exact", "primary", *SIGNED_GATES)


def sealed_earlier(name, file):
    path = ROOT / file
    raw = check_output(["git", "show", f"{CLOSURE}:{file}"], cwd=ROOT)
    if path.read_bytes() != raw:
        raise ValueError(f"The inherited implementation differs from its closed record: {file}")
    spec = spec_from_file_location(name, path)
    result = module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


older = sealed_earlier("after46_matched_prefix", f"research/{PRIOR}/repeat_reading/check.py")
source, transfer, read, require, Arm = older.source, older.transfer, older.read, older.require, older.Arm


@cache
def _sealed_prefix():
    donor, formation, references = older.reading._closed_prefix()
    repeat, trace = source.request.recorded(CLOSURE, f"{ARCHIVE}/K.json")
    base = read.laws_of(donor["base"])
    births = read.laws_of(formation["births"] + repeat["births"])
    events = tuple(formation["accepted_events"] + repeat["accepted_events"])
    require(len(births) == len(events) == MARK and repeat["terminal_absolute_birth"] == MARK
            and repeat["group"] == 6 and repeat["stage_sha256"] == read.stamp(base + births) == STAGE_SHA256
            and tuple(events[-1]["held_pair"]) == older.PAYER and events[-1]["third"] == older.THIRD,
            "The sealed starting stage is not the recorded seventh continuation through birth 46")
    return base, births, events, (*references, trace)


def _confirmed_prefix(base, births, events):
    expected_base, expected_births, expected_events, references = _sealed_prefix()
    base, births, events = read.laws_of(base), read.laws_of(births), tuple(events)
    require(base == expected_base and births == expected_births and len(events) == MARK,
            "The reader must start on the fixed source through birth 46")
    for received, expected in zip(events, expected_events, strict=True):
        require(all(received[key] == expected[key] or (isinstance(received[key], (tuple, list))
                    and tuple(received[key]) == tuple(expected[key])) for key in EVENT_FIELDS)
                and received.get("absolute_birth", received["birth"]) == expected["birth"],
                "An archived offer or its actual payer has changed")
    return base, births, events, references


def _fixed_origin(base, births, events):
    base, births, events, references = _confirmed_prefix(base, births, events)
    inherited = source.Source.replay(base, births, events, prepare_local=transfer.prepare_local)
    require(inherited.K is not None and inherited.K["birth"] == MARK and inherited.N is None
            and inherited.M["birth"] == older.reading.M and inherited.founder["founder_birth"] == older.reading.J
            and tuple(inherited.M["Q"]) == older.Q and inherited.M["D_index"] == older.reading.D_INDEX,
            "The first source, introducing comparison or actual repeat differs")
    request = inherited.request_seen
    require(request and request["birth"] == 26 and request["payer"] == (13, 21) and request["both_shadows_paid_actual"],
            "The archived lower-payment request no longer selects its matched pair")
    shadows = inherited.shadows[request["payer"]]
    historical = inherited._paid_layouts(shadows)
    require(set(historical) == {*DIAGNOSTIC, "omit_D", "omit_J", "requested_intact"}, "The inherited rosters differ")
    m, k, j = (len(base) + age - 1 for age in (older.reading.M, MARK, older.reading.J))
    cuts = {"physical": (), "bare_K": (k,), "fresh_true": (), "fresh_null": (k,), "intact": (),
            "omit_M": (m,), "omit_K": (k,), "omit_M_K": (m, k), "requested_intact": (),
            "omit_D": (older.reading.D_INDEX,), "omit_J": (j,)}
    stage = base + births
    book = source.old_gates.GateBook()
    local, _, setup = older.prepare_repeat(stage[:-1], stage, book)
    previous, previous_ref = source.request.recorded(CLOSURE, f"research/{PRIOR}/repeat_reading/result.json.gz")
    require(json.loads(json.dumps(setup["choice"])) == previous["matched_preparation"]["choice"],
            "The local 46 comparison chose a different prepared pair")
    arms = {**local, **historical}
    chronology = inherited.switches.steps[-1]["arms"]
    genuinely_paid = all(chronology[name].get("actual_pair_used") for name in ("keep_M_K", "omit_M", "omit_J"))
    require(genuinely_paid and all(source.Source._shadow_step(arm, MARK)["drawn_used"] for arm in shadows.values()),
            "An inherited source reference used a different payer on the mark")
    paid = {name: {**arm.export(), "gate_at_fork": book.check(arm.stage),
                   "projection_at_fork": transfer.layout_proof(arm, stage, source.paired.erased(stage, cuts[name]))}
            for name, arm in arms.items()}
    require(all(row["gate_at_fork"]["passes"] for row in paid.values()), "An enrolled branch is not lawful at the fork")
    return {"birth": MARK, "stage": stage, "cuts": cuts, "paid": paid, "configuration": dict(older.CONFIG),
            "support_roles": {"immediate": ("bare_K", "fresh_null"), "older": ("omit_D", "omit_J")},
            "primary_paid": PRIMARY, "diagnostic_paid": DIAGNOSTIC, "source_references": (*references, previous_ref),
            "source_preparation": setup, "inherited_D_request": request, "actual_mark_offer": events[-1],
            "inherited_paid_at_mark": chronology}


@cache
def _archive_origin():
    base, births, events, _ = _sealed_prefix()
    return _fixed_origin(base, births, events)


def forks_by_sign(snapshot, settings):
    """Query the retained triples on each signed source sector and its paid lift."""
    n = snapshot["width"]
    r, q = tuple(settings["R"]), tuple(settings["Q"])
    recipes = {"bare_K": (r, settings["R_words"]), "fresh_null": (r, settings["R_words"]),
               "omit_D": (q, settings["Q_words"]), "omit_J": (q, settings["Q_words"])}
    output = {}
    for slot in SLOTS:
        retained = r[:slot] + r[slot + 1:]
        detail, masks = {}, {}
        for label, (axes, word_pair) in recipes.items():
            layout, record = snapshot["maps"][label], snapshot["paid"][label]
            arm = Arm(label, record, layout["shifts"], layout["private_bits"]) if record is not None else None
            signed, possible = {}, set()
            with ExitStack() as stack:
                native = read.Projection(stack, snapshot["raw"][label], (1 << n) - 1)
                paid = read.Projection(stack, record, (1 << (n + len(arm.private_bits))) - 1) if arm else None
                for sign in word_pair:
                    rows = signed.setdefault(sign, {})
                    for pattern in TRIPLES:
                        state = native.read_units(read.literals(axes, sign) + read.literals(retained, pattern))
                        if paid is not None:
                            copy = paid.read_units(read.literals(arm.names(axes), sign) + read.literals(arm.names(retained), pattern))
                            require((state is None) == (copy is None), "The paid fork sign changes one retained reading")
                        if state is None:
                            continue
                        possible.add(pattern)
                        rows[pattern] = {"real_state": hex(state), "original_input": hex(state & read.ORIGINAL_MASK),
                                         "paid_state": hex(copy) if paid is not None else None}
            detail[label] = {"source_axes": axes, "by_sign": signed, "retained_patterns": sorted(possible),
                             "paid_at_fork": arm is not None}
            masks[label] = possible
        common = set.intersection(*masks.values())
        output[slot] = {"retained_names": retained, "source_sectors": detail, "common_retained_patterns": sorted(common)}
    return {"slots": output, "any_primary_overlap": any(slot["common_retained_patterns"] for slot in output.values())}


def snapshot(stage, arms, cuts):
    raw = {name: source.paired.erased(stage, cuts[name]) for name in arms}
    return {"width": source.width(stage), "raw": raw,
            "paid": {name: arm.stage if arm.first_failure is None else None for name, arm in arms.items()},
            "maps": {name: {"shifts": arm.shifts, "private_bits": arm.private_bits,
                            "private_names": tuple(v for v, _, _ in arm.private_bits)} for name, arm in arms.items()},
            "omissions": {name: tuple(stage[i] for i in cuts[name]) for name in arms}}


def _arms(layouts):
    return {name: Arm(name, row["roster"], row["shifts"], row["private_bits"]) for name, row in layouts.items()}


def fork_certificate():
    """Return the signed necessary-condition certificate for the frozen birth-46 source."""
    origin = _archive_origin()
    stage = origin["stage"]
    overlap = forks_by_sign(snapshot(stage, _arms(origin["paid"]), origin["cuts"]), origin["configuration"])
    require(not overlap["any_primary_overlap"], "The sealed old-name fork projections disagree")
    return {"fixed_birth": MARK, "stage_sha256": read.stamp(stage), "source_references": origin["source_references"],
            "configuration": origin["configuration"], "paid_primary": PRIMARY, "paid_diagnostics": DIAGNOSTIC,
            "reachable_rosters": {name: row["gate_at_fork"] for name, row in origin["paid"].items()},
            "local_preparation": origin["source_preparation"]["choice"], "the_actual_mark": origin["actual_mark_offer"],
            "inherited_D_request": origin["inherited_D_request"], "overlap": overlap, "fresh_offers": 0}


def original_models(stage, axes, word, n):
    """One complete physical witness per distinct assignment of all 27 originals."""
    models = {}
    with ExitStack() as stack:
        solver = read.Projection(stack, stage, (1 << n) - 1)
        while (solution := solver.read(axes, word)) is not None:
            original = solution & read.ORIGINAL_MASK
            require(original not in models, "A restoring input was counted twice")
            models[original] = solution
            solver.sat.add_clause([-v for v in read.literals(read.ORIGINALS, read.bits(original, read.ORIGINALS))])
    return models


def switched_originals(restored, intact, target, slot, word, g, n, *, true=None, null=None):
    """Read all intact (retained holder, new holder) options for each restoring original."""
    h = target[slot]
    old_g, old_h = word[2], word[slot]
    flipped_g = old_g.translate(read.FLIP)
    rows, counts = [], Counter()
    for original, witness in sorted(restored.items()):
        units = read.literals(read.ORIGINALS, read.bits(original, read.ORIGINALS))
        options = {}
        for bits in ("00", "01", "10", "11"):
            state = intact.read_units(units + read.literals((g, h), bits))
            if state is not None:
                require((state & read.ORIGINAL_MASK) == original, "An intact witness changes the complete original input")
                options[bits] = hex(state)
        require(old_g + old_h not in options, "A complete original still admits the lost target word intact")
        shared = bool(options)
        same_h = flipped_g + old_h in options
        all_flip = shared and all(bits[0] == flipped_g for bits in options)
        counts.update(shared_original=shared, same_original_and_h_forces_g_flip=same_h,
                      all_intact_completions_force_g_flip=all_flip, same_h_and_all_intact_force_g_flip=(same_h and all_flip))
        result = {"original_input": hex(original), "restoration": hex(witness), "intact_options_g_then_h": options,
                  "shared_original": shared, "same_original_and_h_forces_g_flip": same_h,
                  "all_intact_completions_force_g_flip": all_flip}
        same_h_state = int(options[flipped_g + old_h], 16) if same_h else None
        for label, arm, physical in (("matched_null_lift", null, witness), ("matched_true_lift", true, same_h_state)):
            if arm is None or physical is None:
                continue
            paid = arm.lift(physical)
            require(read.bits(paid, arm.names(range(n))) == read.bits(physical, range(n))
                    and transfer.deep.law_holds(paid, arm.stage), "A fixed-original example fails its paid lift")
            result[label] = hex(paid)
        rows.append(result)
    return {"restored_originals": len(restored), "counts": dict(counts), "rows": rows}


def source_available(stage, settings, cuts):
    recipes = {"bare_K": (settings["R"], settings["R_words"]), "omit_D": (settings["Q"], settings["Q_words"]),
               "omit_J": (settings["Q"], settings["Q_words"])}
    available = {}
    names = (1 << source.width(stage)) - 1
    with ExitStack() as stack:
        for label, (axes, words) in recipes.items():
            solver = read.Projection(stack, source.paired.erased(stage, cuts[label]), names)
            available[label] = [word for word in words if solver.read(axes, word) is not None]
            require(len(available[label]) in (0, 2), "One complement ceased to be possible by itself")
    return available


class Reader:
    """Advance physical and paid roles on the same events and keep every reached reading."""

    def __init__(self, origin):
        self.stage, self.age = read.laws_of(origin["stage"]), origin["birth"]
        self.settings = deepcopy(origin["configuration"])
        self.r = tuple(self.settings["R"])
        self.g = self.r[2]
        self.cuts = {name: tuple(cut) for name, cut in origin["cuts"].items()}
        self.primary_paid = tuple(origin["primary_paid"])
        self.arms = _arms(origin["paid"])
        require({"physical", "bare_K", "fresh_true", "fresh_null", "omit_D", "omit_J"} <= self.arms.keys()
                and set(self.primary_paid) <= self.arms.keys(), "The reader needs the fixed true and omission histories")
        self.fork = forks_by_sign(snapshot(self.stage, self.arms, self.cuts), self.settings)
        self.book = source.old_gates.GateBook()
        self.paid_initial = {name: read.stamp(arm.stage) for name, arm in self.arms.items()}
        self.fork_stage_sha256 = read.stamp(self.stage)
        self.references = origin.get("source_references", ())
        self.start = self.age
        self.born, self.steps, self.losses, self.panel_prefixes = {}, [], [], []
        self.decision = None
        self.counts, self.sign_counts = Counter(dict.fromkeys(TALLY_KEYS, 0)), Counter(dict.fromkeys(SIGNED_GATES, 0))
        self.first_source_closure = {}
        self.source_before = source_available(self.stage, self.settings, self.cuts)

    def _pay(self, age, law, payer):
        width = source.width(self.stage)
        results = {}
        for name, arm in self.arms.items():
            row = arm.retain(self.book, age, law, payer, width, require_drawn=True)
            if row is None:
                row = {"passes": False, "reason": "already_stopped", "first_failure": arm.first_failure}
            else:
                require(row["passes"] == row["drawn_used"] and row["required_payer"] == arm.names(payer),
                        "A retained comparison substituted a different actual payer")
            results[name] = row
        return results

    def observe(self, birth, knot, full_stage_after, *, offer):
        """Use an absolute accepted birth and return the first complete decision at that birth."""
        require(birth == self.age + 1 and self.decision is None, "The reader skipped an accepted birth or continued past a stop")
        before, law, after = self.stage, tuple(knot), read.laws_of(full_stage_after)
        payer = source.validate_accepted(before, law, after, offer, birth)
        previous = snapshot(before, self.arms, self.cuts)
        paid = self._pay(birth, law, payer)
        require(paid["physical"]["passes"] and paid["physical"]["gate"]["ordered_stage_sha256"] == offer["stage_sha256"],
                "The actual accepted write does not reproduce its whole-stage check")
        self.steps.append({"birth": birth, "knot": law, "payer": payer, "arms": paid})
        self.stage, self.age = after, birth
        current = snapshot(after, self.arms, self.cuts)
        old_n, n = previous["width"], current["width"]
        if n != old_n:
            require(n == old_n + 1, "The fresh name clock skipped a real distinction")
            self.born[old_n] = birth
        holders = sorted(h for h in law if h in self.born and self.born[h] < birth)
        common_paid = all(paid[name]["passes"] for name in self.primary_paid)
        available = source_available(after, self.settings, self.cuts)
        for label, words in available.items():
            require(set(words) <= set(self.source_before[label]), "A new knot reopened a forbidden source sector")
            if not words:
                self.first_source_closure.setdefault(label, birth)
        self.source_before = available
        self.counts.update(physical_births=1, paid_births=common_paid, watched_holder_births=bool(holders),
                           viable_source_sign_births=all(available.values()),
                           paid_and_source_sign_births=(common_paid and all(available.values())))
        panels, governing = self._read_birth(birth, before, law, after, payer, holders, previous, current, common_paid)
        self.panel_prefixes.append({"birth": birth, "knot": law, "payer": payer, "eligible_holders": holders,
                                    "source_signs_open": available, "all_primary_paid": common_paid, "panels": panels})
        self.decision = governing
        return governing

    def _read_birth(self, birth, before, law, after, payer, holders, previous, current, common_paid):
        panels, winner = [], None
        if not holders:
            return panels, winner
        n = current["width"]
        with ExitStack() as stack:
            pre = read.Projection(stack, before, (1 << previous["width"]) - 1)
            post = read.Projection(stack, after, (1 << n) - 1)
            for holder in holders:
                for slot in SLOTS:
                    axes = (*self.r[:slot], holder, *self.r[slot + 1:])
                    left = pre.table(axes)
                    old = read.table_mask(left)
                    new = read.table_mask(post.table(axes, prior=left, new_mask=read.law_mask(law)))
                    require(new & ~old == 0, "A retained write creates a new old-name word")
                    lost = tuple(read.listed(old ^ new))
                    exact = old == read.FULL and new.bit_count() == 14
                    panel = {"holder": holder, "holder_birth": self.born[holder], "slot": slot, "axes": axes,
                             "before_mask": old, "after_mask": new, "words_lost": lost, "exact_16_to_14": exact}
                    panels.append(panel)
                    self.counts.update(panels=1, changed=bool(lost), exact=exact)
                    if not exact:
                        continue
                    require(len(lost) == 2 and lost[0].translate(read.FLIP) == lost[1], "The new missing words do not complement")
                    canonical = transfer.score.native.verified(tuple(read.listed(new)), slot)
                    require(canonical["is_knot"], "The measured 14-word relation fails the finite reading")
                    detail = self._score(birth, before, after, law, payer, panel, canonical, previous, current, post, common_paid)
                    self.losses.append(detail)
                    if detail["primary"] and winner is None:
                        winner = {key: detail[key] for key in ("birth", "knot", "payer", "axes", "holder", "holder_birth", "slot", "words")}
        return panels, winner

    def _score(self, birth, before, after, law, payer, panel, canonical, previous, current, solver, common_paid):
        axes, slot, words = panel["axes"], panel["slot"], panel["words_lost"]
        n, signed = current["width"], {}
        tables = {"before": transfer.signed_tables(previous, axes, words, self.settings),
                  "after": transfer.signed_tables(current, axes, words, self.settings)}
        end = tables["after"]
        paid_local = all(end[name]["paid_reached"] for name in ("bare_K", "fresh_true", "fresh_null"))
        paid_older = all(end[name]["paid_reached"] for name in ("requested_intact", "omit_D", "omit_J"))
        reaching = {name: self.arms[name] for name in ("fresh_true", "fresh_null", "omit_D", "omit_J") if end[name]["paid_reached"]}
        for name, arm in reaching.items():
            transfer.layout_proof(arm, after, current["raw"][name])

        def classes(cohort):
            return [(row["original_input"], row["class"]) for row in cohort["rows"]]

        for word in words:
            siblings = transfer.score.cohort(before, after, (1 << n) - 1, axes, word, slot, self.g)
            require(word in tables["before"]["physical"]["tables"]["target"]["open"]["raw"]
                    and word not in end["physical"]["tables"]["target"]["open"]["raw"], "The stopped signed loss is not literal")
            cuts = {name: {mode: word in states["raw"] for mode, states in evidence["tables"]["target"].items()}
                    for name, evidence in end.items()}
            local = all(cuts[name]["open"] and not cuts[name]["R_only"] for name in ("bare_K", "fresh_null"))
            lower = cuts["omit_D"]["open"] and not cuts["omit_D"]["Q_only"]
            introducing = cuts["omit_J"]["open"] and not cuts["omit_J"]["Q_only"]
            originals = {name: original_models(current["raw"][name], axes, word, n) for name in ("bare_K", "omit_D", "omit_J")}
            for name, literal in (("fresh_null", "bare_K"), ("omit_D", "omit_D"), ("omit_J", "omit_J")):
                if name not in reaching:
                    continue
                arm = reaching[name]
                paid_originals = original_models(arm.stage, arm.names(axes), word, n + len(arm.private_bits))
                require(paid_originals.keys() == originals[literal].keys(), "A paid cut changes the original restoration cohort")
            switch = switched_originals(originals["bare_K"], solver, axes, slot, word, self.g, n,
                                        true=reaching.get("fresh_true"), null=reaching.get("fresh_null"))
            spent = switch["counts"]
            flips = spent.get("same_original_and_h_forces_g_flip", 0) > 0
            if "fresh_true" in reaching:
                true = reaching["fresh_true"]
                expected = transfer.score.cohort(previous["paid"]["fresh_true"], true.stage,
                                                  (1 << (n + len(true.private_bits))) - 1, true.names(axes), word, slot,
                                                  true.names((self.g,))[0])
                require(classes(siblings) == classes(expected), "Private true changes the signed whole-original cohort")
            gates = {"all_intact_siblings": siblings["all_survive"], "immediate_only_R": local,
                     "shared_original": spent.get("shared_original", 0) > 0, "fixed_h_switch": flips,
                     "all_intact_completions_force_retained_flip": spent.get("all_intact_completions_force_g_flip", 0) > 0,
                     "lower_only_Q": lower, "introducing_only_Q": introducing, "older_both_only_Q": lower and introducing,
                     "both_mediation_families": local and lower and introducing,
                     "pure_logical": siblings["all_survive"] and local and lower and introducing and flips,
                     "local_paid": local and paid_local, "older_paid": lower and introducing and paid_older,
                     "primary_paid": common_paid}
            self.sign_counts.update(gates)
            signed[word] = {"gates": gates, "literal_modes": cuts, "intact_siblings": siblings, "restored_works_intact": switch,
                            "original_restorations": {label: {hex(number): hex(state) for number, state in sorted(values.items())}
                                                      for label, values in originals.items()}}
        gates = {key: all(row["gates"][key] for row in signed.values()) for key in signed[words[0]]["gates"]}
        require(self.fork["any_primary_overlap"] or not gates["both_mediation_families"],
                "Future writes appear to create a missing retained-sign overlap")
        self.counts.update(gates)
        primary = gates["pure_logical"] and common_paid
        self.counts["primary"] += primary
        return {"birth": birth, "knot": law, "payer": payer, **panel, "words": words, "canonical": canonical,
                "gates": gates, "signed": signed, "paid_and_literal_tables": tables, "primary": primary}

    def receipts(self):
        return deepcopy({"start": self.start, "end": self.age, "configuration": self.settings, "fork": self.fork,
                         "fork_stage_sha256": self.fork_stage_sha256, "source_references": self.references,
                         "retained_grown": self.g, "primary_paid_roles": self.primary_paid,
                         "initial_paid_stage_sha256": self.paid_initial, "tally": dict(self.counts), "signed_tally": dict(self.sign_counts),
                         "prefixes": self.panel_prefixes, "losses": self.losses, "decision": self.decision,
                         "retained_steps": self.steps, "first_failures": {name: arm.first_failure for name, arm in self.arms.items()},
                         "source_word_first_closed": self.first_source_closure, "whole_stage_certificates": self.book.proofs})


def start(base, births, events):
    """Authenticate the physical fork and attach the immutable paid references."""
    _confirmed_prefix(base, births, events)
    return Reader(_archive_origin())
