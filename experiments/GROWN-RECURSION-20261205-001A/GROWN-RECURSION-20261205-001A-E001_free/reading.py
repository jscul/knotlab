"""Read the next four-grown-distinction use after the licensed birth 99."""

from collections import Counter
from contextlib import ExitStack
from copy import deepcopy
from functools import cache
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from subprocess import check_output


ROOT = Path(__file__).resolve().parents[3]
PARENT = "FREE-READING-AFTER-65-20261205-001"
SEAL = "3a2e1cbab25a078bbb4dba20ecf5b9d5881c5b4e"
FAMILY = f"{PARENT}/{PARENT}-E001_free"
TAPE = f"artifacts/{FAMILY}/streams/stream-7"
PREPARATION = f"research/{PARENT}/next_payment"
MARK, SLOT = 99, 1
LAW, PAYER, THIRD = (25, 46, 58), (25, 58), 46
STAGE_SHA256 = "a047cf9794b4808c2de135cb2bacb1910541d0a4a23beb90ac55f9fc40830f90"
T, S, R, Q = (46, 4, 44, 58), (46, 4, 44, 25), (3, 4, 44, 25), (3, 4, 18, 25)
GROWN, T_WORDS = (46, 44, 58), ("0000", "1111")
SOURCES = {"T": (T, T_WORDS), "S": (S, ("0001", "1110")), "R": (R, ("0110", "1001")), "Q": (Q, ("0110", "1001"))}
ALIGNMENT = {"0000": {"T": "0000", "S": "0001", "R": "1001", "Q": "1001"},
             "1111": {"T": "1111", "S": "1110", "R": "0110", "Q": "0110"}}
RESTORATIONS = {"omit_99": "T", "fresh_null_99": "T", "omit_65": "S", "fresh_null_65": "S",
                "bare_K": "R", "fresh_null": "R", "omit_D": "Q", "omit_J": "Q"}
NEW_ROLES = {"omit_51": "omit_99", "fresh_true": "fresh_true_99", "fresh_null": "fresh_null_99"}
REVERSALS = {99: ("omit_99", "fresh_null_99", "fresh_true_99", 58),
             65: ("omit_65", "fresh_null_65", "fresh_true_65", 46),
             58: ("bare_K", "fresh_null", "fresh_true", 44)}
CORE = ("aligned_sign", "all_intact_siblings", "newest_only_T", "fixed_99_mate", "inherited_65_only_S",
        "older_58_only_R", "lower_only_Q", "introducing_only_Q")
SIGNED_GATES = (*CORE, "fixed_65_mate", "fixed_58_mate", "raw_core", "raw_primary", "raw_strongest", "all_seventeen_paid",
                "core", "primary", "strongest")


def archived(path):
    raw = check_output(["git", "show", f"{SEAL}:{path}"], cwd=ROOT)
    return raw, {"seal": SEAL, "path": path, "sha256": sha256(raw).hexdigest()}


def load_inherited():
    relative = f"experiments/{FAMILY}/reading.py"
    frozen, reference = archived(relative)
    path = ROOT / relative
    if path.read_bytes() != frozen:
        raise ValueError("The inherited birth-65 reader differs from its scientific seal")
    spec = spec_from_file_location("b391_birth65_reader", path)
    loaded = module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded, reference


older, OLDER_REFERENCE = load_inherited()
engine, transfer, read, require = older.engine, older.transfer, older.read, older.require
ALL_SEVENTEEN = (*older.ALL_FOURTEEN, *NEW_ROLES.values())
GOVERNING_THIRTEEN = (*older.GOVERNING_TEN, *NEW_ROLES.values())


