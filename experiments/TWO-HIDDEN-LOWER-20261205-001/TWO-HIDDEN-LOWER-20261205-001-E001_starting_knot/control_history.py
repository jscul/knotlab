"""Diagnose literal historical erasures without repairing their chronology."""

from collections.abc import Mapping
from functools import cache
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
FREE = ("artifacts/REPEAT-FREE-USE-20261204-001/"
        "REPEAT-FREE-USE-20261204-001-E001_independent_history/growth/history.json")
CHECKED = "research/INDIRECT-27-20261205-001/independent/sealed_reconciliation.json"
COVER = (ROOT / "experiments/FRESH-SPONSOR-446-20261204-001"
         / "FRESH-SPONSOR-446-20261204-001-E001_fresh_sponsor/gate/coverage.py")
FREE_SHA = "d31d7caa8bd595c99853b52a4e17e0719c725b74fc3dc6ad301e94206d45451c"
CHECKED_SHA = "93dacfd12b081eb11afe7c39fd2d207d0fa0105e3963a3055c27521d451e1780"
RAW_SHA = "1b8689195e0f15e4bf44747579eea0f9d91fe1e159257d9f15e35307f4efabcd"
FORMAT = "nae-literal-erasure-chronology-v1"
ORIGINALS = tuple(range(27))

_spec = spec_from_file_location("_hidden_lower_history_word_cover", COVER)
_cover = module_from_spec(_spec)
_spec.loader.exec_module(_cover)


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _read(path, expected):
    data = (ROOT / path).read_bytes()
    _require(sha256(data).hexdigest() == expected, f"archived chronology differs at {path}")
    return json.loads(gzip.decompress(data) if path.endswith(".gz") else data)


@cache
def _provenance():
    saved = _read(FREE, FREE_SHA)
    raw_path = saved["raw_trace"]["file"]
    _require(saved["raw_trace"]["sha256"] == RAW_SHA, "wrong sealed random-proposal trace")
    raw = _read(raw_path, RAW_SHA)
    checked = _read(CHECKED, CHECKED_SHA)["exact_chronology"]
    first = [row for row in raw["rows"] if row[5] == "accepted"]
    rows = checked["actual_births"]
    _require(len(first) == len(saved["births"]) == 23 and len(rows) == 26
             and checked["checked_initial_gate"]["passes"], "incomplete sealed chronology")
    base = tuple(map(tuple, saved["base"]))
    births = tuple(tuple(row["law"]) for row in rows)
    _require(len(base) == 32 and births[:23] == tuple(map(tuple, saved["births"]))
             and births[23:] == ((5, 22, 28), (5, 27, 30), (0, 10, 30)), "different sealed birth roster")
    result = []
    for birth, (law, row) in enumerate(zip(births, rows, strict=True), 1):
        paid = row["funding"]
        pair = tuple(paid["paid_pair"])
        third, = set(law) - set(pair)
        random = birth <= 23
        _require(row["birth"] == birth and row["passes"] and row["exact_gate"]["passes"] and paid["passes"]
                 and paid["offer"] == list(law) and row["step"] == ("free_draw" if random else "selected_old_name_offer"),
                 "independent historical proof does not certify the named append")
        if random:
            _require(first[birth - 1][:5] == [row["raw_draw"], birth, list(pair), third, list(law)],
                     "historical random paying alias differs from its raw draw")
        else:
            _require(not paid["introduced"] and pair == ((5, 22), (5, 30), (0, 10))[birth - 24],
                     "historical enumerated payer differs from the verified selection")
        result.append({"payer": list(pair), "third": third, "kind": "random_draw" if random else "enumerated",
                       "old_or_fresh": "fresh" if paid["introduced"] else "old", "raw_draw": row.get("raw_draw")})
    return base, births, tuple(result), {FREE: FREE_SHA, raw_path: RAW_SHA, CHECKED: CHECKED_SHA}


def _mask(law):
    return sum(1 << name for name in law)


def _obeys(state, laws):
    return all((state & mask) not in (0, mask) for mask in map(_mask, laws))


