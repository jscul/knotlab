"""Exact unpinned later use of the sealed lower-dependent quartet."""
import argparse
from collections import Counter
from contextlib import ExitStack
from copy import deepcopy
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import gzip
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Minisat22

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = "TWO-HIDDEN-LOWER-20261205-001"
PREVIOUS_FAMILY = f"{PREVIOUS}-E001_starting_knot"
ARCHIVE = ROOT / "artifacts" / PREVIOUS / PREVIOUS_FAMILY
PARENT_SEAL = "999c58d8497ff585a3e684cc6b5a6d3df476c244"
STAGE27_SHA = "027a9a8e71d44a57c0e26f7c084f1b28bf2164a411db77eaaa9d8511f858b410"
START_SHA = "18e53e3790e9d961fb49856820e94bde23aef2fa768d026ae537d009a16a4adf"
RESULT_SHA = "3a9a9e643b6150e30f9b758bff29297fc577cb02854491dcbb7d7d13d6be7ee0"
GATE_SHA = "b091c7f4b6f7a3e51edcb30791235be743c15ce3b521d14eecf009d11c52663a"
EARLIER = "REUSE-QUARTET-25-20261205-001"
EARLIER_FAMILY = f"{EARLIER}-E001_one_birth"
Q = (5, 10, 15, 19)
MISSING = ("0111", "1000")
M = (15, 19, 27)
LOWER = (6, 15, 19)
LOWER_INDEX = 29
M_INDEX = 58
HOLDERS = (27, 28, 29, 30)
OFFER_CAP = 200
AXES = tuple((h, i, (*Q[:i], h, *Q[i + 1:])) for h in HOLDERS for i in range(4))
CUTS = (("omit_M", "birth27", M_INDEX, M), ("omit_starting", "lower29", LOWER_INDEX, LOWER))


def dependency(name, relative):
    spec = spec_from_file_location(name, ROOT / "experiments" / relative)
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


PRIOR = dependency("reuse_lower_parent", Path(PREVIOUS) / PREVIOUS_FAMILY / "physical.py")
QUARTET = dependency("reuse_lower_quartet_checks", Path(EARLIER) / EARLIER_FAMILY / "readings/reader.py")
Projection = PRIOR.Projection
require, stamp, word, literals, clauses = PRIOR.require, PRIOR.stamp, PRIOR.word, PRIOR.literals, PRIOR.clauses
REAL, ORIGINAL_MASK, FLIP = PRIOR.REAL, PRIOR.ORIGINAL_MASK, PRIOR.FLIP
WORDS = PRIOR.input_words(4)
REIMPOSE = tuple([-lit for lit in literals(Q, missing)] for missing in MISSING)


def read_archived(path, expected):
    raw = (ARCHIVE / path).read_bytes()
    require(sha256(raw).hexdigest() == expected, f"Sealed B366 material changed at {path}")
    return json.loads(gzip.decompress(raw) if path.endswith(".gz") else raw)


def source():
    start = read_archived("start.json.gz", START_SHA)
    result = read_archived("result.json", RESULT_SHA)
    final_gate = read_archived("gates/rank-148.json.gz", GATE_SHA)["gate"]
    base = tuple(map(tuple, start["base"]))
    births = tuple(map(tuple, result["actual_births_at_stop"]))
    stage = base + births
    winner = result["witness"]
    require(len(base) == 32 and len(births) == 27 and births[-1] == M
            and tuple(map(tuple, start["births"])) == births[:-1] and base[LOWER_INDEX] == LOWER
            and len(stage) == len(set(stage)) == 59 and stamp(stage) == STAGE27_SHA
            and winner["rank"] == 148 and tuple(winner["knot"]) == M and winner["starting_index"] == LOWER_INDEX
            and final_gate["passes"] and final_gate["base_sha256"] == stamp(stage[:-1])
            and final_gate["certificate"]["stage_sha256"] == STAGE27_SHA, "Wrong sealed birth-27 parent")
    return base, births, stage, final_gate


def witness(state, axes):
    if state is None:
        return None
    return {
        "actual_state_hex": hex(state), "original_input_hex": hex(state & ORIGINAL_MASK),
        "reading_word": word(state, axes), "old_quartet_word": word(state, Q),
    }


def permitted(table):
    return [value for value, model in table.items() if model is not None]


def mask(table):
    return sum(1 << int(value, 2) for value in permitted(table))


