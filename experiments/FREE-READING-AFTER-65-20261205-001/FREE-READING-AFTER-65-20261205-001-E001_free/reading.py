"""Read the next signed use on two grown distinctions after the licensed birth 65."""

from collections import Counter
from contextlib import ExitStack
from copy import deepcopy
from functools import cache
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
from subprocess import check_output


ROOT = Path(__file__).resolve().parents[3]
OLD_TICKET = "FREE-READING-FROM-58-20261205-001"
SEAL = "311ac657c4a46d35f66fc054f17dffd50480d119"
FAMILY = f"{OLD_TICKET}/{OLD_TICKET}-E001_free"
ARC = f"artifacts/{FAMILY}/streams/stream-3"
PREPARATION = f"research/{OLD_TICKET}/next_payment"
MARK, NEW, OLD = 65, 46, 44
LAW, PAYER = (3, 44, 46), (3, 46)
STAGE_SHA256 = "8a1fc17b1cfc84d9096aaf02fc892845bffa9680f0ca6b4fa32572b659c75988"
SLOTS = (1, 3)
S, R, Q = (46, 4, 44, 25), (3, 4, 44, 25), (3, 4, 18, 25)
S_WORDS = ("0001", "1110")
R_WORDS = Q_WORDS = ("0110", "1001")
READINGS = {"S": (S, S_WORDS), "R": (R, R_WORDS), "Q": (Q, Q_WORDS)}
ALIGNED = {"0001": {"S": "0001", "R": "1001", "Q": "1001"}, "1110": {"S": "1110", "R": "0110", "Q": "0110"}}
RESTORATIONS = {"omit_65": "S", "fresh_null_65": "S", "bare_K": "R", "fresh_null": "R", "omit_D": "Q", "omit_J": "Q"}
NEW_ROLES = {"omit_51": "omit_65", "fresh_true": "fresh_true_65", "fresh_null": "fresh_null_65"}
EVENT_FIELDS = ("birth", "raw_draw", "held_pair", "third", "knot", "verdict", "gate_reason", "payer_roster_indices", "stage_sha256")
LOGICAL_GATES = ("aligned_sign", "all_intact_siblings", "immediate_only_S", "fixed_h_and_44_switch_46", "older_58_only_R",
                 "lower_only_Q", "introducing_only_Q")
SIGNED_GATES = (*LOGICAL_GATES, "older_fixed_h_and_46_switch_44", "older_released_h_and_fixed_46_switch_44", "raw_primary",
                "stronger_raw", "all_fourteen_paid", "governing_ten_paid", "primary", "ten_only_complete", "stronger_primary")


def archive(path):
    raw = check_output(["git", "show", f"{SEAL}:{path}"], cwd=ROOT)
    return raw, {"seal": SEAL, "path": path, "sha256": sha256(raw).hexdigest()}


