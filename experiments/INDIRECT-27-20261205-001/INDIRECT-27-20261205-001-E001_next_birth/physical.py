"""Exact physical allowed-state reading on the sealed 302 original inputs."""

import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from functools import cache
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Glucose4, Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = "SURVIVING-INPUT-25-20261205-001"
OLD_ART = ROOT / "artifacts" / PREVIOUS / f"{PREVIOUS}-E001_fixed_input"
OLD_RECORD = ROOT / "research" / PREVIOUS / "explanation"
PRE_USE = OLD_RECORD / "pre_use.py"
PARTNER_READING = OLD_RECORD / "partner_reading.json"
PARTNER_SHA = "3ba3a7d75a0e087a9c7b18987c404b9d8b9c9a82c2be6502d3aa921b65b5921f"
GATES = OLD_ART / "actual-gates.json.gz"
GATES_SHA = "5284076d32bad46427c2b18c994cdf3e81dc91c3156a8904e36d25dbea929362"
STAGE24_SHA = "10e7cb0552b514273e7d202e505dda43c92c80ec104bfd718b23bf53791dc0e6"
STAGE25_SHA = "bcbacd41ee0238913adba19915c3433b93915c1b1b237d7ffd939189364f3392"
GATE_CODE = (ROOT / "experiments/IMMEDIATE-JOINT-23-20261204-001"
             / "IMMEDIATE-JOINT-23-20261204-001-E001_one_birth/offers/word_gate.py")
J = (5, 27, 30)
AXES = (27, 30)
REAL = tuple(range(31))
ORIGINALS = REAL[:27]
ORIGINAL_MASK = (1 << len(ORIGINALS)) - 1
PAIR_WORDS = ("00", "01", "10", "11")
TRIPLE_WORDS = tuple(f"{value:03b}" for value in range(8))
FLIP = str.maketrans("01", "10")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_sha(path, expected):
    value = path.read_bytes()
    require(sha256(value).hexdigest() == expected, f"Archived input differs at {path}")
    return value


