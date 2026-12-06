"""Enroll the first observed primary and read a further chronological use."""

from collections import Counter
from contextlib import ExitStack
from copy import deepcopy
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from subprocess import check_output


ROOT = Path(__file__).resolve().parents[3]
PREDECESSOR = "FREE-READING-AFTER-65-20261205-001"
PARENT_SEAL = "3a2e1cbab25a078bbb4dba20ecf5b9d5881c5b4e"
PARENT_FAMILY = f"{PREDECESSOR}/{PREDECESSOR}-E001_free"
LOCAL = {"omit_51": "omit_mark", "fresh_true": "fresh_true_mark", "fresh_null": "fresh_null_mark"}
ROUTES = {"omit_mark": "S", "fresh_null_mark": "S", "bare_K": "R", "fresh_null": "R", "omit_D": "Q", "omit_J": "Q"}
MARK_FIELDS = ("birth", "knot", "payer", "holder", "holder_birth", "slot", "axes", "words")
LOGIC = ("aligned_sign", "all_intact_siblings", "immediate_only_S", "fixed_h_and_44_switch_h1",
         "older_58_only_R", "lower_only_Q", "introducing_only_Q")
GATES = (*LOGIC, "older_fixed_h_and_h1_switch_44", "older_released_h_and_fixed_h1_switch_44",
         "raw_primary", "raw_strongest", "all_fourteen_paid", "governing_ten_paid", "primary", "ten_only_complete", "stronger_primary")


def archived(path):
    raw = check_output(["git", "show", f"{PARENT_SEAL}:{path}"], cwd=ROOT)
    return raw, {"seal": PARENT_SEAL, "path": path, "sha256": sha256(raw).hexdigest()}


