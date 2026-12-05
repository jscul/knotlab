"""Recover the 54 source-resolved inputs and their signs relative to original 21."""
from hashlib import sha256
import json
from pathlib import Path

from pysat.solvers import Cadical195

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / "artifacts" / HERE.parent.parent.name / HERE.parent.name / "mechanism"
EARLIER = ROOT / "artifacts/LOWER-AND-REPEAT-20261204-001/LOWER-AND-REPEAT-20261204-001-E001_two_tests/replication"
HISTORY_SHA = "ab256c6415f8364be2fba11608ec1a1f4cc4f60756ac1da01f58c4f901c61511"
CENSUS_SHA = "7e04fce2f1ee68ac1591c676cf26c29b181b779557dcaacef67cd920db00e596"
ALL_ORIGINAL = (1 << 27) - 1


def read(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"unexpected sealed bytes for {path}")
    return json.loads(raw)


def keep(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    serial = json.loads(json.dumps(value))
    if path.exists():
        if json.loads(path.read_text()) != serial:
            raise ValueError(f"replay differs from {path}")
    else:
        with path.open("x") as out:
            json.dump(serial, out, indent=2)
            out.write("\n")


def lit(name, value):
    return name + 1 if value else -name - 1


def pin(w):
    return [lit(x, w >> x & 1) for x in range(27)]


def clauses(laws):
    return [tuple(sign * (x + 1) for x in law) for law in laws for sign in (1, -1)]


def val(state, names):
    return "".join(str(state >> x & 1) for x in names)


def satisfies(state, laws):
    return all(len(set(val(state, k))) == 2 for k in laws)


def state(solver, values):
    if not solver.solve(assumptions=values):
        return None
    return sum(1 << (x - 1) for x in solver.get_model() if x > 0)


def load_source():
    old = read(EARLIER / "followup.json", HISTORY_SHA)
    census = read(EARLIER / "endpoint_census.json", CENSUS_SHA)["observations"]
    start = list(map(tuple, old["base"]))
    early = list(map(tuple, old["births"]))
    newly = {int(word, 16): int(after[-1]) for word, before, after in census["changed_words"]
             if before == "open" and after in ("fixed_0", "fixed_1")}
    if len(newly) != 54 or len(early) != 198 or len(start) != 33:
        raise ValueError("incorrect source cohort")
    return start, early, newly


def source_proof():
    base, births, new = load_source()
    rows = []
    checks = {23: (5, 22, 30), 24: (2, 21, 30), 73: (10, 22, 30), 104: (5, 30, 55), 198: (11, 55, 58)}
    assert all(births[i - 1] == law for i, law in checks.items())
    before, after = base + births[:197], base + births
    omitted_104 = base + births[:103] + births[104:]
    with (Cadical195(bootstrap_with=clauses(before)) as pre, Cadical195(bootstrap_with=clauses(after)) as post,
          Cadical195(bootstrap_with=clauses(omitted_104)) as minus):
        for w, sign in new.items():
            assert new[w ^ ALL_ORIGINAL] == 1 - sign
            wrong = 1 - sign
            on_input = pin(w)
            old_loser = state(pre, on_input + [lit(30, wrong)])
            winner = state(post, on_input + [lit(30, sign)])
            liberated = state(minus, on_input + [lit(30, wrong)])
            assert old_loser is not None and winner is not None and liberated is not None
            assert not post.solve(assumptions=on_input + [lit(30, wrong)])
            assert satisfies(old_loser, before) and satisfies(winner, after) and satisfies(liberated, omitted_104)
            assert len(set(val(liberated, checks[104]))) == 1 and len(set(val(old_loser, checks[198]))) == 1
            assert val(w, (5, 10, 11, 22)) == (str(wrong) * 2 + str(sign) * 2) and (w >> 2 & 1) != (w >> 21 & 1)
            rows.append({"original": f"0x{w:07x}", "source_holder": sign, "value_21": w >> 21 & 1,
                         "opposing_pre198_state": hex(old_loser), "surviving_198_state": hex(winner),
                         "restored_losing_state_without_104": hex(liberated)})
    return {"source_sha256": HISTORY_SHA, "input_census_sha256": CENSUS_SHA, "source_births": checks,
            "newly_settled_inputs": len(rows), "source_holder_equals_21": sum(r["source_holder"] == r["value_21"] for r in rows),
            "source_holder_differs_from_21": sum(r["source_holder"] != r["value_21"] for r in rows), "rows": rows}


if __name__ == "__main__":
    keep(OUT / "source.json", source_proof())
