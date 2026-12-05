"""Ordered one-offer menu and independent whole-stage gates at sealed birth 23."""

import argparse
from collections import Counter
from fractions import Fraction
from functools import cache
import gzip
from hashlib import sha256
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
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name / "offers"
PARENT_ID = "REPEAT-FREE-USE-20261204-001"
PARENT = ROOT / "artifacts" / PARENT_ID / (PARENT_ID + "-E001_independent_history") / "growth"
HISTORY = PARENT / "history.json"
RAW = PARENT / "history_offers.json.gz"
SEAL = "8e7b0dc56a014e5ccb82543681983cabec91cb13"
HISTORY_SHA = "d31d7caa8bd595c99853b52a4e17e0719c725b74fc3dc6ad301e94206d45451c"
STAGE_SHA = "e17b4261618c0bf430769f9fb113d5ab60c84cbd3e6097baf9284e92d08f3b21"


def encoded(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def digest(value):
    return sha256(encoded(value)).hexdigest()


def ref(path):
    return {"file": str(path.relative_to(ROOT)), "sha256": sha256(path.read_bytes()).hexdigest()}


def read(path):
    data = path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix == ".gz" else data)


def store(path, value):
    raw = encoded(value) + b"\n"
    if path.suffix == ".gz":
        raw = gzip.compress(raw, compresslevel=6, mtime=0)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_bytes() != raw:
            raise ValueError(f"different earlier record at {path}")
    else:
        with path.open("xb") as handle:
            handle.write(raw)
    return ref(path)


@cache
def source():
    if ref(HISTORY)["sha256"] != HISTORY_SHA:
        raise ValueError("expected the published independent history through birth 23")
    for path in (HISTORY, RAW):
        frozen = subprocess.check_output(["git", "show", f"{SEAL}:{path.relative_to(ROOT)}"], cwd=ROOT)
        if frozen != path.read_bytes():
            raise ValueError(f"source differs from its Git seal: {path}")
    report = read(HISTORY)
    base, births = (tuple(map(tuple, report[key])) for key in ("base", "births"))
    stage = base + births
    assert digest(stage) == STAGE_SHA == report["stage_sha256"] and len(base) == 32
    assert len(births) == 23 and births[-1] == (5, 24, 30) and set().union(*stage) == set(range(31))
    assert ref(RAW) == report["raw_trace"] and report["all_prefix_gate_and_sponsor_checks"]["endpoint"]["passes"]
    return base, births


@cache
def gate_type():
    spec = spec_from_file_location("_immediate_joint_23_word_gate", HERE / "word_gate.py")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.WordGate


class OfferMenu:
    """The complete syntax is public. Only gate(row) evaluates a counterfactual."""

    def __init__(self):
        self.base, self.births = source()
        self.stage = self.base + self.births
        self.names = tuple(sorted(set().union(*self.stage)))
        self.next_fresh = self.names[-1] + 1
        self._donors = {}
        for i, knot in enumerate(self.stage):
            for pair in combinations(knot, 2):
                self._donors.setdefault(pair, []).append(i)
        written = set(self.stage)
        self._old = tuple(k for k in combinations(self.names, 3)
                          if k not in written and any(p in self._donors for p in combinations(k, 2)))
        self._rank = {k: i for i, k in enumerate(self._old, 1)}
        self._reader = None
        self._gates = {}

    def _who(self, index):
        is_start = index < len(self.base)
        return {"origin": "start" if is_start else "birth", "index": index if is_start else index - len(self.base) + 1,
                "knot": list(self.stage[index])}

    def _aliases(self, knot):
        return [{"held_pair": list(pair), "third": next(v for v in knot if v not in pair),
                 "donors": [self._who(i) for i in self._donors[pair]]}
                for pair in combinations(knot, 2) if pair in self._donors]

    def old_offers(self):
        for rank, knot in enumerate(self._old, 1):
            yield {"rank": rank, "knot": list(knot), "aliases": self._aliases(knot)}

    def fresh_offers(self):
        for pair in sorted(self._donors):
            knot = (*pair, self.next_fresh)
            yield {"knot": list(knot), "aliases": self._aliases(knot)}

    def syntax(self):
        rows = list(self.old_offers())
        fresh = list(self.fresh_offers())
        pair_count = len(self._donors)
        raw_old = len(self.names) * pair_count
        histogram = Counter(len(row["aliases"]) for row in rows)
        aliases = sum(n * count for n, count in histogram.items())
        same_member = 2 * pair_count
        written = 3 * len(self.stage)
        assert aliases + same_member + written == raw_old
        assert (len(rows), pair_count, dict(histogram), aliases) == (2472, 112, {1: 1884, 2: 565, 3: 23}, 3083)
        assert all(len(row["aliases"]) == 1 and row["aliases"][0]["third"] == self.next_fresh for row in fresh)
        # The choice below works for every old state on every selected pair.
        extension = [[x, y, 1 - x] for x, y in product((0, 1), repeat=2)]
        assert all(len(set(row)) == 2 for row in extension)
        return {"source_seal": SEAL, "source": ref(HISTORY), "stage_sha256": digest(self.stage),
                "old_names": list(self.names), "next_fresh": self.next_fresh, "written_knots": len(self.stage),
                "held_pairs": pair_count, "old_distinct_name_triples": comb(len(self.names), 3),
                "old_unwritten_without_held_pair": comb(len(self.names), 3) - len(self.stage) - len(rows),
                "old_supported_unwritten_triples": len(rows), "old_supported_pair_third_aliases": aliases,
                "alias_multiplicities": {str(i): histogram[i] for i in sorted(histogram)},
                "raw_old_pair_third_choices": raw_old, "old_repeated_member_choices": same_member,
                "old_already_written_choices": written, "fresh_supported_triples": len(fresh),
                "old_raw_mass_per_alias": str(Fraction(9, 10 * raw_old)),
                "fresh_raw_mass_per_alias": str(Fraction(1, 10 * pair_count)),
                "fresh_extension": {"pair_inputs_then_fresh": extension,
                    "argument": "For any old complete assignment and any paying pair (a,b), set fresh 31 to 1 minus a. The new triple is mixed, and every old value is unchanged. Deleting the fresh coordinate from any new state gives an old state. Therefore every such trial keeps exactly the old projections, including every measured old tuple.",
                    "whole_gate_status": "The extension establishes projection preservation for the scientific target; it does not assert whole-stage eligibility on triples involving the fresh name."},
                "rank_order": "One-based numerical lexicographic order of sorted unwritten all-old triples having a held pair.",
                "old_offers_sha256": digest(rows), "fresh_offers_sha256": digest(fresh)}

    def gate(self, row):
        knot = tuple(row["knot"])
        rank = self._rank.get(knot)
        if rank is None or rank != row["rank"] or self._aliases(knot) != row["aliases"]:
            raise ValueError("offer differs from the sealed supported menu")
        if rank not in self._gates:
            if self._reader is None:
                self._reader = gate_type()(self.stage)
            self._gates[rank] = self._reader.check(knot)
        return json.loads(encoded(self._gates[rank]))

    def issue(self):
        """Write receipts only for rows actually passed to gate(), in their evaluation order."""
        if list(self._gates) != list(range(1, len(self._gates) + 1)):
            raise ValueError("the issued gates must form an initial segment of the frozen numeric order")
        syntax = write_syntax(self)
        attempted = [{"rank": r, "knot": list(self._old[r - 1]), "gate": proof} for r, proof in self._gates.items()]
        positives = sum(int(row["gate"]["passes"]) for row in attempted)
        counts = {"tested": len(attempted), "accepted": positives, "rejected": len(attempted) - positives,
                  "untested": len(self._old) - len(attempted)}
        receipt = {"source": ref(HISTORY), "stage_sha256": STAGE_SHA, "syntax": syntax, "rows": attempted,
                   **counts}
        bundle = store(OUT / "evaluated_gates.json.gz", receipt)
        return {"syntax": syntax, "gates": bundle, **counts}