def _payment(indexed, law, provenance):
    written_names = {name for _, knot in indexed for name in knot}
    known = written_names | set(ORIGINALS)
    added_names = sorted(set(law) - known)
    duplicate = any(knot == law for _, knot in indexed)
    next_fresh = max(known) + 1
    nominated = tuple(provenance["payer"])
    aliases = []
    for pair in combinations(law, 2):
        third, = set(law) - set(pair)
        fresh = provenance["old_or_fresh"] == "fresh"
        donors = [{"origin": "start" if i < 32 else "birth", "index": i if i < 32 else i - 31,
                   "knot": list(knot)} for i, knot in indexed if set(pair) <= set(knot)]
        name_legal = added_names == ([next_fresh] if fresh else []) and (not fresh or third == next_fresh)
        reason = ("already_written" if duplicate else "pair_unheld" if not donors else
                  "original_name_disposition_changed" if not name_legal else None)
        aliases.append({"held_pair": list(pair), "third": third, "held": bool(donors), "donors": donors,
                        "payable": reason is None, "reason": reason, "third_is_free_original": third in known - written_names})
    carried = next(row for row in aliases if row["held_pair"] == list(nominated))
    alternatives = [row["held_pair"] for row in aliases if row is not carried and row["payable"]]
    return {"recorded": provenance, "original_pair_present": carried["held"],
            "original_payer_legal": carried["payable"], "original_payer_reason": carried["reason"],
            "other_legal_payers": alternatives, "any_legal_payer": carried["payable"] or bool(alternatives),
            "preferred_legal_payer": carried["held_pair"] if carried["payable"] else next(iter(alternatives), None),
            "introduced": added_names, "next_fresh": next_fresh, "aliases": aliases}


