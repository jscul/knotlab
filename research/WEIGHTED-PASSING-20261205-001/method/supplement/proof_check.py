"""Prove a static CNF empty, with an independent unit-propagation replay."""

from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess
import sys
from time import monotonic


def _encoded(value):
    return json.dumps(value, separators=(",", ":")).encode("ascii")


def _formula(clauses):
    rows = tuple(tuple(row) for row in clauses)
    if any(type(lit) is not int or not 0 < abs(lit) < (1 << 31) for row in rows for lit in row):
        raise ValueError("CNF must contain nonzero signed integer literals")
    return rows


def formula_sha256(clauses):
    """Digest the exact clause and literal order supplied to the solver."""
    return sha256(_encoded(_formula(clauses))).hexdigest()


def _proof_additions(lines):
    for line in lines.splitlines() if isinstance(lines, str) else lines:
        fields = line.split()
        if not fields or fields[0] in {"c", "d"}:
            continue
        if fields[-1] != "0":
            raise ValueError("DRUP addition is missing its zero terminator")
        clause = tuple(int(lit) for lit in fields[:-1])
        if 0 in clause:
            raise ValueError("DRUP addition contains an interior zero")
        yield clause


def _proof_line(clause):
    return " ".join(map(str, (*clause, 0)))


def _verify(clauses, lines):
    from pysat.solvers import Minisat22

    maximum = max((abs(lit) for row in clauses for lit in row), default=0)
    checked = 0
    done = False
    with Minisat22(bootstrap_with=clauses) as board:
        for clause in _proof_additions(lines):
            if done:
                raise ValueError("The proof adds a clause after the empty clause")
            if any(abs(lit) > maximum for lit in clause):
                raise ValueError("A proof literal lies outside the static CNF")
            consistent, _ = board.propagate(assumptions=[-lit for lit in clause])
            if consistent:
                raise ValueError(f"Addition {checked + 1} fails reverse unit propagation")
            checked += 1
            if clause:
                board.add_clause(clause)
            else:
                done = True
    if not done:
        raise ValueError("The proof never derived the empty clause")
    return checked


def check_proof(clauses, lines):
    """Check textual DRUP additions with Minisat22 propagation only.

    Deletion records may be discarded: each earlier accepted addition is
    already implied, and using more clauses preserves unit contradiction.
    The final empty clause is mandatory, even when it follows from the input
    units directly. A failed replay returns its reason without a proof claim.
    """
    formula = _formula(clauses)
    digest = sha256(_encoded(formula)).hexdigest()
    try:
        additions = _verify(formula, lines)
    except (TypeError, ValueError, OverflowError) as error:
        return {"passes": False, "formula_sha256": digest, "reason": str(error)}
    return {"passes": True, "formula_sha256": digest, "additions": additions}


def _solver_status():
    return {"glucose4": "not_run", "minisat22_replay": "not_run", "cadical195": "not_run"}


def _outcome(status, solvers, **details):
    return {"status": status, "negative": status in {"rup_verified", "independent_unsat"},
            "proof_verified": status == "rup_verified", "solvers": dict(solvers), **details}


def _finish_unsat(formula, log, solvers, phase):
    solvers["minisat22_replay"] = "running"
    phase(solvers)
    try:
        certified = []
        for addition in _proof_additions(log or ()):
            certified.append(_proof_line(addition))
            if not addition:
                break
        if not certified or certified[-1] != "0":
            certified.append("0")  # Immediate UNSAT may have no explicit trace.
        checked = _verify(formula, certified)
    except (TypeError, ValueError, OverflowError) as error:
        reason = str(error)
    else:
        solvers["minisat22_replay"] = "verified"
        return _outcome("rup_verified", solvers, proof_lines=certified, proof_additions=checked,
                        proof_sha256=sha256(_encoded(certified)).hexdigest())

    from pysat.solvers import Cadical195

    solvers["minisat22_replay"] = "failed"
    solvers["cadical195"] = "running"
    phase(solvers)
    with Cadical195() as independence:
        for row in formula:
            independence.add_clause(row)
        status = independence.solve()
    solvers["cadical195"] = "sat" if status else "unsat" if status is False else "unknown"
    return _outcome("independent_unsat" if status is False else "inconsistent", solvers, replay_error=reason)


def _worker(formula, phase):
    from pysat.solvers import Glucose4

    solvers = _solver_status()
    solvers["glucose4"] = "running"
    phase(solvers)
    with Glucose4(bootstrap_with=formula, with_proof=True) as board:
        status = board.solve()
        if status is not False:
            solvers["glucose4"] = "sat" if status else "unknown"
            return _outcome("sat" if status else "unverified", solvers)
        log = board.get_proof()
    solvers["glucose4"] = "unsat"
    return _finish_unsat(formula, log, solvers, phase)


