"""Prospective introducing-birth comparison with its actually drawn payers."""

from contextlib import ExitStack
from functools import lru_cache
import gzip
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import subprocess
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = "PAID-AND-DEEP-REUSE-20261205-001"
PARENT_FAMILY = f"{PARENT}-E001_two_arms"
PARENT_CODE = ROOT / "experiments" / PARENT / PARENT_FAMILY
ARCHIVED_SOURCE = "3ff6930aca9081dce3c02046c24b0a9a065f8067"
ARCHIVED_UPPER = "c2b08e02c07b3114dd287c3e85d60734d93c67c6"
ARCHIVED_CONTROL = "7a4c11b3f2f80575170b2e7b15aa5f98d50d185e"


def parent_module(name):
    spec = spec_from_file_location(f"_direct_deep_parent_{name}", PARENT_CODE / f"{name}.py")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


deep = parent_module("deep")
read, paid, require = deep.read, deep.paid, deep.require
formation = deep.formation


def mapped(names, g):
    return tuple(name + int(name >= g) for name in names)


def stretched(state, g):
    return (state & ((1 << g) - 1)) | ((state >> g) << (g + 1))


def project(state, g):
    return (state & ((1 << g) - 1)) | ((state >> (g + 1)) << g)


def lift(state, a, g):
    return stretched(state, g) | ((1 - ((state >> a) & 1)) << g)


def layout(a, b, g):
    """The first knot introduces private r at g, and the second introduces real g at g+1."""
    require(a < b < g, "The actual introducing pair precedes the new name")
    return (((a, b, g), (a, b)), ((a, g, g + 1), (a, g)))


def held_pairs(funding):
    return [tuple(alias["held_pair"]) for alias in funding["aliases"]]


def drawn_available(receipt):
    return receipt["intended_payer"] in held_pairs(receipt["funding"])


def retain(gates, physical, comparison, law, drawn, width, g, birth):
    actual = paid.funding(physical, law, width, drawn)
    require(actual["chosen"] == drawn, "An actually drawn payer is absent from its physical chronology")
    checked = deep.paid_step(gates, comparison, mapped(law, g), width + 1, mapped(drawn, g), "retain_real")
    common = [pair for pair in held_pairs(actual) if mapped(pair, g) in held_pairs(checked["funding"])]
    return {**checked, "birth": birth, "real_knot": law, "real_payer": drawn,
            "real_payer_available": drawn_available(checked), "common_public_pairs": common}


@lru_cache(maxsize=24)
def replay_to_source(base, births, pairs, at):
    """A single template, determined by the exact introducing payer and fixed before replay."""
    actual = base + births[:at]
    J, (a, b) = births[at], pairs[at]
    g = max(J)
    require(J == (a, b, g) and g == max(map(max, actual)) + 1, "The nominated J was not a fresh physical birth")
    inserts = layout(a, b, g)
    selection = {"a": a, "b": b, "r": g, "g": g, "mapped_g": g + 1,
                 "template": [law for law, _ in inserts], "payers": [pair for _, pair in inserts]}
    attempt = {"inserted_steps": [], "retained_steps": []}
    evidence = {"selection": selection, "attempts": [attempt]}
    gates = paid.GateBook()
    comparison = actual
    for i, (law, payer) in enumerate(inserts):
        checked = deep.paid_step(gates, comparison, law, g + i, payer, "introduce_r" if i == 0 else "introduce_g")
        checked.update(birth=at + 1, insert=i + 1, physical_drawn_payer=(a, b),
                       prescribed_pair_available=drawn_available(checked))
        attempt["inserted_steps"].append(checked)
        if not checked["passes"]:
            attempt["status"] = "inserted_step_failed"
            return {**evidence, "passes": False, "status": attempt["status"], "first_failure": checked}, None, gates
        comparison += (law,)
    actual += (J,)
    width = g + 1
    for i in range(at + 1, len(births)):
        law = births[i]
        checked = retain(gates, actual, comparison, law, pairs[i], width, g, i + 1)
        attempt["retained_steps"].append(checked)
        if not checked["passes"]:
            attempt["status"] = "retained_real_step_failed"
            return {**evidence, "passes": False, "status": attempt["status"], "first_failure": checked}, None, gates
        comparison += (mapped(law, g),)
        actual += (law,)
        width += int(max(law) == width)
    attempt["status"] = "funded_through_M"
    return {**evidence, "passes": True, "status": attempt["status"], "first_failure": None}, comparison, gates


