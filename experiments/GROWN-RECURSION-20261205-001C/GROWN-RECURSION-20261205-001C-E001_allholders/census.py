"""Enumerate every eligible holder on a fixed reached prebirth stage."""

from collections import Counter, defaultdict
from contextlib import ExitStack
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
from subprocess import check_output


ROOT = Path(__file__).resolve().parents[3]
MENU_SEAL = "294cccad2746a4905ff20fb89e0d6e33f4f5cd1d"
MENU_FILE = "experiments/GROWN-RECURSION-20261205-001B/GROWN-RECURSION-20261205-001B-E001_free/menu.py"
MARK, SLOT = 99, 1
SOURCES = {"omit_99": (46, 4, 44, 58), "omit_65": (46, 4, 44, 25), "bare_K": (3, 4, 44, 25),
           "omit_D": (3, 4, 18, 25), "omit_J": (3, 4, 18, 25)}
SIGNS = {"omit_99": "0000", "omit_65": "0001", "bare_K": "1001", "omit_D": "1001", "omit_J": "1001"}
MATES = {"omit_99": 58, "omit_65": 46, "bare_K": 44}
NEUTRALS = {"fresh_null_99": "omit_99", "fresh_null_65": "omit_65", "fresh_null": "bare_K"}
CORE = ("all_siblings", "omit_99_only_aligned", "omit_65_only_aligned", "bare_K_only_aligned",
        "omit_D_only_aligned", "omit_J_only_aligned", "omit_99_fixed_mate")
MEASURES = ("eligible_holders", "full_before", "orientations", "source_compatible_orientations", "funded_orientations",
            "structural_options", "structural_panels", "exact", "raw_core", "raw_primary", "raw_strongest",
            "paid_core_options", "paid_primary_options", "paid_strongest_options", "checked_spellings")


