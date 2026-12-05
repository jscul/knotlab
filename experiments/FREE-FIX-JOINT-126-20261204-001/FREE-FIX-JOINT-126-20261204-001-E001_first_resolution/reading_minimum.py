"""Certify paired-state change at the two fixed original inputs."""

from hashlib import sha256
import json

from pysat.card import CardEnc, EncType
from pysat.solvers import Glucose3, Glucose4


ORIGINALS = tuple(range(27))
ORIGINAL_MASK = (1 << len(ORIGINALS)) - 1
PRIMARY = 0x000AFFD
COMPLEMENT = PRIMARY ^ ORIGINAL_MASK
HOLDER = 126
BASELINE = 13
CONFLICT_LIMIT = 25_000
PROOF_LIMIT = 4_096


def _digest(rows):
    return sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def _normalize(stage):
    stage = tuple(tuple(row) for row in stage)
    if not stage or any(len(row) != 3 or any(type(x) is not int or x < 0 for x in row)
                        or len(set(row)) != 3 for row in stage):
        raise ValueError("expected a nonempty stage of unsigned NAE knots")
    stage = tuple(tuple(sorted(row)) for row in stage)
    names = tuple(sorted({x for row in stage for x in row}))
    if not {*ORIGINALS, HOLDER} <= set(names):
        raise ValueError("the stage must contain the original distinctions and holder 126")
    return stage, names


def _pins(original, offset, holder_bit):
    pins = [(offset + x + 1) * (1 if (original >> x) & 1 else -1) for x in ORIGINALS]
    pins.append((offset + HOLDER + 1) * (1 if holder_bit else -1))
    return pins


def _clauses(stage, offsets):
    return [tuple(sign * (x + 1 + offset) for x in row)
            for row in stage for sign in (1, -1) for offset in offsets]


def _paired_formula(stage, names, original):
    width = names[-1] + 1
    rows = _clauses(stage, (0, width))
    rows.extend((lit,) for lit in _pins(original, 0, 0) + _pins(original, width, 1))
    changed_names = [x for x in names if x not in ORIGINALS and x != HOLDER]
    switches = list(range(2 * width + 1, 2 * width + 1 + len(changed_names)))
    for x, different in zip(changed_names, switches, strict=True):
        a, b = x + 1, width + x + 1
        rows.extend(((-a, b, different), (a, -b, different),
                     (-a, -b, -different), (a, b, -different)))
    return rows, switches


def _bound(rows, switches, k):
    if k >= len(switches):
        return rows
    counter = CardEnc.atmost(switches, bound=k, top_id=switches[-1], encoding=EncType.seqcounter)
    return rows + counter.clauses


def _witness(stage, names, original, states):
    left, right = states
    check_mask = sum(1 << x for x in names)
    for sign, state in enumerate(states):
        if (state & ~check_mask or (state & ORIGINAL_MASK) != original
                or ((state >> HOLDER) & 1) != sign
                or any(len({(state >> x) & 1 for x in row}) != 2 for row in stage)):
            raise AssertionError("an opposed-state witness fails raw replay")
    changes = [x for x in names if ((left ^ right) >> x) & 1]
    if HOLDER not in changes or any(x in ORIGINALS for x in changes):
        raise AssertionError("the opposed-state witness changes the wrong roster")
    return changes


def _solve(rows, stage, names, original):
    with Glucose4(bootstrap_with=rows) as solver:
        solver.conf_budget(CONFLICT_LIMIT)
        status = solver.solve_limited()
        if status is not True:
            return status, None, None
        true = {v for v in solver.get_model() if v > 0}
    width = names[-1] + 1
    masks = tuple(sum(1 << x for x in names if x + offset + 1 in true) for offset in (0, width))
    return status, masks, _witness(stage, names, original, masks)


def _replay_rup(rows, proof):
    """Ignore deletion lines and verify every retained addition by propagation."""
    if not proof or proof[-1] != []:
        return False
    with Glucose3(bootstrap_with=rows) as checker:
        for clause in proof:
            accepted, _ = checker.propagate(assumptions=[-literal for literal in clause])
            if accepted:
                return False
            checker.add_clause(clause)
    return True