@cache
def _fixed_prefix():
    anchor = older.archived_prefix()
    tape, tape_ref = archived(f"{TAPE}/physical.json")
    text = tape.decode("ascii")
    take = transfer.prior.array_prefix
    count = MARK - 1 - older.MARK
    later_laws = read.laws_of(take(text, "births", count))
    later_events = take(text, "accepted_events", count)
    raw, source_ref = archived(f"{PREPARATION}/result.json")
    source = json.loads(raw)["evidence"]
    licensed = {**source["licensed_tip"], "gate_reason": "licensed_whole_stage"}
    births = anchor["births"] + later_laws + (LAW,)
    events = (*anchor["events"], *later_events, licensed)
    base = anchor["base"]
    require(len(births) == len(events) == MARK and source["stream"] == 7 and source["recorded_prefix_ends"] == MARK - 1
            and read.stamp(base + births[:-1]) == source["recorded_prefix_sha256"]
            and read.stamp(base + births) == licensed["stage_sha256"] == STAGE_SHA256
            and tuple(licensed["held_pair"]) == PAYER and licensed["third"] == THIRD and not licensed["drawn"]
            and source["prior_fourteen_pay"] and source["inherited_actual_offers"] == 340 and source["after_tip_growth"] == 0,
            "The fixed history is not the licensed alternative 99")
    refs = (*anchor["references"], OLDER_REFERENCE, tape_ref, source_ref)
    return base, births, events, refs, source


def archived_prefix():
    base, births, events, refs, _ = _fixed_prefix()
    return {"base": base, "births": births, "events": deepcopy(events), "stage": base + births, "references": deepcopy(refs)}


def _authenticate(base, births, events):
    old_base, old_births, old_events, _, _ = _fixed_prefix()
    require(read.laws_of(base) == old_base and read.laws_of(births) == old_births and len(events) == MARK,
            "The source must retain the 97 actual and two licensed births")
    for age, (event, expected) in enumerate(zip(events, old_events, strict=True), 1):
        fields = older.EVENT_FIELDS
        if age in (65, MARK):
            require(event.get("origin") == "licensed_alternate" and event.get("drawn") is False and event.get("raw_draw") is None,
                    f"The supplied birth {age} has been counted as a free draw")
        require(older.canonical({key: event.get(key) for key in fields}) == older.canonical({key: expected.get(key) for key in fields})
                and event.get("absolute_birth", age) == age, f"The fixed accepted event differs at birth {age}")


def _inherited_through_98():
    base, births, events, _, _ = _fixed_prefix()
    reader = older.start(base, births[:older.MARK], events[:older.MARK])
    original, source_ref = archived(f"{TAPE}/readings.json.gz")
    expected = transfer.prior.array_prefix(gzip.decompress(original).decode("ascii"), "retained_steps", MARK - 1 - older.MARK)
    stage = reader.stage
    for age, row in enumerate(expected, older.MARK + 1):
        stage += (births[age - 1],)
        require(reader.observe(age, stage[-1], stage, offer=events[age - 1]) is None
                and older.canonical(reader.retained_steps[-1]) == older.canonical(row),
                f"The fourteen earlier exact-payer roles differ at recorded birth {age}")
    return reader, source_ref