def load_inherited():
    rel = f"experiments/{FAMILY}/reading.py"
    raw, ref = archive(rel)
    path = ROOT / rel
    if path.read_bytes() != raw:
        raise ValueError("The inherited birth-58 reader differs from its scientific seal")
    spec = spec_from_file_location("b389_frozen_58_reader", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, ref


older, OLDER_CODE = load_inherited()
engine, transfer, read, require = older.engine, older.transfer, older.read, older.require
ALL_FOURTEEN = (*older.ALL_ELEVEN, *NEW_ROLES.values())
GOVERNING_TEN = (*older.GOVERNING_SEVEN, *NEW_ROLES.values())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


@cache
def _fixed_prefix():
    fixed = older.archived_prefix()
    raw, tape_ref = archive(f"{ARC}/physical.json")
    take = transfer.prior.array_prefix
    body = raw.decode("ascii")
    laws = read.laws_of(take(body, "births", 6))
    events = take(body, "accepted_events", 6)
    receipt, receipt_ref = archive(f"{PREPARATION}/result.json")
    summary = json.loads(receipt)["evidence"]
    tip = {**summary["hypothetical_tip"], "origin": "licensed_alternate", "drawn": False, "raw_draw": None,
           "local_birth": None, "birth_offset": None, "gate_reason": "licensed_whole_stage"}
    base, births = fixed["base"], fixed["births"] + laws + (LAW,)
    chronology = (*fixed["events"], *events, tip)
    require(len(births) == len(chronology) == MARK and read.stamp(base + births) == tip["stage_sha256"] == STAGE_SHA256
            and tuple(tip["held_pair"]) == PAYER and tip["third"] == OLD and summary["after_tip_growth"] == 0,
            "The fixed source must be the licensed alternative to the fourth stream's birth 65")
    return base, births, chronology, (*fixed["references"], OLDER_CODE, tape_ref, receipt_ref), summary


def archived_prefix():
    base, births, events, refs, _ = _fixed_prefix()
    return {"base": base, "births": births, "events": deepcopy(events), "stage": base + births, "references": deepcopy(refs)}


def _authenticate(base, births, events):
    old_base, old_births, old_events, _, _ = _fixed_prefix()
    require(read.laws_of(base) == old_base and read.laws_of(births) == old_births and len(events) == MARK,
            "The source must be the sealed 64 records and the licensed 65th write")
    for age, (actual, expected) in enumerate(zip(events, old_events, strict=True), 1):
        require(canonical({key: actual[key] for key in EVENT_FIELDS}) == canonical({key: expected[key] for key in EVENT_FIELDS})
                and actual.get("absolute_birth", age) == age, f"The archived accepted event differs at birth {age}")
    require(events[-1].get("origin") == "licensed_alternate" and events[-1].get("drawn") is False,
            "The supplied birth 65 must be identified as the licensed unoffered write")


def _retained_arms():
    base, births, events, _, _ = _fixed_prefix()
    previous = older.start(base, births[:58], events[:58])
    stage = base + births[:58]
    raw, payments_ref = archive(f"{ARC}/readings.json.gz")
    recorded = transfer.prior.array_prefix(gzip.decompress(raw).decode("ascii"), "retained_steps", 6)
    for age, row in enumerate(recorded, 59):
        stage += (births[age - 1],)
        require(previous.observe(age, stage[-1], stage, offer=events[age - 1]) is None
                and canonical(previous.steps[-1]) == canonical(row), f"The inherited eleven paid histories differ at birth {age}")
    return previous, payments_ref


@cache
def _fixed_origin():
    base, births, events, refs, summary = _fixed_prefix()
    previous, payments_ref = _retained_arms()
    stage, before = base + births, previous.stage
    decision = previous.observe(MARK, LAW, stage, offer=events[-1])
    require(decision and tuple(decision["axes"]) == S and tuple(decision["words"]) == S_WORDS and decision["all_eleven_paid"],
            "The licensed write no longer reproduces the independently sealed birth-58 use")
    blob, details_ref = archive(f"{PREPARATION}/receipts.json.gz")
    details = json.loads(gzip.decompress(blob))
    require(canonical(previous.steps[-1]["arms"]) == canonical(details["older_payments_at_tip"]),
            "An inherited history pays the licensed knot differently")
    local = transfer.prepare_local(base, births, details["configuration"], events[-1])
    require(local["passes"] and canonical(local["selection"]) == canonical(summary["local_preparation"]["selection"]),
            "The established birth-65 fresh pair or its first qualifying anchor changed")
    cuts = {**previous.cuts, "omit_65": (len(base) + MARK - 1,), "fresh_true_65": (), "fresh_null_65": (len(base) + MARK - 1,)}
    paid = {**{name: arm.export() for name, arm in previous.arms.items()},
            **{NEW_ROLES[name]: layout for name, layout in local["layouts"].items()}}
    layout_check, roles = {}, {}
    for name, arm in engine._arms(paid).items():
        literal = engine.source.paired.erased(stage, cuts[name])
        gate = previous.book.check(arm.stage)
        require(gate["passes"], "A fixed role fails its whole-stage check at the fork")
        layout_check[name] = {"gate": gate, "projection": transfer.layout_proof(arm, stage, literal)}
        roles[name] = {"omitted_ordered_indices": cuts[name], "omitted_physical_knots": tuple(stage[i] for i in cuts[name]),
                       "required_for_all_fourteen_stop": True, "governing_ten": name in GOVERNING_TEN,
                       "restriction_checked_for_return": RESTORATIONS.get(name)}
    require(len(ALL_FOURTEEN) == len(paid) == len(cuts) == 14 and set(cuts) == set(paid) == set(ALL_FOURTEEN),
            "The source must have all fourteen paid roles")
    return {"birth": MARK, "stage": stage, "pre_mark_stage": before, "cuts": cuts, "paid": paid,
            "source_references": (*refs, payments_ref, details_ref), "configuration": {"S": S, "R": R, "Q": Q,
                "S_words": S_WORDS, "R_words": R_WORDS, "Q_words": Q_WORDS, "alignment": ALIGNED, "slots": SLOTS},
            "role_gates_and_projections": layout_check, "control_roles": roles, "licensed_offer": events[-1],
            "local_preparation": local["selection"], "older_component_decision": decision,
            "inherited_paid_at_65": previous.steps[-1], "archived_signed_source_counts": summary["signed_original_counts"]}


def fork_certificate():
    """Expose the physical mark, exact name maps and all paid source projections."""
    source = _fixed_origin()
    live = source_words(engine.snapshot(source["stage"], engine._arms(source["paid"]), source["cuts"]))
    return deepcopy({**source, "fork_stage_sha256": read.stamp(source["stage"]), "source_signs_at_fork": live, "new_draws": 0})


def source_words(snapshot):
    """Track the required literal sectors after every actual write."""
    output = {}
    for role, mark in RESTORATIONS.items():
        axes, words = READINGS[mark]
        with ExitStack() as stack:
            solver = read.Projection(stack, snapshot["raw"][role], (1 << snapshot["width"]) - 1)
            output[role] = [word for word in words if solver.read(axes, word) is not None]
        require(len(output[role]) in (0, 2), "A literal source loses only one complementary sign")
    return output


def aligned_sign(axes, word, slot):
    require(axes[0] == NEW and axes[2] == OLD and slot in SLOTS, "A watched reading must retain both grown distinctions")
    signs = [sign for sign in S_WORDS if all(word[i] == sign[i] for i in range(len(S)) if i != slot)]
    require(len(signs) <= 1, "One target word is compatible with both source signs")
    return signs[0] if signs else None


def pinned_original(original):
    return read.literals(read.ORIGINALS, read.bits(original, read.ORIGINALS))


def word_table(board, axes):
    return {word: hex(state) for word, state in zip(read.WORDS, board.table(axes), strict=True) if state is not None}


def paid_lift(arm, real, n):
    answer = arm.lift(real)
    require(read.bits(answer, arm.names(range(n))) == read.bits(real, range(n)) and transfer.deep.law_holds(answer, arm.stage),
            "A complete real state has a different prescribed paid extension")
    return hex(answer)


def signed_tables(snapshot, axes, arms):
    """Compare literal and paid target words with each source restriction separately."""
    output = {}
    n = snapshot["width"]
    modes = {"open": ((), ()), **{f"{name}_only": info for name, info in READINGS.items()}}
    for role, stage in snapshot["raw"].items():
        paid = snapshot["paid"][role]
        arm = None if paid is None else arms[role]
        records = {}
        if arm is not None:
            arm = engine.Arm(role, paid, arm.shifts, arm.private_bits)
            private = {name for name, _, _ in arm.private_bits}
            require(sorted(law for law in paid if private.isdisjoint(law)) == sorted(map(arm.names, stage)),
                    "A paid comparison changed one of its mapped real laws")
        for mode, (coords, excluded) in modes.items():
            with ExitStack() as stack:
                blocked = tuple([-lit for lit in read.literals(coords, word)] for word in excluded)
                real = read.Projection(stack, stage, (1 << n) - 1, blocked)
                words = word_table(real, axes)
                record = {"raw": words}
                if arm is not None:
                    mapped = arm.names(axes)
                    constraints = tuple([-lit for lit in read.literals(arm.names(coords), word)] for word in excluded)
                    fitted = read.Projection(stack, paid, (1 << (n + len(arm.private_bits))) - 1, constraints)
                    matching = word_table(fitted, mapped)
                    require(matching.keys() == words.keys(), "A paid reading disagrees with its literal target table")
                    record["paid"] = matching
                    record["lifts_of_raw_witnesses"] = {word: paid_lift(arm, int(state, 16), n) for word, state in words.items()}
                records[mode] = record
        output[role] = {"paid_reached": paid is not None, "target": records}
    return output


def whole_siblings(before, intact, axes, word, slot, n):
    """Find the full intact-input support and all alternatives on its grown distinctions."""
    original_states = engine.original_models(before, axes, word, n)
    sibling = word[:slot] + word[slot].translate(read.FLIP) + word[slot + 1:]
    grown = tuple(dict.fromkeys(v for v in (axes[slot], OLD, NEW) if v in axes))
    ordered = tuple(axes.index(v) for v in grown)
    changed_grown = tuple("".join(bits) for bits in product("01", repeat=len(grown)))
    expected = "".join(sibling[i] for i in ordered)
    results, counts = [], Counter()
    for original, before_state in sorted(original_states.items()):
        pins = pinned_original(original)
        options = {}
        for values in changed_grown:
            state = intact.read_units(pins + read.literals(grown, values))
            if state is not None:
                require(state & read.ORIGINAL_MASK == original, "A sibling check changed an original input")
                options[values] = hex(state)
        category = "sibling" if expected in options else "requires_retained_grown_change" if options else "erased"
        counts[category] += 1
        results.append({"original_input": hex(original), "before": hex(before_state), "after_sibling": options.get(expected),
                        "class": category, "intact_grown_assignments": options})
    require(bool(results), "A lost word has no complete original support immediately before the write")
    return {"word": word, "sibling": sibling, "grown_assignment_order": grown, "signed_counts": dict(counts), "rows": results,
            "cohort": len(results), "all_survive": counts["sibling"] == len(results)}


def switched(originals, intact, *, moving, held, h=None):
    """Fix all originals and the other retained distinction while resolving h and the reversal."""
    mover, former = moving
    anchor, anchor_value = held
    opposite = former.translate(read.FLIP)
    counts, rows = Counter(), []
    for original, restored in sorted(originals.items()):
        pins = pinned_original(original) + read.literals((anchor,), anchor_value)
        exact = pins + (read.literals((h[0],), h[1]) if h is not None else [])
        forward = intact.read_units(exact + read.literals((mover,), opposite))
        former_held = intact.read_units(exact + read.literals((mover,), former))
        weaker = intact.read_units(pins + read.literals((mover,), opposite)) if h is not None else forward
        holds_old_released = intact.read_units(pins + read.literals((mover,), former)) if h is not None else former_held
        require(former_held is None, "The intact history still contains the supposedly lost sign at the held values")
        counts.update(fixed_h_admits_reversal=forward is not None, released_h_admits_reversal=weaker is not None,
                      released_h_requires_reversal=weaker is not None and holds_old_released is None)
        rows.append({"original_input": hex(original), "restoration": hex(restored),
                     "intact_fixed_h_and_reversed": None if forward is None else hex(forward),
                     "intact_released_h_and_reversed": None if weaker is None else hex(weaker),
                     "intact_released_h_without_reversal": None if holds_old_released is None else hex(holds_old_released)})
    return {"moving": moving, "held": held, "h": h, "counts": dict(counts), "rows": rows}


def restoration(snapshot, role, axes, word, expected, table, arm):
    """Enumerate exact original assignments and rule out all unaligned restoring states."""
    mark = RESTORATIONS[role]
    source_axes, _ = READINGS[mark]
    stage, width = snapshot["raw"][role], snapshot["width"]
    raw = engine.original_models(stage, axes, word, width)
    datum = {"source_mark": mark, "expected_source_word": expected, "count": len(raw), "paid_reached": arm is not None,
             "reimposing_source_blocks_all": bool(raw) and word not in table[f"{mark}_only"]["raw"], "aligned_only": False,
             "originals": {hex(original): {"raw": hex(state), **{name: read.bits(state, loc) for name, (loc, _) in READINGS.items()}}
                           for original, state in sorted(raw.items())}}
    if expected is not None and raw:
        with ExitStack() as stack:
            banned = ([-li for li in read.literals(source_axes, expected)],)
            bypass = read.Projection(stack, stage, (1 << width) - 1, banned).read(axes, word)
        datum["aligned_only"] = bypass is None
        datum["aligned_bypass"] = None if bypass is None else hex(bypass)
        require(not datum["aligned_only"] or datum["reimposing_source_blocks_all"], "Reimposing both source words lost an aligned exclusion")
    if arm is not None:
        matched = engine.original_models(arm.stage, arm.names(axes), word, width + len(arm.private_bits))
        require(matched.keys() == raw.keys(), "A paid comparison changes the complete original restoration cohort")
        for original, state in raw.items():
            datum["originals"][hex(original)].update(paid_model=hex(matched[original]), paid_lift=paid_lift(arm, state, width))
    return raw, datum


class Reader:
    """Advance all paid histories once and score every reached exact direct loss."""

    def __init__(self, origin):
        self.age = self.start = origin["birth"]
        self.stage, self.settings = origin["stage"], deepcopy(origin["configuration"])
        self.cuts, self.arms = origin["cuts"], engine._arms(origin["paid"])
        self.roles, self.references = origin["control_roles"], origin["source_references"]
        self.book = engine.source.old_gates.GateBook()
        self.source_before = source_words(engine.snapshot(self.stage, self.arms, self.cuts))
        self.paid_initial = {name: read.stamp(arm.stage) for name, arm in self.arms.items()}
        self.fork_digest = read.stamp(self.stage)
        self.born, self.first_source_closure = {}, {}
        self.prefixes, self.losses, self.retained_steps = [], [], []
        self.decision = None
        self.counts = Counter(dict.fromkeys(("physical_births", "watched_holder_births", "panels", "changed", "exact", "paid_births",
                                             "all_fourteen_paid_births", "governing_ten_paid_births", "viable_source_sign_births",
                                             "paid_and_source_sign_births", *SIGNED_GATES), 0))
        self.sign_counts = Counter(dict.fromkeys(SIGNED_GATES, 0))

    def observe(self, birth, knot, full_stage_after, *, offer):
        require(birth == self.age + 1 and self.decision is None, "The reader skipped a birth or continued past a provisional stop")
        before, law, after = self.stage, tuple(knot), read.laws_of(full_stage_after)
        payer = engine.source.validate_accepted(before, law, after, offer, birth)
        previous = engine.snapshot(before, self.arms, self.cuts)
        paid = engine.Reader._pay(self, birth, law, payer)
        require(paid["physical"]["passes"] and paid["physical"]["gate"]["ordered_stage_sha256"] == offer["stage_sha256"],
                "The physical whole-stage check differs from the actual accepted write")
        self.retained_steps.append({"birth": birth, "knot": law, "payer": payer, "arms": paid})
        self.stage, self.age = after, birth
        current = engine.snapshot(after, self.arms, self.cuts)
        old_n, n = previous["width"], current["width"]
        require(n in (old_n, old_n + 1), "A fresh distinction skipped a name")
        if n != old_n:
            self.born[old_n] = birth
        holders = sorted(h for h in law if h in self.born and self.born[h] < birth)
        all_paid = all(paid[name]["passes"] for name in ALL_FOURTEEN)
        ten = all(paid[name]["passes"] for name in GOVERNING_TEN)
        sources = source_words(current)
        for name, words in sources.items():
            require(set(words) <= set(self.source_before[name]), "An actual write reopened a source sign")
            if not words:
                self.first_source_closure.setdefault(name, birth)
        self.counts.update(physical_births=1, watched_holder_births=bool(holders), paid_births=all_paid,
                           all_fourteen_paid_births=all_paid, governing_ten_paid_births=ten, viable_source_sign_births=all(sources.values()),
                           paid_and_source_sign_births=all_paid and all(sources.values()))
        panels = self._panels(birth, before, law, payer, holders, previous, current, all_paid, ten)
        self.prefixes.append({"birth": birth, "knot": law, "payer": payer, "eligible_holders": holders,
                              "all_primary_paid": all_paid, "all_fourteen_paid": all_paid, "governing_ten_paid": ten,
                              "source_signs_open_before": self.source_before, "source_signs_open": sources, "panels": panels})
        self.source_before = sources
        return self.decision

    def _panels(self, birth, before, law, payer, holders, previous, current, all_paid, ten):
        panels = []
        if not holders:
            return panels
        with ExitStack() as stack:
            pre = read.Projection(stack, before, (1 << previous["width"]) - 1)
            post = read.Projection(stack, self.stage, (1 << current["width"]) - 1)
            for h in holders:
                for slot in SLOTS:
                    axes = S[:slot] + (h,) + S[slot + 1:]
                    initial = pre.table(axes)
                    old = read.table_mask(initial)
                    new = read.table_mask(post.table(axes, prior=initial, new_mask=read.law_mask(law)))
                    lost = tuple(read.listed(old & ~new))
                    exact = old == read.FULL and new.bit_count() == 14
                    panel = {"holder": h, "holder_birth": self.born[h], "slot": slot, "axes": axes, "before_mask": old,
                             "after_mask": new, "words_lost": lost, "exact_16_to_14": exact}
                    panels.append(panel)
                    self.counts.update(panels=1, changed=bool(lost), exact=exact)
                    if not exact:
                        continue
                    canonical_test = transfer.score.native.verified(tuple(read.listed(new)), slot)
                    require(lost[0].translate(read.FLIP) == lost[1] and canonical_test["is_knot"], "A target exact loss failed complement or K1–K3")
                    detail = self._score(birth, before, law, payer, panel, canonical_test, previous, current, post, all_paid, ten)
                    self.losses.append(detail)
                    if detail["primary"] and self.decision is None:
                        self.decision = {key: detail[key] for key in ("birth", "knot", "payer", "axes", "holder", "holder_birth", "slot", "words")}
                        self.decision.update(all_fourteen_paid=True, governing_ten_paid=True, stronger_older=detail["gates"]["stronger_primary"])
        return panels

    def _score(self, birth, before, knot, payer, panel, canonical_test, previous, current, post, all_paid, ten):
        axes, slot, words = panel["axes"], panel["slot"], panel["words_lost"]
        tables = {"before": signed_tables(previous, axes, self.arms), "after": signed_tables(current, axes, self.arms)}
        end, n, signed = tables["after"], current["width"], {}
        active = {name: arm for name, arm in self.arms.items() if end[name]["paid_reached"]}
        for name, arm in active.items():
            transfer.layout_proof(arm, self.stage, current["raw"][name])
        for word in words:
            signed[word] = self._signed(before, axes, slot, word, current, post, end, active, n, all_paid, ten)
        gates = {name: all(row["gates"][name] for row in signed.values()) for name in SIGNED_GATES}
        self.counts.update(gates)
        return {"birth": birth, "knot": knot, "payer": payer, **panel, "words": words, "canonical": canonical_test,
                "gates": gates, "primary": gates["primary"], "signed": signed, "paid_and_literal_tables": tables}

    def _signed(self, before, axes, slot, word, current, post, end, active, n, all_paid, ten):
        source_sign = aligned_sign(axes, word, slot)
        opened, results = {}, {}
        for name, mark in RESTORATIONS.items():
            aligned = ALIGNED[source_sign][mark] if source_sign is not None else None
            opened[name], results[name] = restoration(current, name, axes, word, aligned, end[name]["target"], active.get(name))
        require(opened["omit_65"].keys() == opened["fresh_null_65"].keys() and opened["bare_K"].keys() == opened["fresh_null"].keys(),
                "The literal and matched neutral returns disagree")
        h = (axes[slot], word[slot])
        under_65 = switched(opened["omit_65"], post, moving=(NEW, word[0]), held=(OLD, word[2]), h=h)
        under_58 = switched(opened["bare_K"], post, moving=(OLD, word[2]), held=(NEW, word[0]), h=h)
        for record, truth, null in ((under_65, "fresh_true_65", "fresh_null_65"), (under_58, "fresh_true", "fresh_null")):
            for row in record["rows"]:
                if null in active:
                    row["paid_null_restoration"] = paid_lift(active[null], int(row["restoration"], 16), n)
                if truth in active and row["intact_fixed_h_and_reversed"] is not None:
                    row["paid_true_fixed_h_and_reversed"] = paid_lift(active[truth], int(row["intact_fixed_h_and_reversed"], 16), n)
        siblings = whole_siblings(before, post, axes, word, slot, n)
        for name in ("fresh_true_65", "fresh_true", "requested_intact"):
            if name in active:
                arm = active[name]
                for row in siblings["rows"]:
                    if row["after_sibling"] is not None:
                        row.setdefault("paid_true_sibling_lifts", {})[name] = paid_lift(arm, int(row["after_sibling"], 16), n)
        gates = {"aligned_sign": source_sign is not None, "all_intact_siblings": siblings["all_survive"],
                 "immediate_only_S": all(results[name]["aligned_only"] for name in ("omit_65", "fresh_null_65")),
                 "fixed_h_and_44_switch_46": under_65["counts"].get("fixed_h_admits_reversal", 0) > 0,
                 "older_58_only_R": all(results[name]["aligned_only"] for name in ("bare_K", "fresh_null")),
                 "lower_only_Q": results["omit_D"]["aligned_only"], "introducing_only_Q": results["omit_J"]["aligned_only"],
                 "older_fixed_h_and_46_switch_44": under_58["counts"].get("fixed_h_admits_reversal", 0) > 0,
                 "older_released_h_and_fixed_46_switch_44": under_58["counts"].get("released_h_admits_reversal", 0) > 0}
        raw = all(gates[name] for name in LOGICAL_GATES)
        strong = raw and gates["older_fixed_h_and_46_switch_44"]
        gates.update(raw_primary=raw, stronger_raw=strong, all_fourteen_paid=all_paid, governing_ten_paid=ten,
                     primary=raw and all_paid, ten_only_complete=raw and ten and not all_paid, stronger_primary=strong and all_paid)
        self.sign_counts.update(gates)
        return {"source_sign": source_sign, "gates": gates, "intact_siblings": siblings, "restorations": results,
                "immediate_65_fixed_originals": under_65, "older_58_fixed_originals": under_58}

    def receipts(self):
        return deepcopy({"start": self.start, "end": self.age, "configuration": self.settings, "fork_stage_sha256": self.fork_digest,
                         "source_references": self.references, "control_roles": self.roles, "primary_paid_roles": ALL_FOURTEEN,
                         "governing_ten_roles": GOVERNING_TEN, "initial_paid_stage_sha256": self.paid_initial, "tally": dict(self.counts),
                         "signed_tally": dict(self.sign_counts), "prefixes": self.prefixes, "losses": self.losses, "decision": self.decision,
                         "retained_steps": self.retained_steps, "first_failures": {name: arm.first_failure for name, arm in self.arms.items()},
                         "source_word_first_closed": self.first_source_closure, "whole_stage_certificates": self.book.proofs})


def start(base, births, events):
    """Authenticate the 65 fixed births and attach their fourteen exact-payer histories."""
    _authenticate(base, births, tuple(events))
    return Reader(_fixed_origin())