def quartet_shape(words):
    details = QUARTET.row_checks(words)
    return {**details, "is_knot": all(details[key] for key in ("K1", "K2", "K3"))}


def cut_view(raw, reimposed, axes, value, removed):
    actual = raw.read(axes, value)
    bypass = reimposed.read(axes, value)
    removed_mask, = PRIOR.law_masks((removed,))
    for model in (actual, bypass):
        require(model is None or not PRIOR.obeys(model, (removed_mask,)),
                "A restored word has a witness satisfying the omitted law")
    require(bypass is None or word(bypass, Q) not in MISSING, "Q reimposition did not exclude its forbidden words")
    compatible = [q for q in MISSING if all(q[Q.index(v)] == value[axes.index(v)] for v in Q if v in axes)]
    require(len(compatible) <= 1, "Fixed values of three shared names did not select a unique old excluded word")
    origin = None
    if compatible:
        # Three of the old quartet names are already pinned by the new reading,
        # so the union pins all its values without conflicting assumptions.
        fixed_names = tuple(dict.fromkeys((*axes, *Q)))
        q = compatible[0]
        fixed_values = "".join(value[axes.index(v)] if v in axes else q[Q.index(v)] for v in fixed_names)
        origin = raw.read(fixed_names, fixed_values)
        require(origin is None or word(origin, Q) == q and not PRIOR.obeys(origin, (removed_mask,)),
                "Old-quartet restoration violates its literal cut")
    require((actual is not None) == (bypass is not None or origin is not None),
            "The old excluded word and its bypass do not exhaust restored states")
    return {
        "reading_word": value, "restores": actual is not None, "restores_via_old_quartet": origin is not None,
        "still_possible_with_Q_reimposed": bypass is not None, "compatible_old_excluded_word": compatible[0] if compatible else None,
        "restored": witness(actual, axes), "via_old_quartet": witness(origin, axes), "bypass": witness(bypass, axes),
    }