@cache
def _fixed_origin():
    base, births, events, refs, summary = _fixed_prefix()
    old, observed_ref = _inherited_through_98()
    before, stage = old.stage, base + births
    found = old.observe(MARK, LAW, stage, offer=events[-1])
    require(found and tuple(found["axes"]) == T and tuple(found["words"]) == T_WORDS and found["stronger_older"],
            "The licensed source fails the previous level's strongest signed test")
    raw, preparation_ref = archived(f"{PREPARATION}/receipts.json.gz")
    body = gzip.decompress(raw)
    require(sha256(body).hexdigest() == summary["receipts_gzip_payload_sha256"], "The sealed source receipt has changed")
    archived_details = json.loads(body)
    require(older.canonical(old.retained_steps[-1]["arms"]) == older.canonical(archived_details["earlier_tip_payments"]),
            "A previously matched history cannot reproduce the licensed tip")
    local = transfer.prepare_local(base, births, archived_details["source_configuration"], events[-1])
    require(local["passes"] and older.canonical(local["selection"]) == older.canonical(summary["local_preparation"]["selection"]),
            "The local neutral preparation differs at 99")
    omitted = len(base) + MARK - 1
    cuts = {**old.cuts, "omit_99": (omitted,), "fresh_true_99": (), "fresh_null_99": (omitted,)}
    paid = {**{name: arm.export() for name, arm in old.arms.items()},
            **{NEW_ROLES[name]: layout for name, layout in local["layouts"].items()}}
    checks, roles = {}, {}
    for name, arm in engine._arms(paid).items():
        literal = engine.source.paired.erased(stage, cuts[name])
        gate = old.book.check(arm.stage)
        require(gate["passes"], "A fixed role lacks a lawful whole-stage anchor")
        checks[name] = {"gate": gate, "projection": transfer.layout_proof(arm, stage, literal)}
        roles[name] = {"omitted_ordered_indices": cuts[name], "omitted_physical_knots": tuple(stage[i] for i in cuts[name]),
                       "source_restriction": RESTORATIONS.get(name), "required_for_primary": True,
                       "governing_thirteen": name in GOVERNING_THIRTEEN}
    require(len(paid) == len(cuts) == len(ALL_SEVENTEEN) == 17 and set(paid) == set(cuts) == set(ALL_SEVENTEEN),
            "Expected all seventeen finished source comparisons")
    settings = {"T": T, "S": S, "R": R, "Q": Q, "alignment": ALIGNMENT,
                **{f"{name}_words": words for name, (_, words) in SOURCES.items()}, "slot": SLOT}
    return {"birth": MARK, "stage": stage, "pre_mark_stage": before, "cuts": cuts, "paid": paid, "configuration": settings,
            "source_references": (*refs, observed_ref, preparation_ref), "control_roles": roles, "role_gates_and_projections": checks,
            "local_preparation": local["selection"], "licensed_offer": events[-1], "older_component_decision": found,
            "inherited_paid_at_99": old.retained_steps[-1], "archived_signed_source_counts": summary["signed_original_counts"]}


def fork_certificate():
    source = _fixed_origin()
    snapshot = engine.snapshot(source["stage"], engine._arms(source["paid"]), source["cuts"])
    broad, held = source_words(snapshot)
    return deepcopy({**source, "fork_stage_sha256": read.stamp(source["stage"]), "source_signs_at_fork": broad,
                     "source_signs_with_retained_grown": held, "new_draws": 0})


def source_words(snapshot):
    """Read bare source liveness and liveness with the three retained grown values."""
    broad, held = {}, {}
    for role, mark in RESTORATIONS.items():
        axes, words = SOURCES[mark]
        with ExitStack() as stack:
            board = read.Projection(stack, snapshot["raw"][role], (1 << snapshot["width"]) - 1)
            broad[role] = [w for w in words if board.read(axes, w) is not None]
            held[role] = [s for s in T_WORDS if board.read_units(read.literals(axes, ALIGNMENT[s][mark])
                          + read.literals(GROWN, s[0] * len(GROWN))) is not None]
        require(len(broad[role]) in (0, 2) and len(held[role]) in (0, 2), "A literal source loses only one complementary sign")
    return broad, held


def aligned_sign(axes, word):
    require(tuple(v for i, v in enumerate(axes) if i != SLOT) == GROWN, "The target keeps the three assigned grown distinctions")
    eligible = [s for s in T_WORDS if all(word[i] == s[i] for i in range(len(T)) if i != SLOT)]
    return eligible[0] if eligible else None


