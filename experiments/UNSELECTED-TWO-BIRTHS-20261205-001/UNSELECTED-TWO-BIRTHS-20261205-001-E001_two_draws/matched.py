"""Chronological paid controls for two drawn, old-name additions."""

from collections.abc import Mapping
from contextlib import ExitStack
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from pathlib import Path


EXPERIMENTS = Path(__file__).resolve().parents[2]
PREDECESSOR = (EXPERIMENTS / "REUSE-QUARTET-25-20261205-001"
               / "REUSE-QUARTET-25-20261205-001-E001_one_birth")
FORMAT = "nae-matched-two-draws-v1"
OMIT = "intact_on_omit24"


def _load(name, path):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_menu = _load("_two_draws_predecessor_material", PREDECESSOR / "gates/menu.py")
_paid = _load("_two_draws_paid_five_arms", PREDECESSOR / "gates/paid.py")
_first_paid = _load("_two_draws_paid_four_arms", PREDECESSOR / "gates/paid.py")
# Configure only this separately loaded module. The five-arm reader stays fixed.
_first_paid.ARM_ORDER = tuple(arm for arm in _paid.ARM_ORDER if arm != OMIT)
_comparison = _load("_two_draws_predecessor_comparison", PREDECESSOR / "paid.py")
old = _comparison.old
REIMPOSE = tuple(tuple(-v for v in old.PRIOR.indicators(old.ORDER, word)) for word in old.MISSING)
FLIP = str.maketrans("01", "10")


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _drawn(row, rasters):
    law = tuple(row["knot"])
    pair, third = tuple(row["held_pair"]), row["third"]
    _require(len(law) == len(set(law)) == 3 and tuple(sorted(law)) == law and law not in rasters,
             "expected a new sorted drawn knot")
    # A fresh third extends each preceding state by taking the opposite value
    # of a paying-pair member. Neither old observable can lose a word that way.
    _require(set(law) <= set(old.REAL), "a strict finalist requires two old-name offers")
    _require(len(pair) == 2 and tuple(sorted((*pair, third))) == law,
             "the drawn pair and third do not form the offered knot")
    aliases = tuple(row["aliases"])
    reported = [tuple(a["held_pair"] if isinstance(a, Mapping) else a) for a in aliases]
    held = {p for knot in rasters for p in combinations(knot, 2)}
    _require(reported == [p for p in combinations(law, 2) if p in held] and pair in reported,
             "the drawn alias does not match the complete ordered real roster")
    return law, aliases, {"held_pair": list(pair), "third": third}


def _payment(reader, law, aliases, actual_drawn):
    receipt = reader.check(law, aliases)
    replay = reader.verify(law, aliases, receipt)
    selected = receipt["selected_paying_pair"]
    actual = actual_drawn["held_pair"]
    return {"status": "passed" if receipt["passes"] else "failed", "passes": receipt["passes"],
            "actual_drawn_payer": actual_drawn, "selected_paying_pair": selected,
            "drawn_matches_first_common": None if selected is None else actual == selected,
            "drawn_has_common_funding": actual in receipt["common_paying_pairs"],
            "receipt": receipt, "replay": replay}