class Physical:
    """A fixed actual parent, ordered menu, actual gate and exact signed reading."""

    def __init__(self):
        self.base, self.births, self.stage, self.source_gate = source()
        donors = PRIOR.all_donors(enumerate(self.stage))
        written = set(self.stage)
        roster = []
        for law in combinations(REAL, 3):
            if law[-1] not in HOLDERS or law in written:
                continue
            aliases = PRIOR.aliases(law, donors)
            if aliases:
                roster.append({"rank": len(roster) + 1, "knot": list(law), "aliases": aliases})
        self.menu_size = len(roster)
        self._menu = tuple(roster[:OFFER_CAP])
        self.alias_count = sum(len(row["aliases"]) for row in self._menu)
        self.total_alias_count = sum(len(row["aliases"]) for row in roster)
        require((self.menu_size, self.alias_count, self.total_alias_count) == (790, 243, 969),
                "Whole roster, cap or alias count differs from the sealed parent")
        self._gate = PRIOR.gate_type()(self.stage)
        self._issued = {}
        with ExitStack() as stack:
            pre = Projection(stack, self.stage)
            self.parent_Q = permitted(pre.table(Q))
            require(self.parent_Q == [value for value in WORDS if value not in MISSING],
                    "The sealed source does not have the registered quartet reading")
            self._pre = {axes: pre.table(axes) for _, _, axes in AXES}
            for _, _, index, _ in CUTS:
                earlier = Projection(stack, self.stage[:index] + self.stage[index + 1:])
                require(permitted(earlier.table(Q)) == list(WORDS), "A source omission did not restore the complete quartet")

    def baseline(self):
        return {
            "source_seal": PARENT_SEAL, "parent_stage_sha256": STAGE27_SHA, "source_quartet": Q,
            "source_missing": MISSING, "source_allowed": self.parent_Q,
            "whole_menu_size": self.menu_size, "whole_menu_alias_count": self.total_alias_count,
            "offers_within_cap": len(self._menu), "paying_aliases": self.alias_count, "cap": OFFER_CAP,
            "nominee_order_sha256": stamp(self._menu),
            "readings_at_parent": [
                {"holder": h, "replaced_slot": i, "axes": axes, "before_words": permitted(self._pre[axes]),
                 "before_free": all(v is not None for v in self._pre[axes].values())}
                for h, i, axes in AXES
            ],
        }

    def offers(self):
        return deepcopy(self._menu)

    def _nominee(self, row):
        rank = row["rank"]
        require(type(rank) is int and 1 <= rank <= len(self._menu) and self._menu[rank - 1] == row,
                "Offer is outside the registered first 200")
        return rank, tuple(row["knot"])

    def gate(self, row):
        rank, law = self._nominee(row)
        if rank not in self._issued:
            require(rank == len(self._issued) + 1, "The actual gate is evaluated in increasing rank order")
            self._issued[rank] = self._gate.check(law)
        return deepcopy(self._issued[rank])

    def verify_gate(self, row, receipt):
        _, law = self._nominee(row)
        return self._gate.verify(law, receipt)

    def funding(self, law):
        rosters = {"actual": None, **{key: index for key, _, index, _ in CUTS}}
        result = {}
        for name, cut in rosters.items():
            pre = [(i, k) for i, k in enumerate(self.stage) if i != cut]
            held = PRIOR.aliases(law, PRIOR.all_donors(pre))
            result[name] = {
                "funded": bool(held), "aliases": held, "parent_sha256": stamp([k for _, k in pre]),
            }
        result["common_pairs"] = [list(pair) for pair in sorted(set.intersection(*(
            {tuple(alias["held_pair"]) for alias in row["aliases"]} for row in result.values()
        )))]
        return result

    def cut_solvers(self, stack, after):
        solvers = {}
        for key, kind, index, removed in CUTS:
            stage = after[:index] + after[index + 1:]
            raw = Projection(stack, stage)
            reimposed = Projection(stack, stage)
            for clause in REIMPOSE:
                reimposed.sat.add_clause(clause)
            solvers[key] = raw, reimposed, kind, removed
        return solvers

    def loss(self, contexts, axes, slot, before, after, value, new_law):
        pair = (value, value.translate(FLIP))
        cuts = {}
        actual_witnesses = []
        for cut, (raw, reimposed, label, removed) in contexts.items():
            signs = [cut_view(raw, reimposed, axes, missing, removed) for missing in pair]
            for key in ("restores", "restores_via_old_quartet", "still_possible_with_Q_reimposed"):
                require(signs[0][key] == signs[1][key], "Complementary omitted readings disagree")
            actual_witnesses.extend(
                {"omitted": label, "cut": cut, "bin_index": i, "omitted_knot": removed, **row["via_old_quartet"]}
                for i, row in enumerate(signs) if row["via_old_quartet"] is not None
            )
            cuts[cut] = {
                "omitted": label, "omitted_knot": removed, "signs": signs,
                "both_restored": all(row["restores"] for row in signs),
                "both_restore_only_through_Q": all(row["restores_via_old_quartet"] and not row["still_possible_with_Q_reimposed"]
                                                    for row in signs),
            }
        restored = sum(row["both_restored"] for row in cuts.values())
        old_route = sum(all(s["restores_via_old_quartet"] for s in row["signs"]) for row in cuts.values())
        exclusive = sum(row["both_restore_only_through_Q"] for row in cuts.values())
        outcome = ("strict_both_cut_release" if exclusive == 2 else "both_cut_release_with_bypass" if restored == 2
                   else "one_cut_release" if restored == 1 else "no_cut_release")
        missing_before, intact_siblings = [], []
        law_mask, = PRIOR.law_masks((new_law,))
        for i, missing in enumerate(pair):
            require(before[missing] is not None and after[missing] is None and not PRIOR.obeys(before[missing], (law_mask,)),
                    "An issued before-state does not demonstrate a real loss at the nominated birth")
            missing_before.append({"bin_index": i, **witness(before[missing], axes)})
            sibling = missing[:slot] + missing[slot].translate(FLIP) + missing[slot + 1:]
            intact_siblings.append({"bin_index": i, "sibling_word": sibling, "state": witness(after[sibling], axes)})
        return {
            "word": value, "complement": pair[1], "lost_by_bin": pair, "outcome": outcome,
            "restoring_cuts": restored, "old_quartet_restoring_cuts": old_route, "old_quartet_only_cuts": exclusive,
            "cuts": cuts, "before_witnesses": missing_before, "intact_siblings": intact_siblings,
            "actual_witnesses": actual_witnesses,
        }

    def score(self, row):
        """Measure one gated branch, including noncanonical losses, in frozen order."""
        rank, law = self._nominee(row)
        require(self._issued.get(rank, {}).get("passes") is True, "Only an issued lawful offer can be scored")
        after_stage = self.stage + (law,)
        funding = self.funding(law)
        counts = Counter()
        readings, candidates, nearest = [], [], {}
        with ExitStack() as stack:
            pre_raw = Projection(stack, self.stage)
            post = Projection(stack, after_stage)
            contexts = None
            offer_words = {"before": permitted(pre_raw.table(law)), "after": permitted(post.table(law))}
            require(offer_words["before"] == list(PRIOR.input_words(3))
                    and offer_words["after"] == list(PRIOR.input_words(3))[1:-1],
                    "Literal actual projections disagree with the admitted offer 8-to-6 check")
            for holder, slot, axes in AXES:
                before, after = self._pre[axes], post.table(axes)
                pre_words, post_words = permitted(before), permitted(after)
                require(set(post_words) <= set(pre_words), "A written law created a visible word")
                before_shape, after_shape = quartet_shape(pre_words), quartet_shape(post_words)
                before_free = len(pre_words) == len(WORDS)
                new_knot = before_free and after_shape["is_knot"]
                common = {
                    "holder": holder, "replaced_name": Q[slot], "replaced_slot": slot,
                    "axes": axes, "retained_axes": (*Q[:slot], *Q[slot + 1:]), "offer_contains_holder": holder in law,
                    "before_words": pre_words, "after_words": post_words, "before_mask": mask(before), "after_mask": mask(after),
                    "before_free": before_free, "before_is_knot": before_shape["is_knot"],
                    "after_is_knot": after_shape["is_knot"], "new_canonical_knot": new_knot,
                }
                lost_words = [value for value in pre_words if after[value] is None]
                reading = {**common, "before_shape": before_shape, "after_shape": after_shape, "newly_lost_words": lost_words,
                           "losses": []}
                counts["readings"] += 1
                counts["before_free_readings"] += int(before_free)
                counts["after_canonical_readings"] += int(after_shape["is_knot"])
                counts["new_canonical_knots"] += int(new_knot)
                readings.append(reading)
                if not lost_words:
                    counts["unchanged_readings"] += 1
                    continue
                counts["readings_with_new_losses"] += 1
                if after_shape["is_knot"]:
                    reading["canonical_after"] = QUARTET.canonical(tuple(post_words), slot)
                if contexts is None:
                    contexts = self.cut_solvers(stack, after_stage)
                for value in lost_words:
                    if value > value.translate(FLIP):
                        continue
                    item = self.loss(contexts, axes, slot, before, after, value, law)
                    reading["losses"].append(item)
                    counts["newly_lost_word_pairs"] += 1
                    counts["new_canonical_knot_loss_pairs" if new_knot else "other_loss_pairs"] += 1
                    counts[item["outcome"]] += 1
                    key = item["outcome"]
                    score = (item["old_quartet_only_cuts"], item["old_quartet_restoring_cuts"],
                             item["restoring_cuts"], new_knot)
                    if key not in nearest or score > nearest[key][0]:
                        nearest[key] = score, {**common, **item}
                    if item["outcome"] != "strict_both_cut_release":
                        continue
                    require(len(item["actual_witnesses"]) == 4, "Strict reuse is missing an actual restored state")
                    counts["strict_new_canonical_word_pairs" if new_knot else "strict_other_word_pairs"] += 1
                    canonical_offer = {
                        "birth": 28, "knot": law, "held_pair": row["aliases"][0]["held_pair"],
                        "third": row["aliases"][0]["third"], "nominee_rank": rank,
                        "verdict": "accepted", "proposal_kind": "enumerated_gate_legal",
                    }
                    candidates.append({
                        **common, **item, "rank": rank, "arm_rank": rank, "knot": law, "use": 28, "source_birth": 27,
                        "base": self.base, "births": self.births + (law,), "offer": canonical_offer,
                        "payer_aliases": row["aliases"], "canonical_after": reading.get("canonical_after"),
                        "complete_stage_sha256": stamp(after_stage), "old_quartet": Q, "old_excluded": MISSING,
                        "starting_index": LOWER_INDEX, "starting_knot": LOWER, "funding": funding,
                    })
        verify_candidates(after_stage, candidates)
        count_keys = (
            "readings", "before_free_readings", "after_canonical_readings", "new_canonical_knots",
            "unchanged_readings", "readings_with_new_losses", "newly_lost_word_pairs",
            "new_canonical_knot_loss_pairs", "other_loss_pairs", "strict_both_cut_release",
            "both_cut_release_with_bypass", "one_cut_release", "no_cut_release", "strict_new_canonical_word_pairs",
            "strict_other_word_pairs",
        )
        return {
            "rank": rank, "arm_rank": rank, "knot": law, "funding": funding, "actual_offer_words": offer_words,
            "readings": readings, "counts": {key: counts[key] for key in count_keys}, "candidates": candidates,
            "nearest": {key: value for key, (_, value) in nearest.items()},
            "parent_sha256": STAGE27_SHA, "complete_stage_sha256": stamp(after_stage),
        }


