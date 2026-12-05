"""Offer enumeration and chronological paid comparisons immediately after birth 24."""

import argparse
from collections import Counter
from fractions import Fraction
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from math import comb
from pathlib import Path
import subprocess
from time import perf_counter


HERE = Path(__file__).resolve().parent
FAMILY = HERE.parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name / "gates"
PAID_ID = "REPAIR-QUARTET-24-20261205-001"
PAID_FAMILY = PAID_ID + "-E001_paired_controls"
PAID_ROOT = ROOT / "artifacts" / PAID_ID / PAID_FAMILY / "funding"
HOLDER = PAID_ROOT / "holder-14.json.gz"
FUNDED_CHECK = PAID_ROOT / "verified_receipts.json"
HOLDER_SHA = "e663abf7825ff10cef4e4f5935ec7fe94992e11944afc3e49e70b0d39c142eec"
FUNDED_SHA = "195fa610bc21b6d31b00c572bacef8921b171ebbdacc70358b4e0279a19093db"
SOURCE_SEAL = "1dbd48d6b7cc10d2f6a22fe0273da441874ef384"
STAGE_SHA = "10e7cb0552b514273e7d202e505dda43c92c80ec104bfd718b23bf53791dc0e6"
OLD_ID = "IMMEDIATE-JOINT-23-20261204-001"
OLD_FAMILY = OLD_ID + "-E001_one_birth"
OLD_SRC = ROOT / "experiments" / OLD_ID / OLD_FAMILY / "offers"
OLD_GATES = ROOT / "artifacts" / OLD_ID / OLD_FAMILY / "offers/evaluated_gates.json.gz"


def load_module(name, path):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


previous = load_module("_reuse_quartet_predecessor_menu", OLD_SRC / "menu.py")
digest, ref, read, store = previous.digest, previous.ref, previous.read, previous.store


@cache
def paid_type():
    return load_module("_reuse_quartet_paid_arms", HERE / "paid.py").PaidControl


def laws(sequence):
    return tuple(map(tuple, sequence))


@cache
def source():
    for path, expected in ((HOLDER, HOLDER_SHA), (FUNDED_CHECK, FUNDED_SHA)):
        frozen = subprocess.check_output(["git", "show", f"{SOURCE_SEAL}:{path.relative_to(ROOT)}"], cwd=ROOT)
        if ref(path)["sha256"] != expected or path.read_bytes() != frozen:
            raise ValueError(f"changed funded source: {path}")
    saved = read(HOLDER)
    layout = saved["layout"]
    assert saved["passes"] and saved["first_failure"] is None and saved["structural"]["passes"]
    assert (layout["holder"], layout["q"], layout["h"], layout["shared"]) == (14, 43, 59, [3, 6, 22])
    base, births = laws(layout["base"]), laws(layout["births"])
    old_base, old_births = previous.source()
    assert base == old_base and births[:-1] == old_births and births[-1] == tuple(layout["winner"]) == (5, 22, 28)
    assert len(base) == 32 and base[13] == (3, 14, 22) and len(births) == 24
    assert digest(base + births) == STAGE_SHA
    copied, paid = laws(layout["copied"]), laws(layout["paid"])
    assert len(copied) == 53 and paid == ((5, 24, 59), (5, 43, 59), (5, 24, 43))
    private = {}
    for context, raw in (("intact", base + births[:-2]), ("cut13", base[:13] + base[14:] + births[:-2])):
        assert raw == laws(layout["raw"][context])
        recorded = saved["contexts"][context]
        for switch, imports in (("off", paid[:2]), ("on", paid)):
            before = raw + copied + imports
            after = before + births[-1:]
            assert digest(before) == recorded["before_24"][switch] and digest(after) == recorded["after_24"][switch]
            assert len(set(after)) == len(after)
            private[context + "_" + switch] = after
    private["intact_on_omit24"] = private["intact_on"][:-1]
    return base, births, private


