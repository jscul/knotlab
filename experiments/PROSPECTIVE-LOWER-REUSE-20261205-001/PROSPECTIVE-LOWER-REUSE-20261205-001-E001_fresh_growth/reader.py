"""Exact chronological source and reuse readings on the accepted stream.

The driver calls source_candidates until its external funding test selects
one source, then calls select_source and read_later at strictly later births.
The reader sees only the supplied accepted prefix, never an offer queue.
"""

import argparse
from collections import Counter
from contextlib import ExitStack
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Cadical195


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINALS = tuple(range(27))
ORIGINAL_MASK = (1 << len(ORIGINALS)) - 1
ALL_QUARTETS = tuple(combinations(ORIGINALS, 4))
WORDS = tuple(f"{value:04b}" for value in range(16))
FULL = (1 << len(WORDS)) - 1
RELATIVE_FULL = (1 << (len(WORDS) // 2)) - 1
FLIP = str.maketrans("01", "10")
SOURCE_ARCHIVE = "REUSE-LOWER-QUARTET-20261205-001"
ARCHIVE_RESULT = (ROOT / "artifacts" / SOURCE_ARCHIVE / f"{SOURCE_ARCHIVE}-E001_next_use"
                  / "result.json")
ARCHIVE_SHA = "69fba7e4be77691ca6d4f00488e20b9ffa95913c887372e6e161f476481305a0"
BYPASS_ARCHIVE = ARCHIVE_RESULT.parent / "readings" / "rank-054.json.gz"
BYPASS_SHA = "b3b33f6297b4edd667e60522bdac3d447652adb4df5782187acc2a28a435de07"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def stamp(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


def laws_of(rows):
    laws = tuple(map(tuple, rows))
    require(all(len(law) == 3 and all(type(name) is int and name >= 0 for name in law)
                and law[0] < law[1] < law[2] for law in laws),
            "Expected sorted triples of distinct nonnegative names")
    require(len(set(laws)) == len(laws), "Duplicate written knot in accepted history")
    return laws


def law_mask(names):
    return sum(1 << name for name in names)


def allows(state, mask):
    return (state & mask) not in (0, mask)


def bits(state, names):
    return "".join("1" if state & (1 << name) else "0" for name in names)


def literals(axes, word):
    return [(name + 1) if sign == "1" else -(name + 1) for name, sign in zip(axes, word, strict=True)]


def clauses(stage):
    return [[sign * (name + 1) for name in law] for law in stage for sign in (1, -1)]


def state_from_model(model, names_mask):
    return sum(1 << (lit - 1) for lit in model if lit > 0) & names_mask


def witness(state, axes, old_quartet=None):
    if state is None:
        return None
    result = {
        "actual_state_hex": hex(state),
        "original_input_hex": hex(state & ORIGINAL_MASK),
        "reading_word": bits(state, axes),
    }
    if old_quartet is not None:
        result["old_quartet_word"] = bits(state, old_quartet)
    return result


def listed(mask):
    return [word for i, word in enumerate(WORDS) if mask & (1 << i)]


def quartet_shape(mask):
    missing = [i for i in range(16) if not mask & (1 << i)]
    k2 = all(mask & (1 << (i ^ (1 << slot))) for i in missing for slot in range(4))
    return {"K1": bool(missing), "K2": k2, "K3": bool(mask),
            "is_knot": k2 and bool(missing) and bool(mask)}


def table_mask(table):
    return sum(1 << i for i, state in enumerate(table) if state is not None)


class Projection:
    """Literal NAE queries on a declared prefix, with optional extra clauses."""

    def __init__(self, stack, stage, names_mask, extra=()):
        self.names_mask = names_mask
        self.sat = stack.enter_context(Cadical195(bootstrap_with=clauses(stage) + list(extra)))
        last = names_mask.bit_length()
        if last:
            self.sat.add_clause([last, -last])

    def read(self, axes, value):
        return self.read_units(literals(axes, value))

    def read_units(self, units):
        if self.sat.solve(assumptions=units):
            return state_from_model(self.sat.get_model(), self.names_mask)
        return None

    def table(self, axes, prior=None, new_mask=None):
        table = [None] * 16
        for i, value in enumerate(WORDS[:8]):
            if prior is None:
                state = self.read(axes, value)
            elif prior[i] is None:
                continue
            elif allows(prior[i], new_mask):
                state = prior[i]
            else:
                state = self.read(axes, value)
            if state is not None:
                table[i] = state
                table[15 ^ i] = state ^ self.names_mask
        return table


class OriginalColumns:
    """Bit i indexes one whole-original assignment modulo global complementation."""

    def __init__(self, originals):
        length = (len(originals) + 7) // 8
        columns = [bytearray(length) for _ in ORIGINALS]
        for index, original in enumerate(originals):
            byte, shift = divmod(index, 8)
            while original:
                low_bit = original & -original
                columns[low_bit.bit_length() - 1][byte] |= 1 << shift
                original ^= low_bit
        unsigned = [int.from_bytes(column, "little") for column in columns]
        self.all = (1 << len(originals)) - 1
        self.relative = {
            (a, b): (self.all ^ unsigned[a] ^ unsigned[b], unsigned[a] ^ unsigned[b])
            for a, b in combinations(ORIGINALS, 2)
        }

    def sector(self, quartet, index):
        a, b, c, d = quartet
        return (self.relative[a, b][index >> 2] & self.relative[a, c][(index >> 1) & 1]
                & self.relative[a, d][index & 1])

    def read(self, quartet, live):
        a, b, c, d = quartet
        columns_b, columns_c, columns_d = self.relative[a, b], self.relative[a, c], self.relative[a, d]
        table = 0
        for bit_b in (0, 1):
            half = live & columns_b[bit_b]
            for bit_c in (0, 1):
                quarter = half & columns_c[bit_c]
                for bit_d in (0, 1):
                    if quarter & columns_d[bit_d]:
                        table |= 1 << ((bit_b << 2) | (bit_c << 1) | bit_d)
        return table


class OriginalBank:
    """Keep one actual completion for each surviving original complement pair."""

    def __init__(self, base):
        with Cadical195(bootstrap_with=clauses(base)) as enumeration:
            originals = []
            while enumeration.solve(assumptions=[-len(ORIGINALS)]):
                original = state_from_model(enumeration.get_model(), ORIGINAL_MASK)
                originals.append(original)
                enumeration.add_clause([-lit for lit in literals(ORIGINALS, bits(original, ORIGINALS))])
        require(originals, "The starting stage has no allowed original assignment")
        self.originals = tuple(sorted(originals))
        self.columns = OriginalColumns(self.originals)
        self.states = dict(enumerate(self.originals))
        self.live = self.columns.all
        self.sat = Cadical195(bootstrap_with=clauses(base))

    def close(self):
        self.sat.delete()

    def advance(self, law, fresh, names_mask):
        """Retest only cached completions that fail the new rule."""
        old_states = self.states
        self.sat.append_formula(clauses((law,)))
        updated = {}
        live_bytes = None
        mask = law_mask(law)
        if fresh:
            flag = 1 << fresh[0]
            old_flag = 1 << next(name for name in law if name != fresh[0])
            self.states = {i: state if state & old_flag else state | flag
                           for i, state in old_states.items()}
            return
        for i, state in old_states.items():
            if allows(state, mask):
                updated[i] = state
                continue
            if mask & ~ORIGINAL_MASK:
                units = literals(ORIGINALS, bits(self.originals[i], ORIGINALS))
                if self.sat.solve(assumptions=units):
                    updated[i] = state_from_model(self.sat.get_model(), names_mask)
                    continue
            if live_bytes is None:
                live_bytes = bytearray(self.live.to_bytes((len(self.originals) + 7) // 8, "little"))
            byte, shift = divmod(i, 8)
            live_bytes[byte] &= ~(1 << shift)
        self.states = updated
        if live_bytes is not None:
            self.live = int.from_bytes(live_bytes, "little")


def cut_view(raw, reimposed, axes, value, old_quartet, old_excluded, removed):
    recovered = raw.read(axes, value)
    bypass = reimposed.read(axes, value)
    removed_mask = law_mask(removed)
    for state in (recovered, bypass):
        require(state is None or not allows(state, removed_mask),
                "A restored completion obeys the allegedly necessary omitted knot")
    require(bypass is None or bits(bypass, old_quartet) not in old_excluded,
            "Reinstatement did not exclude the old forbidden quartet words")
    compatible = [missing for missing in old_excluded
                  if all(missing[i] == value[axes.index(name)]
                         for i, name in enumerate(old_quartet) if name in axes)]
    require(len(compatible) <= 1, "A replacement did not retain three original values")
    origin = None
    if compatible:
        missing = compatible[0]
        union = tuple(dict.fromkeys((*axes, *old_quartet)))
        word = "".join(value[axes.index(name)] if name in axes else missing[old_quartet.index(name)]
                       for name in union)
        origin = raw.read(union, word)
        require(origin is None or not allows(origin, removed_mask),
                "A completion via the old excluded word obeys the omitted knot")
    require((recovered is not None) == (origin is not None or bypass is not None),
            "The old forbidden quartet and its bypass fail to partition restorations")
    return {
        "word": value, "restores": recovered is not None,
        "restores_via_old_quartet": origin is not None,
        "still_possible_with_Q_reimposed": bypass is not None,
        "compatible_old_excluded_word": compatible[0] if compatible else None,
        "restored": witness(recovered, axes, old_quartet),
        "via_old_quartet": witness(origin, axes, old_quartet),
        "bypass": witness(bypass, axes, old_quartet),
    }


def support_counts(pre, post, names_mask, axes, word, slot):
    """Count all previously supporting originals by SAT and their post siblings."""
    sibling = word[:slot] + word[slot].translate(FLIP) + word[slot + 1:]
    counts = {"before_lost": 0, "after_sibling_on_same_original": 0}
    lost_example = None
    survived_example = None
    with ExitStack() as stack:
        before = Projection(stack, pre, names_mask)
        after = Projection(stack, post, names_mask)
        units = literals(axes, word)
        while (before_state := before.read_units(units)) is not None:
            signed_original = literals(ORIGINALS, bits(before_state, ORIGINALS))
            before.sat.add_clause([-lit for lit in signed_original])
            counts["before_lost"] += 1
            after_state = after.read_units(signed_original + literals(axes, sibling))
            if after_state is not None:
                counts["after_sibling_on_same_original"] += 1
                if survived_example is None:
                    require((before_state ^ after_state) & ORIGINAL_MASK == 0
                            and bits(after_state, axes) == sibling, "An issued same-input pair disagrees")
                    survived_example = {
                        "before_lost": witness(before_state, axes),
                        "after_sibling": witness(after_state, axes),
                    }
            elif lost_example is None:
                require(after.read_units(signed_original) is None,
                        "A surviving original cannot avoid both complementary holder values")
                lost_example = witness(before_state, axes)
    return {
        "word": word, "sibling_word": sibling, **counts,
        "removed_originals": counts["before_lost"] - counts["after_sibling_on_same_original"],
        "all_supports_survive": counts["before_lost"] > 0 and (
            counts["before_lost"] == counts["after_sibling_on_same_original"]),
        "example_removed_original": lost_example,
        "example_surviving_original": survived_example,
    }


def fiber_check(pre, candidate):
    ticket = "SURVIVING-INPUT-25-20261205-001"
    path = ROOT / "experiments" / ticket / f"{ticket}-E001_fixed_input" / "fibers.py"
    spec = spec_from_file_location("prospective_fixed_input", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.check(pre, candidate)


class Reader:
    """Chronological reader. Source funding and the ultimate stop are driver decisions."""

    def __init__(self, base):
        self.base = laws_of(base)
        require({name for law in self.base for name in law} == set(ORIGINALS),
                "Starting distinctions must be exactly the 27 registered names")
        self.stage = self.base
        self.names_mask = ORIGINAL_MASK
        self.bank = None
        self.still_open = []
        self.source_rows = []
        self.sources = []
        self.prefixes = []
        self.entries = self.prefixes
        self.active_source = None
        self.last_sources = []
        self.later_rows = []
        self.nearest = []
        self._counts = Counter()

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        self.close()

    def close(self):
        if self.bank is not None:
            self.bank.close()
            self.bank = None

    def _accepted(self, birth, knot, stage, offer):
        next_stage = laws_of(stage)
        law = tuple(knot)
        require(birth == len(self.stage) - len(self.base) + 1
                and next_stage == self.stage + (law,), "The supplied birth is not the next accepted prefix")
        if offer is not None:
            require(tuple(offer.get("knot", law)) == law and offer.get("birth", birth) == birth,
                    "The physical offer does not match this accepted birth")
        fresh = tuple(name for name in law if not self.names_mask & (1 << name))
        require(len(fresh) <= 1, "An accepted offer must use at least two already present names")
        before, old_names = self.stage, self.names_mask
        self.stage = next_stage
        self.names_mask |= law_mask(law)
        return before, old_names, law, fresh

    def _start_sources(self):
        self.bank = OriginalBank(self.base)
        written = set(self.base)
        self.still_open = [
            quartet for quartet in ALL_QUARTETS
            if not any(triple in written for triple in combinations(quartet, 3))
            and self.bank.columns.read(quartet, self.bank.live) == RELATIVE_FULL
        ]
        self._counts.update(starting_original_pairs=len(self.bank.states),
                            starting_open_quartets=len(self.still_open))

    def source_candidates(self, birth, knot, stage, *, offer=None):
        """Issue all signed canonical and lower-restored sources at one accepted prefix."""
        require(self.active_source is None, "A source is already selected")
        if self.bank is None:
            require(self.stage == self.base, "Original bank closed before source selection")
            self._start_sources()
        before, old_names, law, fresh = self._accepted(birth, knot, stage, offer)
        prior_states, prior_live = self.bank.states, self.bank.live
        initial_open = len(self.still_open)
        self.bank.advance(law, fresh, self.names_mask)
        self.last_sources = []
        new_shapes = Counter()
        if not fresh and self.bank.live != prior_live:
            with ExitStack() as stack:
                cut_projections = {}
                still_open = []
                for quartet in self.still_open:
                    current = self.bank.columns.read(quartet, self.bank.live)
                    if current == RELATIVE_FULL:
                        still_open.append(quartet)
                        continue
                    new_shapes[2 * current.bit_count()] += 1
                    lost = RELATIVE_FULL ^ current
                    if lost.bit_count() != 1:
                        continue
                    index = lost.bit_length() - 1
                    signed = (WORDS[index], WORDS[15 ^ index])
                    half = self.bank.columns.sector(quartet, index) & prior_live
                    require(half, "The bitset lost an initially allowed source word")
                    prior = prior_states[(half & -half).bit_length() - 1]
                    if bits(prior, quartet) != signed[0]:
                        prior ^= old_names
                    prior_witnesses = [witness(prior, quartet), witness(prior ^ old_names, quartet)]
                    require([item["reading_word"] for item in prior_witnesses] == list(signed)
                            and not allows(prior, law_mask(law)), "Invalid source-birth restoration")
                    after_mask = FULL ^ ((1 << index) | (1 << (15 ^ index)))
                    shape = quartet_shape(after_mask)
                    require(shape["is_knot"], "The complementary 16-to-14 loss is not canonical")
                    source = {
                        "source_birth": birth, "source_knot": list(law), "knot": list(law),
                        "quartet": list(quartet), "old_quartet": list(quartet), "axes": list(quartet),
                        "word": signed[0], "complement": signed[1], "lost_by_bin": list(signed),
                        "old_excluded": list(signed), "before_mask": FULL, "after_mask": after_mask,
                        "before_words": list(WORDS), "after_words": listed(after_mask),
                        "before_free": True, "after_is_knot": True, "canonical_after": shape,
                        "base": list(map(list, self.base)),
                        "births": list(map(list, self.stage[len(self.base):])),
                        "source_offer": offer, "stage_sha256": stamp(self.stage),
                        "omit_source_witnesses": prior_witnesses,
                    }
                    matches = []
                    for d, omitted in enumerate(self.base):
                        if d not in cut_projections:
                            cut = self.stage[:d] + self.stage[d + 1:]
                            cut_projections[d] = Projection(stack, cut, self.names_mask)
                        raw = cut_projections[d]
                        states = [raw.read(quartet, sign) for sign in signed]
                        require((states[0] is None) == (states[1] is None),
                                "The lower cut restores only one global sign")
                        if states[0] is None:
                            continue
                        require(all(not allows(state, law_mask(omitted)) for state in states),
                                "The deleted starting knot does not exclude a restoring state")
                        matches.append(d)
                        record = {
                            **source, "starting_index": d, "starting_knot": list(omitted),
                            "omit_lower_witnesses": [witness(state, quartet) for state in states],
                        }
                        self.last_sources.append(record)
                    self.source_rows.append({**source, "starting_restorations": matches})
                self.still_open = still_open
        self.sources.extend(self.last_sources)
        self._counts.update(source_births=1, source_canonical=new_shapes[14],
                            source_lower_pairs=len(self.last_sources),
                            source_lower_quartets=len({tuple(row["quartet"]) for row in self.last_sources}))
        self.prefixes.append({
            "phase": "source", "birth": birth, "knot": list(law), "fresh": list(fresh),
            "before_original_pairs": len(prior_states), "after_original_pairs": len(self.bank.states),
            "before_open_quartets": initial_open, "after_open_quartets": len(self.still_open),
            "newly_restricted_panels_by_word_count": dict(sorted(new_shapes.items())),
            "source_candidates": len(self.last_sources),
        })
        return self.last_sources

    def select_source(self, candidate):
        """Seal the immediate source choice made by the external funded test."""
        require(self.active_source is None and candidate in self.last_sources,
                "Select a candidate issued at the current birth")
        self.active_source = candidate
        self.close()
        return candidate

    def read_later(self, birth, knot, stage, *, offer=None):
        """Read all grown replacements present before this birth and return every new loss."""
        source = self.active_source
        require(source is not None, "Select the source before inspecting a later use")
        before, old_names, law, fresh = self._accepted(birth, knot, stage, offer)
        grown = [name for name in range(len(ORIGINALS), old_names.bit_length()) if old_names & (1 << name)]
        quartet, excluded = tuple(source["quartet"]), tuple(source["old_excluded"])
        m_index = len(self.base) + source["source_birth"] - 1
        d_index = source["starting_index"]
        omissions = (("omit_source", "omit_M", m_index), ("omit_lower", "omit_starting", d_index))
        repaired = tuple([-lit for lit in literals(quartet, value)] for value in excluded)
        panels, losses, candidates, exact = [], [], [], []
        prefix_counts = Counter()
        with ExitStack() as stack:
            pre = Projection(stack, before, old_names)
            post = Projection(stack, self.stage, self.names_mask) if not fresh else None
            cut_projections = {}
            for holder in grown:
                for slot in range(4):
                    axes = (*quartet[:slot], holder, *quartet[slot + 1:])
                    prior = pre.table(axes)
                    after = prior if fresh else post.table(axes, prior=prior, new_mask=law_mask(law))
                    before_mask, after_mask = table_mask(prior), table_mask(after)
                    lost_mask = before_mask & ~after_mask
                    panel = {
                        "holder": holder, "replaced_slot": slot, "axes": list(axes),
                        "before_mask": before_mask, "after_mask": after_mask,
                        "before_free": before_mask == FULL, "after_is_knot": quartet_shape(after_mask)["is_knot"],
                        "offer_contains_holder": holder in law,
                        "lost_word_count": lost_mask.bit_count(),
                    }
                    panels.append(panel)
                    for value in listed(lost_mask & 255):
                        complement = value.translate(FLIP)
                        require(lost_mask & (1 << int(complement, 2)), "A lost use word did not lose its complement")
                        signed = (value, complement)
                        cuts = {}
                        restored = []
                        passed = []
                        actual_witnesses = []
                        for label, control_cut, index in omissions:
                            omitted = self.stage[index]
                            if label not in cut_projections:
                                deleted = self.stage[:index] + self.stage[index + 1:]
                                cut_projections[label] = (
                                    Projection(stack, deleted, self.names_mask),
                                    Projection(stack, deleted, self.names_mask, repaired),
                                )
                            raw, reimposed = cut_projections[label]
                            signs = [cut_view(raw, reimposed, axes, sign, quartet, excluded, omitted)
                                     for sign in signed]
                            restores = all(item["restores"] for item in signs)
                            bypass_free = restores and all(not item["still_possible_with_Q_reimposed"]
                                                           for item in signs)
                            cuts[label] = {
                                "omitted_index": index, "omitted_knot": list(omitted),
                                "signs": signs, "restores_both": restores,
                                "Q_alone_excludes_both_restorations": bypass_free,
                            }
                            if restores:
                                restored.append(label)
                            if bypass_free:
                                passed.append(label)
                            for sign_index, item in enumerate(signs):
                                if item["restores"]:
                                    actual_witnesses.append({
                                        "cut": control_cut, "omitted": label,
                                        "bin_index": sign_index, **item["restored"],
                                    })
                        canonical_new = before_mask == FULL and panel["after_is_knot"]
                        loss = {
                            **panel, "birth": birth, "use": birth, "knot": list(law), "offer": offer,
                            "source_birth": source["source_birth"], "source_knot": source["source_knot"],
                            "starting_index": d_index, "starting_knot": source["starting_knot"],
                            "old_quartet": list(quartet), "old_excluded": list(excluded),
                            "word": value, "complement": complement, "lost_by_bin": list(signed),
                            "retained_axes": list(quartet[:slot] + quartet[slot + 1:]),
                            "replaced_name": quartet[slot], "before_words": listed(before_mask),
                            "after_words": listed(after_mask), "new_canonical_knot": canonical_new,
                            "exact_16_to_14": canonical_new and after_mask.bit_count() == 14,
                            "canonical_after": quartet_shape(after_mask),
                            "restoring_cuts": restored, "old_quartet_only_cuts": passed, "cuts": cuts,
                            "before_witnesses": [witness(prior[int(sign, 2)], axes, quartet) for sign in signed],
                            "actual_witnesses": actual_witnesses,
                        }
                        supports = [support_counts(before, self.stage, self.names_mask, axes, sign, slot)
                                    for sign in signed]
                        require(all(row["before_lost"] for row in supports)
                                and len({(row["before_lost"], row["after_sibling_on_same_original"])
                                         for row in supports}) == 1, "The signed full original counts disagree")
                        loss["original_supports"] = supports
                        loss["every_supporting_original_survives"] = all(row["all_supports_survive"] for row in supports)
                        fixed = None
                        outcome = "new_loss"
                        if restored:
                            outcome = "one_or_more_restorations"
                        if len(restored) == 2:
                            outcome = "two_restorations_with_bypass"
                        if len(passed) == 2:
                            loss["base"] = list(map(list, self.base))
                            loss["births"] = list(map(list, self.stage[len(self.base):]))
                            loss["complete_stage_sha256"] = stamp(self.stage)
                            fixed = fiber_check(before, loss)
                            require(fixed["passes"] == all(row["after_sibling_on_same_original"] for row in supports),
                                    "The fixed-input and exact full original census disagree")
                            outcome = "two_strict_restorations_without_fixed_input"
                            if fixed["passes"]:
                                outcome = "fixed_input_reuse"
                                candidates.append(loss)
                                if (loss["offer_contains_holder"] and loss["exact_16_to_14"]
                                        and loss["every_supporting_original_survives"]):
                                    outcome = "exact_match"
                                    exact.append(loss)
                        loss["fixed_input"] = fixed
                        loss["outcome"] = outcome
                        losses.append(loss)
                        prefix_counts[outcome] += 1
                        self._record_near(loss)
        result = {
            "birth": birth, "knot": list(law), "fresh": list(fresh), "offer": offer,
            "grown_holders": grown, "panels": panels, "losses": losses,
            "candidates": candidates, "exact_matches": exact, "outcomes": dict(prefix_counts),
        }
        self.later_rows.append(result)
        self.prefixes.append({
            "phase": "use", "birth": birth, "knot": list(law), "fresh": list(fresh),
            "grown_holders": len(grown), "scored_panels": len(panels), "loss_pairs": len(losses),
            "reuse_candidates": len(candidates), "exact_matches": len(exact), "outcomes": dict(prefix_counts),
        })
        self._counts.update(use_births=1, use_panels=len(panels), use_loss_pairs=len(losses),
                            use_candidates=len(candidates), exact_matches=len(exact))
        self._counts.update(prefix_counts)
        return result

    def _record_near(self, loss):
        fields = ("birth", "knot", "holder", "replaced_slot", "axes", "word", "complement",
                  "before_mask", "after_mask", "restoring_cuts", "old_quartet_only_cuts", "outcome")
        self.nearest.append({key: loss[key] for key in fields})
        self.nearest.sort(key=lambda row: (
            -len(row["old_quartet_only_cuts"]), -len(row["restoring_cuts"]),
            row["outcome"] not in ("exact_match", "fixed_input_reuse"),
            row["outcome"] != "exact_match", row["birth"], row["holder"], row["replaced_slot"], row["word"]))
        del self.nearest[12:]

    def summary(self):
        return {
            "quartets_in_census": len(ALL_QUARTETS), "counts": dict(self._counts),
            "terminal_birth": len(self.stage) - len(self.base), "active_source": self.active_source,
            "nearest_losses": self.nearest,
        }


def calibrate():
    """Exercise the complete archived signed source, its use, and its known bypass."""
    quartet = (0, 1, 2, 3)
    lower, source_knot = (0, 1, 4), (2, 3, 4)
    toy = {}
    with ExitStack() as stack:
        for stage in ((lower,), (source_knot,), (lower, source_knot)):
            width_mask = (1 << 5) - 1
            sat = Projection(stack, stage, width_mask)
            permitted = [state for state in range(16) if all(allows(state, law_mask(knot)) for knot in stage)]
            bank = OriginalColumns(permitted)
            quotient = bank.read(quartet, bank.all)
            table = table_mask(sat.table(quartet))
            exact = {i for i, word in enumerate(WORDS) if any(
                bits(state, quartet) == word and all(allows(state, law_mask(knot)) for knot in stage)
                for state in range(32))}
            require(table == sum(1 << i for i in exact)
                    and all(bool(quotient & (1 << i)) == (i in exact and 15 ^ i in exact) for i in range(8)),
                    "Toy SAT, original bank, and direct enumeration disagree")
            toy[stage] = listed(FULL ^ table)
    require(toy[(lower,)] == toy[(source_knot,)] == [] and toy[(lower, source_knot)] == ["0011", "1100"],
            "Toy formation or its separate erasures were missed")

    archived = ARCHIVE_RESULT.read_bytes()
    require(sha256(archived).hexdigest() == ARCHIVE_SHA, "B368 calibration archive has changed")
    record = json.loads(archived)["witness"]
    base, births = laws_of(record["base"]), laws_of(record["births"])
    bypass_data = BYPASS_ARCHIVE.read_bytes()
    require(sha256(bypass_data).hexdigest() == BYPASS_SHA, "B368 bypass archive has changed")
    bypass_offer = json.loads(gzip.decompress(bypass_data))
    require(bypass_offer["rank"] == 54 and bypass_offer["knot"] == [0, 21, 28],
            "Wrong archived bypass alternate")
    times = []
    with ExitStack() as stack:
        reader, alternate = [stack.enter_context(Reader(base)) for _ in range(2)]
        for current in (reader, alternate):
            for birth, law in enumerate(births[:-1], 1):
                start = perf_counter()
                rows = current.source_candidates(birth, law, base + births[:birth])
                if current is reader:
                    times.append(perf_counter() - start)
            known = [row for row in rows if row["quartet"] == [5, 10, 15, 19] and row["starting_index"] == 29]
            require(len(known) == 1 and known[0]["old_excluded"] == ["0111", "1000"],
                    "The independently archived source was missed")
            current.select_source(known[0])
        start = perf_counter()
        use = reader.read_later(28, births[-1], base + births, offer=record["offer"])
        use_seconds = perf_counter() - start
        winner = [row for row in use["exact_matches"]
                  if row["axes"] == [5, 10, 28, 19] and row["lost_by_bin"] == ["0101", "1010"]]
        require(len(winner) == 1 and [row["before_lost"] for row in winner[0]["original_supports"]] == [84, 84],
                "Failed to independently recover the signed same-input use at archived birth 28")
        alternate_knot = tuple(bypass_offer["knot"])
        bypass = alternate.read_later(28, alternate_knot, base + births[:-1] + (alternate_knot,))
        disqualified = [row for row in bypass["losses"]
                        if row["axes"] == [5, 28, 15, 19] and row["lost_by_bin"] == ["0011", "1100"]]
        require(len(disqualified) == 1 and disqualified[0]["outcome"] == "two_restorations_with_bypass"
                and not disqualified[0]["old_quartet_only_cuts"]
                and all(sign["bypass"] for cut in disqualified[0]["cuts"].values() for sign in cut["signs"]),
                "Failed to preserve both signed, literal archived bypasses")
        base_stats = reader.summary()["counts"]
        print(json.dumps({
            "archive_sha256": ARCHIVE_SHA, "source_seconds_total": sum(times), "source_seconds_max": max(times),
            "use_seconds": use_seconds, "counts": base_stats, "source_axes": known[0]["quartet"],
            "source_birth": known[0]["source_birth"], "source_starting_index": known[0]["starting_index"],
            "use_axes": winner[0]["axes"], "use_loss": winner[0]["lost_by_bin"],
            "readout": winner[0]["outcome"], "surviving_supports": winner[0]["original_supports"],
            "bypass_archive_rank": bypass_offer["rank"], "bypass_archive_sha256": BYPASS_SHA,
            "bypass_axes": disqualified[0]["axes"], "bypass_loss": disqualified[0]["lost_by_bin"],
            "bypass_outcome": disqualified[0]["outcome"],
            "exhaustively_enumerated_toy_loss": toy[(lower, source_knot)],
        }, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--calibrate", action="store_true", help="replay only sealed B368")
    args = parser.parse_args()
    if not args.calibrate:
        parser.error("Live use is available only by importing Reader in the ordered driver")
    calibrate()