def verify_candidates(after, candidates):
    """Replay the literal complete restored states and decisive unsatisfiable queries."""
    if not candidates:
        return
    with Minisat22(bootstrap_with=clauses(after)) as intact:
        for candidate in candidates:
            axes = candidate["axes"]
            require(all(not intact.solve(assumptions=literals(axes, value)) for value in candidate["lost_by_bin"]),
                    "Independent SAT backend admits a claimed lost word")
    for name, _, index, _ in CUTS:
        formula = clauses(after[:index] + after[index + 1:])
        with Minisat22(bootstrap_with=formula) as cut, Minisat22(bootstrap_with=formula + list(REIMPOSE)) as reapplied:
            for candidate in candidates:
                axes = candidate["axes"]
                for row in candidate["cuts"][name]["signs"]:
                    full = int(row["via_old_quartet"]["actual_state_hex"], 16)
                    value = row["reading_word"]
                    require(word(full, axes) == value and cut.solve(assumptions=literals(REAL, word(full, REAL))),
                            "A complete raw state does not replay independently under its one omission")
                    require(not reapplied.solve(assumptions=literals(axes, value)),
                            "A lost word survives after directly reimposing the earlier quartet")


def fixed_original_diagnostic(stage, candidate):
    """Exhaust the complete original inputs of a stopped or closest loss.

    The intact pre-stage is supplied separately. This diagnostic is not part of
    candidate eligibility and never draws or gates any later offer.
    """
    pre = tuple(map(tuple, stage))
    new_law = tuple(candidate["knot"])
    axes, slot = tuple(candidate["axes"]), candidate["replaced_slot"]
    retained = axes[:slot] + axes[slot + 1:]
    pair = (candidate["word"], candidate["complement"]) if "word" in candidate else tuple(candidate["lost_by_bin"])
    require(len(axes) == len(set(axes)) == 4 and axes[slot] == candidate["holder"]
            and pair[0].translate(FLIP) == pair[1] and new_law not in pre,
            "The selected fixed-original reading does not identify a genuine later branch")
    originals = REAL[:27]
    after = pre + (new_law,)
    by_sign = []
    for missing in pair:
        sibling = missing[:slot] + missing[slot].translate(FLIP) + missing[slot + 1:]
        wanted = literals(axes, missing)
        prior_support = {}
        with Minisat22(bootstrap_with=clauses(pre)) as prior:
            while prior.solve(assumptions=wanted):
                state = sum(1 << (lit - 1) for lit in prior.get_model() if 0 < lit <= len(REAL))
                original = state & ORIGINAL_MASK
                require(original not in prior_support and word(state, axes) == missing
                        and PRIOR.obeys(state, PRIOR.law_masks(pre)), "The projected original input is repeated or invalid")
                prior_support[original] = state
                prior.add_clause([-lit for lit in literals(originals, word(original, originals))])
        require(prior_support, "The claimed lost word had no original input before the nominated birth")
        rows = []
        with ExitStack() as stack:
            post = Projection(stack, after, solver=Minisat22)
            require(post.read(axes, missing) is None, "A reportedly lost word is still globally present")
            for original, old in sorted(prior_support.items()):
                original_values = word(original, originals)
                survivor = post.read(originals, original_values)
                sibling_state = None
                if survivor is not None:
                    if all(name in originals for name in retained):
                        require(word(survivor, axes) == sibling, "A surviving original input did not fix the opposite holder")
                        sibling_state = survivor
                    else:
                        all_names = tuple(dict.fromkeys((*originals, *axes)))
                        held = "".join(original_values[name] if name in originals else sibling[axes.index(name)]
                                       for name in all_names)
                        sibling_state = post.read(all_names, held)
                        require(sibling_state is None or word(sibling_state, axes) == sibling,
                                "The fixed original and retained names fail to give the stated sibling")
                rows.append({
                    "original_input": original, "original_input_hex": hex(original),
                    "before_lost_state": witness(old, axes), "after_survivor": witness(survivor, axes),
                    "after_sibling_with_retained_names": witness(sibling_state, axes),
                })
        alive = sum(row["after_survivor"] is not None for row in rows)
        same = sum(row["after_sibling_with_retained_names"] is not None for row in rows)
        by_sign.append({
            "word": missing, "sibling_word": sibling, "supporting_original_inputs_before": len(rows),
            "surviving_original_inputs": alive, "original_inputs_with_sibling_at_same_retained_values": same,
            "erased_original_inputs": len(rows) - alive, "survives_only_on_other_retained_values": alive - same,
            "all_supporting_original_inputs_erased": not alive, "same_input_holder_change_exists": bool(same),
            "original_rows": rows,
        })
    zeros = {row["original_input"]: (row["after_survivor"] is not None, row["after_sibling_with_retained_names"] is not None)
             for row in by_sign[0]["original_rows"]}
    ones = {row["original_input"]: (row["after_survivor"] is not None, row["after_sibling_with_retained_names"] is not None)
            for row in by_sign[1]["original_rows"]}
    require({value ^ ORIGINAL_MASK: checks for value, checks in zeros.items()} == ones,
            "Fixed-input support or survival fails complementation")
    return {
        "axes": axes, "holder": candidate["holder"], "retained_axes": retained, "knot": new_law,
        "same_input_holder_change_exists": all(row["same_input_holder_change_exists"] for row in by_sign),
        "all_supporting_original_inputs_erased": all(row["all_supporting_original_inputs_erased"] for row in by_sign),
        "before_stage_sha256": stamp(pre), "after_stage_sha256": stamp(after), "by_sign": by_sign,
    }