class OfferMenu(previous.OfferMenu):
    """Syntax is available in advance. The coordinator calls gate in increasing rank."""

    def __init__(self):
        self.base, self.births, private = source()
        self.private_stages = private.copy()
        self.stage = self.base + self.births
        self.names = tuple(sorted(set().union(*self.stage)))
        assert self.names == tuple(range(31))
        self.next_fresh = self.names[-1] + 1
        self._donors = {}
        for index, law in enumerate(self.stage):
            for pair in combinations(law, 2):
                self._donors.setdefault(pair, []).append(index)
        written = set(self.stage)
        self._old = tuple(knot for knot in combinations(self.names, 3)
                          if knot not in written and any(pair in self._donors for pair in combinations(knot, 2)))
        self._rank = {knot: rank for rank, knot in enumerate(self._old, 1)}
        self._reader = self._paid_reader = None
        self._gates, self._controls = {}, {}

    def syntax(self):
        rows, fresh = list(self.old_offers()), list(self.fresh_offers())
        held = len(self._donors)
        counts = Counter(len(row["aliases"]) for row in rows)
        # Conversely enumerate every ordered pair/third outcome directly.
        by_pair = {(tuple(sorted((*pair, third))), pair, third) for pair in self._donors
                   for third in self.names if third not in pair}
        written = set(self.stage)
        by_pair = {offer for offer in by_pair if offer[0] not in written}
        emitted = {(tuple(row["knot"]), tuple(alias["held_pair"]), alias["third"])
                   for row in rows for alias in row["aliases"]}
        assert emitted == by_pair
        raw_old = held * len(self.names)
        written_choices = 3 * len(self.stage)
        assert len(emitted) + 2 * held + written_choices == raw_old
        assert (len(rows), held, counts, len(emitted)) == (2508, 114, {1: 1902, 2: 582, 3: 24}, 3138)
        assert len(fresh) == held and all(len(row["aliases"]) == 1 and row["knot"][-1] == self.next_fresh for row in fresh)
        extension = [[a, b, 1 - a] for a, b in product((0, 1), repeat=2)]
        assert all(len(set(word)) == 2 for word in extension)
        all_old = comb(len(self.names), 3)
        return {
            "source_seal": SOURCE_SEAL, "funded_source": ref(HOLDER), "source_verification": ref(FUNDED_CHECK),
            "stage_sha256": STAGE_SHA, "written_knots": len(self.stage), "old_names": list(self.names),
            "next_fresh": self.next_fresh, "held_pairs": held, "old_distinct_name_triples": all_old,
            "old_unwritten_without_held_pair": all_old - len(self.stage) - len(rows),
            "old_supported_unwritten_triples": len(rows), "old_supported_pair_third_aliases": len(emitted),
            "alias_multiplicities": {str(i): counts[i] for i in sorted(counts)},
            "raw_old_pair_third_choices": raw_old, "old_repeated_member_choices": 2 * held,
            "old_already_written_choices": written_choices, "fresh_supported_triples": len(fresh),
            "old_raw_mass_per_alias": str(Fraction(9, 10 * raw_old)),
            "fresh_raw_mass_per_alias": str(Fraction(1, 10 * held)),
            "rank_order": "Increasing sorted triple, then increasing paying pair. Each triple has one actual gate.",
            "old_offers_sha256": digest(rows), "fresh_offers_sha256": digest(fresh),
            "private_stage_sha256": {key: digest(stage) for key, stage in self.private_stages.items()},
            "fresh_extension": {"pair_inputs_then_fresh": extension,
                "argument": "For each preceding complete real state choose fresh 31 opposite the first member of the paying pair. This keeps all previous values, and projection of any extended state satisfies every preceding law. Hence every old observable has exactly its preceding projection.",
                "scope": "Preservation of the old observables. No experimental eligibility is inferred for triples involving the new name."},
        }

    def gate(self, row):
        rank = row["rank"]
        if rank not in self._gates and rank != len(self._gates) + 1:
            raise ValueError("actual trials must enter once in increasing rank")
        return super().gate(row)

    def _static_payments(self, knot):
        answer = {}
        for name, removed in (("omit_real24", len(self.stage) - 1), ("omit_start13", 13)):
            aliases = []
            for pair in combinations(knot, 2):
                donors = [self._who(i) for i in self._donors.get(pair, ()) if i != removed]
                if donors:
                    aliases.append({"held_pair": list(pair), "third": next(v for v in knot if v not in pair),
                                    "donors": donors})
            retained = self.stage[:removed] + self.stage[removed + 1:]
            answer[name] = {"omitted": self._who(removed), "before_sha256": digest(retained),
                            "aliases": aliases, "funded": bool(aliases)}
        return answer

    def control(self, row):
        knot, rank = tuple(row["knot"]), row["rank"]
        if self._rank.get(knot) != rank or row["aliases"] != self._aliases(knot):
            raise ValueError("control does not match the actual enumeration")
        if rank not in self._gates or not self._gates[rank]["passes"]:
            raise ValueError("a finalist must already have passed its actual whole-stage gate")
        if rank not in self._controls:
            if self._paid_reader is None:
                self._paid_reader = paid_type()(self.private_stages, self.stage)
            paid = self._paid_reader.check(knot, row["aliases"])
            self._controls[rank] = {**paid, "rank": rank, "static_real_payments": self._static_payments(knot)}
        return json.loads(previous.encoded(self._controls[rank]))

    def issue(self):
        syntax = write_syntax(self)
        if list(self._gates) != list(range(1, len(self._gates) + 1)) or list(self._controls) != sorted(self._controls):
            raise ValueError("issues must follow the chronological rank order")
        actual = [{"rank": rank, "knot": list(self._old[rank - 1]), "gate": gate} for rank, gate in self._gates.items()]
        positive = sum(row["gate"]["passes"] for row in actual)
        counts = {"tested": len(actual), "accepted": positive, "rejected": len(actual) - positive,
                  "untested": len(self._old) - len(actual)}
        gates = store(OUT / "evaluated_gates.json.gz", {
            "source": ref(HOLDER), "stage_sha256": STAGE_SHA, "syntax": syntax, "rows": actual, **counts})
        controls = store(OUT / "paid_controls.json.gz", {
            "source": ref(HOLDER), "actual_gates": gates, "rows": list(self._controls.values())})
        return {"syntax": syntax, "gates": gates, "controls": controls,
                "controls_tested": len(self._controls), **counts}


