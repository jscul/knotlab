"""Replay the 200-birth start and sample continuations under the registered law."""
import hashlib
import json
from pathlib import Path
import sys

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
ARTIFACTS = ROOT / "artifacts" / TICKET / HERE.name
PREDECESSOR = "REUSE-GROWN-20261203-001"
PREVIOUS = ROOT / "experiments" / PREDECESSOR / f"{PREDECESSOR}-E001_free_births"
SOURCE = (ROOT / "artifacts" / PREDECESSOR / PREVIOUS.name / "witness_grown.json")
sys.path.insert(0, str(PREVIOUS))

from growth import generate, clauses

START_AT = 200
HORIZON = 400
READING = 92
SEED = 202612031930000
SOURCE_BIRTHS_SHA = "498a6e193762e5d808c6988e3746cf4926f52447ded102cc50afd8f777b0cb41"
SMOKE = False


def digest(value):
    return hashlib.sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def load_start():
    record = json.loads(SOURCE.read_text())
    base = tuple(map(tuple, record["base"]))
    births = tuple(map(tuple, record["births"]))
    if digest(births) != SOURCE_BIRTHS_SHA or len(base) != 33 or len(births) != 600:
        raise ValueError("unexpected source history")
    before = base + births[:START_AT - 1]
    older = tuple(sorted({x for knot in before for x in knot}))
    if older != tuple(range(READING)) or births[START_AT - 1] != (37, 53, READING):
        raise ValueError("the source does not introduce 92 at birth 200")
    return before + (births[START_AT - 1],), older


PARENT, OLDER = load_start()
PARENT_SHA = digest(PARENT)


def setup(params):
    global SMOKE
    SMOKE = str(params.get("smoke", "false")).lower() in {"yes", "true", "1"}


def cases():
    count = 2 if SMOKE else 100
    for i in range(count):
        if not SMOKE and (ARTIFACTS / "verified_witness.json").exists():
            return
        yield f"case-{i:03d}", {"index": i}


def model_to_bits(model, width, offset=0):
    values = set(model)
    return sum(1 << n for n in range(width) if n + offset + 1 in values)


def certificate(knots, y, older):
    """Try changing y alone first, then permit distinct completions at fixed older inputs."""
    width = 1 + max(n for knot in knots for n in knot)
    with Solver(name="g4", bootstrap_with=clauses(knots)) as solver:
        for knot in knots:
            if y in knot:
                others = tuple(n + 1 for n in knot if n != y)
                solver.add_clause(others)
                solver.add_clause(tuple(-n for n in others))
        if solver.solve():
            state = model_to_bits(solver.get_model(), width)
            return state, state ^ (1 << y)

    with Solver(name="g4", bootstrap_with=clauses(knots)) as solver:
        for clause in clauses(knots):
            solver.add_clause(tuple(x + width if x > 0 else x - width for x in clause))
        for n in older:
            solver.add_clause((-(n + 1), width + n + 1))
            solver.add_clause((n + 1, -(width + n + 1)))
        if not solver.solve(assumptions=(-(y + 1), width + y + 1)):
            return None
        model = solver.get_model()
        return model_to_bits(model, width), model_to_bits(model, width, width)


def checked_pair(pair, knots, y, older):
    left, right = pair
    if any(len({(state >> n) & 1 for n in knot}) != 2 for state in pair for knot in knots):
        raise ValueError("a proposed state violates a recorded knot")
    difference = left ^ right
    if not ((difference >> y) & 1) or any((difference >> n) & 1 for n in older):
        raise ValueError("the proposed pair does not witness an undetermined output")
    return {"states_hex": [hex(left), hex(right)], "only_92_differs": difference == 1 << y}


def read_history(suffix, uses):
    final = PARENT + suffix
    pair = certificate(final, READING, OLDER)
    if pair is not None:
        return {"fixed": False, "certificate": checked_pair(pair, final, READING, OLDER),
                "first_fixed": None, "uses_after_fixed": []}
    # A stage only gains laws. Once every completion of an earlier word agrees, it stays so.
    first = 0
    last = len(suffix)
    while first < last:
        mid = (first + last) // 2
        if certificate(PARENT + suffix[:mid], READING, OLDER) is not None:
            first = mid + 1
        else:
            last = mid
    first += START_AT
    return {"fixed": True, "certificate": None, "first_fixed": first,
            "uses_after_fixed": [step for step in uses if step > first],
            "determined_from_original_27_at_end": certificate(final, READING, tuple(range(27))) is None}


def write_entry(path, record):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(record, separators=(",", ":")) + "\n"
    temporary = path.with_suffix(".tmp")
    temporary.write_text(data)
    temporary.replace(path)


def run(case_id, payload):
    i = payload["index"]
    weight = 0.6 if i % 2 == 0 else 0.9
    seed = SEED + i if not SMOKE else 88440000 + i
    suffix, diagnostics = generate(PARENT, "pair", 1, weight, seed, HORIZON)
    diagnostics.pop("terminal_states", None)
    suffix = tuple(map(tuple, suffix))
    if len(suffix) != HORIZON or diagnostics["accepted_batches"] != HORIZON:
        raise ValueError("incomplete continuation")
    uses = [step for step, knot in enumerate(suffix, START_AT + 1) if READING in knot]
    determination = read_history(suffix, uses)
    entry = {"case": case_id, "index": i, "seed": seed, "weight_old": weight, "parent_sha256": PARENT_SHA,
             "suffix": suffix, "suffix_sha256": digest(suffix), "uses_92": uses,
             "determination": determination, "growth": diagnostics}
    if not SMOKE:
        write_entry(ARTIFACTS / "continuations" / (case_id + ".json"), entry)
    summary = {key: entry[key] for key in ("case", "index", "seed", "weight_old", "suffix_sha256",
                                           "parent_sha256", "uses_92", "determination")}
    summary["births"] = len(suffix)
    return summary