class _Matched:
    def __init__(self):
        base, births, stages = _menu.source()
        self.real = base + births[:-1]
        _require(len(self.real) == 55 and self.real[13] == (3, 14, 22) and old.names(self.real) == set(old.REAL),
                 "incorrect sealed parent through birth 23")
        self.real_lower = self.real[:13] + self.real[14:]
        self.first_private = {arm: stages[arm][:-1] for arm in _first_paid.ARM_ORDER}
        _require(all(stages[arm][-1] == births[-1] for arm in _first_paid.ARM_ORDER)
                 and stages[OMIT] == self.first_private["intact_on"], "different inherited paid chronology")
        self.first_gate = _first_paid.PaidControl(self.first_private, self.real)
        self.compare = _comparison.PaidComparison()
        with ExitStack() as stack:
            reference_only = self.compare.world(stack, ())
            _require(len(old.projected_interface(reference_only, old.SHARED)) == 8,
                     "independent reference constrains its shared interface")

    def stages_after_first(self, first):
        return {**{name: stage + (first,) for name, stage in self.first_private.items()},
                OMIT: self.first_private["intact_on"]}

    def semantic(self, first, second, candidate, private):
        axes = tuple(candidate["axes"])
        slot = candidate["replaced_slot"]
        signs = tuple(candidate["lost_by_bin"])
        retained = axes[:slot] + axes[slot + 1:]
        actual = self.real + (first,)
        raw = {"actual": actual, "lower": self.real_lower + (first,), "omit24": self.real}
        stages = {**raw, "intact_on": private["intact_on"], "lower_on": private["cut13_on"],
                  "intact_off": private["intact_off"], "lower_off": private["cut13_off"],
                  OMIT: private[OMIT]}
        parents = {name: {law for law in stage if set(law) <= set(old.REAL)} for name, stage in stages.items()}
        _require(all(parents[arm] <= parents[matched] for arm, matched in _comparison.MATCH.items())
                 and parents["intact_on"] - parents["omit24"] == {first}
                 and stages["intact_on"] == stages[OMIT] + (first,), "private switch crosses a real intervention")

        tables, differences, intact, restorations = {}, [], [], []
        interface = self.compare.interface
        with ExitStack() as stack:
            for phase, extra in (("before_25", ()), ("after_25", (second,))):
                worlds = {name: self.compare.world(stack, laws + extra) for name, laws in stages.items()}
                tables[phase] = {name: self.compare.table(world, axes) for name, world in worlds.items()}
                for arm, matched in _comparison.MATCH.items():
                    raw_words, private_words = set(tables[phase][matched]), set(tables[phase][arm])
                    if raw_words != private_words:
                        differences.append({"phase": phase, "arm": arm, "matched_raw": matched,
                                            "raw_only": sorted(raw_words - private_words),
                                            "private_only": sorted(private_words - raw_words)})

                for word in signs:
                    retained_word = word[:slot] + word[slot + 1:]
                    pins = old.PRIOR.indicators(retained, retained_word)
                    states = old.projected_interface(worlds["actual"], interface, pins)
                    for arm in ("intact_on", "lower_on"):
                        review = old.evaluate_extension(states, self.compare.source_domains["on"], worlds[arm],
                                                        expect_extension=True)
                        intact.append({"phase": phase, "reading": word, "retained_word": retained_word,
                                       "private_arm": arm, **review, "passes": bool(states) and review["passes"]})
                    if phase == "before_25":
                        continue

                    fixed = old.PRIOR.indicators(axes, word)
                    absent_intact = word not in tables[phase]["actual"]
                    for raw_arm, off, on, source, removed in (
                        ("omit24", OMIT, "intact_on", "on", first),
                        ("lower", "lower_off", "lower_on", "off", self.real[13]),
                    ):
                        released = old.projected_interface(worlds[raw_arm], interface, fixed)
                        if absent_intact:
                            _require(all(old.PRIOR.bits(int(state["actual_state_hex"], 16), removed) in ("000", "111")
                                         for state in released.values()), "restoration does not violate the omitted law")
                        before_switch = old.evaluate_extension(released, self.compare.source_domains[source], worlds[off],
                                                                 expect_extension=True)
                        on_domain = set() if raw_arm == "omit24" and absent_intact else self.compare.source_domains["on"]
                        after_switch = old.evaluate_extension(released, on_domain, worlds[on], expect_extension=False)
                        reimposed = old.World(stack, stages[raw_arm] + extra, self.compare.reference,
                                              self.compare.reference_map, restrictions=REIMPOSE)
                        bypass = reimposed.parts(reimposed.state(fixed))
                        restores_via_old_q = bool(released) and bypass is None
                        restorations.append({"reading": word, "raw_arm": raw_arm, "off_arm": off, "on_arm": on,
                                             "omitted_knot": list(removed), "off": before_switch, "on": after_switch,
                                             "reimposition_reexcludes": restores_via_old_q, "bypass_state": bypass,
                                             "passes": absent_intact and restores_via_old_q
                                             and before_switch["passes"] and after_switch["passes"]})

        before = tables["before_25"]["actual"]
        after = tables["after_25"]["actual"]
        new_knot = set(before) == set(old.WORDS) and 0 < len(after) < len(old.WORDS) and all(
            len({word[:index] + word[index + 1:] for word in after}) == 8 for index in range(4))
        actual_loses = new_knot and all(word in before and word not in after for word in signs)
        tables_match = not differences
        intact_kept = all(row["passes"] for row in intact)
        switches = all(row["passes"] for row in restorations)
        return {"rank": candidate["arm_rank"], "law": list(second), "axes": list(axes), "signs": list(signs),
                "interface": list(interface), "tables": tables, "table_differences": differences,
                "relevant_intact": intact, "restorations": restorations, "tables_match": tables_match,
                "relevant_intact_preserved": intact_kept, "all_restoration_switches": switches,
                "actual_loses_nominated_words": actual_loses, "reimpose_clauses": [list(c) for c in REIMPOSE],
                "passes": actual_loses and tables_match and intact_kept and switches}


@cache
def _matched():
    return _Matched()


def check(first_row, second_row, candidate):
    """Check the paid analogue of a strict raw finalist on the two drawn knots."""
    reader = _matched()
    first, first_aliases, drawn_first = _drawn(first_row, reader.real)
    real_after_first = reader.real + (first,)
    second, second_aliases, drawn_second = _drawn(second_row, real_after_first)
    slot = candidate["replaced_slot"]
    axes = tuple(candidate["axes"])
    signs = tuple(candidate["lost_by_bin"])
    _require(tuple(candidate["knot"]) == second and len(axes) == 4 and type(slot) is int and 0 <= slot < 4
             and axes[slot] in (27, 29, 30) and axes == old.ORDER[:slot] + (axes[slot],) + old.ORDER[slot + 1:]
             and len(signs) == 2 and signs[0] in old.WORDS and signs[0].translate(FLIP) == signs[1],
             "candidate is not a registered complementary loss on the second knot")

    first_result = _payment(reader.first_gate, first, first_aliases, drawn_first)
    result = {"format": FORMAT, "passes": False, "first": first_result, "stop": "first_payment_or_gate",
              "second": {"status": "not_reached", "actual_drawn_payer": drawn_second,
                         "selected_paying_pair": None, "drawn_matches_first_common": None}, "semantic": None}
    if not first_result["passes"]:
        return result

    private = reader.stages_after_first(first)
    paid = _paid.PaidControl(private, real_after_first)
    second_result = _payment(paid, second, second_aliases, drawn_second)
    result.update({"second": second_result, "stop": "second_payment_or_gate"})
    if not second_result["passes"]:
        return result

    semantic = reader.semantic(first, second, candidate, private)
    return {**result, "semantic": semantic, "passes": semantic["passes"],
            "stop": "qualified" if semantic["passes"] else "semantic_comparison"}