def signed_tables(snapshot, axes, arms):
    """Reuse the older literal and paid tables and add the newest restriction alone."""
    tables = older.signed_tables(snapshot, axes, arms)
    n = snapshot["width"]
    exclude = tuple([-x for x in read.literals(T, word)] for word in T_WORDS)
    for name, stage in snapshot["raw"].items():
        with ExitStack() as stack:
            real = read.Projection(stack, stage, (1 << n) - 1, exclude)
            raw = older.word_table(real, axes)
            record = {"raw": raw}
            if (paid := snapshot["paid"][name]) is not None:
                old = arms[name]
                arm = engine.Arm(name, paid, old.shifts, old.private_bits)
                blocked = tuple([-x for x in read.literals(arm.names(T), word)] for word in T_WORDS)
                fitted = read.Projection(stack, paid, (1 << (n + len(arm.private_bits))) - 1, blocked)
                matches = older.word_table(fitted, arm.names(axes))
                require(raw.keys() == matches.keys(), "The paid T-only projection changes the literal target table")
                record.update(paid=matches, lifts_of_raw_witnesses={word: older.paid_lift(arm, int(state, 16), n)
                                                                    for word, state in raw.items()})
        tables[name]["target"]["T_only"] = record
    return tables


def reimposed_witness(stage, n, axes, word, source_axes, banned_words):
    clauses = tuple([-x for x in read.literals(source_axes, bad)] for bad in banned_words)
    with ExitStack() as stack:
        return read.Projection(stack, stage, (1 << n) - 1, clauses).read(axes, word)


def restoration(snapshot, role, axes, word, source_sign, table, arm):
    """Require the one aligned old word, in addition to testing the full exclusion."""
    mark = RESTORATIONS[role]
    source_axes, excluded = SOURCES[mark]
    expected = ALIGNMENT[source_sign][mark] if source_sign is not None else None
    stage, n = snapshot["raw"][role], snapshot["width"]
    originals = engine.original_models(stage, axes, word, n)
    bypass = reimposed_witness(stage, n, axes, word, source_axes, (expected,)) if originals and expected else None
    blocked_both = bool(originals) and word not in table[f"{mark}_only"]["raw"]
    aligned_only = bool(originals) and expected is not None and bypass is None
    require(not aligned_only or blocked_both, "Reimposing the entire exclusion reopens a singly blocked word")
    records = {hex(u): {"raw": hex(state), "source_word": read.bits(state, source_axes)}
               for u, state in sorted(originals.items())}
    if arm is not None:
        width = n + len(arm.private_bits)
        matched = engine.original_models(arm.stage, arm.names(axes), word, width)
        require(matched.keys() == originals.keys(), "A paid deletion changes a complete-original restoration cohort")
        if originals and expected:
            fitted = reimposed_witness(arm.stage, width, arm.names(axes), word, arm.names(source_axes), (expected,))
            require((fitted is None) == (bypass is None), "The paid aligned reimposition disagrees with its literal comparison")
        for u, state in originals.items():
            records[hex(u)].update(paid_model=hex(matched[u]), paid_lift=older.paid_lift(arm, state, n))
    return originals, {"source_mark": mark, "expected_source_word": expected, "count": len(originals), "originals": records,
                       "aligned_only": aligned_only, "aligned_bypass": None if bypass is None else hex(bypass),
                       "reimposing_source_blocks_all": blocked_both, "paid_reached": arm is not None}


def siblings(before, intact, axes, word, slot, n):
    """Hold all originals and every other target value while reversing the later holder."""
    supported = engine.original_models(before, axes, word, n)
    sibling = word[:slot] + word[slot].translate(read.FLIP) + word[slot + 1:]
    expected = read.literals(axes, sibling)
    counts, rows = Counter(), []
    for original, state in sorted(supported.items()):
        pins = older.pinned_original(original)
        mate = intact.read_units(pins + expected)
        after = mate if mate is not None else intact.read_units(pins)
        status = "sibling" if mate is not None else "requires_retained_grown_change" if after is not None else "erased"
        if after is not None:
            require(after & read.ORIGINAL_MASK == original, "An after witness changes a complete original input")
        counts[status] += 1
        rows.append({"original_input": hex(original), "before": hex(state), "after_sibling": None if mate is None else hex(mate),
                     "any_intact": None if after is None else hex(after), "class": status})
    require(rows, "The lost sign lacks a complete original before-state")
    return {"word": word, "sibling": sibling, "signed_counts": dict(counts), "rows": rows,
            "cohort": len(rows), "all_survive": counts["sibling"] == len(rows)}