def sealed_predecessor():
    rel = f"experiments/{PARENT_FAMILY}/reading.py"
    raw, reference = archived(rel)
    path = ROOT / rel
    if path.read_bytes() != raw:
        raise ValueError("The inherited reading code differs from its closed seal")
    spec = spec_from_file_location("b392_inherited_reading", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, reference


previous, SOURCE_REFERENCE = sealed_predecessor()
first, engine, transfer, read, require = previous.older, previous.engine, previous.transfer, previous.read, previous.require
ALL_FOURTEEN = (*first.ALL_ELEVEN, *LOCAL.values())
GOVERNING_TEN = (*first.GOVERNING_SEVEN, *LOCAL.values())


def first_start(base, births, events):
    """Read exactly the inherited first-stage test from its unchanged birth-58 source."""
    return first.start(base, births, events)


def comparison_key(row):
    """Normalize one actual or prospective candidate, including its exact payer."""
    words = row.get("words", row.get("lost", row.get("words_lost")))
    return (row["birth"], tuple(row["knot"]), tuple(row["payer"]), row["holder"], row["slot"], tuple(sorted(words)))


def menu_keys(menu, before_birth):
    """Use the same identity for each paid menu panel and its possible observed result."""
    return tuple(sorted({
        comparison_key({**panel, "birth": before_birth, "knot": choice["knot"], "payer": choice["payer"]})
        for choice in menu["qualified"] for panel in choice["panels"]
    }))


def _observed(offer):
    draw = offer.get("raw_draw")
    return type(draw) is int and draw > 0 and offer.get("drawn", True) is not False and offer.get("origin") != "licensed_alternate"


def _directions(first_reader, result):
    """Freeze the complementary S/R/Q correspondence from the actual first receipt."""
    settings = first_reader.settings
    axes, words = tuple(result["axes"]), tuple(result["words"])
    h1 = result["holder"]
    slots = tuple(i for i, name in enumerate(axes) if name in read.ORIGINALS)
    require(len(slots) == 2 and h1 in axes and 44 in axes and words[0].translate(read.FLIP) == words[1],
            "The first mark does not have two remaining originals and one complementary loss")
    issued = result["paid_and_literal_tables"]["after"]
    alignment = {}
    for word in words:
        r = issued["bare_K"]["signed"][word]["R_word"]
        q = issued["omit_D"]["signed"][word]["Q_word"]
        require(r in settings["R_words"] and q in settings["Q_words"]
                and issued["fresh_null"]["signed"][word]["R_word"] == r
                and issued["omit_J"]["signed"][word]["Q_word"] == q,
                "The earlier literal and paid routes disagree on a first-stage source sign")
        alignment[word] = {"S": word, "R": r, "Q": q}
        for previous_mark, required in (("R", r), ("Q", q)):
            known = dict(zip(axes, word, strict=True))
            compatible = [s for s in settings[f"{previous_mark}_words"]
                          if all(name not in known or s[i] == known[name] for i, name in enumerate(settings[previous_mark]))]
            require(compatible == [required], "The first receiving word does not fix the archived older orientation")
    require(all(alignment[words[0]][label].translate(read.FLIP) == alignment[words[1]][label] for label in ("S", "R", "Q")),
            "The first receiving source signs fail complement symmetry")
    return {"S": axes, "S_words": words, "R": tuple(settings["R"]), "R_words": tuple(settings["R_words"]),
            "Q": tuple(settings["Q"]), "Q_words": tuple(settings["Q_words"]), "alignment": alignment, "h1": h1, "slots": slots}


def prepare(base, births, events, first_reader, decision):
    """Enroll the first actually drawn B387 primary, with no substitute on failure."""
    return _prepare(base, births, events, first_reader, decision, archived_fixture=False)


def _prepare(base, births, events, first_reader, decision, *, archived_fixture):
    base, births, events = read.laws_of(base), read.laws_of(births), tuple(events)
    stage, mark = base + births, len(births)
    chosen = next((row for row in first_reader.losses if row["primary"]), None)
    require(chosen is not None and first_reader.decision is not None and comparison_key(chosen) == comparison_key(decision)
            == comparison_key(first_reader.decision) and mark == decision["birth"] == first_reader.age
            and stage == first_reader.stage and len(events) == mark, "Enrollment must use the first accepted primary receiving mark")
    offer = events[-1]
    observed = _observed(offer)
    require(observed or (archived_fixture and offer.get("origin") == "licensed_alternate" and offer.get("drawn") is False),
            "A supplied or unoffered write cannot mark the observed recurrence")
    payer = engine.source.validate_accepted(stage[:-1], births[-1], stage, offer, mark)
    require(payer == tuple(decision["payer"]) and all(arm.first_failure is None for arm in first_reader.arms.values()),
            "The first mark lost its actual payer or an inherited chronological comparison")
    settings = _directions(first_reader, chosen)
    older = first_reader.settings
    specification = {**older, "birth": mark, "R": settings["S"], "R_words": settings["S_words"],
                     "N": births[-1], "N_payer": payer, "N_third": offer["third"], "source_holder": settings["h1"],
                     "g": settings["h1"], "replaced_slot": decision["slot"], "stage_sha256": read.stamp(stage),
                     "width": engine.source.width(stage)}
    local = transfer.prepare_local(base, births, specification, offer)
    enrollment = {"mark": {key: chosen[key] for key in MARK_FIELDS}, "configuration": settings, "mark_offer": deepcopy(offer),
                  "observed_mark": observed, "archived_fixture": archived_fixture, "stage_sha256": read.stamp(stage),
                  "local_preparation": local.get("selection"), "preparation_status": local["status"],
                  "local_anchor_attempts": local["attempts"], "eligible_anchor_count": local["eligible_count"]}
    if not local["passes"]:
        return {"status": "local_preparation_failed", "passes": False, "enrollment": enrollment, "reader": None}
    position = len(base) + mark - 1
    cuts = {**first_reader.cuts, "omit_mark": (position,), "fresh_true_mark": (), "fresh_null_mark": (position,)}
    paid = {**{name: arm.export() for name, arm in first_reader.arms.items()},
            **{LOCAL[name]: value for name, value in local["layouts"].items()}}
    require(set(paid) == set(cuts) == set(ALL_FOURTEEN), "Expected all fourteen paid and literal layouts")
    return {"status": "enrolled", "passes": True, "enrollment": enrollment,
            "reader": Reader(stage, mark, settings, paid, cuts, enrollment)}


def source_words(snapshot, config):
    """Read each old sector with and without retaining both grown values of that sign."""
    n = snapshot["width"]
    h1 = config["h1"]
    source = config["S"]
    labels = (h1, 44)
    opening, aligned = {}, {}
    for role, mark in ROUTES.items():
        names, words = config[mark], config[f"{mark}_words"]
        with ExitStack() as stack:
            board = read.Projection(stack, snapshot["raw"][role], (1 << n) - 1)
            opening[role] = [word for word in words if board.read(names, word) is not None]
            aligned[role] = []
            for s in config["S_words"]:
                port_values = "".join(s[source.index(v)] for v in labels)
                units = read.literals(names, config["alignment"][s][mark]) + read.literals(labels, port_values)
                if board.read_units(units) is not None:
                    aligned[role].append(s)
        require(len(opening[role]) in (0, 2) and len(aligned[role]) in (0, 2), "A source sign disappears without its complement")
    return opening, aligned


def aligned_sign(axes, word, slot, config):
    require(slot in config["slots"] and all(axes[i] == name for i, name in enumerate(config["S"]) if i != slot),
            "A second reading changes an unregistered slot")
    matches = [s for s in config["S_words"] if all(word[i] == s[i] for i in range(4) if i != slot)]
    require(len(matches) <= 1, "Both complementary source signs match the same target")
    return next(iter(matches), None)


def signed_tables(snapshot, axes, words, config, arms):
    """Extend the inherited two-restriction table to the newly marked reading."""
    tables = transfer.signed_tables(snapshot, axes, words, config)
    n = snapshot["width"]
    new, missing = config["S"], config["S_words"]
    blocked = tuple([-lit for lit in read.literals(new, word)] for word in missing)
    for role, stage in snapshot["raw"].items():
        paid = snapshot["paid"][role]
        with ExitStack() as stack:
            literal = read.Projection(stack, stage, (1 << n) - 1, blocked)
            raw = previous.word_table(literal, axes)
            result = {"raw": raw}
            if paid is not None:
                current = arms[role]
                paid_arm = engine.Arm(role, paid, current.shifts, current.private_bits)
                extra = tuple([-lit for lit in read.literals(paid_arm.names(new), word)] for word in missing)
                paid_solver = read.Projection(stack, paid, (1 << (n + len(current.private_bits))) - 1, extra)
                mapped = previous.word_table(paid_solver, paid_arm.names(axes))
                require(mapped.keys() == raw.keys(), "Reimposing S changes the paid and raw target differently")
                result.update(paid=mapped, lifts_of_raw_witnesses={word: previous.paid_lift(paid_arm, int(state, 16), n)
                                                                 for word, state in raw.items()})
        tables[role]["tables"]["target"]["S_only"] = result
    return tables


def permitted_after_ban(stage, n, axes, word, source_axes, banned_word):
    banned = ([-lit for lit in read.literals(source_axes, banned_word)],)
    with ExitStack() as stack:
        return read.Projection(stack, stage, (1 << n) - 1, banned).read(axes, word)


def restore(snapshot, label, config, axes, word, sign, table, arm):
    mark = ROUTES[label]
    expected = config["alignment"][sign][mark] if sign is not None else None
    source_axes = config[mark]
    stage, n = snapshot["raw"][label], snapshot["width"]
    held = engine.original_models(stage, axes, word, n)
    all_blocked = bool(held) and word not in table["tables"]["target"][f"{mark}_only"]["raw"]
    bypass = permitted_after_ban(stage, n, axes, word, source_axes, expected) if held and expected else None
    aligned_only = bool(held) and expected is not None and bypass is None
    require(not aligned_only or all_blocked, "Reimposing the whole source exclusion leaves an aligned restoration")
    evidence = {hex(u): {"raw": hex(state), "source_word": read.bits(state, source_axes)} for u, state in held.items()}
    if arm is not None:
        width = n + len(arm.private_bits)
        match = engine.original_models(arm.stage, arm.names(axes), word, width)
        require(match.keys() == held.keys(), "A paid arm changes its complete original restoration set")
        if held and expected:
            paid_bypass = permitted_after_ban(arm.stage, width, arm.names(axes), word, arm.names(source_axes), expected)
            require((paid_bypass is None) == (bypass is None), "The paid comparison changes the signed bypass result")
        for u, state in held.items():
            evidence[hex(u)].update(paid_model=hex(match[u]), paid_lift=previous.paid_lift(arm, state, n))
    return held, {"source_mark": mark, "expected_source_word": expected, "count": len(held), "originals": evidence,
                  "aligned_only": aligned_only, "aligned_bypass": None if bypass is None else hex(bypass),
                  "reimposing_source_blocks_all": all_blocked, "paid_reached": arm is not None}


def siblings(before, intact, axes, word, slot, n):
    """Find every same-original sibling with the three other values held."""
    supported = engine.original_models(before, axes, word, n)
    flipped = word[:slot] + word[slot].translate(read.FLIP) + word[slot + 1:]
    want = read.literals(axes, flipped)
    counts, rows = Counter(), []
    for u, model in sorted(supported.items()):
        pins = previous.pinned_original(u)
        mate = intact.read_units(pins + want)
        any_intact = mate if mate is not None else intact.read_units(pins)
        kind = "sibling" if mate is not None else "requires_retained_grown_change" if any_intact is not None else "erased"
        if any_intact is not None:
            require(any_intact & read.ORIGINAL_MASK == u, "The intact or sibling model changes one of its original values")
        counts[kind] += 1
        rows.append({"original_input": hex(u), "before": hex(model), "class": kind,
                     "after_sibling": None if mate is None else hex(mate), "any_intact": None if any_intact is None else hex(any_intact)})
    require(rows, "The lost word has no complete original support")
    return {"word": word, "sibling": flipped, "signed_counts": dict(counts), "rows": rows, "cohort": len(rows),
            "all_survive": counts["sibling"] == len(rows)}


class Reader:
    """Follow only the already selected receiving context."""

    def __init__(self, stage, age, config, paid, cuts, enrollment):
        self.age = self.start = age
        self.stage = stage
        self.settings, self.cuts, self.arms = deepcopy(config), cuts, engine._arms(paid)
        self.enrollment = deepcopy(enrollment)
        self.book = engine.source.old_gates.GateBook()
        self.born, self.first_source_closure, self.first_held_source_closure = {}, {}, {}
        self.prefixes, self.losses, self.retained_steps = [], [], []
        self.decision = None
        snapshot = engine.snapshot(stage, self.arms, cuts)
        self.source_before, self.with_grown_before = source_words(snapshot, self.settings)
        self.fork_digest = read.stamp(stage)
        self.paid_initial = {name: read.stamp(arm.stage) for name, arm in self.arms.items()}
        self.fork_payments = {}
        for name, arm in self.arms.items():
            gate = self.book.check(arm.stage)
            require(gate["passes"], "A chronological comparison fails at enrollment")
            self.fork_payments[name] = {"gate": gate, "projection": transfer.layout_proof(arm, stage, snapshot["raw"][name])}
        self.counts = Counter(dict.fromkeys(("physical_births", "watched_holder_births", "panels", "changed", "exact",
                                             "paid_births", "all_fourteen_paid_births", "governing_ten_paid_births",
                                             "viable_source_sign_births", "held_source_sign_births", "paid_and_source_sign_births",
                                             *GATES), 0))
        self.sign_counts = Counter(dict.fromkeys(GATES, 0))

    def menu_state(self):
        """A detached view of the current prefix, before any next draw."""
        return deepcopy({"birth": self.age, "stage": self.stage, "born": self.born, "configuration": self.settings,
                         "cuts": self.cuts, "paid": {name: (arm.export() if arm.first_failure is None else None)
                                                    for name, arm in self.arms.items()},
                         "first_failures": {name: arm.first_failure for name, arm in self.arms.items()}})

    def observe(self, birth, knot, full_stage_after, *, offer):
        require(birth == self.age + 1 and self.decision is None, "The receiving reader skipped a birth or ran past a provisional stop")
        require(_observed(offer) or (self.enrollment["archived_fixture"] and offer.get("origin") == "licensed_alternate"
                                    and offer.get("drawn") is False and offer.get("raw_draw") is None),
                "The second-stage reader requires a free accepted draw")
        before, law, after = self.stage, tuple(knot), read.laws_of(full_stage_after)
        payer = engine.source.validate_accepted(before, law, after, offer, birth)
        earlier = engine.snapshot(before, self.arms, self.cuts)
        paid = engine.Reader._pay(self, birth, law, payer)
        require(paid["physical"]["passes"] and paid["physical"]["gate"]["ordered_stage_sha256"] == offer["stage_sha256"],
                "Physically observed payment or whole-stage check differs")
        self.retained_steps.append({"birth": birth, "knot": law, "payer": payer, "arms": paid})
        self.stage, self.age = after, birth
        current = engine.snapshot(after, self.arms, self.cuts)
        old_n, n = earlier["width"], current["width"]
        require(n in (old_n, old_n + 1), "A fresh name was skipped")
        if n != old_n:
            self.born[old_n] = birth
        holders = sorted(h for h in law if h in self.born and self.born[h] < birth)
        all_paid = all(paid[name]["passes"] for name in ALL_FOURTEEN)
        ten = all(paid[name]["passes"] for name in GOVERNING_TEN)
        available, held = source_words(current, self.settings)
        for old, now, closure in ((self.source_before, available, self.first_source_closure),
                                   (self.with_grown_before, held, self.first_held_source_closure)):
            for name, words in now.items():
                require(set(words) <= set(old[name]), "A new retained law reopened a source sign")
                if not words:
                    closure.setdefault(name, birth)
        self.counts.update(physical_births=1, watched_holder_births=bool(holders), paid_births=all_paid,
                           all_fourteen_paid_births=all_paid, governing_ten_paid_births=ten,
                           viable_source_sign_births=all(available.values()), held_source_sign_births=all(held.values()),
                           paid_and_source_sign_births=all_paid and all(held.values()))
        panels = self._panels(birth, before, law, payer, holders, earlier, current, all_paid, ten)
        self.prefixes.append({"birth": birth, "knot": law, "payer": payer, "eligible_holders": holders, "panels": panels,
                              "all_primary_paid": all_paid, "all_fourteen_paid": all_paid, "governing_ten_paid": ten,
                              "source_signs_open_before": self.source_before, "source_signs_open": available,
                              "source_signs_with_grown_before": self.with_grown_before, "source_signs_with_grown": held})
        self.source_before, self.with_grown_before = available, held
        return self.decision

    def _panels(self, birth, before, law, payer, holders, previous_snapshot, snapshot, all_paid, ten):
        panels = []
        if not holders:
            return panels
        source = self.settings["S"]
        with ExitStack() as stack:
            pre = read.Projection(stack, before, (1 << previous_snapshot["width"]) - 1)
            post = read.Projection(stack, self.stage, (1 << snapshot["width"]) - 1)
            for holder in holders:
                for slot in self.settings["slots"]:
                    axes = source[:slot] + (holder,) + source[slot + 1:]
                    before_table = pre.table(axes)
                    was = read.table_mask(before_table)
                    now = read.table_mask(post.table(axes, prior=before_table, new_mask=read.law_mask(law)))
                    require(now & ~was == 0, "An actual accepted write reopens a read word")
                    lost = tuple(read.listed(was & ~now))
                    exact = was == read.FULL and now.bit_count() == 14
                    row = {"holder": holder, "holder_birth": self.born[holder], "slot": slot, "axes": axes,
                           "before_mask": was, "after_mask": now, "words_lost": lost, "exact_16_to_14": exact}
                    panels.append(row)
                    self.counts.update(panels=1, changed=bool(lost), exact=exact)
                    if not exact:
                        continue
                    canonical = transfer.score.native.verified(tuple(read.listed(now)), slot)
                    require(lost[0].translate(read.FLIP) == lost[1] and canonical["is_knot"],
                            "A signed old-word loss failed symmetry or the finite knot test")
                    result = self._score(birth, before, law, payer, row, canonical, previous_snapshot, snapshot, post, all_paid, ten)
                    self.losses.append(result)
                    if result["primary"] and self.decision is None:
                        self.decision = {key: result[key] for key in MARK_FIELDS}
                        self.decision.update(all_fourteen_paid=True, governing_ten_paid=True,
                                             stronger_older=result["gates"]["stronger_primary"])
        return panels

    def _score(self, birth, before, law, payer, row, canonical, previous_snapshot, snapshot, post, all_paid, ten):
        axes, slot, words = row["axes"], row["slot"], row["words_lost"]
        old = signed_tables(previous_snapshot, axes, words, self.settings, self.arms)
        new = signed_tables(snapshot, axes, words, self.settings, self.arms)
        active = {label: self.arms[label] for label, result in new.items() if result["paid_reached"]}
        for name, arm in active.items():
            transfer.layout_proof(arm, self.stage, snapshot["raw"][name])
        signed = {word: self._sign(before, snapshot, new, active, post, axes, word, slot, all_paid, ten) for word in words}
        gates = {name: all(row["gates"][name] for row in signed.values()) for name in GATES}
        self.counts.update(gates)
        return {"birth": birth, "knot": law, "payer": payer, **row, "words": words, "canonical": canonical,
                "gates": gates, "primary": gates["primary"], "signed": signed, "paid_and_literal_tables": {"before": old, "after": new}}

    def _sign(self, before, snapshot, tables, active, intact, axes, word, slot, paid, ten):
        config, n = self.settings, snapshot["width"]
        sign = aligned_sign(axes, word, slot, config)
        states, returns = {}, {}
        for role in ROUTES:
            states[role], returns[role] = restore(snapshot, role, config, axes, word, sign, tables[role], active.get(role))
        require(states["omit_mark"].keys() == states["fresh_null_mark"].keys() and states["bare_K"].keys() == states["fresh_null"].keys(),
                "A literal omission disagrees with its matched neutral")
        moving = (config["h1"], word[axes.index(config["h1"])])
        fixed = (44, word[axes.index(44)])
        later = (axes[slot], word[slot])
        newest = previous.switched(states["omit_mark"], intact, moving=moving, held=fixed, h=later)
        older = previous.switched(states["bare_K"], intact, moving=fixed, held=moving, h=later)
        for record, truth, neutral in ((newest, "fresh_true_mark", "fresh_null_mark"), (older, "fresh_true", "fresh_null")):
            for row in record["rows"]:
                if neutral in active:
                    row["paid_null_restoration"] = previous.paid_lift(active[neutral], int(row["restoration"], 16), n)
                if truth in active and row["intact_fixed_h_and_reversed"] is not None:
                    state = int(row["intact_fixed_h_and_reversed"], 16)
                    row["paid_true_fixed_h_and_reversed"] = previous.paid_lift(active[truth], state, n)
        kept = siblings(before, intact, axes, word, slot, n)
        for name in ("fresh_true_mark", "fresh_true", "requested_intact"):
            if name in active:
                for row in kept["rows"]:
                    if row["after_sibling"] is not None:
                        lift = previous.paid_lift(active[name], int(row["after_sibling"], 16), n)
                        row.setdefault("paid_true_sibling_lifts", {})[name] = lift
        gates = {"aligned_sign": sign is not None, "all_intact_siblings": kept["all_survive"],
                 "immediate_only_S": all(returns[name]["aligned_only"] for name in ("omit_mark", "fresh_null_mark")),
                 "fixed_h_and_44_switch_h1": newest["counts"].get("fixed_h_admits_reversal", 0) > 0,
                 "older_58_only_R": all(returns[name]["aligned_only"] for name in ("bare_K", "fresh_null")),
                 "lower_only_Q": returns["omit_D"]["aligned_only"], "introducing_only_Q": returns["omit_J"]["aligned_only"],
                 "older_fixed_h_and_h1_switch_44": older["counts"].get("fixed_h_admits_reversal", 0) > 0,
                 "older_released_h_and_fixed_h1_switch_44": older["counts"].get("released_h_admits_reversal", 0) > 0}
        raw = all(gates[name] for name in LOGIC)
        strongest = raw and gates["older_fixed_h_and_h1_switch_44"]
        gates.update(raw_primary=raw, raw_strongest=strongest, all_fourteen_paid=paid, governing_ten_paid=ten, primary=raw and paid,
                     ten_only_complete=raw and ten and not paid, stronger_primary=strongest and paid)
        self.sign_counts.update(gates)
        return {"source_sign": sign, "gates": gates, "intact_siblings": kept, "restorations": returns,
                "immediate_fixed_originals": newest, "older_58_fixed_originals": older}

    def receipts(self):
        return deepcopy({"start": self.start, "end": self.age, "configuration": self.settings, "fork_stage_sha256": self.fork_digest,
                         "source_references": (SOURCE_REFERENCE,), "enrollment": self.enrollment, "primary_paid_roles": ALL_FOURTEEN,
                         "governing_ten_roles": GOVERNING_TEN, "initial_paid_stage_sha256": self.paid_initial, "tally": dict(self.counts),
                         "signed_tally": dict(self.sign_counts), "prefixes": self.prefixes, "losses": self.losses, "decision": self.decision,
                         "retained_steps": self.retained_steps, "first_failures": {name: arm.first_failure for name, arm in self.arms.items()},
                         "source_word_first_closed": self.first_source_closure, "source_word_with_grown_first_closed": self.first_held_source_closure,
                         "opening_payment_and_projection": self.fork_payments, "whole_stage_certificates": self.book.proofs})