def stamp(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


@cache
def module(name, path):
    spec = spec_from_file_location(name, path)
    loaded = module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


def bits(state, axes):
    return "".join(str(state >> name & 1) for name in axes)


def mask_of(law):
    return sum(1 << name for name in law)


def allows(state, mask):
    return state & mask not in (0, mask)


def table(states):
    seen = {}
    for state in states:
        seen.setdefault(bits(state, AXES), state)
    return {word: seen[word] for word in PAIR_WORDS if word in seen}


def literals(axes, word):
    return [name + 1 if bit == "1" else -name - 1 for name, bit in zip(axes, word, strict=True)]


def occupations(source, intact, cut, original):
    pre, after, omitted = [list(group) for group in (source, intact, cut)]
    observed = {
        "before_27": sorted({word[0] for word in pre}), "before_30": sorted({word[1] for word in pre}),
        "after_27": sorted({word[0] for word in after}), "after_30": sorted({word[1] for word in after}),
        "omitted_J_27": sorted({word[0] for word in omitted}), "omitted_J_30": sorted({word[1] for word in omitted}),
    }
    p = (original >> 5) & 1
    raw = observed["before_27"] == ["0", "1"] and len(observed["after_27"]) == 1 and observed["omitted_J_27"] == ["0", "1"]
    requested = (raw and observed["after_27"] == [str(1 - p)] and observed["after_30"] == [str(p)]
                 and observed["omitted_J_30"] == [str(p)])
    if requested:
        outcome = "indirect_resolution"
    elif raw:
        outcome = "resolution_with_other_30_values"
    elif not after:
        outcome = "input_ceases_to_have_a_completion"
    elif len(observed["after_30"]) == 1:
        outcome = "only_30_fixed"
    elif after == pre:
        outcome = "unchanged"
    else:
        outcome = "other_loss"
    return {
        "original": original, "bit5": p, "at_24_words": list(PAIR_WORDS),
        "before_words": pre, "after_words": after, "omitted_J_words": omitted,
        "live": bool(after), **observed, "raw_resolution": raw, "passes": requested, "outcome": outcome,
    }


def source_fixture():
    pre_use = module("indirect27_archived_pre_use", PRE_USE)
    record = json.loads(read_sha(pre_use.SOURCE, pre_use.SOURCE_SHA))
    base, births = tuple(map(tuple, record["base"])), tuple(map(tuple, record["births"]))
    stage24, stage25 = base + births, base + births + (J,)
    require(len(base) == 32 and len(births) == 24 and stamp(stage24) == STAGE24_SHA and stamp(stage25) == STAGE25_SHA
            and set().union(*stage25) == set(REAL), "Unexpected archived birth-24/25 prefix")
    rows = json.loads(gzip.decompress(read_sha(GATES, GATES_SHA)))
    entry, = (row for row in rows if row["rank"] == 1244)
    gate = entry["gate"]
    require(tuple(entry["knot"]) == J and gate["passes"] and gate["base_sha256"] == STAGE24_SHA
            and gate["certificate"]["stage_sha256"] == STAGE25_SHA, "Archived birth 25 was issued on another prefix")
    return pre_use, base, births, stage24, stage25, gate


class Physical:
    """The archived allowed states, the prospective offer order and its actual gate."""

    def __init__(self):
        pre_use, self.base, births, self.stage24, self.stage25, self.source_gate = source_fixture()
        self.births = births + (J,)
        require(all(sum(name not in ORIGINALS for name in law) <= 1 for law in self.stage24),
                "A previously grown law couples two non-original names before J")
        combinations_at_input = defaultdict(list)
        states = pre_use.raw_states(self.stage24)
        for state in states:
            combinations_at_input[state & ORIGINAL_MASK].append(state)
        require(len(states) == 23736 and len(combinations_at_input) == 8608, "Archived stage-24 state population changed")
        jmask = mask_of(J)
        self._at_24 = {}
        self._before = {}
        for original, models in sorted(combinations_at_input.items()):
            pre = table(models)
            if len(pre) != len(PAIR_WORDS):
                continue
            post = table(model for model in models if allows(model, jmask))
            p = original >> 5 & 1
            expect = [word for word in PAIR_WORDS if word != str(p) * 2]
            require(list(post) == expect, "The archived joining knot did not remove its unique equal word")
            self._at_24[original] = tuple(models)
            self._before[original] = post
        self.inputs = tuple(self._at_24)
        self.representatives = tuple(u for u in self.inputs if u < (u ^ ORIGINAL_MASK))
        distribution = Counter(str(u >> 5 & 1) for u in self.inputs)
        archived = json.loads(read_sha(PARTNER_READING, PARTNER_SHA))
        require(len(self.inputs) == 302 and len(self.representatives) == 151
                and all(u ^ ORIGINAL_MASK in self._at_24 for u in self.inputs)
                and distribution == archived["from_four_words_to_three_by_value_of_5"]
                and archived["fixed_offer_rank"] == 1244 and archived["measured_pair"] == list(AXES),
                "The exact source set disagrees with the published 302-input reading")
        self._donors24 = self.donors(self.stage24)
        self._donors25 = self.donors(self.stage25)
        eligible = []
        for a, b in combinations((name for name in REAL if name not in AXES), 2):
            knot = (a, b, 30)
            if knot not in self.stage25 and any(pair in self._donors25 for pair in combinations(knot, 2)):
                eligible.append({"rank": len(eligible) + 1, "knot": list(knot), "aliases": self.aliases(knot, self._donors25)})
        self._offers = tuple(eligible)
        require(len(self._offers) == 200, "The registered old-name menu does not have 200 offers")
        self._gate = module("indirect27_word_gate", GATE_CODE).WordGate(self.stage25)
        self._checked = {}

    def donors(self, stage):
        seen = defaultdict(list)
        for index, knot in enumerate(stage):
            starting = index < len(self.base)
            donor = {"origin": "start" if starting else "birth",
                     "index": index if starting else index - len(self.base) + 1, "knot": list(knot)}
            for pair in combinations(knot, 2):
                seen[pair].append(donor)
        return seen

    @staticmethod
    def aliases(knot, donors):
        return [{"held_pair": list(pair), "third": next(name for name in knot if name not in pair),
                 "donors": donors[pair]} for pair in combinations(knot, 2) if pair in donors]

    def offers(self):
        return deepcopy(self._offers)

    def _nominee(self, row):
        rank = row["rank"]
        require(type(rank) is int and 1 <= rank <= len(self._offers) and self._offers[rank - 1] == row,
                "The nominee does not match the frozen ranked roster")
        return rank, tuple(row["knot"])

    def gate(self, row):
        rank, knot = self._nominee(row)
        if rank not in self._checked:
            require(rank == len(self._checked) + 1, "Whole-stage trials must enter in increasing rank")
            self._checked[rank] = self._gate.check(knot)
        return deepcopy(self._checked[rank])

    def baseline(self):
        return {
            "stage24_sha256": STAGE24_SHA, "stage25_sha256": STAGE25_SHA, "inputs": self.inputs,
            "inputs_sha256": stamp(self.inputs), "input_count": len(self.inputs),
            "complementary_pair_count": len(self.representatives), "source_rank_before_25": 1244, "J": J,
            "actual_old_name_offers": len(self._offers),
            "paying_aliases": sum(len(row["aliases"]) for row in self._offers),
        }

    def read_input(self, law_mask, original):
        """Filter every completion of one already frozen input through the new law."""
        models = self._at_24[original]
        cut_states = [state for state in models if allows(state, law_mask)]
        jmask = mask_of(J)
        actual_states = [state for state in cut_states if allows(state, jmask)]
        before = self._before[original]
        intact, cut = table(actual_states), table(cut_states)
        return occupations(before, intact, cut, original), before, intact, cut

    def funding(self, knot):
        actual = self.aliases(knot, self._donors25)
        cut = self.aliases(knot, self._donors24)
        require(all(any(row["held_pair"] == old["held_pair"] and row["third"] == old["third"] for old in actual)
                    for row in cut), "Omitting J created an actual paying pair")
        return {
            "actual": {"aliases": actual, "funded": bool(actual), "before_sha256": STAGE25_SHA},
            "omit_J": {"aliases": cut, "funded": bool(cut), "before_sha256": STAGE24_SHA, "omitted": J},
            "common_pairs": [alias["held_pair"] for alias in cut],
        }

    def positive_bin(self, row, before, intact, cut, law):
        original, p = row["original"], row["bit5"]
        surviving = str(1 - p) + str(p)
        restored = str(p) * 2
        earlier_lost = str(p) + str(1 - p)
        require(list(intact) == [surviving] and set(cut) == {surviving, restored}, "Wrong exact positive tables")
        actual = intact[surviving]
        restored_state = actual ^ (1 << 27)
        prior_lost_state = restored_state ^ (1 << 30)
        require(restored_state & ORIGINAL_MASK == original and prior_lost_state & ORIGINAL_MASK == original
                and bits(restored_state, AXES) == restored and bits(prior_lost_state, AXES) == earlier_lost
                and restored_state in self._at_24[original] and prior_lost_state in self._at_24[original]
                and not allows(restored_state, mask_of(J)) and allows(restored_state, mask_of(law))
                and allows(prior_lost_state, mask_of(J)) and not allows(prior_lost_state, mask_of(law)),
                "The matched same-input loss/restoration states do not obey their declared histories")
        before = {**before, earlier_lost: prior_lost_state, surviving: actual}
        cut = {**cut, restored: restored_state, surviving: actual}
        return {
            **row, "original_hex": hex(original), "lost_27": p, "surviving_27": 1 - p,
            "before_witnesses": {word: hex(value) for word, value in before.items()},
            "after_witnesses": {word: hex(value) for word, value in intact.items()},
            "omitted_J_witnesses": {word: hex(value) for word, value in cut.items()},
            "lost_before_state_hex": hex(prior_lost_state), "surviving_state_hex": hex(actual),
            "restored_state_hex": hex(restored_state),
            "before_loss_to_intact_survival_changed_names": [27, 30],
            "intact_survival_to_cut_restoration_changed_names": [27],
        }

    def verify_positives(self, candidates, law):
        """Independent signed replay of every claimed complete fixed-input positive."""
        if not candidates:
            return
        archived = module("indirect27_archived_pre_use", PRE_USE)
        for stage, field in (
            (self.stage25, "before_witnesses"),
            (self.stage25 + (law,), "after_witnesses"),
            (self.stage24 + (law,), "omitted_J_witnesses"),
        ):
            with Minisat22(bootstrap_with=archived.clauses(stage)) as solver:
                for candidate in candidates:
                    for entry in candidate["bins"]:
                        original = entry["original"]
                        pins = literals(ORIGINALS, bits(original, ORIGINALS))
                        states = entry[field]
                        observed = [word for word in PAIR_WORDS
                                    if solver.solve(assumptions=[*pins, *literals(AXES, word)])]
                        require(observed == sorted(states), "Independent exact 27/30 projection disagrees")
                        for word, value in states.items():
                            assignment = int(value, 16)
                            require(assignment & ORIGINAL_MASK == original and bits(assignment, AXES) == word
                                    and solver.solve(assumptions=literals(REAL, bits(assignment, REAL))),
                                    "Complete witness is not valid in its literal history")

    def score(self, row):
        """Read all 302 fixed inputs after the actual gate has issued a legal verdict."""
        rank, law = self._nominee(row)
        require(self._checked.get(rank, {}).get("passes") is True, "Physical observations require a passing actual gate")
        law_mask = mask_of(law)
        read = {original: self.read_input(law_mask, original) for original in self.inputs}
        counts = Counter(item[0]["outcome"] for item in read.values())
        by_value_of_5 = {
            str(sign): dict(sorted(Counter(item[0]["outcome"] for item in read.values() if item[0]["bit5"] == sign).items()))
            for sign in (0, 1)
        }
        funding = self.funding(law)
        candidates = []
        for original in self.representatives:
            other = original ^ ORIGINAL_MASK
            left, right = read[original], read[other]
            for name in ("at_24_words", "before_words", "after_words", "omitted_J_words"):
                require(sorted(word.translate(FLIP) for word in left[0][name]) == right[0][name],
                        "Complementary fixed inputs disagree")
            require(left[0]["passes"] == right[0]["passes"] and left[0]["outcome"] == right[0]["outcome"],
                    "Complementary outcomes disagree")
            if left[0]["passes"]:
                bins = [self.positive_bin(*entry, law) for entry in (left, right)]
                candidates.append({
                    "arm_rank": rank, "knot": law, "candidate_birth": 26, "axes": AXES, "J": J,
                    "representative": original, "original_inputs": [original, other], "bins": bins,
                    "funding": funding, "stage24_sha256": STAGE24_SHA, "stage25_sha256": STAGE25_SHA,
                    "complete_stage_sha256": stamp(self.stage25 + (law,)),
                })
        self.verify_positives(candidates, law)
        genuine = unpinned_offer_words(self.stage25, law)
        require(genuine["before"] == list(TRIPLE_WORDS) and genuine["after"] == list(TRIPLE_WORDS[1:-1]),
                "Literal new offer does not have the intact unpinned eight-to-six word table")
        categories = ("indirect_resolution", "resolution_with_other_30_values", "input_ceases_to_have_a_completion",
                      "only_30_fixed", "unchanged", "other_loss")
        return {
            "arm_rank": rank, "knot": law, "axes": AXES, "inputs": self.inputs,
            "rows": [item[0] for item in read.values()],
            "counts": {category: counts[category] for category in categories}, "counts_by_value_of_5": by_value_of_5,
            "candidate_pair_count": len(candidates), "funding": funding, "candidates": candidates,
            "actual_offer_words": genuine, "complete_stage_sha256": stamp(self.stage25 + (law,)),
        }


def unpinned_offer_words(before, law):
    exact = module("indirect27_archived_pre_use", PRE_USE)
    result = {}
    for phase, stage in (("before", before), ("after", before + (law,))):
        with Glucose4(bootstrap_with=exact.clauses(stage)) as solver:
            result[phase] = [word for word in TRIPLE_WORDS if solver.solve(assumptions=literals(law, word))]
    return result


def calibrate():
    """Replay the archived parent and small planted inputs without opening an offer."""
    t0 = perf_counter()
    physical = Physical()
    setup = perf_counter() - t0
    archived = module("indirect27_archived_pre_use", PRE_USE)
    direct = {}
    for label, stage in (("at_24", physical.stage24), ("at_25", physical.stage25)):
        with Minisat22(bootstrap_with=archived.clauses(stage)) as solver:
            seen = []
            for u in physical.inputs:
                held = literals(ORIGINALS, bits(u, ORIGINALS))
                rows = [word for word in PAIR_WORDS if solver.solve(assumptions=[*held, *literals(AXES, word)])]
                expected = list(PAIR_WORDS) if label == "at_24" else list(physical._before[u])
                require(rows == expected, "Archived exact input table disagrees with independent SAT")
                seen.append(rows)
        direct[label] = len(seen)
    t0 = perf_counter()
    old_gate = module("indirect27_word_gate", GATE_CODE).WordGate(physical.stage24)
    verified = old_gate.verify(J, physical.source_gate)
    require(verified["passes"], "Archived J gate does not replay")
    gate_replay = perf_counter() - t0
    require(unpinned_offer_words(physical.stage24, J) == {
        "before": list(TRIPLE_WORDS), "after": list(TRIPLE_WORDS[1:-1])
    }, "Archived J does not have its literal eight-to-six unpinned table")

    # These two complementary assignments are synthetic. The two operands 3 and
    # 22 are both opposite to 5, so the planted later law fixes 30 to 5.
    sample = Physical.__new__(Physical)
    first = (1 << 5) | (1 << 6)
    sample._at_24 = {u: tuple(u | (int(w[0]) << 27) | (int(w[1]) << 30) for w in PAIR_WORDS)
                     for u in (first, first ^ ORIGINAL_MASK)}
    sample._before = {u: table(state for state in states if allows(state, mask_of(J)))
                      for u, states in sample._at_24.items()}
    for u in sample._at_24:
        plant = (3, 22, 30)
        won = sample.read_input(mask_of(plant), u)
        require(won[0]["passes"] and sample.positive_bin(*won, plant)["intact_survival_to_cut_restoration_changed_names"] == [27],
                "Planted indirect fixed-input case failed")
        require(sample.read_input(mask_of((5, 6, 30)), u)[0]["outcome"] == "only_30_fixed",
                "The opposite 30 sign should leave 27 open")
        require(sample.read_input(mask_of((3, 5, 30)), u)[0]["outcome"] == "unchanged",
                "The mixed old partners should allow both signs of 30")

    t0 = perf_counter()
    repeats = 35
    for _ in range(repeats):
        for u in physical.inputs:
            observed, *_ = physical.read_input(mask_of(J), u)
            require(observed["after_words"] == observed["before_words"], "Archived idempotent control failed")
    elapsed = (perf_counter() - t0) / repeats
    return {
        "source_inputs": len(physical.inputs), "complementary_pairs": len(physical.representatives),
        "inputs_sha256": physical.baseline()["inputs_sha256"], "menu_offers": len(physical.offers()),
        "independent_archived_projection_count": direct, "archived_gate_passes": verified["passes"],
        "setup_seconds": round(setup, 6), "archive_gate_replay_seconds": round(gate_replay, 6),
        "seconds_per_302_input_read_on_archived_law": round(elapsed, 6),
        "synthetic_pairs": "indirect resolution, only 30 fixed, unchanged",
        "new_later_offers_scored": 0,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--calibrate", action="store_true", required=True)
    parser.parse_args()
    print(json.dumps(calibrate(), sort_keys=True))