def fixed_mates(originals, intact, axes, word, moving, *, h=None):
    """Change one grown port at fixed U and fixed other ports, with h also fixed or released."""
    held = tuple(v for v in GROWN if v != moving)
    held_word = "".join(word[axes.index(v)] for v in held)
    former = word[axes.index(moving)]
    opposite = former.translate(read.FLIP)
    later = [] if h is None else read.literals((h,), word[axes.index(h)])
    before_pin = read.literals((moving,), former)
    after_pin = read.literals((moving,), opposite)
    counts, rows = Counter(), []
    for u, state in sorted(originals.items()):
        same = older.pinned_original(u) + read.literals(held, held_word)
        fixed = intact.read_units(same + later + after_pin)
        require(intact.read_units(same + later + before_pin) is None, "The intact history still permits the returned target word")
        released = fixed if fixed is not None else intact.read_units(same + after_pin)
        unchanged = intact.read_units(same + before_pin) if h is not None else None
        counts.update(fixed_h_admits_reversal=fixed is not None, released_h_admits_reversal=released is not None,
                      released_h_requires_reversal=released is not None and unchanged is None)
        rows.append({"original_input": hex(u), "restoration": hex(state),
                     "intact_fixed_h_and_reversed": None if fixed is None else hex(fixed),
                     "intact_released_h_and_reversed": None if released is None else hex(released),
                     "intact_released_h_without_reversal": None if unchanged is None else hex(unchanged)})
    return {"moving": moving, "held": held, "h": h, "counts": dict(counts), "rows": rows}


