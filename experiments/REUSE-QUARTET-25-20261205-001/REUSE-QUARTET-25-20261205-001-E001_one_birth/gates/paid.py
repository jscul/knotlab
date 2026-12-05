"""Replay a common paying pair and the unpinned gate in each private roster."""

from collections.abc import Mapping
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from pathlib import Path


EXPERIMENTS = Path(__file__).resolve().parents[3]
WORD_GATE = (EXPERIMENTS / "IMMEDIATE-JOINT-23-20261204-001"
             / "IMMEDIATE-JOINT-23-20261204-001-E001_one_birth/offers/word_gate.py")
ARM_ORDER = ("intact_off", "intact_on", "cut13_off", "cut13_on", "intact_on_omit24")
FORMAT = "nae-common-paying-pair-v1"

_spec = spec_from_file_location("_reuse_quartet_word_gate", WORD_GATE)
_word = module_from_spec(_spec)
_spec.loader.exec_module(_word)


class _Stage:
    def __init__(self, stage):
        coverage = _word._coverage()
        self.knots, names, _ = coverage._stage(stage)
        self.names = set(names)
        self.next_fresh = names[-1] + 1
        self.digest = coverage._digest(self.knots)
        self.written = {knot: i for i, knot in enumerate(self.knots)}
        self.donors = {}
        for index, knot in enumerate(self.knots):
            for pair in combinations(knot, 2):
                self.donors.setdefault(pair, []).append((index, knot))

    def disposition(self, knot):
        return {"written_index": self.written.get(knot), "already_written": knot in self.written,
                "introduced": sorted(set(knot) - self.names), "next_fresh": self.next_fresh}

    def payment(self, pair, third, disposition):
        donors = self.donors.get(pair, ())
        new = disposition["introduced"]
        if disposition["already_written"]:
            reason = "identical_knot_already_written"
        elif not donors:
            reason = "specified_pair_unheld"
        elif new and new != [third]:
            reason = "offered_pair_contains_unheld_name"
        elif new and third != self.next_fresh:
            reason = "third_not_next_fresh"
        else:
            reason = None
        return {"funded": reason is None, "reason": reason, "third_kind": "fresh" if new == [third] else "old",
                "donors": [{"stage_index": i, "law": list(law)} for i, law in donors]}


def _verify_alias_roster(aliases, actual):
    if aliases is None:
        return
    reported = list(aliases)
    pairs = [tuple(row["held_pair"] if isinstance(row, Mapping) else row) for row in reported]
    if pairs != [tuple(row["held_pair"]) for row in actual]:
        raise ValueError("the supplied alias roster differs from the ordered real paying pairs")
    for given, expected in zip(reported, actual, strict=True):
        if not isinstance(given, Mapping):
            continue
        if "third" in given and given["third"] != expected["third"]:
            raise ValueError("a supplied third differs from the remaining offered name")
        expected_laws = [row["law"] for row in expected["real_payment"]["donors"]]
        if "donor_knots" in given and list(map(list, given["donor_knots"])) != expected_laws:
            raise ValueError("supplied real donor knots differ from the written roster")
        if "donors" in given:
            donor_laws = [list(row.get("law", row.get("knot"))) if isinstance(row, Mapping) else list(row)
                          for row in given["donors"]]
            if donor_laws != expected_laws:
                raise ValueError("supplied real donor knots differ from the written roster")


class PaidControl:
    """Charge a literal knot to a real pair in all five private contexts."""

    def __init__(self, private_stages, real_stage):
        if set(private_stages) != set(ARM_ORDER):
            raise ValueError("the five fixed private rosters are required")
        self._real = _Stage(real_stage)
        self._private = {arm: _Stage(private_stages[arm]) for arm in ARM_ORDER}
        self._gates = {arm: _word.WordGate(stage.knots) for arm, stage in self._private.items()}

    def _read(self, knot, aliases, gate):
        knot = tuple(sorted(_word._coverage()._knot(knot)))
        real_disposition = self._real.disposition(knot)
        dispositions = {arm: stage.disposition(knot) for arm, stage in self._private.items()}
        verdicts = {arm: {"status": "not_reached", "receipt": None} for arm in ARM_ORDER}
        nominations = []
        for pair in combinations(knot, 2):
            third = next(name for name in knot if name not in pair)
            real = self._real.payment(pair, third, real_disposition)
            if not real["funded"]:
                continue
            arms = {arm: {"status": "not_reached", "payment": stage.payment(pair, third, dispositions[arm])}
                    for arm, stage in self._private.items()}
            same_laws = {tuple(row["law"]) for row in real["donors"]}
            for row in arms.values():
                same_laws.intersection_update(tuple(donor["law"]) for donor in row["payment"]["donors"])
            nominations.append({"held_pair": list(pair), "third": third, "real_payment": real, "stages": arms,
                                "common_funding": all(row["payment"]["funded"] for row in arms.values()),
                                "literal_real_donor_knots_in_all": [row["law"] for row in real["donors"]
                                                                    if tuple(row["law"]) in same_laws],
                                "status": "not_reached", "first_failure": None})
        _verify_alias_roster(aliases, nominations)

        selected = None
        attempted = 0
        for nomination in nominations:
            attempted += 1
            for arm, trial in nomination["stages"].items():
                if not trial["payment"]["funded"]:
                    trial["status"] = "unfunded"
                    nomination["first_failure"] = {"arm": arm, "kind": "funding", "reason": trial["payment"]["reason"]}
                    break
                saved = verdicts[arm]
                if saved["receipt"] is None:
                    receipt = gate(arm, knot)
                    saved.update({"status": "passed" if receipt["passes"] else "failed", "receipt": receipt})
                if saved["status"] == "failed":
                    trial["status"] = "gate_failed"
                    receipt = saved["receipt"]
                    nomination["first_failure"] = {"arm": arm, "kind": "gate", "missing_triple": receipt["missing_triple"],
                                                   "missing_word": receipt["missing_word"]}
                    break
                trial["status"] = "passed"
            if nomination["first_failure"] is None:
                nomination["status"] = "passed"
                selected = nomination["held_pair"]
                break
            nomination["status"] = "failed"

        return {"format": FORMAT, "knot": list(knot), "real_stage_sha256": self._real.digest,
                "stage_sha256": {arm: self._private[arm].digest for arm in ARM_ORDER}, "stage_order": list(ARM_ORDER),
                "passes": selected is not None, "selected_paying_pair": selected,
                "common_paying_pairs": [row["held_pair"] for row in nominations if row["common_funding"]],
                "dispositions": {"real": real_disposition, **dispositions}, "nominations": nominations,
                "nominations_attempted": attempted, "gates": verdicts,
                "gates_checked": sum(row["receipt"] is not None for row in verdicts.values())}

    def check(self, knot, aliases):
        """Test nominations through the first common paying pair that passes."""
        return self._read(knot, aliases, lambda arm, law: self._gates[arm].check(law))

    def verify(self, knot, aliases, receipt):
        """Recompute payments and replay exactly the gate evidence reached in order."""
        def replay(arm, law):
            saved = receipt["gates"][arm]["receipt"]
            if saved is None:
                raise ValueError(f"missing reached gate for {arm}")
            self._gates[arm].verify(law, saved)
            return saved

        reconstructed = self._read(knot, aliases, replay)
        if reconstructed != receipt:
            raise ValueError("payment receipt does not match the fixed rosters and nomination order")
        return {key: reconstructed[key] for key in
                ("passes", "selected_paying_pair", "common_paying_pairs", "nominations_attempted", "gates_checked")}
