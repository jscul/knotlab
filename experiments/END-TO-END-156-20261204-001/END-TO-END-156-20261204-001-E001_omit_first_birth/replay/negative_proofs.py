"""Produce and independently replay bounded RUP certificates for pinned NAE cells."""

from collections import defaultdict
from collections.abc import Mapping
from hashlib import sha256
import json


ORIGINAL_WIDTH = 27
AXES = (30, 157, 75, 156, 172)
FORMAT = "nae-pinned-rup-v1"
RUP_FORMAT = "rup-additions-without-deletions"
MAX_ADDITIONS = 512
MAX_PROOF_BYTES = 64 * 1024
MAX_TOTAL_PROOF_BYTES = 512 * 1024
CONFLICT_BUDGET = 10_000
UNPROVED = {"solver_limit", "proof_limit", "proof_unavailable", "proof_unreplayable"}


def _encoded(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def _digest(value):
    return sha256(_encoded(value)).hexdigest()


def _axes(names):
    names = tuple(names)
    if len(names) != len(AXES) or any(type(name) is not int or name < 0 for name in names):
        raise ValueError("each cell requires five nonnegative integer names")
    if len(set(names)) != len(names):
        raise ValueError("the five cell names must be distinct")
    return names


def _cell_keys(pinned_cells, default_axes=AXES):
    axes = None
    keys = []
    for cell in pinned_cells:
        if isinstance(cell, Mapping):
            original, word = cell["original"], cell["word"]
            cell_axes = _axes(cell.get("axes", default_axes))
        else:
            original, word = cell
            cell_axes = default_axes
        if axes is None:
            axes = cell_axes
        if cell_axes != axes:
            raise ValueError("all cells in one receipt must use the same ordered names")
        if isinstance(original, str):
            original = int(original, 16 if original.lower().startswith("0x") else 10)
        if type(original) is not int or not 0 <= original < (1 << ORIGINAL_WIDTH):
            raise ValueError("an original word must fit in 27 bits")
        if type(word) is int and 0 <= word < 1 << len(AXES):
            word = format(word, f"0{len(AXES)}b")
        elif isinstance(word, (tuple, list)) and all(type(bit) is int for bit in word):
            word = "".join(map(str, word))
        if not isinstance(word, str) or len(word) != len(AXES) or set(word) - {"0", "1"}:
            raise ValueError("a cell word must contain exactly five Boolean bits")
        keys.append((original, word))
    if len(keys) > 64 or len({original for original, _ in keys}) > 2:
        raise ValueError("one receipt covers at most 64 cells on at most two originals")
    if len(set(keys)) != len(keys):
        raise ValueError("duplicate pinned cell")
    return axes if axes is not None else default_axes, sorted(keys)


def _stage_formula(stage):
    knots = []
    clauses = []
    for knot in stage:
        names = tuple(knot)
        if len(names) != 3 or any(type(name) is not int or name < 0 for name in names):
            raise ValueError("a knot must have three nonnegative integer names")
        if len(set(names)) != 3:
            raise ValueError("a knot must have three distinct names")
        names = tuple(sorted(names))
        knots.append(names)
        positive = tuple(name + 1 for name in names)
        clauses.extend((positive, tuple(-lit for lit in positive)))
    return _digest(knots), clauses


def _query(clauses, axes, original, word):
    units = [name + 1 if original >> name & 1 else -(name + 1) for name in range(ORIGINAL_WIDTH)]
    units.extend(name + 1 if bit == "1" else -(name + 1) for name, bit in zip(axes, word))
    formula = clauses + [(lit,) for lit in units]
    return formula, {
        "original": original,
        "word": word,
        "unit_literals": units,
        "formula_sha256": _digest(formula),
    }


class _UnitPropagation:
    def __init__(self, clauses):
        self._containing = defaultdict(list)
        self._units = []
        self._empty = False
        for clause in clauses:
            self.add(clause)

    def add(self, clause):
        clause = tuple(dict.fromkeys(clause))
        if len(clause) == 0:
            self._empty = True
        elif len(clause) == 1:
            self._units.append(clause[0])
        else:
            for lit in clause:
                self._containing[lit].append(clause)

    def contradicts(self, assumptions=()):
        if self._empty:
            return True
        pending = [*self._units, *assumptions]
        assigned = set()
        while pending:
            lit = pending.pop()
            if -lit in assigned:
                return True
            if lit in assigned:
                continue
            assigned.add(lit)
            for clause in self._containing.get(-lit, ()):
                unassigned = 0
                for member in clause:
                    if member in assigned:
                        break
                    if -member not in assigned:
                        if unassigned:
                            break
                        unassigned = member
                else:
                    if not unassigned:
                        return True
                    pending.append(unassigned)
        return False


def _proof_record(additions):
    encoded = _encoded(additions)
    return {
        "format": RUP_FORMAT,
        "additions": additions,
        "additions_count": len(additions),
        "additions_bytes": len(encoded),
        "additions_sha256": sha256(encoded).hexdigest(),
    }


def _check_proof(formula, proof):
    additions = proof["additions"]
    if (
        not isinstance(additions, list)
        or not 1 <= len(additions) <= MAX_ADDITIONS
        or additions[-1] != []
        or any(not isinstance(clause, list) for clause in additions)
        or any(not clause for clause in additions[:-1])
    ):
        raise ValueError("RUP additions must end at the first empty clause")
    upper = max(abs(lit) for clause in formula for lit in clause)
    if any(type(lit) is not int or not 0 < abs(lit) <= upper for clause in additions for lit in clause):
        raise ValueError("RUP proof contains an invalid literal")
    if proof != _proof_record(additions) or proof["additions_bytes"] > MAX_PROOF_BYTES:
        raise ValueError("RUP proof metadata or size does not match the additions")
    propagation = _UnitPropagation(formula)
    for index, clause in enumerate(additions):
        if not propagation.contradicts(-lit for lit in clause):
            raise ValueError(f"RUP addition {index} does not propagate to a contradiction")
        propagation.add(clause)


def _produce(formula, row):
    if _UnitPropagation(formula).contradicts():
        return _proof_record([[]]), "proved"

    from pysat.solvers import Glucose4

    with Glucose4(bootstrap_with=formula, with_proof=True) as solver:
        solver.conf_budget(CONFLICT_BUDGET)
        result = solver.solve_limited()
        if result is None:
            return None, "solver_limit"
        if result:
            raise ValueError(f"pinned cell {row['original']:#09x}/{row['word']} is satisfiable")
        lines = solver.get_proof()
    if lines is None:
        return None, "proof_unavailable"
    if sum(len(line) + 1 for line in lines) > MAX_PROOF_BYTES:
        return None, "proof_limit"
    additions = []
    for line in lines:
        fields = line.split()
        if not fields or fields[0] in {"c", "d"}:
            continue  # Keeping earlier RUP additions can only strengthen propagation.
        if fields[-1] != "0":
            return None, "proof_unavailable"
        try:
            clause = list(map(int, fields[:-1]))
        except ValueError:
            return None, "proof_unavailable"
        additions.append(clause)
        if not clause:
            break
    if not additions or additions[-1]:
        additions.append([])
    proof = _proof_record(additions)
    if len(additions) > MAX_ADDITIONS or proof["additions_bytes"] > MAX_PROOF_BYTES:
        return None, "proof_limit"
    try:
        _check_proof(formula, proof)
    except ValueError:
        return None, "proof_unreplayable"
    return proof, "proved"


def certify(stage, pinned_cells):
    """Certify requested impossible cells, or save exact queries at a proof limit.

    A cell may be ``(original, word)`` or ``{'original': original, 'word': word}``.
    A mapping may specify custom ordered ``axes``.  The original integer uses
    raw name 0 as its low bit.  The five-bit word is in the order of ``axes``.
    """
    axes, keys = _cell_keys(pinned_cells)
    stage_sha256, clauses = _stage_formula(stage)
    rows = []
    total_bytes = 0
    for original, word in keys:
        formula, row = _query(clauses, axes, original, word)
        proof, status = _produce(formula, row)
        if proof is not None and total_bytes + proof["additions_bytes"] > MAX_TOTAL_PROOF_BYTES:
            proof, status = None, "proof_limit"
        row["status"] = status
        if proof is not None:
            total_bytes += proof["additions_bytes"]
            row["proof"] = proof
        rows.append(row)
    return {
        "format": FORMAT,
        "axes": list(axes),
        "stage_sha256": stage_sha256,
        "pinned_cells_sha256": _digest([axes, keys]),
        "cells": rows,
        "proofs": sum(row["status"] == "proved" for row in rows),
        "proof_bytes": total_bytes,
    }


def verify(stage, receipt, pinned_cells=None):
    """Replay all present proofs using only unit propagation and check the cell roster."""
    if receipt["format"] != FORMAT:
        raise ValueError("unknown pinned-cell certificate format")
    axes = _axes(receipt["axes"])
    rows = receipt["cells"]
    row_keys = [(row["original"], row["word"]) for row in rows]
    _, keys = _cell_keys(row_keys, axes)
    if row_keys != keys or receipt["pinned_cells_sha256"] != _digest([axes, keys]):
        raise ValueError("pinned cell roster does not match its digest")
    if pinned_cells is not None and _cell_keys(pinned_cells) != (axes, keys):
        raise ValueError("receipt does not cover the expected pinned cells")
    stage_sha256, clauses = _stage_formula(stage)
    if receipt["stage_sha256"] != stage_sha256:
        raise ValueError("receipt does not match the supplied stage")
    proved = 0
    proof_bytes = 0
    unproved = []
    for (original, word), row in zip(keys, rows):
        formula, expected_query = _query(clauses, axes, original, word)
        if any(row[key] != value for key, value in expected_query.items()):
            raise ValueError("the saved query does not match the pinned formula")
        status = row["status"]
        if status == "proved":
            proof = row["proof"]
            _check_proof(formula, proof)
            proof_bytes += proof["additions_bytes"]
            proved += 1
        elif status in UNPROVED and "proof" not in row:
            unproved.append([original, word, status])
        else:
            raise ValueError("invalid pinned-cell proof status")
    if proved != receipt["proofs"] or proof_bytes != receipt["proof_bytes"]:
        raise ValueError("receipt proof totals do not match the proofs")
    if proof_bytes > MAX_TOTAL_PROOF_BYTES:
        raise ValueError("receipt exceeds the total proof size limit")
    return {"proofs_verified": proved, "proof_bytes": proof_bytes, "unproved_queries": unproved}