def write_syntax(menu):
    roster = {"stage_sha256": STAGE_SHA, "old_offers": list(menu.old_offers()), "fresh_offers": list(menu.fresh_offers())}
    return store(OUT / "syntax.json", {**menu.syntax(), "candidate_roster": store(OUT / "roster.json.gz", roster)})


def verify_issued():
    menu = OfferMenu()
    syntax = write_syntax(menu)
    gates, controls = OUT / "evaluated_gates.json.gz", OUT / "paid_controls.json.gz"
    issued, paid = read(gates), read(controls)
    assert issued["source"] == paid["source"] == ref(HOLDER) and issued["stage_sha256"] == STAGE_SHA
    assert issued["syntax"] == syntax and paid["actual_gates"] == ref(gates)
    reader = previous.gate_type()(menu.stage)
    paid_reader = paid_type()(menu.private_stages, menu.stage) if paid["rows"] else None
    accepted = set()
    for expected, row in enumerate(issued["rows"], 1):
        knot = tuple(row["knot"])
        assert row["rank"] == expected == menu._rank[knot]
        verdict = reader.verify(knot, row["gate"])["passes"]
        assert verdict == row["gate"]["passes"]
        if verdict:
            accepted.add(expected)
    ranks = [row["rank"] for row in paid["rows"]]
    assert sorted(set(ranks)) == ranks and set(ranks) <= accepted
    for row in paid["rows"]:
        knot = menu._old[row["rank"] - 1]
        core = {key: val for key, val in row.items() if key not in ("rank", "static_real_payments")}
        assert row["static_real_payments"] == menu._static_payments(knot)
        assert paid_reader.verify(knot, menu._aliases(knot), core)["passes"] == row["passes"]
    tested = len(issued["rows"])
    counts = {"tested": tested, "accepted": len(accepted), "rejected": tested - len(accepted),
              "untested": len(menu._old) - tested}
    assert all(issued[k] == v for k, v in counts.items())
    return {"gates": ref(gates), "controls": ref(controls), "controls_tested": len(ranks),
            "controls_passed": sum(row["passes"] for row in paid["rows"]), **counts}


