"""The final two accepted writes of a shortest deterministic three-transfer path."""

from collections import Counter, defaultdict
from contextlib import ExitStack
from copy import deepcopy
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from pathlib import Path
from subprocess import check_output


ROOT = Path(__file__).resolve().parents[3]
PREFIX = "GROWN-RECURSION-20261205-001"
B_CODE = "294cccad2746a4905ff20fb89e0d6e33f4f5cd1d"
C_CODE = "0dc7546c5447ce1178d2ddba7cbbf613a2049fab"
A_CODE = "af5b1fd97fbcf95c674d53fe7e4e8c651b17199b"
LOCAL = {"omit_51": "omit_second", "fresh_true": "fresh_true_second", "fresh_null": "fresh_null_second"}
ROUTES = {"omit_second": "T", "omit_mark": "S", "bare_K": "R", "omit_D": "Q", "omit_J": "Q"}
NEUTRALS = {"fresh_null_second": "omit_second", "fresh_null_mark": "omit_mark", "fresh_null": "bare_K"}
CORE = ("all_siblings", "omit_second_only_aligned", "omit_mark_only_aligned", "bare_K_only_aligned",
        "omit_D_only_aligned", "omit_J_only_aligned", "omit_second_fixed_mate")


def inherited(letter, family, file, seal):
    ticket = PREFIX + letter
    relative = f"experiments/{ticket}/{ticket}-E001_{family}/{file}.py"
    path = ROOT / relative
    raw = check_output(["git", "show", f"{seal}:{relative}"], cwd=ROOT)
    if path.read_bytes() != raw:
        raise ValueError(f"The inherited implementation differs from the frozen record: {relative}")
    spec = spec_from_file_location(f"b394_third_{letter}_{file}", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


receiving = inherited("B", "free", "receiving", B_CODE)
census = inherited("C", "allholders", "census", C_CODE)
all_grown = inherited("A", "free", "reading", A_CODE)
sat = census.sat
engine, transfer, read, require = receiving.engine, receiving.transfer, receiving.read, receiving.require
SEVENTEEN = (*receiving.ALL_FOURTEEN, *LOCAL.values())
THIRTEEN = (*receiving.GOVERNING_TEN, *LOCAL.values())


def supplied(offer):
    return offer.get("origin") == "licensed_alternate" and offer.get("drawn") is False and offer.get("raw_draw") is None


def _directions(second_reader, result):
    settings = second_reader.settings
    axes, words = tuple(result["axes"]), tuple(result["words"])
    grown = {44, settings["h1"], result["holder"]}
    slots = [i for i, name in enumerate(axes) if name in read.ORIGINALS]
    require(len(grown) == 3 and len(slots) == 1 and set(axes) - {axes[slots[0]]} == grown
            and words[0].translate(read.FLIP) == words[1], "The second mark does not retain exactly three grown names and one original")
    alignment = {}
    for sign in words:
        record = result["signed"][sign]
        inherited_sign = record["source_sign"]
        source = settings["alignment"][inherited_sign]
        for role, label in (("omit_mark", "S"), ("bare_K", "R"), ("omit_D", "Q"), ("omit_J", "Q")):
            realized = record["restorations"][role]
            require(realized["aligned_only"] and realized["expected_source_word"] == source[label],
                    "The second receipt names a different ancestral signed word")
        alignment[sign] = {"T": sign, **source}
    require(all(alignment[words[0]][name].translate(read.FLIP) == alignment[words[1]][name] for name in ("T", "S", "R", "Q")),
            "Both signed source chains must be complements")
    return {**settings, "T": axes, "T_words": words, "alignment": alignment, "h2": result["holder"], "slot": slots[0],
            "held": tuple(name for name in axes if name in grown)}


def prepare(base, births, events, second_reader, decision, *, archived_fixture=False):
    """Start only on a legally paid and signed second mark on the supplied prefix."""
    if decision is None or second_reader is None:
        return {"status": "no_enrollable_second_mark", "passes": False, "reader": None, "enrollment": None}
    base, births, events = read.laws_of(base), read.laws_of(births), tuple(events)
    age, stage = len(births), base + births
    selected = next((row for row in second_reader.losses if row["primary"]), None)
    key = receiving.comparison_key
    require(selected is not None and second_reader.decision is not None and key(selected) == key(decision) == key(second_reader.decision)
            and age == decision["birth"] == second_reader.age and stage == second_reader.stage and len(events) == age
            and all(arm.first_failure is None for arm in second_reader.arms.values()),
            "The source is not the first fully paid second mark")
    require(archived_fixture or (age == 62 and second_reader.start == 60),
            "The third phase can start only at the shortest four-write mark")
    offer = events[-1]
    require(supplied(offer), "A deterministic second mark cannot be represented as a free draw")
    law = births[-1]
    payer = engine.source.validate_accepted(stage[:-1], law, stage, offer, age)
    require(payer == tuple(decision["payer"]), "The second mark's exact payer was substituted")
    config = _directions(second_reader, selected)
    source = {**receiving.first._fixed_origin()["configuration"], "birth": age, "R": config["T"], "R_words": config["T_words"],
              "N": law, "N_payer": payer, "N_third": offer["third"], "source_holder": config["h2"], "g": config["h2"],
              "replaced_slot": decision["slot"], "stage_sha256": read.stamp(stage), "width": engine.source.width(stage)}
    prep = transfer.prepare_local(base, births, source, offer)
    enrollment = {"mark": {name: selected[name] for name in receiving.MARK_FIELDS}, "offer": deepcopy(offer), "configuration": config,
                  "stage_sha256": read.stamp(stage), "preparation_status": prep["status"], "local_preparation": prep.get("selection"),
                  "local_anchor_attempts": prep["attempts"], "eligible_anchor_count": prep["eligible_count"],
                  "observed_mark": False, "archived_fixture": archived_fixture}
    if not prep["passes"]:
        return {"status": "local_preparation_failed", "passes": False, "reader": None, "enrollment": enrollment}
    index = len(base) + age - 1
    cuts = {**second_reader.cuts, "omit_second": (index,), "fresh_true_second": (), "fresh_null_second": (index,)}
    layouts = {**{name: arm.export() for name, arm in second_reader.arms.items()},
               **{LOCAL[name]: row for name, row in prep["layouts"].items()}}
    require(set(layouts) == set(cuts) == set(SEVENTEEN) and len(layouts) == 17, "Expected all seventeen chronological roles")
    return {"status": "enrolled", "passes": True, "enrollment": enrollment,
            "reader": Reader(stage, age, config, layouts, cuts, enrollment)}


def aligned(config, axes, word):
    slot = config["slot"]
    require(all(axes[i] == v for i, v in enumerate(config["T"]) if i != slot) and not set(axes) & set(read.ORIGINALS),
            "The third reading must keep all three grown names and no original")
    matches = [sign for sign in config["T_words"] if all(sign[i] == word[i] for i in range(4) if i != slot)]
    require(len(matches) <= 1, "A third reading fits both complementary antecedents")
    return next(iter(matches), None)


def fixed_mates(origins, board, axes, word, port, slot):
    """Keep the original input and the other grown values. Then optionally release h3."""
    reverse = census.moved(axes, word, port)
    fixed_pins = read.literals(axes, reverse)
    axes_without_h = axes[:slot] + axes[slot + 1:]
    weak_pins = read.literals(axes_without_h, reverse[:slot] + reverse[slot + 1:])
    same_pins = read.literals(axes_without_h, word[:slot] + word[slot + 1:])
    records, counts = {}, Counter()
    for u, deleted in sorted(origins.items()):
        pinned = receiving.previous.pinned_original(u)
        mate = board.read_units(pinned + fixed_pins)
        released = mate if mate is not None else board.read_units(pinned + weak_pins)
        unchanged = board.read_units(pinned + same_pins)
        counts.update(same_h_reversal=mate is not None, released_h_reversal=released is not None,
                      forced_with_h_released=released is not None and unchanged is None)
        records[hex(u)] = {"restored": hex(deleted), "same_h": None if mate is None else hex(mate),
                           "h_released": None if released is None else hex(released),
                           "h_released_without_reversal": None if unchanged is None else hex(unchanged)}
    return {"moving": port, "held": axes_without_h, "counts": dict(counts), "rows": records}


def signed_return(literal, n, axes, word, expected, source_axes):
    states = engine.original_models(literal, axes, word, n)
    bypass = all_grown.reimposed_witness(literal, n, axes, word, source_axes, (expected,)) if states and expected else None
    original_rows = {hex(u): {"state": hex(val), "source_word": read.bits(val, source_axes)} for u, val in states.items()}
    return states, {"expected_source_word": expected, "count": len(states), "originals": original_rows,
                    "only_aligned": bool(states) and expected is not None and bypass is None,
                    "bypass": None if bypass is None else {"state": hex(bypass), "source_word": read.bits(bypass, source_axes)}}


def signed_case(before, after, deletions, axes, words, config):
    """Read full intact and deleted original sets, independently on both signs."""
    slot, n = config["slot"], engine.source.width(after)
    moves = {"omit_second": config["h2"], "omit_mark": config["h1"], "bare_K": 44}
    signed = {}
    with ExitStack() as stack:
        intact = read.Projection(stack, after, (1 << n) - 1)
        for word in words:
            sign = aligned(config, axes, word)
            brothers = all_grown.siblings(before, intact, axes, word, slot, n)
            gates, restored, witnesses = {"all_siblings": brothers["all_survive"], "aligned_sign": sign is not None}, {}, {}
            for name, mark in ROUTES.items():
                expected = config["alignment"][sign][mark] if sign is not None else None
                restored[name], witnesses[name] = signed_return(deletions[name], n, axes, word, expected, config[mark])
                gates[f"{name}_only_aligned"] = witnesses[name]["only_aligned"]
            reversals = {name: fixed_mates(restored[name], intact, axes, word, port, slot) for name, port in moves.items()}
            for name, row in reversals.items():
                gates[f"{name}_fixed_mate"] = row["counts"].get("same_h_reversal", 0) > 0
            signed[word] = {"source_sign": sign, "gates": gates, "intact_siblings": brothers, "restorations": witnesses, "fixed_mates": reversals}
    gates = {k: all(v["gates"][k] for v in signed.values()) for k in next(iter(signed.values()))["gates"]}
    core = gates["aligned_sign"] and all(gates[name] for name in CORE)
    primary = core and gates["omit_mark_fixed_mate"]
    strongest = primary and gates["bare_K_fixed_mate"]
    return {"axes": axes, "slot": slot, "holder": axes[slot], "words": words, "gates": gates, "signed": signed,
            "raw_core": core, "raw_primary": primary, "raw_strongest": strongest}


def raw_cuts(stage, cuts):
    return {name: engine.source.paired.erased(stage, cuts[name]) for name in ROUTES}


def structural_options(stage, born, config, raw, held, counts):
    n, slot = engine.source.width(stage), config["slot"]
    ordered, written = defaultdict(set), set(stage)
    with ExitStack() as stack:
        intact = sat.solver(stack, stage)
        branches = {label: sat.solver(stack, roster) for label, roster in raw.items()}
        twin = sat.twin(stack, raw["omit_second"], stage, n)
        for h in sorted(born):
            axes = config["T"][:slot] + (h,) + config["T"][slot + 1:]
            if sat.whole_mask(intact, axes) != 65535:
                counts["restricted_before"] += 1
                continue
            source = config["T_words"][0]
            signs = config["alignment"][source]
            for val in "01":
                word = sat.at(source, slot, val)
                target = sat.pins(axes, word)
                if any(not board.solve(assumptions=target + sat.pins(config[ROUTES[label]], signs[ROUTES[label]]))
                       for label, board in branches.items()):
                    counts["missing_aligned_source_before"] += 1
                    continue
                mate = census.moved(axes, word, config["h2"])
                if not twin.solve(assumptions=target + sat.pins(config["T"], source) + sat.pins(axes, mate, n)):
                    counts["missing_newest_same_original_mate_before"] += 1
                    continue
                forced = sat.forced_names(intact, axes, word, slot, n)
                require(forced == sat.forced_names(intact, axes, sat.flip(word), slot, n), "Complementary forced names differ")
                for pair in combinations(forced, 2):
                    law = tuple(sorted((*pair, h)))
                    require(law not in written, "The present target violates an already written knot")
                    if any(payer in held for payer in combinations(law, 2)):
                        ordered[law].add((h, word))
    return ordered


def menu(reader, *, book=None):
    """Exhaust the next deterministic spending choices without advancing the reader."""
    config, stage, born = reader.settings, reader.stage, reader.born
    require(reader.enrollment["archived_fixture"] or reader.age == reader.start + 1,
            "The third menu is reserved for the single fresh introduction in the shortest window")
    require(reader.decision is None, "A new menu cannot be opened after the third decision")
    held = {p for law in stage for p in combinations(law, 2)}
    n = engine.source.width(stage)
    report = {"phase": 3, "current_birth": reader.age, "next_birth": reader.age + 1, "pre_stage_sha256": read.stamp(stage),
              "width": n, "distinct_held_pairs": len(held), "postmark_holders": sorted(born), "structural_candidates": [],
              "pure_signed": [], "qualified": [], "refused_signed_spellings": [], "exact_raw_mass": (0, 1), "rejections": {}}
    stopped = [role for role in SEVENTEEN if reader.arms[role].first_failure is not None]
    if stopped:
        report["permanent_zero"] = {"already_unpaid": stopped}
        return report
    raw = raw_cuts(stage, reader.cuts)
    counts, verified = Counter(), False
    options = structural_options(stage, born, config, raw, held, counts)
    report["structural_candidates"] = sorted(options)
    book = reader.book if book is None else book
    for law, cases in sorted(options.items()):
        candidate = stage + (law,)
        cuts = {label: roster + (law,) for label, roster in raw.items()}
        exact = []
        with ExitStack() as stack:
            after = sat.solver(stack, candidate)
            for h, word in sorted(cases):
                slot = config["slot"]
                axes = config["T"][:slot] + (h,) + config["T"][slot + 1:]
                lost = (word, sat.flip(word))
                allowed = 65535 ^ (1 << int(lost[0], 2)) ^ (1 << int(lost[1], 2))
                if sat.whole_mask(after, axes) != allowed:
                    counts["nonexact_target_loss"] += 1
                    continue
                detail = signed_case(stage, candidate, cuts, axes, lost, config)
                detail.update(lost=lost, holder_birth=born[h])
                exact.append(detail)
        if not any(row["raw_core"] for row in exact):
            continue
        if not verified:
            sat.verify_maps(stage, reader.cuts, reader.arms, n)
            verified = True
        report["pure_signed"].append({"knot": law, "panels": exact})
        panels = [row for row in exact if row["raw_primary"]]
        for offer in census.pay(law, held, reader.arms, SEVENTEEN, THIRTEEN, book):
            if offer["all_seventeen"] and panels:
                report["qualified"].append({"knot": law, **offer, "panels": panels})
            else:
                report["refused_signed_spellings"].append({"knot": law, **offer})
    mass = Fraction(9 * len(report["qualified"]), 10 * len(held) * n)
    report.update(exact_raw_mass=(mass.numerator, mass.denominator), rejections=dict(counts))
    return report


def paid_projections(snapshot, arms, row, axes):
    """Compare complete real original sets and single-alignment bypasses on live roles."""
    n, results = snapshot["width"], {}
    for role, roster in snapshot["paid"].items():
        if roster is None:
            results[role] = {"reached": False}
            continue
        arm = arms[role]
        projected = transfer.layout_proof(arm, snapshot["raw"]["physical"], snapshot["raw"][role])
        width = n + len(arm.private_bits)
        route = NEUTRALS.get(role, role)
        proofs = {}
        for word, signed in row["signed"].items():
            original = engine.original_models(snapshot["raw"][role], axes, word, n)
            matched = engine.original_models(roster, arm.names(axes), word, width)
            require(original.keys() == matched.keys(), "A live paid arm changes its full original projections")
            proof = {"originals": {hex(u): {"real": hex(value), "paid_model": hex(matched[u]),
                                          "paid_lift": receiving.previous.paid_lift(arm, value, n)} for u, value in original.items()}}
            if route in ROUTES and (expected := signed["restorations"][route]["expected_source_word"]) is not None:
                source_axes = row["configuration"][ROUTES[route]]
                bypass = all_grown.reimposed_witness(roster, width, arm.names(axes), word, arm.names(source_axes), (expected,))
                require((bypass is None) == (signed["restorations"][route]["bypass"] is None),
                        "A paid arm changes the possibility of an opposite or bypassing source sign")
                proof["paid_bypass"] = None if bypass is None else hex(bypass)
            proofs[word] = proof
        results[role] = {"reached": True, "projection": projected, "signed": proofs}
    return results


def source_overlap(reader):
    """Record each aligned original set separately, with their pairwise intersections."""
    config, stage = reader.settings, reader.stage
    raw = raw_cuts(stage, reader.cuts)
    n = engine.source.width(stage)
    by_sign = {}
    for word in config["T_words"]:
        sets, cases = {}, {}
        for name, mark in ROUTES.items():
            expected = config["alignment"][word][mark]
            states, cases[name] = signed_return(raw[name], n, config["T"], word, expected, config[mark])
            sets[name] = set(states)
        by_sign[word] = {"routes": cases, "overlap": [
            {"roles": (a, b), "originals": list(map(hex, sorted(sets[a] & sets[b])))} for a, b in combinations(sets, 2)]}
    return by_sign


class Reader:
    """Track the exact seventeen comparisons on a deterministic path."""

    def __init__(self, stage, age, config, layouts, cuts, enrollment):
        self.stage, self.age, self.start = stage, age, age
        self.settings, self.arms, self.cuts = deepcopy(config), engine._arms(layouts), cuts
        self.enrollment = deepcopy(enrollment)
        self.book = engine.source.old_gates.GateBook()
        self.born, self.losses, self.retained_steps, self.prefixes = {}, [], [], []
        self.decision = None
        self.fork_digest = read.stamp(stage)
        self.fork_payments = {}
        for name, arm in self.arms.items():
            gate = self.book.check(arm.stage)
            raw = engine.source.paired.erased(stage, cuts[name])
            require(gate["passes"], "An enrolled third comparison is not lawful")
            self.fork_payments[name] = {"gate": gate, "projection": transfer.layout_proof(arm, stage, raw)}

    def menu_state(self):
        return deepcopy({"birth": self.age, "stage": self.stage, "born": self.born, "configuration": self.settings, "cuts": self.cuts,
                         "paid": {name: arm.export() if arm.first_failure is None else None for name, arm in self.arms.items()},
                         "first_failures": {name: arm.first_failure for name, arm in self.arms.items()}})

    def observe(self, birth, knot, full_stage_after, *, offer):
        archived_fixture = self.enrollment["archived_fixture"]
        require(birth == self.age + 1 and self.decision is None, "The third reader skipped a write or continued past its stop")
        require(supplied(offer) or (archived_fixture and receiving._observed(offer)), "A deterministic spelling must not be counted as a free draw")
        before, law, after = self.stage, tuple(knot), read.laws_of(full_stage_after)
        payer = engine.source.validate_accepted(before, law, after, offer, birth)
        old_n, n = engine.source.width(before), engine.source.width(after)
        require(n in (old_n, old_n + 1), "A fresh name was skipped")
        if not archived_fixture:
            require((birth == self.start + 1 and n == old_n + 1)
                    or (birth == self.start + 2 and n == old_n and any(h in law for h in self.born)),
                    "An extra write leaves the shortest six-birth scope")
        if n != old_n:
            self.born[old_n] = birth
        paid = engine.Reader._pay(self, birth, law, payer)
        require(paid["physical"]["passes"] and paid["physical"]["gate"]["ordered_stage_sha256"] == offer["stage_sha256"],
                "The supplied spelling does not pass the full physical gate")
        self.retained_steps.append({"birth": birth, "knot": law, "payer": payer, "arms": paid})
        self.stage, self.age = after, birth
        holders = sorted(h for h in law if h in self.born and self.born[h] < birth)
        all_paid = all(row["passes"] for row in paid.values())
        panels = self._panels(birth, law, payer, before, after, holders, all_paid, not supplied(offer))
        self.prefixes.append({"birth": birth, "knot": law, "payer": payer, "eligible_holders": holders,
                              "all_seventeen_paid": all_paid, "panels": panels, "observed_draw": not supplied(offer)})
        return self.decision

    def _panels(self, birth, law, payer, before, after, holders, all_paid, observed_draw):
        reports = []
        if not holders:
            return reports
        config, snapshot = self.settings, engine.snapshot(after, self.arms, self.cuts)
        literal = {name: snapshot["raw"][name] for name in ROUTES}
        with ExitStack() as stack:
            pre, post = sat.solver(stack, before), sat.solver(stack, after)
            for h in holders:
                slot = config["slot"]
                axes = config["T"][:slot] + (h,) + config["T"][slot + 1:]
                l, r = sat.whole_mask(pre, axes), sat.whole_mask(post, axes)
                lost = tuple(read.listed(l & ~r))
                exact = l == read.FULL and r.bit_count() == 14
                reports.append({"holder": h, "holder_birth": self.born[h], "slot": slot, "axes": axes,
                                "before_mask": l, "after_mask": r, "words_lost": lost, "exact_16_to_14": exact})
                if not exact:
                    continue
                canonical = transfer.score.native.verified(tuple(read.listed(r)), slot)
                require(canonical["is_knot"] and lost[0].translate(read.FLIP) == lost[1], "The third loss fails the finite knot test")
                row = signed_case(before, after, literal, axes, lost, config)
                row.update(birth=birth, knot=law, payer=payer, holder_birth=self.born[h], canonical=canonical, all_seventeen_paid=all_paid,
                           primary=all_paid and row["raw_primary"], strongest=all_paid and row["raw_strongest"],
                           observed_draw=observed_draw, configuration=config)
                row["paid_projections"] = paid_projections(snapshot, self.arms, row, axes)
                self.losses.append(row)
                if row["primary"] and self.decision is None:
                    self.decision = {key: row[key] for key in (*receiving.MARK_FIELDS, "strongest", "observed_draw")}
        return reports

    def receipts(self):
        return deepcopy({"start": self.start, "end": self.age, "configuration": self.settings, "enrollment": self.enrollment,
                         "fork_stage_sha256": self.fork_digest, "primary_paid_roles": SEVENTEEN,
                         "governing_thirteen_roles": THIRTEEN, "fork_payment": self.fork_payments,
                         "prefixes": self.prefixes, "losses": self.losses, "retained_steps": self.retained_steps,
                         "decision": self.decision, "first_failures": {name: arm.first_failure for name, arm in self.arms.items()},
                         "whole_stage_certificates": self.book.proofs})