class Actual(deep.Deep):
    """Reuse the exact B372 raw predicate with the one-helper actual-payer comparison."""

    def lock(self):
        if self.summary is not None:
            return self.summary
        self.summary = {"founder": self.founder, "raw_chronology": self._raw_funding(),
                        "passes": False, "status": "no_raw_source_restoration", "selection": None}
        if not self.founder["raw_passes"]:
            return self.summary
        result, self.paid_stage, self.gates = replay_to_source(self.base, self.births, self.pairs, self.index)
        self.summary.update(result)
        self.first_paid_failure = result["first_failure"]
        if result["passes"]:
            cut = deep.roster(self.stage, self.erase)
            self.summary["source_paid_equivalence"] = self._compare(cut, self.paid_stage, self.Q,
                                                                      sign_words=self.forbidden)
            self.summary["signed_source_J_switches"] = {
                row["word"]: self._fixed_switch(row["witness"]["actual_state_hex"])
                for row in self.founder["raw_source_signs"]
            }
        return self.summary

    def advance(self, knot, offer):
        self.lock()
        law = paid.knot(knot)
        birth = len(self.births) + len(self.steps) + 1
        if isinstance(offer, dict):
            require(offer.get("birth", birth) == birth, "A later physical offer arrived out of sequence")
            require(offer.get("stage_sha256", read.stamp(self.stage + (law,))) == read.stamp(self.stage + (law,)),
                    "The issued physical prefix differs from the comparison")
        drawn, = paid.offer_pairs((law,), (offer,))
        actual = paid.funding(self.stage, law, self.width, drawn)
        require(actual["chosen"] == drawn, "The physical draw does not have its actual payer")
        bare = paid.funding(deep.roster(self.stage, self.erase), law, self.width, drawn)
        row = {"birth": birth, "knot": law, "physical_drawn_payer": drawn, "mapped_drawn_payer": mapped(drawn, self.g),
               "actual_funding": actual, "bare_J_omission_funding": bare, "paid": None,
               "drawn_pair_held_in_J": None, "common_public_pairs": []}
        if self.paid_stage is not None and self.first_paid_failure is None:
            comparison = retain(self.gates, self.stage, self.paid_stage, law, drawn, self.width, self.g, birth)
            row.update(paid=comparison, drawn_pair_held_in_J=comparison["real_payer_available"],
                       common_public_pairs=comparison["common_public_pairs"])
            if comparison["passes"]:
                self.paid_stage += (comparison["knot"],)
            else:
                self.first_paid_failure = row
        self.stage += (law,)
        self.width += int(max(law) == self.width)
        self.steps.append(row)
        return row

    def _compare(self, raw_stage, private_stage, axes, *, sign_words=()):
        """Check both readings as complete sixteen-word tables in all matched states."""
        J = tuple(self.founder["founder_knot"])
        a = self.founder["founder_payer"][0]
        clauses = [[-lit for lit in read.literals(mapped(self.Q, self.g), word)] for word in self.forbidden]
        inserts = tuple(law for law, _ in layout(*J))
        require(tuple(law for law in private_stage if self.g in law) == inserts
                and tuple(law for law in private_stage if self.g not in law)
                == tuple(mapped(law, self.g) for law in raw_stage), "The paid expansion alters a retained real law")
        variants = (
            ("J_omitted", raw_stage, private_stage, (), ()),
            ("J_restored", raw_stage + (J,), private_stage + (mapped(J, self.g),), (), ()),
            ("Q_reimposed", raw_stage, private_stage, self.reimpose, clauses),
        )
        output = {}
        for label, names in (("source", self.Q), ("target", axes)):
            if label == "target" and names == self.Q:
                output["target"] = output["source"]
                continue
            target = mapped(names, self.g)
            panels = {}
            with ExitStack() as stack:
                for name, actual_laws, paid_laws, original_filter, paid_filter in variants:
                    original = read.Projection(stack, actual_laws, deep.names_mask(actual_laws), original_filter)
                    private = read.Projection(stack, paid_laws, deep.names_mask(paid_laws), paid_filter)
                    raw_table, paid_table = original.table(names), private.table(target)
                    raw_mask, paid_mask = read.table_mask(raw_table), read.table_mask(paid_table)
                    require(raw_mask == paid_mask, "The paid J comparison changes an exact reading")
                    witnesses = {}
                    for word, state, paid_state in zip(read.WORDS, raw_table, paid_table, strict=True):
                        if state is None:
                            continue
                        lifted = lift(state, a, self.g)
                        require(read.bits(lifted, target) == word and deep.law_holds(lifted, paid_laws)
                                and deep.law_holds(project(paid_state, self.g), actual_laws),
                                "A complete state fails the paid lift or the real projection")
                        if name == "Q_reimposed":
                            require(read.bits(lifted, mapped(self.Q, self.g)) not in self.forbidden,
                                    "The allowed complete state violates Q reimposition")
                        witnesses[word] = {"raw": hex(state), "paid": hex(paid_state), "lifted": hex(lifted)}
                    panels[name] = {"raw_mask": raw_mask, "paid_mask": paid_mask, "words": read.listed(raw_mask),
                                    "witnesses": witnesses}
            output[label] = {"axes": names, "paid_axes": target, **panels}
        for word in sign_words:
            table = output["target"]
            require(word in table["J_omitted"]["words"] and word not in table["J_restored"]["words"]
                    and word not in table["Q_reimposed"]["words"], "The signed J switch or source mediation fails")
        return output

    def _fixed_switch(self, raw_hex):
        real = int(raw_hex, 16)
        J = self.stage[self.erase]
        mapped_J = mapped(J, self.g)
        canonical = lift(real, J[0], self.g)
        extensions = [stretched(real, self.g) | (r << self.g) for r in (0, 1)]
        off = [state for state in extensions if deep.law_holds(state, self.paid_stage)]
        on = [state for state in off if deep.law_holds(state, (mapped_J,))]
        allowed_Q = [state for state in off if read.bits(state, mapped(self.Q, self.g)) not in self.forbidden]
        require(canonical in off and not on and not allowed_Q
                and deep.law_holds(real, deep.roster(self.stage, self.erase)),
                "A sealed complete physical state did not switch as nominated")
        return {"real": raw_hex, "all_private_assignments": list(map(hex, extensions)),
                "paid_restorations": list(map(hex, off)), "with_J": [], "with_Q_reimposed": [],
                "old_quartet_word": read.bits(real, self.Q)}

    def test(self, loss, baseline_paid=None):
        """Use the existing raw predicate, then require the same actually drawn payer in every arm."""
        result = super().test(loss)
        step = self.steps[-1]
        drawn = step["physical_drawn_payer"]
        direct = result["holder"] in step["knot"]
        require(direct == result["offer_contains_holder"], "Holder incidence differs from the actual receiving knot")
        result.setdefault("direct_passes", False)
        result.setdefault("full_passes", False)
        result.update(physical_drawn_payer=drawn,
                      mapped_drawn_payer=step["mapped_drawn_payer"], drawn_pair_held_in_J=step["drawn_pair_held_in_J"])
        if not result["raw_passes"]:
            return result
        if result["J_paid_matched"] and "intact_paid_original_supports" not in result:
            J, axes = mapped(self.stage[self.erase], self.g), mapped(result["axes"], self.g)
            before, after = self.paid_stage[:-1] + (J,), self.paid_stage + (J,)
            signed = (result["word"], result["complement"])
            supports = [read.support_counts(before, after, deep.names_mask(after), axes, word, loss["replaced_slot"])
                        for word in signed]
            keys = ("word", "sibling_word", "before_lost", "after_sibling_on_same_original", "removed_originals")
            require(all(all(old[k] == new[k] for k in keys)
                        for old, new in zip(result["original_supports"], supports, strict=True)),
                    "Reinstating J in the paid comparison changes the intact original census")
            result["intact_paid_original_supports"] = supports
        if baseline_paid is None:
            return result
        require(baseline_paid["birth"] == step["birth"] and tuple(baseline_paid["axes"]) == result["axes"]
                and tuple(baseline_paid["signs"]) == (result["word"], result["complement"]),
                "The supplied M/D receipt is from another signed use")
        baseline = baseline_paid.get("baseline") or baseline_paid
        shared = baseline.get("common_public_pairs", ())
        result["drawn_pair_held_in_M_D"] = drawn in tuple(map(tuple, shared))
        if not result["J_paid_matched"]:
            result["status"] = "paid_J_chronology_failed"
        elif not baseline["passes"]:
            result["status"] = "earlier_paid_arms_failed"
        elif not result["drawn_pair_held_in_M_D"] or tuple(baseline.get("common_payer") or ()) != drawn:
            result["status"] = "actual_drawn_pair_not_shared"
        else:
            require(step["drawn_pair_held_in_J"], "A lawful paid J endpoint lacks the actually drawn payer")
            result.update(passes=True, status="paid_three_cut_reuse", common_payer=drawn,
                          mapped_common_payer=mapped(drawn, self.g), direct_passes=direct,
                          full_passes=direct and result["exact_16_to_14"]
                          and result["every_supporting_original_survives"])
        return result