def lower_formula(stage, bound):
    """Rebuild the exact primary-input cardinality CNF for independent replay."""
    stage, names = _normalize(stage)
    if type(bound) is not int or bound < 0:
        raise ValueError("the cardinality bound must be nonnegative")
    rows, switches = _paired_formula(stage, names, PRIMARY)
    return _bound(rows, switches, bound)


def _lower_certificate(rows, switches, lower):
    if lower == 0:
        return {"kind": "nonnegative", "infeasible_other_bound": None}
    tested = lower - 1
    formula = _bound(rows, switches, tested)
    certificate = {"kind": "exact_cardinality_query", "infeasible_other_bound": tested,
                   "cnf_sha256": _digest(formula), "cnf_clauses": len(formula),
                   "solver": "Glucose4", "rup_additions": None}
    with Glucose4(bootstrap_with=formula, with_proof=True) as solver:
        solver.conf_budget(CONFLICT_LIMIT)
        status = solver.solve_limited()
        if status is True:
            raise AssertionError("the independently rebuilt lower CNF admits a counterexample")
        lines = solver.get_proof() if status is False else None
    if lines is not None:
        additions = [row for row in lines if not row.startswith("d ")]
        if len(additions) <= PROOF_LIMIT:
            parsed = [list(map(int, line.split())) for line in additions]
            if all(clause and clause[-1] == 0 for clause in parsed):
                proof = [clause[:-1] for clause in parsed]
                if not proof or proof[-1] != []:
                    proof.append([])
                if _replay_rup(formula, proof):
                    certificate["rup_additions"] = proof
    certificate["rup_replayed"] = certificate["rup_additions"] is not None
    return certificate


def _case(original, masks, changes, lower, exact):
    other = len(changes) - 1
    return {"original_hex": f"0x{original:07x}", "state_order": [0, 1],
            "raw_opposite_state_hex": [hex(state) for state in masks],
            "different_names": changes, "lower_other_changes": lower, "upper_other_changes": other,
            "min_other_changes": other if exact else None}


def minimum_report(stage):
    """Return checked bounds, with an exact minimum when they meet.

    This callable reads no archive. Supply only the stage authorized for this
    check. A conflict-limited query leaves the last proved lower and witnessed
    upper bounds in place.
    """
    stage, names = _normalize(stage)
    rows, switches = _paired_formula(stage, names, PRIMARY)
    record = {"schema_version": 1, "holder": HOLDER, "stage_sha256": _digest(stage),
              "live_names": len(names), "earlier_1476_minimum_other_changes": BASELINE,
              "conflict_limit_per_query": CONFLICT_LIMIT, "bound_queries": []}
    exists, masks, changes = _solve(rows, stage, names, PRIMARY)
    if exists is not True:
        status = "no_opposite_states" if exists is False else "unresolved_opposition"
        return {**record, "status": status, "claims": []}

    low, high = 0, len(changes) - 1
    # Recheck the previous cutoff first; the later search does not assume it.
    nearby = iter((BASELINE - 1, BASELINE))
    while low < high:
        target = next((k for k in nearby if low <= k < high), (low + high) // 2)
        verdict, sample, different = _solve(_bound(rows, switches, target), stage, names, PRIMARY)
        label = "sat" if verdict is True else "unsat" if verdict is False else "conflict_limit"
        record["bound_queries"].append({"other_changes_at_most": target, "result": label})
        if verdict is None:
            break
        if verdict is False:
            low = target + 1
        else:
            high = len(different) - 1
            if not low <= high <= target:
                raise AssertionError("the raw witness disagrees with the cardinality bound")
            masks, changes = sample, different

    exact = low == high
    roster_mask = sum(1 << x for x in names)
    opposite_masks = (masks[1] ^ roster_mask, masks[0] ^ roster_mask)
    mirrored_changes = _witness(stage, names, COMPLEMENT, opposite_masks)
    if mirrored_changes != changes:
        raise AssertionError("complementing and swapping changed the disagreement set")
    return {**record, "status": "exact" if exact else "bounded",
            "minimum_change_from_1476": [low - BASELINE, high - BASELINE],
            "claims": [_case(PRIMARY, masks, changes, low, exact),
                       _case(COMPLEMENT, opposite_masks, mirrored_changes, low, exact)],
            "lower_bound_certificate": _lower_certificate(rows, switches, low),
            "paired_input_transfer": "Complement every live value and swap the two states."}
