"""Lock the first repeat of the two source exclusions with M absent. Reads no target table."""

from contextlib import contextmanager
import gzip
import hashlib
import json
from pathlib import Path
import subprocess

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCOPE = HERE.parent.name
ARENA = Path("artifacts") / SCOPE / (SCOPE + "-E001_direct")
SEAL = "fc18fbfec51c7dc89f395eb28b792bc6d3f6120f"
END = 99


def require(ok, why):
    if not ok:
        raise ValueError(why)


def read(name, compressed=False):
    f = ARENA / name / ("group-6.json.gz" if compressed else "group-6.json")
    b = subprocess.check_output(["git", "show", f"{SEAL}:{f}"], cwd=ROOT)
    return json.loads(gzip.decompress(b) if compressed else b), hashlib.sha256(b).hexdigest()


def raw():
    donor, fd = read("donors")
    control, fc = read("source-control", True)
    growth, fg = read("later")
    return tuple(map(tuple, donor["base"])), tuple(map(tuple, growth["births"])), growth["accepted_events"], control, [
        {"file": "donors/group-6.json", "sha256": fd}, {"file": "source-control/group-6.json.gz", "sha256": fc},
        {"file": "later/group-6.json", "sha256": fg}]


def pin(axes, w):
    return [v + 1 if b == "1" else -v - 1 for v, b in zip(axes, w, strict=True)]


def pattern(state, axes):
    return "".join(str((state >> v) & 1) for v in axes)


def holds(s, knots):
    return all(len(set(pattern(s, k))) == 2 for k in knots)


@contextmanager
def world(stage, extra=()):
    clauses = [tuple(d * (v + 1) for v in k) for k in stage for d in (1, -1)]
    with Minisat22(bootstrap_with=clauses + list(extra)) as solver:
        yield solver


def model(solver, pins, stage):
    if not solver.solve(assumptions=pins):
        return None
    state = sum(1 << (lit - 1) for lit in solver.get_model() if lit > 0)
    require(holds(state, stage) and all((state >> (abs(lit) - 1) & 1) == (lit > 0) for lit in pins),
            "invalid literal state")
    return state


def panel(stage, axes, signs, fixed=()):
    with world(stage) as solver:
        return {w: hex(s) if (s := model(solver, list(fixed) + pin(axes, w), stage)) is not None else None for w in signs}


def save(name, data):
    b = (json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n").encode()
    f = HERE / name
    if f.exists():
        require(f.read_bytes() == b, "fixed result differs on replay")
    else:
        with f.open("xb") as writer:
            writer.write(b)
    return hashlib.sha256(b).hexdigest()


def select():
    base, births, offers, control, files = raw()
    s = control["source"]
    m, q, forbidden = s["source_birth"], tuple(s["quartet"]), tuple(s["old_excluded"])
    require(s["source_knot"] == list(births[m - 1]) and forbidden[1] == forbidden[0].translate(str.maketrans("01", "10")),
            "invalid original source")
    cut = base + births[:m - 1]
    origin = panel(cut, q, forbidden)
    require(all(origin.values()) and not any(panel(cut + (births[m - 1],), q, forbidden).values()),
            "M does not give the original signed loss")
    trace, choice = [{"age": m, "source_words": origin}], None
    for age in range(m + 1, END):
        knot = births[age - 1]
        cut += (knot,)
        states = panel(cut, q, forbidden)
        require(bool(states[forbidden[0]]) == bool(states[forbidden[1]]), "lost complement symmetry")
        trace.append({"age": age, "retained_knot": knot, "source_words": states})
        if not any(states.values()):
            choice = {"birth": age, "knot": knot, "recorded_offer": offers[age - 1], "prior_age": age - 1}
            break
    return {"label": "retrospective diagnosis, source-only selection", "original_seal": SEAL, "inputs": files,
            "criterion": "First retained physical birth strictly after M and before 99 that excludes both original Q "
                         "words again with M alone omitted. No target sign, payer or double omission enters the choice.",
            "M_birth": m, "M_knot": births[m - 1], "Q": q, "source_forbidden": forbidden,
            "source_lower_index": s["starting_index"], "source_lower_knot": s["starting_knot"],
            "source_founder": control["source_decision"]["founder"], "choice": choice, "checked": trace}


if __name__ == "__main__":
    data = select()
    print(json.dumps({"choice": data["choice"], "last_inspected": data["checked"][-1]["age"],
                      "sha256": save("selection.json", data)}))