def sealed(seal, path):
    raw = subprocess.check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)
    return json.loads(gzip.decompress(raw) if path.endswith(".gz") else raw)


def original_supports(stage, axes, word):
    """Literal original cohort, used to match identities in the archived calibration."""
    originals = set()
    with ExitStack() as stack:
        raw = read.Projection(stack, stage, deep.names_mask(stage))
        while (state := raw.read(axes, word)) is not None:
            original = state & read.ORIGINAL_MASK
            require(original not in originals, "The archived cohort repeated an original input")
            originals.add(original)
            raw.sat.add_clause([-lit for lit in read.literals(read.ORIGINALS, read.bits(original, read.ORIGINALS))])
    return {hex(original) for original in originals}


def calibrate():
    """Exercise one archived indirect match, its direct bypass, and two local failures."""
    start = perf_counter()
    archive = f"artifacts/{PARENT}/{PARENT_FAMILY}"
    reference = f"research/{PARENT}/actual_payment"
    source_control = sealed(ARCHIVED_SOURCE, f"{archive}/source-control/deep-7.json.gz")
    physical = sealed(ARCHIVED_UPPER, f"{archive}/later/deep-7.json")
    panels = sealed(ARCHIVED_UPPER, f"{archive}/later-readings/deep-7.json.gz")
    primary = sealed(ARCHIVED_CONTROL, f"{reference}/receipt.json.gz")
    independent = sealed(ARCHIVED_CONTROL, f"{reference}/independent.json")
    source = source_control["source"]
    base, births, offers = source["base"], physical["births"], physical["accepted_events"]
    age = source["source_birth"]
    founder, = formation(base, births[:age], source, offers[:age])
    require(age == 26 and founder["founder_birth"] == 12 and founder["founder_knot"] == [10, 20, 28]
            and primary["passes"] and independent["passes"], "The known archived comparison has changed")
    actual = Actual(base, births[:age], source, offers[:age], founder)
    old = parent_module("paid").Paid(base, births[:age], source, offers[:age])
    require(actual.lock()["passes"] and old.prepare(revised_required=False)["passes"], "Archived source failed")
    measured = {}
    for birth in range(age + 1, 102):
        knot, offer = births[birth - 1], offers[birth - 1]
        step = actual.advance(knot, offer)
        require(step["paid"]["passes"] and step["drawn_pair_held_in_J"], "An archived written step failed")
        old.advance(knot, offer)
        if birth not in (29, 101):
            continue
        axes = [1, 30, 9, 22] if birth == 29 else [1, 8, 9, 35]
        loss_word = "0100" if birth == 29 else "0101"
        batch = next(batch for batch in panels["readings"] if batch["birth"] == birth)
        loss, = [row for row in batch["losses"] if row["axes"] == axes and row["word"] == loss_word]
        measured[birth] = actual.test(loss)
        if birth == 101:
            drawn = tuple(offer["held_pair"])
            require(drawn in old.common_pairs("baseline"), "The archived actually drawn payer differs")
            measured[birth] = actual.test(loss, old.test(loss, common_payer=drawn))
    bypass, endpoint = measured[29], measured[101]
    require(bypass["offer_contains_holder"] and bypass["J_Q_bypass"] and not bypass["raw_passes"]
            and endpoint["passes"] and not endpoint["offer_contains_holder"] and not endpoint["direct_passes"]
            and endpoint["exact_16_to_14"] and endpoint["every_supporting_original_survives"]
            and endpoint["common_payer"] == (4, 33) and endpoint["mapped_common_payer"] == (4, 34),
            "Archived signed bypass or indirect calibration differs")

    for birth, compared in ((26, actual.summary["source_paid_equivalence"]), (100, endpoint["private_before"]),
                            (101, endpoint["private_after"])):
        saved_panels = primary["snapshots"][str(birth)]
        for panel in ("source", "target"):
            for mode, old_name in (("J_omitted", "J_omitted"), ("J_restored", "J_reinstated"),
                                   ("Q_reimposed", "Q_exclusions_reinstated")):
                require(compared[panel][mode]["words"] == saved_panels[panel][old_name],
                        "A complete archived source or target table differs")
    got = endpoint["signed_complete_states"]
    for sign, saved in independent["later_signed_states"].items():
        require(got[sign]["real"] == saved["literal"] and got[sign]["paid_restorations"] == saved["paid_extensions"],
                "The archived paid comparison changes a complete signed state")
        exact_cohort = independent["exact_original_cohorts"][sign]["physical"]
        intact_before = actual.stage[:-1]
        private_before = actual.paid_stage[:-1] + (mapped(actual.stage[actual.erase], actual.g),)
        expected = set(exact_cohort["before"])
        require(len(expected) == 5
                and original_supports(intact_before, endpoint["axes"], sign) == expected
                and original_supports(private_before, mapped(endpoint["axes"], actual.g), sign) == expected,
                "The exact five original inputs differ from the independently archived cohort")
    require(all(s["before_lost"] == s["after_sibling_on_same_original"] == 5
                for s in endpoint["intact_paid_original_supports"]), "The archived complete inputs changed")

    toy_base, toy_births = ((0, 1, 2),), ((0, 1, 3), (1, 2, 3))
    require(paid.GateBook().check(toy_base + toy_births)["passes"], "The planted physical prefix is unlawful")
    gate_failure, _, _ = replay_to_source(toy_base, toy_births, ((0, 1), (1, 2)), 0)
    payer_failure, _, _ = replay_to_source(toy_base, toy_births, ((0, 1), (1, 3)), 0)
    failed_gate, failed_pair = gate_failure["first_failure"], payer_failure["first_failure"]
    require(failed_gate["birth"] == failed_pair["birth"] == 2 and failed_gate["real_payer_available"]
            and failed_gate["gate"]["missing_triple"] == [0, 2, 3] and failed_gate["gate"]["missing_word"] == "010"
            and not failed_pair["real_payer_available"] and "gate" not in failed_pair,
            "The toy failed to separate missing actual funding from a held-pair gate refusal")
    return {
        "archive_source_birth": age, "archive_birth": endpoint["birth"], "archive_axes": endpoint["axes"],
        "archive_signs": (endpoint["word"], endpoint["complement"]), "archive_passes": endpoint["passes"],
        "archive_direct_passes": endpoint["direct_passes"], "archive_common_actual_payer": endpoint["common_payer"],
        "archive_mapped_actual_payer": endpoint["mapped_common_payer"], "signed_original_counts": [5, 5],
        "archive_checked_comparison_writes": sum(len(a["inserted_steps"]) + len(a["retained_steps"])
                                                  for a in actual.summary["attempts"]) + len(actual.steps),
        "direct_bypass_birth": bypass["birth"], "direct_bypass": bypass["J_Q_bypass"],
        "toy_required_gate_word": failed_gate["gate"]["missing_word"],
        "toy_missing_actual_payer": failed_pair["intended_payer"], "seconds": perf_counter() - start,
    }


if __name__ == "__main__":
    print(json.dumps(calibrate(), indent=2))