def _last_phase(output):
    statuses = _solver_status()
    blob = output or b""
    start = 0
    while blob.startswith(b'{"phase":', start):
        end = blob.find(b"\n", start)
        if end < 0:
            break
        try:
            statuses = json.loads(blob[start:end])["phase"]
        except (UnicodeDecodeError, ValueError):
            break
        start = end + 1
    return statuses


def negative_certificate(clauses, seconds=30):
    """Run Glucose, proof replay and any fallback under one wall deadline.

    `rup_verified` includes independent proof lines. `independent_unsat`
    means two full solvers agreed after proof replay failed. A timeout,
    satisfiable result, disagreement, or worker error has negative=False.
    """
    if not math.isfinite(seconds) or seconds < 0:
        raise ValueError("The deadline must be a finite nonnegative number of seconds")
    deadline = monotonic() + seconds
    formula = _formula(clauses)
    payload = _encoded(formula)
    context = {"formula_sha256": sha256(payload).hexdigest(), "clause_count": len(formula)}
    remaining = deadline - monotonic()
    if remaining <= 0:
        return {**context, **_outcome("timeout", _solver_status())}
    command = [sys.executable, "-B", str(Path(__file__).resolve()), "--worker"]
    try:
        completed = subprocess.run(command, input=payload, capture_output=True, timeout=remaining, check=False)
    except subprocess.TimeoutExpired as error:
        statuses = {key: "timeout" if value == "running" else value for key, value in _last_phase(error.stdout).items()}
        return {**context, **_outcome("timeout", statuses)}
    except OSError as error:
        return {**context, **_outcome("error", _solver_status(), error=str(error))}
    statuses = _last_phase(completed.stdout)
    if monotonic() > deadline:
        return {**context, **_outcome("timeout", statuses)}
    if completed.returncode != 0:
        tail = completed.stderr.decode("utf-8", errors="replace").splitlines()
        return {**context, **_outcome("error", statuses, error=tail[-1] if tail else "Proof worker failed")}
    try:
        result = json.loads(completed.stdout.rstrip(b"\n").rsplit(b"\n", 1)[-1])["result"]
    except (IndexError, KeyError, UnicodeDecodeError, ValueError):
        return {**context, **_outcome("error", statuses, error="Proof worker returned no receipt")}
    if monotonic() > deadline:
        return {**context, **_outcome("timeout", result["solvers"])}
    return {**context, **result}


def self_check():
    nonunit = ((1, 2), (-1, 2), (1, -2), (-1, -2))
    unit = ((-1, 2), (1,), (-2,))
    satisfiable = ((1, 2), (-1, 2))
    for formula in (((),), unit, nonunit):
        result = negative_certificate(formula, seconds=5)
        replay = check_proof(formula, result.get("proof_lines", ()))
        if not result["negative"] or not result["proof_verified"] or not replay["passes"]:
            raise AssertionError(result)
        if (formula == nonunit) != (result["proof_additions"] > 1):
            raise AssertionError("The nonunit proof needs a learned clause")
    if check_proof(nonunit, ["0"])["passes"]:
        raise AssertionError("An unstated learned clause was credited")
    if not check_proof(nonunit, ["c log", "2 0", "d 1 2 0", "0"])["passes"]:
        raise AssertionError("A valid addition-only proof failed with deletion records")
    for formula, expected, negative in ((nonunit, "independent_unsat", True), (satisfiable, "inconsistent", False)):
        status = _solver_status()
        status["glucose4"] = "unsat"
        fallback = _finish_unsat(formula, ["0"], status, lambda _: None)
        if fallback["negative"] != negative or fallback["status"] != expected or fallback["proof_verified"]:
            raise AssertionError(fallback)
    sat = negative_certificate(satisfiable, seconds=5)
    expired = negative_certificate(nonunit, seconds=0)
    if sat["status"] != "sat" or expired["status"] != "timeout" or sat["negative"] or expired["negative"]:
        raise AssertionError((sat, expired))
    return {"checked": ["empty clause", "unit propagation", "learned clause", "deletion", "fallback",
                        "solver disagreement", "SAT", "deadline"]}


if __name__ == "__main__":
    if sys.argv[1:] == ["--worker"]:
        typed = _formula(json.load(sys.stdin))

        def publish_phase(solvers):
            print(json.dumps({"phase": solvers}), flush=True)

        print(json.dumps({"result": _worker(typed, publish_phase)}, separators=(",", ":")), flush=True)
    else:
        print(json.dumps(self_check()))