class Reader:
    """Read one registered slot on each actual later use and advance every paid history once."""

    def __init__(self, origin):
        self.age = self.start = origin["birth"]
        self.stage, self.settings = origin["stage"], deepcopy(origin["configuration"])
        self.cuts, self.arms = origin["cuts"], engine._arms(origin["paid"])
        self.roles, self.references = origin["control_roles"], origin["source_references"]
        self.book = engine.source.old_gates.GateBook()
        current = engine.snapshot(self.stage, self.arms, self.cuts)
        self.source_before, self.with_grown_before = source_words(current)
        self.paid_initial = {name: read.stamp(arm.stage) for name, arm in self.arms.items()}
        self.fork_digest = read.stamp(self.stage)
        self.born, self.source_closed, self.with_grown_closed = {}, {}, {}
        self.prefixes, self.losses, self.retained_steps = [], [], []
        self.decision = None
        self.counts = Counter(dict.fromkeys(("physical_births", "watched_holder_births", "panels", "changed", "exact",
                                             "paid_births", "all_seventeen_paid_births", "governing_thirteen_paid_births",
                                             "viable_source_sign_births", "all_source_signs_with_grown_births",
                                             "paid_and_source_sign_births", *SIGNED_GATES), 0))
        self.sign_counts = Counter(dict.fromkeys(SIGNED_GATES, 0))

    def observe(self, birth, knot, full_stage_after, *, offer):
        require(birth == self.age + 1 and self.decision is None, "The reader skipped a birth or continued past its provisional stop")
        before, law, after = self.stage, tuple(knot), read.laws_of(full_stage_after)
        payer = engine.source.validate_accepted(before, law, after, offer, birth)
        previous = engine.snapshot(before, self.arms, self.cuts)
        paid = engine.Reader._pay(self, birth, law, payer)
        require(paid["physical"]["passes"] and paid["physical"]["gate"]["ordered_stage_sha256"] == offer["stage_sha256"],
                "The physical whole-stage check differs from the actual accepted write")
        self.retained_steps.append({"birth": birth, "knot": law, "payer": payer, "arms": paid})
        self.stage, self.age = after, birth
        snapshot = engine.snapshot(after, self.arms, self.cuts)
        n, old_n = snapshot["width"], previous["width"]
        require(n in (old_n, old_n + 1), "A fresh name was skipped")
        if n != old_n:
            self.born[old_n] = birth
        holders = sorted(v for v in law if v in self.born and self.born[v] < birth)
        all_paid = all(paid[name]["passes"] for name in ALL_SEVENTEEN)
        thirteen = all(paid[name]["passes"] for name in GOVERNING_THIRTEEN)
        current, held = source_words(snapshot)
        for earlier, later, closed in ((self.source_before, current, self.source_closed), (self.with_grown_before, held, self.with_grown_closed)):
            for name, signs in later.items():
                require(set(signs) <= set(earlier[name]), "A retained actual knot reopened a source sector")
                if not signs:
                    closed.setdefault(name, birth)
        self.counts.update(physical_births=1, watched_holder_births=bool(holders), paid_births=all_paid,
                           all_seventeen_paid_births=all_paid, governing_thirteen_paid_births=thirteen,
                           viable_source_sign_births=all(current.values()), all_source_signs_with_grown_births=all(held.values()),
                           paid_and_source_sign_births=all_paid and all(held.values()))
        panels = self._panels(birth, before, law, payer, holders, previous, snapshot, all_paid)
        self.prefixes.append({"birth": birth, "knot": law, "payer": payer, "eligible_holders": holders, "panels": panels,
                              "all_primary_paid": all_paid, "all_seventeen_paid": all_paid, "governing_thirteen_paid": thirteen,
                              "source_signs_open_before": self.source_before, "source_signs_open": current,
                              "source_signs_with_grown_before": self.with_grown_before, "source_signs_with_grown": held})
        self.source_before, self.with_grown_before = current, held
        return self.decision

    def _panels(self, birth, before, knot, payer, holders, previous, current, paid):
        panels = []
        if not holders:
            return panels
        with ExitStack() as stack:
            pre = read.Projection(stack, before, (1 << previous["width"]) - 1)
            post = read.Projection(stack, self.stage, (1 << current["width"]) - 1)
            for h in holders:
                axes = (46, h, 44, 58)
                first = pre.table(axes)
                before_mask = read.table_mask(first)
                after_mask = read.table_mask(post.table(axes, prior=first, new_mask=read.law_mask(knot)))
                require(not after_mask & ~before_mask, "A new write reopens an old target word")
                lost = tuple(read.listed(before_mask & ~after_mask))
                exact = before_mask == read.FULL and after_mask.bit_count() == 14
                panel = {"holder": h, "holder_birth": self.born[h], "slot": SLOT, "axes": axes, "before_mask": before_mask,
                         "after_mask": after_mask, "words_lost": lost, "exact_16_to_14": exact}
                panels.append(panel)
                self.counts.update(panels=1, changed=bool(lost), exact=exact)
                if not exact:
                    continue
                canonical = transfer.score.native.verified(tuple(read.listed(after_mask)), SLOT)
                require(lost[0].translate(read.FLIP) == lost[1] and canonical["is_knot"], "An exact signed loss fails complement or K1–K3")
                result = self._score(birth, before, knot, payer, panel, canonical, previous, current, post, paid)
                self.losses.append(result)
                if result["primary"] and self.decision is None:
                    self.decision = {key: result[key] for key in ("birth", "knot", "payer", "axes", "holder", "holder_birth", "slot", "words")}
                    self.decision.update(all_seventeen_paid=True, core=True, primary=True, strongest=result["gates"]["strongest"])
        return panels

    def _score(self, birth, before, knot, payer, panel, canonical, previous, current, post, paid):
        axes, words = panel["axes"], panel["words_lost"]
        views = {"before": signed_tables(previous, axes, self.arms), "after": signed_tables(current, axes, self.arms)}
        after = views["after"]
        active = {name: arm for name, arm in self.arms.items() if after[name]["paid_reached"]}
        for name, arm in active.items():
            transfer.layout_proof(arm, self.stage, current["raw"][name])
        signed = {word: self._sign(before, current, after, active, post, axes, word, paid) for word in words}
        gates = {name: all(row["gates"][name] for row in signed.values()) for name in SIGNED_GATES}
        self.counts.update(gates)
        return {"birth": birth, "knot": knot, "payer": payer, **panel, "words": words, "canonical": canonical,
                "signed": signed, "gates": gates, "primary": gates["primary"], "paid_and_literal_tables": views}

    def _sign(self, before, current, tables, active, intact, axes, word, paid):
        n = current["width"]
        source = aligned_sign(axes, word)
        retained, returns = {}, {}
        for name in RESTORATIONS:
            retained[name], returns[name] = restoration(current, name, axes, word, source, tables[name]["target"], active.get(name))
        reversals = {}
        for age, (literal, neutral, truth, port) in REVERSALS.items():
            require(retained[literal].keys() == retained[neutral].keys(), "A matched neutral changes the literal deletion cohort")
            record = fixed_mates(retained[literal], intact, axes, word, port, h=axes[SLOT])
            for row in record["rows"]:
                if neutral in active:
                    row["paid_null_restoration"] = older.paid_lift(active[neutral], int(row["restoration"], 16), n)
                if truth in active and row["intact_fixed_h_and_reversed"] is not None:
                    value = int(row["intact_fixed_h_and_reversed"], 16)
                    row["paid_true_fixed_h_and_reversed"] = older.paid_lift(active[truth], value, n)
            reversals[age] = record
        mates = siblings(before, intact, axes, word, SLOT, n)
        for name in ("fresh_true_99", "fresh_true_65", "fresh_true", "requested_intact"):
            if name in active:
                for row in mates["rows"]:
                    if row["after_sibling"] is not None:
                        lifted = older.paid_lift(active[name], int(row["after_sibling"], 16), n)
                        row.setdefault("paid_true_sibling_lifts", {})[name] = lifted
        gates = {"aligned_sign": source is not None, "all_intact_siblings": mates["all_survive"],
                 "newest_only_T": all(returns[name]["aligned_only"] for name in ("omit_99", "fresh_null_99")),
                 "inherited_65_only_S": all(returns[name]["aligned_only"] for name in ("omit_65", "fresh_null_65")),
                 "older_58_only_R": all(returns[name]["aligned_only"] for name in ("bare_K", "fresh_null")),
                 "lower_only_Q": returns["omit_D"]["aligned_only"], "introducing_only_Q": returns["omit_J"]["aligned_only"]}
        for age in REVERSALS:
            gates[f"fixed_{age}_mate"] = reversals[age]["counts"].get("fixed_h_admits_reversal", 0) > 0
        raw_core = all(gates[name] for name in CORE)
        primary = raw_core and gates["fixed_65_mate"]
        strongest = primary and gates["fixed_58_mate"]
        gates.update(raw_core=raw_core, raw_primary=primary, raw_strongest=strongest, all_seventeen_paid=paid,
                     core=raw_core and paid, primary=primary and paid, strongest=strongest and paid)
        self.sign_counts.update(gates)
        return {"source_sign": source, "gates": gates, "intact_siblings": mates, "restorations": returns, "fixed_original_mates": reversals}

    def receipts(self):
        return deepcopy({"start": self.start, "end": self.age, "configuration": self.settings, "fork_stage_sha256": self.fork_digest,
                         "source_references": self.references, "control_roles": self.roles, "primary_paid_roles": ALL_SEVENTEEN,
                         "governing_thirteen_roles": GOVERNING_THIRTEEN, "initial_paid_stage_sha256": self.paid_initial,
                         "tally": dict(self.counts), "signed_tally": dict(self.sign_counts), "prefixes": self.prefixes, "losses": self.losses,
                         "decision": self.decision, "retained_steps": self.retained_steps,
                         "first_failures": {name: arm.first_failure for name, arm in self.arms.items()}, "source_word_first_closed": self.source_closed,
                         "source_word_with_grown_first_closed": self.with_grown_closed, "whole_stage_certificates": self.book.proofs})


def start(base, births, events):
    """Verify the fixed physical history and attach the seventeen paid comparisons."""
    _authenticate(base, births, tuple(events))
    return Reader(_fixed_origin())