class HistoryChecks:
    """Read gates and payments separately on all retained historical prefixes."""

    def __init__(self, base, births):
        self.base, self.births = tuple(map(tuple, base)), tuple(map(tuple, births))
        saved_base, saved_births, provenance, self._sources = _provenance()
        _require(self.base == saved_base and self.births == saved_births[:len(self.births)],
                 "history must be a literal prefix of the sealed donor and births")
        _require({n for law in self.base for n in law} == set(ORIGINALS), "intact donor changes the named originals")
        self._provenance = provenance[:len(self.births)]
        self._gates = {}

    def _exact(self, stage):
        digest = _cover._digest(stage)
        if digest not in self._gates:
            result = _cover.positive(stage)
            proof = None
            if result["passes"]:
                _cover.verify_positive(stage, result)
                method = "literal_model_cover"
            else:
                names, word = result["missing_triple"], result["missing_word"]
                proof = _cover.negative(stage, names, word)
                replay = _cover.verify_negative(stage, proof)
                method = "rup"
                if not replay["proof_verified"]:
                    from pysat.solvers import Solver

                    _, formula, _ = _cover._negative_query(stage, names, word)
                    with Solver(name="maplesat", bootstrap_with=formula) as solver:
                        _require(not solver.solve(), "the missing word passed on the replay backend")
                    method = "maplesat"
                _require(proof["required"], "a gate failure must remove a required word")
            self._gates[digest] = {"result": result, "negative_proof": proof, "replay_method": method}
        result = self._gates[digest]["result"]
        row = {"method": "exact_cover", "stage_sha256": digest, "receipt": digest, "passes": result["passes"]}
        if not result["passes"]:
            row.update({"missing_triple": result["missing_triple"], "missing_word": result["missing_word"]})
        return row

    def receipts(self):
        """Return the shared exact gate receipts keyed by ordered stage digest."""
        return {"sources": dict(self._sources), "exact_gates": dict(self._gates)}

    def check(self, omit_kind, omit_index, M, positive_recovery_states=None, payer=None):
        """Use a zero-based start index or a one-based historical birth index."""
        _require((omit_kind == "intact" and omit_index is None) or
                 (type(omit_index) is int and ((omit_kind == "start" and 0 <= omit_index < 32)
                  or (omit_kind == "birth" and 1 <= omit_index <= len(self.births)))), "invalid literal erasure")
        M = tuple(M)
        actual = self.base + self.births
        _require(M == tuple(sorted(_cover._knot(M))) and M not in actual
                 and set(M) <= {n for law in actual for n in law}, "expected an unwritten old-name finalist")
        cut_at = (omit_index if omit_kind == "start" else 31 + omit_index if omit_kind == "birth" else None)
        removed = None if cut_at is None else actual[cut_at]
        reduced_post = tuple(law for i, law in enumerate(actual) if i != cut_at) + (M,)
        witnesses = None if positive_recovery_states is None else tuple(positive_recovery_states)
        if witnesses is not None:
            _require(removed is not None and len(witnesses) == 2 and len(set(witnesses)) == 2
                     and all(type(state) is int and 0 <= state < 1 << 31 and _obeys(state, reduced_post)
                             and not _obeys(state, (removed,)) for state in witnesses), "invalid complete erased-roster witnesses")

        pairs = [p for p in combinations(M, 2) if any(set(p) <= set(law) for law in actual)]
        carried = next(iter(pairs), None) if payer is None else tuple(payer)
        _require(carried in pairs, "the nominated final payer is not held in the intact history")
        third, = set(M) - set(carried)
        final_offer = {"payer": list(carried), "third": third, "kind": "enumerated", "old_or_fresh": "old", "raw_draw": None}
        final_intact_gate = self._exact(actual + (M,))
        final_birth = len(self.births) + 1

        indexed = [(i, law) for i, law in enumerate(self.base) if cut_at != i]
        rows = []

        def measure(birth, law, status, funding):
            stage = tuple(k for _, k in indexed)
            active = {n for k in stage for n in k}
            free_originals = sorted(set(ORIGINALS) - active)
            intact_passes = birth < final_birth or final_intact_gate["passes"]
            erased = cut_at is not None and cut_at < 32 + birth
            digest = _cover._digest(stage)
            if not erased:
                gate = (final_intact_gate if birth == final_birth else
                        {"passes": True, "method": "archived_intact_prefix", "stage_sha256": digest})
            elif intact_passes and (witnesses is not None or not set(removed) <= active):
                # Every other required word is inherited from the faithful intact
                # roster. Equal words on the erased knot are witnessed at the
                # largest cut and survive in all earlier retained subsets.
                gate = {"passes": True, "method": ("retained_state_after_erasure" if witnesses is not None
                                                   else "erased_member_free"), "stage_sha256": digest}
            else:
                gate = self._exact(stage)
            rows.append({"birth": birth, "knot": None if law is None else list(law), "status": status,
                         "written_knots": len(stage), "free_original_names": free_originals,
                         "funding": funding, "gate": gate})

        measure(0, None, "start", None)
        for birth, (law, provenance) in enumerate(zip(self.births + (M,), self._provenance + (final_offer,), strict=True), 1):
            index = 31 + birth
            if index == cut_at:
                measure(birth, law, "omitted", None)
                continue
            funding = _payment(indexed, law, provenance)
            indexed.append((index, law))
            measure(birth, law, "retained", funding)

        gates_pass = all(row["gate"]["passes"] for row in rows)
        funded = [row["funding"] for row in rows if row["funding"] is not None]
        original_payments = all(row["original_payer_legal"] for row in funded)
        alternate_payments = all(row["any_legal_payer"] for row in funded)
        return {"format": FORMAT, "omitted": {"kind": omit_kind, "index": omit_index,
                                               "knot": None if removed is None else list(removed)},
                "original_names_retained": list(ORIGINALS), "sources": dict(self._sources),
                "donor_names_all_written": not rows[0]["free_original_names"],
                "recovery_states_hex": None if witnesses is None else [hex(s) for s in witnesses],
                "intact_final_gate": final_intact_gate, "rows": rows, "gates_pass": gates_pass,
                "all_original_payments_valid": original_payments, "all_steps_have_a_legal_payment": alternate_payments,
                "chronological_as_written": gates_pass and original_payments,
                "chronological_with_alternate_payers": gates_pass and alternate_payments,
                "pre_m_gate_passes": rows[-2]["gate"]["passes"], "post_m_gate_passes": rows[-1]["gate"]["passes"]}