def pilot():
    """Time already published actual gates through 24 and the archived funded source."""
    old = read(OLD_GATES)
    historical = previous.OfferMenu()
    menu = OfferMenu()
    assert historical.stage == menu.stage[:-1]
    trials = old["rows"][:64] + old["rows"][-1:]
    reader = previous.gate_type()(historical.stage)
    t0 = perf_counter()
    accepted = 0
    for row in trials:
        knot = tuple(row["knot"])
        result = reader.check(knot)
        assert historical._rank[knot] == row["rank"] and result["passes"] == row["gate"]["passes"]
        accepted += result["passes"]
    generate_seconds = perf_counter() - t0
    t0 = perf_counter()
    for row in trials:
        assert reader.verify(tuple(row["knot"]), row["gate"])["passes"] == row["gate"]["passes"]
    verify_seconds = perf_counter() - t0
    last = trials[-1]
    assert last["rank"] == 1206 and tuple(last["knot"]) == menu.births[-1] and last["gate"]["passes"]
    t0 = perf_counter()
    reach = load_module("_reuse_quartet_source_funding", ROOT / "experiments" / PAID_ID / PAID_FAMILY / "funding/reach.py")
    previous_paid = reach.replay(read(HOLDER))
    archived_paid_seconds = perf_counter() - t0
    assert previous_paid["passes"] and previous_paid["paid_gate_certificates"] == 10
    summary = {"historical_actual_source": ref(OLD_GATES), "historical_stage_sha256": digest(historical.stage),
               "ranks": [row["rank"] for row in trials], "accepted": accepted, "rejected": len(trials) - accepted,
               "historical_funding_source": ref(HOLDER), "historical_funding_replay": previous_paid}
    timings = {"produce_actual_seconds": round(generate_seconds, 6), "verify_actual_seconds": round(verify_seconds, 6),
               "verify_historical_funding_seconds": round(archived_paid_seconds, 6),
               "linear_full_actual_production_estimate_seconds": round(2508 * generate_seconds / len(trials), 3)}
    path = OUT / "pilot.json"
    if not path.exists():
        store(path, {**summary, **timings})
    assert all(read(path)[key] == value for key, value in summary.items())
    return {"record": ref(path), **timings}


def paid_pilot():
    """Replay the four paid additions of the published birth 24 and a toy with two possible payers."""
    menu = OfferMenu()
    real = previous.OfferMenu()
    old_stages = {key: stage[:-1] for key, stage in menu.private_stages.items() if key != "intact_on_omit24"}
    # There are four historical additions of birth 24. The fifth slot repeats its known intact-on trial.
    old_stages["intact_on_omit24"] = old_stages["intact_on"]
    start = perf_counter()
    paid = paid_type()(old_stages, real.stage)
    knot = menu.births[-1]
    aliases = real._aliases(knot)
    receipt = paid.check(knot, aliases)
    before_verify = perf_counter()
    checked = paid.verify(knot, aliases, receipt)
    finished = perf_counter()
    assert checked["selected_paying_pair"] == [5, 22] and checked["gates_checked"] == 5
    previous_record = read(HOLDER)
    for context in ("intact", "cut13"):
        for switch in ("off", "on"):
            key = context + "_" + switch
            assert receipt["gates"][key]["receipt"]["certificate"]["stage_sha256"] == previous_record["contexts"][context]["after_24"][switch]

    # First pair fails only at the fifth arm. A different pair works everywhere, paid by different prior laws.
    toy_real = ((0, 1, 3), (1, 2, 4))
    toy_stages = {key: ((0, 1, 5), (1, 2, 6)) for key in menu.private_stages}
    toy_stages["intact_on_omit24"] = ((1, 2, 7), (0, 6, 8))
    toy = paid_type()(toy_stages, toy_real)
    toy_offered = (0, 1, 2)
    toy_aliases = ((0, 1), (1, 2))
    toy_result = toy.check(toy_offered, toy_aliases)
    toy_summary = toy.verify(toy_offered, toy_aliases, toy_result)
    first, second = toy_result["nominations"]
    assert first["first_failure"] == {"arm": "intact_on_omit24", "kind": "funding", "reason": "specified_pair_unheld"}
    assert toy_summary["selected_paying_pair"] == [1, 2] and not second["literal_real_donor_knots_in_all"]
    saved = {"historical_funding": ref(HOLDER), "known_birth24": list(knot), "historical_four_and_repeated_intact_on": checked,
             "stage_sha256": receipt["stage_sha256"], "toy_two_nominees": toy_summary,
             "toy_first_failure": first["first_failure"], "toy_shared_donor_laws_at_selected_pair": second["literal_real_donor_knots_in_all"]}
    timings = {"paid_production_seconds": round(before_verify - start, 6), "paid_replay_seconds": round(finished - before_verify, 6)}
    path = OUT / "paid_pilot.json"
    if not path.exists():
        store(path, {**saved, **timings})
    assert all(read(path)[key] == value for key, value in saved.items())
    return {"record": ref(path), **timings}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("syntax", "pilot", "paid-pilot", "verify"))
    mode = parser.parse_args().mode
    if mode == "verify":
        result = verify_issued()
    elif mode == "pilot":
        result = pilot()
    elif mode == "paid-pilot":
        result = paid_pilot()
    else:
        result = write_syntax(OfferMenu())
    print(json.dumps(result), flush=True)