def calibrate():
    """Calibrate only on sealed earlier stages/cuts and planted distinct cases."""
    start_time = perf_counter()
    earlier = Physical()
    initialization = perf_counter() - start_time
    started = perf_counter()
    require(PRIOR.gate_type()(earlier.stage[:-1]).verify(M, earlier.source_gate)["passes"],
            "The archived birth-27 gate cannot replay")
    archive_replay = perf_counter() - started
    known = QUARTET.canonical(tuple(earlier.parent_Q), 3)
    require(known["report"]["is_knot"], "The sealed old quartet is not canonical")
    with ExitStack() as stack:
        contexts = earlier.cut_solvers(stack, earlier.stage)
        for raw, reimposed, _, removed in contexts.values():
            for value in MISSING:
                stopped = cut_view(raw, reimposed, Q, value, removed)
                require(stopped["restores"] and stopped["restores_via_old_quartet"]
                        and not stopped["still_possible_with_Q_reimposed"], "Wrong sealed source restoration")

    # Each synthetic word makes (10,15,27) equal. In one case 19=15
    # necessitates the old excluded word, and in the other case 19 is free.
    toy_axes, toy_law = (5, 10, 15, 27), (10, 15, 27)
    with ExitStack() as stack:
        for strict in (False, True):
            raw, reimposed = [Projection(stack, ()) for _ in range(2)]
            if strict:
                for projector in (raw, reimposed):
                    projector.sat.add_clause([-16, 20])
                    projector.sat.add_clause([16, -20])
            for clause in REIMPOSE:
                reimposed.sat.add_clause(clause)
            for value in ("0111", "1000"):
                observed = cut_view(raw, reimposed, toy_axes, value, toy_law)
                require(observed["restores"] and observed["restores_via_old_quartet"]
                        and observed["still_possible_with_Q_reimposed"] != strict, "Planted strict/bypass discriminator failed")

    # A planted lower/source pair first restricts (5,15,19). The later
    # (5,19,28) loses the holder value for both values of 10. Reimposing
    # the measured old quartet blocks the route only on the matching 10.
    inherited = ((4, 5, 19), (5, 6, 27), (7, 8, 28), (9, 11, 29), (13, 14, 30))
    live_names = set().union(*inherited, LOWER, M, (10,))
    filler = tuple(k for k in combinations((name for name in REAL if name not in live_names), 3)
                   if len({name % 2 for name in k}) == 2)[:52]
    require(len(filler) == 52, "Synthetic background is incomplete")
    fixture = Physical.__new__(Physical)
    fixture.base = (inherited[0],) + filler[:28] + (LOWER,) + filler[28:30]
    fixture.births = inherited[1:] + filler[30:] + (M,)
    fixture.stage = fixture.base + fixture.births
    synthetic_law = (5, 19, 28)
    synthetic_row = {"rank": 1, "knot": list(synthetic_law),
                     "aliases": PRIOR.aliases(synthetic_law, PRIOR.all_donors(enumerate(fixture.stage)))}
    fixture._menu = (synthetic_row,)
    fixture._issued = {1: {"passes": True}}  # Synthetic semantic fixture only.
    with ExitStack() as stack:
        toy_prior = Projection(stack, fixture.stage)
        fixture._pre = {axes: toy_prior.table(axes) for _, _, axes in AXES}
    synthetic_score = fixture.score(synthetic_row)
    target_axes = (5, 10, 15, 28)
    target_reading, = (r for r in synthetic_score["readings"] if r["axes"] == target_axes)
    outcomes = {row["word"]: row["outcome"] for row in target_reading["losses"]}
    require(outcomes["0010"] == "both_cut_release_with_bypass" and outcomes["0110"] == "strict_both_cut_release"
            and any(c["axes"] == target_axes and c["word"] == "0110" and not c["new_canonical_knot"]
                    for c in synthetic_score["candidates"]), "A noncanonical strict loss or its bypass sibling was misclassified")

    b360 = ROOT / "artifacts" / EARLIER / EARLIER_FAMILY / "finalists/rank-0834-h30-slot3-0000-raw.json.gz"
    archived = json.loads(gzip.decompress(b360.read_bytes()))
    diagnostic_time = perf_counter()
    fixed = fixed_original_diagnostic(archived["base"] + archived["births"][:-1], archived)
    diagnostic_time = perf_counter() - diagnostic_time
    require(fixed["all_supporting_original_inputs_erased"]
            and [row["supporting_original_inputs_before"] for row in fixed["by_sign"]] == [14, 14],
            "The archived fixed-input obstruction changed")
    # Every anchor assignment has two ones. For each additional original,
    # one anchor pair containing 1 is equal and fixes its sign. This gives a
    # six-input synthetic parent with both signs of 27 on the watched inputs.
    planted_stage = list(combinations(range(4), 3))
    planted_stage += [tuple(sorted((1, anchor, name))) for anchor in (0, 2, 3) for name in range(4, 27)]
    planted_stage.append((0, 1, 27))
    planted = fixed_original_diagnostic(planted_stage, {
        "axes": (0, 1, 2, 27), "holder": 27, "replaced_slot": 3,
        "knot": (0, 2, 27), "word": "0100", "complement": "1011",
    })
    require(planted["same_input_holder_change_exists"]
            and [row["surviving_original_inputs"] for row in planted["by_sign"]] == [1, 1],
            "Planted same-original holder change failed")

    reps = 60
    t0 = perf_counter()
    for _ in range(reps):
        with ExitStack() as stack:
            read = Projection(stack, earlier.stage)
            for _, _, axes in AXES:
                require(permitted(read.table(axes)) == permitted(earlier._pre[axes]), "Archived projection changes on replay")
    elapsed = (perf_counter() - t0) / reps
    return {
        "parent_stage_sha256": STAGE27_SHA, "nominee_order_sha256": earlier.baseline()["nominee_order_sha256"],
        "archived_stage27_gate_passes": True, "archived_stage27_quartet_canonical": True,
        "parent_fully_open_readings": sum(row["before_free"] for row in earlier.baseline()["readings_at_parent"]),
        "whole_menu": earlier.menu_size, "capped_menu": len(earlier.offers()), "capped_paying_aliases": earlier.alias_count,
        "source_initialization_seconds": round(initialization, 6), "archived_gate_replay_seconds": round(archive_replay, 6),
        "seconds_per_sixteen_archived_projections": round(elapsed, 6),
        "archived_fixed_original_diagnostic_seconds": round(diagnostic_time, 6),
        "archived_fixed_original_inputs_erasures_by_sign": [row["erased_original_inputs"] for row in fixed["by_sign"]],
        "planted_tests": ["strict source use", "noncanonical strict loss and bypass sibling",
                          "same-original surviving holder change"],
        "new_actual_offers_scored": 0,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--calibrate", action="store_true", required=True)
    parser.parse_args()
    print(json.dumps(calibrate(), sort_keys=True))
