"""Filter sealed pre-birth allowed states by each funded structural option, without growing histories."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from contextlib import ExitStack
from functools import cache
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
CENSUS = HERE / "result.json"
RELEASE = "da45a66aab45f7ddc8043217a3207efe41bd1021"
ARM_NAMES = ("omit_58", "omit_D", "omit_J")
POLICY = ("exact_16_to_14", "all_siblings", "immediate_returns", "immediate_only_R", "fixed_h_forces_44",
          "D_returns", "D_only_Q", "J_returns", "J_only_Q")


spec = spec_from_file_location("b387_structural_census", HERE / "count.py")
census = module_from_spec(spec)
spec.loader.exec_module(census)
track, past, require = census.track, census.past, census.require


def clauses_for(law):
    return tuple([sign * (name + 1) for name in law] for sign in (1, -1))


def complete_state(board):
    return sum(1 << (lit - 1) for lit in board.get_model() if lit > 0)


def originals(stage, pins, filters=()):
    """Return the exact original inputs and one complete witness per input."""
    result = {}
    with past.model(stage, filters) as solver:
        while solver.solve(assumptions=pins):
            state = complete_state(solver)
            original = state & past.ORIGINAL_MASK
            require(original not in result, "A complete original was counted twice")
            result[original] = state
            solver.add_clause([-literal for literal in track.original_units(original)])
    return dict(sorted(result.items()))


def witness(board, pinned):
    return complete_state(board) if board.solve(assumptions=pinned) else None


def show_states(states):
    return {hex(original): hex(state) for original, state in states.items()}


class Prefix:
    def __init__(self, base, births, age, introduced):
        stage = base + births
        require(age == len(births) + 1 and age > track.MARK, "A static filter starts before the wrong actual birth")
        self.age, self.stage = age, stage
        self.rosters = {"intact": stage, "omit_58": past.without(stage, (len(base) + 57,)),
                        "omit_D": past.without(stage, (13,)), "omit_J": past.without(stage, (len(base) + 19,))}
        self.introduced = introduced
        self.reimposed = {name: tuple(past.ban(track.S if name == "omit_58" else track.Q, track.SIGNS)) for name in ARM_NAMES}

    @cache
    def old_words(self, axes):
        with past.model(self.stage) as board:
            return tuple(word for word in track.WORDS if board.solve(assumptions=past.pins(axes, word)))

    @cache
    def old_inputs(self, axes, word):
        return originals(self.stage, past.pins(axes, word))

    @cache
    def pre_source_counts(self, holder, sign, bit):
        q = track.obligations(sign)
        held = past.pins((holder,), bit)
        immediate = originals(self.rosters["omit_58"], q["immediate_S"] + held)
        with past.model(self.stage) as intact:
            shared = sum(intact.solve(assumptions=q["intact_opposite_44"] + held + track.original_units(u)) for u in immediate)
        return {"immediate_shared": shared,
                **{name: len(originals(self.rosters[f"omit_{name}"], q[f"{name}_Q_matching_44"] + held)) for name in ("D", "J")}}

    def filter(self, law, promised):
        require(len(law) == 3 and tuple(sorted(set(law))) == law and law not in self.stage,
                "The static comparison is not a distinct unwritten triple")
        require(set(law) <= set().union(*self.stage), "The filter introduces a previously absent name")
        holders = [name for name in law if name in self.introduced and self.introduced[name] < self.age]
        filtered = clauses_for(law)
        with ExitStack() as stack:
            boards = {name: stack.enter_context(past.model(roster, filtered)) for name, roster in self.rosters.items()}
            bypass_boards = {name: stack.enter_context(past.model(self.rosters[name], filtered + self.reimposed[name])) for name in ARM_NAMES}
            panels = [self.panel(boards, bypass_boards, filtered, h, slot) for h in holders for slot in track.SLOTS]
        keyed = {(panel["holder"], panel["slot"], word): details for panel in panels for word, details in panel["signed"].items()}
        for h, slot, word in promised:
            require((h, slot, word) in keyed and keyed[h, slot, word]["source_compatible_before"],
                    "A funded closure from the exact census failed in the static literal filter")
        return {"before_birth": self.age, "proposed_filter": law, "generating_orientations": sorted(promised), "panels": panels}

    def panel(self, boards, bypass_boards, filtered, holder, slot):
        axes = track.S[:slot] + (holder,) + track.S[slot + 1:]
        before = self.old_words(axes)
        after = tuple(word for word in before if boards["intact"].solve(assumptions=past.pins(axes, word)))
        lost = tuple(word for word in before if word not in after)
        full = len(before) == 16
        exact = full and len(lost) == 2 and lost[0].translate(past.FULL_FLIP) == lost[1]
        canonical = {"K1_constrained": len(after) != 16, "K2_all_triples_open": all(
            len({word[:i] + word[i + 1:] for word in after}) == 8 for i in range(4)), "K3_nonempty": bool(after)}
        require(not exact or all(canonical.values()), "One complementary loss pair failed the finite knot test")
        orientations = {}
        if full:
            for source in track.SIGNS:
                for bit in "01":
                    word = census.spell_target(source, slot, bit)
                    counts = self.pre_source_counts(holder, source, bit)
                    if all(counts.values()):
                        orientations[word] = {"source_sign": source, "h_value": bit, "original_counts": counts, "newly_lost": word in lost}
        signed = {word: self.loss(boards, bypass_boards, filtered, axes, word, slot, exact, keep_sets=exact)
                  for word in lost} if full else {}
        for word, detail in signed.items():
            other = signed[word.translate(past.FULL_FLIP)]
            require(detail["gates"] == other["gates"] and detail["counts"] == other["counts"],
                    "Complementary words have different results in a globally symmetric filter")
        primary = exact and all(detail["complete_signed"] for detail in signed.values())
        require(not primary or set(signed) <= orientations.keys(), "A full static case violates the prebirth source necessity")
        return {"holder": holder, "slot": slot, "axes": axes, "before_words": before, "after_words": after, "lost_words": lost,
                "complete_before": full, "exact_16_to_14": exact, "pre_source_orientations": orientations,
                "canonical": canonical, "signed": signed, "pure_logical_pair": primary}

    def loss(self, boards, bypass_boards, filtered, axes, word, slot, exact, *, keep_sets):
        units = past.pins(axes, word)
        holder, grown = axes[slot], track.S[track.HOLDER_BIT]
        h_bit, old = word[slot], word[track.HOLDER_BIT]
        opposite = old.translate(past.FULL_FLIP)
        sibling = word[:slot] + h_bit.translate(past.FULL_FLIP) + word[slot + 1:]
        require(not boards["intact"].solve(assumptions=units), "A declared lost word is still allowed")
        support = self.old_inputs(axes, word)
        intact, alternatives, erased = {}, {}, []
        for u in support:
            pins = track.original_units(u)
            state = witness(boards["intact"], pins + past.pins(axes, sibling))
            if state is not None:
                intact[u] = state
            elif (state := witness(boards["intact"], pins)) is not None:
                alternatives[u] = state
                require((state >> grown) & 1 != int(old), "An intact original without its sibling preserved all retained values")
            else:
                erased.append(u)

        returns, bypass = {}, {}
        for arm in ARM_NAMES:
            # An UNSAT reading is the empty set and needs no blocking enumeration.
            returns[arm] = originals(self.rosters[arm], units, filtered) if boards[arm].solve(assumptions=units) else {}
            reject = witness(bypass_boards[arm], units)
            bypass[arm] = None if reject is None else hex(reject)

        shared, same_h, forced_even_when_h_released = {}, {}, []
        for u in returns["omit_58"]:
            pins = track.original_units(u)
            state = witness(boards["intact"], pins)
            if state is None:
                continue
            shared[u] = state
            preserved = witness(boards["intact"], pins + past.pins((holder, grown), h_bit + opposite))
            if preserved is not None:
                same_h[u] = preserved
            if not boards["intact"].solve(assumptions=pins + past.pins((grown,), old)):
                forced_even_when_h_released.append(u)

        restored = {name: bool(cohort) for name, cohort in returns.items()}
        gates = {"exact_16_to_14": exact, "all_siblings": len(intact) == len(support),
                 "immediate_returns": restored["omit_58"], "immediate_only_R": restored["omit_58"] and bypass["omit_58"] is None,
                 "fixed_h_forces_44": bool(same_h), "D_returns": restored["omit_D"],
                 "D_only_Q": restored["omit_D"] and bypass["omit_D"] is None,
                 "J_returns": restored["omit_J"], "J_only_Q": restored["omit_J"] and bypass["omit_J"] is None}
        source_sign = census.compatible_sign(word, slot)
        source_counts = self.pre_source_counts(holder, source_sign, h_bit) if source_sign else None
        result = {"matched_source_sign": source_sign, "pre_source_counts": source_counts,
                  "source_compatible_before": bool(source_counts and all(source_counts.values())), "gates": gates,
                  "complete_signed": all(gates.values()), "bypass_complete_witnesses": bypass,
                  "counts": {"intact_support": len(support), "preserved_sibling": len(intact),
                             "intact_but_changes_44_without_h_fixed": len(alternatives), "erased_originals": len(erased),
                             "restorations": {name: len(cohort) for name, cohort in returns.items()}, "immediate_shared": len(shared),
                             "immediate_same_h_switches_44": len(same_h), "44_forced_even_when_h_released": len(forced_even_when_h_released)}}
        if keep_sets:
            result["original_sets_with_complete_witnesses"] = {
                "intact_support": show_states(support), "intact_sibling": show_states(intact),
                "intact_without_sibling": show_states(alternatives), "erased_originals": list(map(hex, erased)),
                "restorations": {name: show_states(cohort) for name, cohort in returns.items()},
                "immediate_shared": show_states(shared), "immediate_same_h_switched_44": show_states(same_h),
                "44_forced_even_when_h_released": list(map(hex, forced_even_when_h_released))}
        return result


def fold(results):
    counts, attrition, simultaneous = Counter(), Counter(), Counter()
    winners, exact_results = [], []
    for result in results:
        counts["evaluated_prefix_triples"] += 1
        counts["generating_signed_orientations"] += len(result["generating_orientations"])
        generating = set(map(tuple, result["generating_orientations"]))
        for panel in result["panels"]:
            orient = panel["pre_source_orientations"]
            counts.update(considered_panels=1, before_complete_panels=panel["complete_before"],
                          exact_panels=panel["exact_16_to_14"], pure_logical_pairs=panel["pure_logical_pair"],
                          compatible_signed_targets_checked=len(orient), compatible_signed_targets_lost=sum(item["newly_lost"] for item in orient.values()))
            if panel["pure_logical_pair"]:
                winners.append({"stream": result["stream"], "before_birth": result["before_birth"], "law": result["proposed_filter"], "panel": panel})
            if panel["exact_16_to_14"]:
                exact_results.append({"stream": result["stream"], "before_birth": result["before_birth"], "law": result["proposed_filter"], "panel": panel})
            for word, detail in panel["signed"].items():
                if not detail["source_compatible_before"]:
                    counts["lost_words_without_pre_source_compatibility"] += 1
                    continue
                if (panel["holder"], panel["slot"], word) not in generating:
                    counts["compatible_lost_words_outside_generating_orientations"] += 1
                simultaneous.update(detail["gates"])
                alive = True
                for key in POLICY:
                    alive = alive and detail["gates"][key]
                    attrition[key] += alive
    return {"counts": dict(counts), "individual_passes_for_compatible_lost_words": dict(simultaneous),
            "cumulative_passes_for_compatible_lost_words": dict(attrition), "raw_complete_cases": winners,
            "exact_cases": exact_results}


def scope_inputs():
    raw = CENSUS.read_bytes()
    result = json.loads(raw)
    require(result["scientific_release"] == RELEASE and result["sum_by_stream"]["funded_prefix_and_triples"] == 217,
            "The paid prebirth census differs from the specifically authorized scope")
    chronology, births, _, _, _, _ = past.read_inputs()
    return result, chronology[0], births[:track.MARK], sha256(raw).hexdigest()


def recorded_stream(stream):
    prefix = f"{track.FAMILY}/streams/stream-{stream}"
    physical, physical_ref = past.archive(f"{prefix}/physical.json", RELEASE)
    return physical, physical_ref


def introduced_at(base, fixed, suffix):
    known = set().union(*(base + fixed))
    introduced = {}
    for age, law in enumerate(suffix, track.MARK + 1):
        for name in set(law) - known:
            introduced[name] = age
        known.update(law)
    return introduced


def actual_calibration(base, fixed):
    confirmations = []
    for stream, age in ((2, 93), (3, 86)):
        actual, _ = recorded_stream(stream)
        laws = tuple(map(tuple, actual["births"]))
        old, ref = past.archive(f"{track.FAMILY}/streams/stream-{stream}/readings.json.gz", RELEASE)
        before = Prefix(base, fixed + laws[:age - track.MARK - 1], age, introduced_at(base, fixed, laws[:age - track.MARK - 1]))
        result = before.filter(laws[age - track.MARK - 1], ())
        cases = [panel for panel in result["panels"] if panel["exact_16_to_14"]]
        originals_seen = [row for row in old["losses"] if row["birth"] == age]
        require(len(cases) == len(originals_seen) == 1, "One of the observed exact calibrations changed")
        panel, expected = cases[0], originals_seen[0]
        require(panel["axes"] == tuple(expected["axes"]) and panel["lost_words"] == tuple(expected["words"]), "The exact target reading differs")
        for word, sign in panel["signed"].items():
            receipt = expected["signed"][word]
            for key, equivalent in (("all_siblings", "all_intact_siblings"), ("immediate_only_R", "immediate_only_R"),
                                    ("fixed_h_forces_44", "fixed_h_switch"), ("D_only_Q", "lower_only_Q"), ("J_only_Q", "introducing_only_Q")):
                require(sign["gates"][key] == receipt["gates"][equivalent], "A calibrated signed gate differs from the recorded loss")
            require(sign["counts"]["preserved_sibling"] == receipt["intact_siblings"]["signed_counts"].get("sibling", 0)
                    and sign["counts"]["immediate_same_h_switches_44"] == receipt["restored_works_intact"]["counts"].get("same_original_and_h_forces_g_flip", 0),
                    "A calibrated complete-original count differs")
            for name, older in (("omit_58", "bare_K"), ("omit_D", "omit_D"), ("omit_J", "omit_J")):
                got = sign["original_sets_with_complete_witnesses"]["restorations"][name]
                require(got.keys() == receipt["original_restorations"][older].keys(), "A calibrated original restoration set differs")
        confirmations.append({"stream": stream, "birth": age, "recorded_reading": ref, "calibration": result})
    return confirmations


def audit(result, base, fixed, limit=None):
    tests = []
    for row in result["streams"]:
        stream = row["stream"]
        actual, _ = recorded_stream(stream)
        laws = tuple(map(tuple, actual["births"]))
        candidates = defaultdict(lambda: defaultdict(set))
        for orientation in row["prebirth_orientations"]:
            age = orientation["before_actual_birth"]
            for new in orientation["funded_unwritten_triples"]:
                candidates[age][tuple(new["knot"])].add((orientation["holder"], orientation["replaced_slot"], orientation["target_word"]))
        for age, available in sorted(candidates.items()):
            old_suffix = laws[:age - track.MARK - 1]
            prefix = Prefix(base, fixed + old_suffix, age, introduced_at(base, fixed, old_suffix))
            for law, promised in sorted(available.items()):
                tests.append({"stream": stream, **prefix.filter(law, promised)})
                if len(tests) == limit:
                    return tests
    require(len(tests) == result["sum_by_stream"]["funded_prefix_and_triples"], "A funded prefix and knot was omitted")
    return tests


def short_case(case):
    panel = case["panel"]
    signed = {word: {key: value for key, value in evidence.items() if key != "original_sets_with_complete_witnesses"}
              for word, evidence in panel["signed"].items()}
    return {**case, "panel": {**panel, "signed": signed}}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", type=int, help="Time just this many census filters after archived calibration")
    args = parser.parse_args()
    scope, base, fixed, digest = scope_inputs()
    calibrations = actual_calibration(base, fixed)
    started = perf_counter()
    trials = audit(scope, base, fixed, args.pilot)
    elapsed = round(perf_counter() - started, 4)
    summary = fold(trials)
    record = {"scientific_release": RELEASE, "structural_census_sha256": digest, "new_draws": 0,
              "counterfactual_filters_only": True, "elapsed_seconds": elapsed, "summary": summary}
    file = HERE / ("pilot.json" if args.pilot else "signed_counterfactual.json")
    summary["raw_complete_cases"] = [short_case(case) for case in summary["raw_complete_cases"]]
    summary["exact_cases"] = [short_case(case) for case in summary["exact_cases"]]
    record["calibrated_actual_losses"] = [{key: value for key, value in item.items() if key != "calibration"} for item in calibrations]
    if not args.pilot:
        detailed = {"actual_calibrations": calibrations, "trials": trials}
        encoded = gzip.compress(json.dumps(detailed, separators=(",", ":")).encode("ascii"), mtime=0)
        detail_path = HERE / "signed_counterfactual_evidence.json.gz"
        detail_path.write_bytes(encoded)
        record["evidence"] = {"file": detail_path.name, "sha256": sha256(encoded).hexdigest()}
    file.write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps({"seconds": elapsed, **{key: summary[key] for key in ("counts", "cumulative_passes_for_compatible_lost_words")}}, indent=2))


if __name__ == "__main__":
    main()