def load_menu():
    path = ROOT / MENU_FILE
    raw = check_output(["git", "show", f"{MENU_SEAL}:{MENU_FILE}"], cwd=ROOT)
    if path.read_bytes() != raw:
        raise ValueError("The inherited exact SAT primitives differ from the sealed menu")
    spec = spec_from_file_location("b391_census_menu_primitives", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sat = load_menu()
need, stamp, flip = sat.need, sat.stamp, sat.flip


def pins(axes, word):
    return sat.pins(axes, word)


def moved(axes, word, distinction):
    i = axes.index(distinction)
    return sat.at(word, i, flip(word[i]))


def complete_word(state, axes):
    return "".join(str((state >> name) & 1) for name in axes)


def witness(board, assumptions):
    return sat.model(board) if board.solve(assumptions=assumptions) else None


def matches(axes, sign):
    """The new reading contains only grown names. Do not pin original 4 in it."""
    base = SIGNS if sign[0] == "0" else {name: flip(word) for name, word in SIGNS.items()}
    need(all(sign[i] == sign[0] for i in (0, 2, 3)) and 4 not in axes, "The all-grown target has the wrong retained sign")
    return {name: pins(SOURCES[name], word) for name, word in base.items()}


def scan_options(stack, stage, born, raw, held, tally, failures):
    """Apply only necessary conditions before considering any whole-stage gate."""
    pre = sat.solver(stack, stage)
    boards = {name: sat.solver(stack, cut) for name, cut in raw.items()}
    n = 1 + max(map(max, stage))
    immediate = sat.twin(stack, raw["omit_99"], stage, n) if born else None
    options = defaultdict(set)
    written = set(stage)
    for h in sorted(born):
        axes = (46, h, 44, 58)
        tally["eligible_holders"] += 1
        if sat.whole_mask(pre, axes) != 65535:
            failures["target_already_restricted"] += 1
            continue
        tally["full_before"] += 1
        for w in ("0000", "0100"):
            tally["orientations"] += 1
            target = pins(axes, w)
            align = matches(axes, w)
            blocked = [name for name, board in boards.items() if not board.solve(assumptions=target + align[name])]
            if blocked:
                failures.update("before_" + name + "_aligned_unavailable" for name in blocked)
                continue
            mate = moved(axes, w, 58)
            if not immediate.solve(assumptions=target + align["omit_99"] + sat.pins(axes, mate, n)):
                failures["before_omit_99_fixed_mate_unavailable"] += 1
                continue
            tally["source_compatible_orientations"] += 1
            forced = sat.forced_names(pre, axes, w, SLOT, n)
            need(forced == sat.forced_names(pre, axes, flip(w), SLOT, n), "A complementary target has different forced names")
            funded = False
            for a, b in combinations(forced, 2):
                law = tuple(sorted((h, a, b)))
                need(law not in written, "A nonempty target already violates a written knot")
                if any(pair in held for pair in combinations(law, 2)):
                    funded = True
                    options[law].add((h, w))
            tally["funded_orientations"] += funded
            if not funded:
                failures["too_few_forced_names" if len(forced) < 2 else "no_held_paying_pair"] += 1
    return options


def read_sign(before, post, cutboards, cuts, axes, word, support_cache):
    """Read both original comparisons and the single aligned word on every deletion."""
    units = pins(axes, word)
    alignment = matches(axes, word)
    key = axes, word
    if key not in support_cache:
        support_cache[key] = sat.projected(before, units)
    supported = support_cache[key]
    sibling_pins = pins(axes, moved(axes, word, axes[SLOT]))
    siblings = [u for u in supported if post.solve(assumptions=sat.original_pins(u) + sibling_pins)]
    gates = {"all_siblings": bool(supported) and len(supported) == len(siblings)}
    evidence = {}
    for name, board in cutboards.items():
        aligned = alignment[name]
        received = witness(board, units + aligned)
        bypass = next((value for lit in aligned if (value := witness(board, units + (-lit,))) is not None), None)
        gates[name + "_only_aligned"] = received is not None and bypass is None
        record = {"aligned_word": complete_word(received, SOURCES[name]) if received is not None else None,
                  "aligned_witness": None if received is None else hex(received), "bypass_witness": None if bypass is None else hex(bypass),
                  "bypass_source_word": None if bypass is None else complete_word(bypass, SOURCES[name])}
        restored = sat.projected(cuts[name], units)
        record["returning_original_count"] = len(restored)
        if restored:
            record["returning_originals_sha256"] = stamp(restored)
        if name in MATES:
            reversed_value = pins(axes, moved(axes, word, MATES[name]))
            mate = next(((u, state) for u in restored
                         if (state := witness(post, sat.original_pins(u) + reversed_value)) is not None), None)
            gates[name + "_fixed_mate"] = mate is not None
            if mate is not None:
                record["same_original_and_h_mate"] = {"original": hex(mate[0]), "intact_state": hex(mate[1]),
                    "deletion_state": hex(witness(board, sat.original_pins(mate[0]) + units))}
        evidence[name] = record
    keep = set(siblings)
    return {"gates": gates, "pre_originals": len(supported), "sibling_originals": len(siblings),
            "first_missing_sibling": next((hex(v) for v in supported if v not in keep), None), "cuts": evidence}


def read_option(stage, raw, law, watchers, tally, failures, supported):
    recorded = []
    after = stage + (law,)
    after_cuts = {name: cut + (law,) for name, cut in raw.items()}
    with ExitStack() as stack:
        post = sat.solver(stack, after)
        cutboards = None
        for h, sign in sorted(watchers):
            axes = (46, h, 44, 58)
            words = (sign, flip(sign))
            expected = 65535 ^ (1 << int(words[0], 2)) ^ (1 << int(words[1], 2))
            if sat.whole_mask(post, axes) != expected:
                failures["not_exact_complementary_16_to_14"] += 1
                continue
            if cutboards is None:
                cutboards = {name: sat.solver(stack, cut) for name, cut in after_cuts.items()}
            signed = {word: read_sign(stage, post, cutboards, after_cuts, axes, word, supported) for word in words}
            pair = {key: all(row["gates"][key] for row in signed.values()) for key in signed[sign]["gates"]}
            core = all(pair[key] for key in CORE)
            primary = core and pair["omit_65_fixed_mate"]
            strongest = primary and pair["bare_K_fixed_mate"]
            tally.update(exact=1, raw_core=core, raw_primary=primary, raw_strongest=strongest)
            failures.update("after_" + name for name, passed in pair.items() if not passed)
            recorded.append({"holder": h, "axes": axes, "slot": SLOT, "words": words, "gates": pair, "signed": signed,
                             "raw_core": core, "raw_primary": primary, "raw_strongest": strongest})
    return recorded


def pay(law, held, arms, order, thirteen, book):
    spells, gates = [], {}
    for pair in combinations(law, 2):
        if pair not in held:
            continue
        results = {}
        for name in order:
            arm = arms[name]
            mapped_pair, mapped_law = arm.names(pair), arm.names(law)
            donors = tuple(i for i, knot in enumerate(arm.stage) if set(mapped_pair) < set(knot))
            record = {"mapped_pair": mapped_pair, "mapped_knot": mapped_law, "donors": donors, "passes": False}
            if arm.first_failure is not None:
                record.update(reason="stopped_before_prefix", first_failure=arm.first_failure)
            elif not donors:
                record["reason"] = "actual_payer_unavailable"
            else:
                if name not in gates:
                    gates[name] = book.check(arm.stage + (mapped_law,))
                gate = gates[name]
                record.update(passes=gate["passes"], gate=gate, reason=None if gate["passes"] else "whole_stage_gate_failed")
            results[name] = record
        physical = results["physical"]["passes"]
        spells.append({"payer": pair, "third": next(v for v in law if v not in pair), "physical": physical,
                       "all_seventeen": physical and all(results[name]["passes"] for name in order),
                       "governing_thirteen": physical and all(results[name]["passes"] for name in thirteen), "arms": results,
                       "unreached_arms": tuple(name for name in order if name not in results)})
    return spells


def holder_clock(stage):
    """Derive the post-99 holder ages from the ordered real roster."""
    need(len(stage) >= 34 + MARK, "A reached stage predates the registered source")
    known = set().union(*stage[:34 + MARK])
    born = {}
    for age, law in enumerate(stage[34 + MARK:], MARK + 1):
        novel = set(law) - known
        need(novel <= {len(known)}, "A reached stage skips a fresh name")
        born.update({h: age for h in novel})
        known.update(law)
    return born


def scan(stage, born, cuts, arms, *, order, thirteen, book=None):
    """Return the finite one-birth census at this prebirth stage without appending a real write."""
    stage = tuple(map(tuple, stage))
    need(born == holder_clock(stage) and len(order) == 17 and len(thirteen) == 13 and order[0] == "physical"
         and set(order) == set(arms) == set(cuts) and set(thirteen) <= arms.keys()
         and arms["physical"].stage == stage and not cuts["physical"], "The held roster or chronology differs")
    need(all(tuple(cuts[role]) == tuple(cuts[literal]) for role, literal in NEUTRALS.items()),
         "One matched neutral erases a different real write")
    raw = {name: tuple(knot for i, knot in enumerate(stage) if i not in cuts[name]) for name in SOURCES}
    held = {p for law in stage for p in combinations(law, 2)}
    width = 1 + max(map(max, stage))
    stopped = tuple(name for name in order if arms[name].first_failure is not None)
    tally = Counter(dict.fromkeys(MEASURES, 0))
    failures = Counter()
    with ExitStack() as stack:
        options = scan_options(stack, stage, born, raw, held, tally, failures)
    tally.update(structural_options=len(options), structural_panels=sum(map(len, options.values())))
    book = sat.gate_book() if book is None else book
    comparisons, checked_maps = [], False
    original_cache, qualified, rejected = {}, [], []
    ordered = sorted(options, key=lambda law: (min(options[law]), law))
    for law in ordered:
        panels = read_option(stage, raw, law, options[law], tally, failures, original_cache)
        if not panels:
            continue
        spells = []
        core = [panel for panel in panels if panel["raw_core"]]
        if core:
            if not checked_maps:
                sat.verify_maps(stage, cuts, {name: arms[name] for name in order if name not in stopped}, width)
                checked_maps = True
            spells = pay(law, held, arms, order, thirteen, book)
        paid_options = [row for row in spells if row["all_seventeen"]]
        tally.update(checked_spellings=len(spells), paid_core_options=bool(paid_options),
                     paid_primary_options=bool(paid_options and any(panel["raw_primary"] for panel in core)),
                     paid_strongest_options=bool(paid_options and any(panel["raw_strongest"] for panel in core)))
        for spelling in spells:
            if not spelling["all_seventeen"]:
                failed = [(name, result["reason"]) for name, result in spelling["arms"].items() if not result["passes"]]
                need(failed, "The seventeen-arm payment failed without recording a first blocker")
                failures["paid_" + "_".join(failed[0])] += 1
                rejected.append({"knot": law, "payer": spelling["payer"], "first_blocker": failed[0]})
        comparison = {"knot": law, "panels": panels, "spellings": spells}
        comparisons.append(comparison)
        primary = [panel for panel in core if panel["raw_primary"]]
        qualified.extend({"knot": law, **spell, "panels": primary} for spell in paid_options if primary)
    tied = sorted(({"knot": spell["knot"], "payer": spell["payer"], "third": spell["third"], "holder": panel["holder"],
                    "words": panel["words"]} for spell in qualified for panel in spell["panels"]),
                  key=lambda item: (item["holder"], item["knot"], item["payer"], item["words"]))
    mass = Fraction(9 * len(qualified), 10 * len(held) * width)
    return {"before_birth": len(stage) - 34 + 1, "stage_sha256": stamp(stage), "width": width, "held_pairs": len(held),
            "post99_holders": dict(sorted(born.items())), "roles": order, "governing_thirteen_roles": thirteen,
            "prior_paid_stops": stopped, "counts": dict(tally), "causal_failures": dict(failures),
            "structural_candidates": [{"knot": law, "holder_orientation": sorted(options[law])} for law in ordered],
            "exact_comparisons": comparisons, "qualified": qualified, "ties": tied, "first": tied[0] if tied else None,
            "first_paid_blockers": rejected, "exact_raw_mass": (mass.numerator, mass.denominator)}