def write_syntax(menu):
    summary = menu.syntax()
    offers = {"stage_sha256": STAGE_SHA, "old_offers": list(menu.old_offers()), "fresh_offers": list(menu.fresh_offers())}
    summary["candidate_roster"] = store(OUT / "roster.json.gz", offers)
    return store(OUT / "syntax.json", summary)


def verify_issued():
    menu = OfferMenu()
    meta = read(OUT / "syntax.json")
    roster = read(OUT / "roster.json.gz")
    assert meta == {**menu.syntax(), "candidate_roster": ref(OUT / "roster.json.gz")}
    assert roster == {"stage_sha256": STAGE_SHA, "old_offers": list(menu.old_offers()), "fresh_offers": list(menu.fresh_offers())}
    path = OUT / "evaluated_gates.json.gz"
    issued = read(path)
    assert issued["source"] == ref(HISTORY) and issued["stage_sha256"] == STAGE_SHA and issued["syntax"] == ref(OUT / "syntax.json")
    reader = gate_type()(menu.stage)
    for expected, row in enumerate(issued["rows"], 1):
        rank, knot = row["rank"], tuple(row["knot"])
        assert expected == rank == menu._rank.get(knot)
        assert reader.verify(knot, row["gate"])["passes"] == row["gate"]["passes"]
    tested = len(issued["rows"])
    positive = sum(int(row["gate"]["passes"]) for row in issued["rows"])
    counts = {"tested": tested, "accepted": positive, "rejected": tested - positive, "untested": len(menu._old) - tested}
    assert all(issued[key] == value for key, value in counts.items())
    return {"record": ref(path), **counts}


def pilot():
    """Replay only the 47 nonrepeat historical proposals submitted at births 1 through 23."""
    base, births = source()
    old = read(RAW)["rows"]
    start = perf_counter()
    stage = base
    gate = gate_type()(stage)
    numbers = Counter()
    for raw, birth, _, _, proposed, verdict, _ in old:
        if verdict == "repeat":
            numbers["repeat"] += 1
            continue
        knot = tuple(proposed)
        result = gate.check(knot)
        assert result["passes"] == (verdict == "accepted"), (raw, birth, knot)
        gate.verify(knot, result)
        numbers[verdict] += 1
        if verdict == "accepted":
            assert knot == births[birth - 1]
            stage += (knot,)
            if birth < len(births):
                gate = gate_type()(stage)
    assert stage == base + births and numbers == {"repeat": 5, "accepted": 23, "rejected": 24}
    elapsed = round(perf_counter() - start, 6)
    counts = {k: numbers[k] for k in ("accepted", "rejected", "repeat")}
    path = OUT / "pilot.json"
    saved = {"source": ref(RAW), "known_offers": counts, "last_old_raw_draw": 52, "last_old_birth": 23}
    if not path.exists():
        store(path, {**saved, "seconds": elapsed})
    assert all(read(path)[k] == v for k, v in saved.items())
    return {"record": ref(path), "counts": counts, "seconds": elapsed}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("syntax", "pilot", "verify"))
    mode = parser.parse_args().mode
    result = write_syntax(OfferMenu()) if mode == "syntax" else pilot() if mode == "pilot" else verify_issued()
    print(json.dumps(result), flush=True)
