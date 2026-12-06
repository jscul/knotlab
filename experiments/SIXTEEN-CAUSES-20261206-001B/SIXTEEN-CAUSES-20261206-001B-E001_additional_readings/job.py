"""Frozen additional readings on the 214 already paid upper histories."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import gzip
import json
from pathlib import Path
from subprocess import check_output
from time import perf_counter

from pysat.solvers import Cadical195, Glucose4

from views import History, before_absence, cnf, measure, pins, projection


ROOT = Path(__file__).resolve().parents[3]
SEAL = "edd8fecd9afb301f825a23a00181b6f4d63b2e16"
PREREG = Path("research/SIXTEEN-CAUSES-20261206-001B/preregistration.md")
OLD_SEAL = "a1d924f66ed025134d668843831dd7e9f6f01771"
PAID = Path("artifacts/GROWN-LOWER-SUPPLY-20261206-001D"
            "/GROWN-LOWER-SUPPLY-20261206-001D-E001_older_words/paid_native/rollup.json.gz")
PAID_SHA = "7beb5ff9badbe46d1844f0383803e3585b1dae7022094d55adf5c233fa995f2d"
WINNERS = ()
KNOWN_SHA = ""


def digest(data):
    return sha256(data).hexdigest()


def sealed(relative, commit):
    seen = check_output(["git", "show", f"{commit}:{relative}"], cwd=ROOT)
    assert seen == (ROOT / relative).read_bytes(), f"Changed sealed input {relative}"
    return seen


def read_gzip(path, sha):
    data = (ROOT / path).read_bytes()
    assert digest(data) == sha
    return json.loads(gzip.decompress(data))


def source():
    sealed(PREREG, SEAL)
    data = sealed(PAID, OLD_SEAL)
    assert digest(data) == PAID_SHA
    wins = json.loads(gzip.decompress(data))["wins"]
    assert len({row["case_id"] for row in wins}) == len(wins) == 214
    return tuple(wins)


def load_history(winner):
    replay = read_gzip(winner["receipt"], winner["receipt_sha256"])
    raw = replay["input_bindings"]["live_original_screen"]
    domain = read_gzip(raw["path"], raw["sha256"])
    assert replay["n"] == domain["n"] and replay["base_sha256"] == domain["base_sha256"] and replay["paid_top"]
    assert replay["results"][0]["case_id"] == winner["case_id"]
    return History(domain, replay), domain["base_source"]["physical_name_for_original_index"]


def known_audit(winners):
    outcomes = Counter()
    rows = []
    samples = []
    started = perf_counter()
    names = {"original_swaps": 0, "earlier_grown_swaps": 0, "enlargements": 0,
             "original_deletions": 0, "deleting_grown_h": 0}
    for i, ref in enumerate(winners):
        h, _ = load_history(ref)
        with Cadical195(bootstrap_with=cnf(h.before)) as pre, Cadical195(bootstrap_with=cnf(h.after)) as post:
            view = projection(post, h.first)
            assert "proper_refusal" not in view
            after = view["after_missing"]
            before = before_absence(pre, h.first, after)
            assert after == tuple(h.first_table["after_missing"]) and before == tuple(h.first_table["before_missing"])
        kind = (len(before) // 2, len(after) // 2)
        outcomes[kind] += 1
        counts = Counter(family for _, _, family, _ in h.swaps())
        names["original_swaps"] += counts["operative_original"] + counts["other_original"]
        names["earlier_grown_swaps"] += counts["older_grown"]
        names["enlargements"] += len(h.alternate)
        names["original_deletions"] += len(h.first) - 1
        names["deleting_grown_h"] += 1
        rows.append({"case_id": ref["case_id"], "width": len(h.first), "before_missing": before, "after_missing": after})
        if i == 0:
            extra = min(h.alternate)
            enlarged = (*sorted({*h.first[:-1], extra}), h.newest)
            word = before[0] if before else after[0]
            fixed = dict(zip(h.first, word, strict=True))
            with Glucose4(bootstrap_with=cnf(h.after)) as board:
                lost = tuple("".join(fixed.get(v, b) for v in enlarged) for b in "01")
                assert all(not board.solve(assumptions=pins(enlarged, w)) for w in lost)
                assert projection(board, h.first[1:])["after_missing"] == ()
            with Glucose4(bootstrap_with=cnf(h.before)) as board:
                assert projection(board, h.first[1:])["after_missing"] == ()
            samples.append({"case_id": ref["case_id"], "enlarged": enlarged, "missing": lost,
                            "deletion": h.first[1:], "full_both_times": True})
    assert outcomes == {(0, 1): 213, (1, 2): 1} and len(rows) == 214
    assert names == {"original_swaps": 156675, "earlier_grown_swaps": 31654, "enlargements": 17836,
                     "original_deletions": 2261, "deleting_grown_h": 214}
    return {"source_sha256": PAID_SHA, "design_seal": SEAL, "rows": rows, "menu_counts": names, "examples": samples,
            "first_versions": [[*source, n] for source, n in sorted(outcomes.items())],
            "elapsed_seconds": perf_counter() - started}


def setup(params):
    global WINNERS, KNOWN_SHA
    WINNERS = source()
    raw = Path(params["known_audit"]).read_bytes()
    KNOWN_SHA = digest(raw)
    assert KNOWN_SHA == params["known_sha256"]
    known = json.loads(raw)
    assert known["source_sha256"] == PAID_SHA and known["design_seal"] == SEAL
    assert tuple(r["case_id"] for r in known["rows"]) == tuple(r["case_id"] for r in WINNERS)
    assert known["first_versions"] == [[0, 1, 213], [1, 2, 1]]


def cases():
    for row in WINNERS:
        yield row["case_id"], row


def run(case_id, payload):
    assert case_id == payload["case_id"]
    started = perf_counter()
    history, names = load_history(payload)
    return measure(history) | {"source_sha256": payload["receipt_sha256"], "known_audit_sha256": KNOWN_SHA,
                               "original_name_map": names, "roster": payload["roster"],
                               "elapsed_seconds": perf_counter() - started}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--known-audit", required=True, type=Path)
    args = parser.parse_args()
    check = known_audit(source())
    with args.known_audit.open("x") as output:
        json.dump(check, output, separators=(",", ":"))
        output.write("\n")
    print(digest(args.known_audit.read_bytes()))
