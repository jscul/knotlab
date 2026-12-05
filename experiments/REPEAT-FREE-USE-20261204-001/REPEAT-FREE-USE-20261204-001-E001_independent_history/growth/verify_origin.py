"""Check the selected donor by enumerating its literal original assignments."""

import argparse
from collections import Counter
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / "artifacts" / HERE.parent.parent.name / HERE.parent.name / "growth"
REUSE = "REUSE-GROWN-20261203-001"
GATE = ROOT / "experiments" / REUSE / (REUSE + "-E001_free_births") / "growth.py"
PUBLISHED = ROOT / "research/PAIR-GROW-20261203-001/out/h2_P6_r0_pair_s_k0_R20_1.json"
LOW = (1 << 27) - 1


def file_ref(path):
    return {"path": str(path.relative_to(ROOT)), "sha256": sha256(path.read_bytes()).hexdigest()}


def table_word(word, names):
    return "".join(str((word >> i) & 1) for i in names)


def three_majorities(raw_group):
    return sum((((raw_group >> i) & 7).bit_count() >= 2) << (i // 3) for i in (0, 3, 6))


def upper_and_top(w):
    upper = sum(three_majorities((w >> i) & 511) << (i // 3) for i in (0, 9, 18))
    return upper, three_majorities(upper)


def equal(w, knot):
    a, b, c = knot
    return ((w >> a) & 1) == ((w >> b) & 1) == ((w >> c) & 1)


def enumerate_upper(laws):
    """Fix the first and third groups and enumerate every permitted middle group."""
    if any(not 0 <= a < 9 <= b < 18 <= c < 27 for a, b, c in laws):
        raise ValueError("expected the registered donors' tripartite name allocation")
    third = np.arange(512, dtype=np.uint16)
    zbits = [((third >> v) & 1).astype(bool) for v in range(9)]
    majority = [three_majorities(i) for i in range(512)]
    counts = Counter()
    for x in range(0, 512, 2):
        one = np.zeros(512, dtype=np.uint16)
        zero = np.zeros_like(one)
        for a, b, c in laws:
            middle = 1 << (b - 9)
            if (x >> a) & 1:
                zero[zbits[c - 18]] |= middle
            else:
                one[~zbits[c - 18]] |= middle
        for v in np.flatnonzero((one & zero) == 0):
            z = int(v)
            fixed = int(one[z])
            free = 511 ^ (fixed | int(zero[z]))
            subset = free
            while True:
                y = fixed | subset
                upper = majority[x] | (majority[y] << 3) | (majority[z] << 6)
                counts[upper] += 1
                counts[511 ^ upper] += 1
                if not subset:
                    break
                subset = (subset - 1) & free
    assert all(n == counts[511 ^ u] for u, n in counts.items())
    return counts


def read():
    path = OUT / "origin.json"
    src = json.loads(path.read_bytes())
    assert src["selected_index"] == 0 and src["selected_seed"] == 202612041000000
    assert len(src["attempts"]) == src["seeds_examined"] == 1 and src["passed"]
    selected = src["attempts"][0]
    base = tuple(map(tuple, src["base"]))
    grown = tuple(map(tuple, selected["record"]["knots list"]))
    upper = tuple(map(tuple, selected["upper"]))
    assert tuple(k for k in grown if k in base) == base and set().union(*base) == set(range(27))
    assert sha256(json.dumps(base, separators=(",", ":")).encode()).hexdigest() == src["base_sha256"]
    spec = spec_from_file_location("_donor_full_registered_word_gate", GATE)
    gate = module_from_spec(spec)
    spec.loader.exec_module(gate)
    stages = {}
    for label, laws, reading in (("before_thinning", grown, selected["grown_reading"]),
                                 ("retained", base, selected["thinned_reading"])):
        assert gate.faithful(laws)
        states = enumerate_upper(laws)
        assert sum(states.values()) == reading["raw_state_count"]
        allowed = {u for u in range(512) if not any(equal(u, law) for law in upper)}
        assert set(states) == allowed == {int(u, 16) for u, _, _ in reading["upper_lifts"]}
        for u, w, _ in reading["upper_lifts"]:
            w = int(w, 16)
            assert upper_and_top(w)[0] == int(u, 16) and not any(equal(w, law) for law in laws)
        tables = []
        for law, saved in zip(upper, reading["upper_words"], strict=True):
            words = sorted({table_word(u, law) for u in states})
            assert list(law) == saved["knot"] and words == sorted(k for k, w in saved["words"].items() if w is not None)
            tables.append(words)
        top = sorted({table_word(three_majorities(u), (0, 1, 2)) for u in states})
        assert top == sorted(k for k, w in reading["top_words"].items() if w is not None)
        stages[label] = {"knots": len(laws), "numeric_raw_states": sum(states.values()),
                         "upper_counts": dict(sorted(states.items())), "top_words": top,
                         "six_upper_knot_words": tables, "registered_whole_gate": True}

    removals = selected["thinned_reading"]["single_lower_removals"]
    assert len(removals) == len(base)
    for index, row in enumerate(removals):
        assert row["index"] == index and tuple(row["knot"]) == base[index]
        for sign, encoded in enumerate(row["top_equal_states"]):
            w = int(encoded, 16)
            assert 0 <= w <= LOW and upper_and_top(w)[1] == 7 * sign
            assert [j for j, law in enumerate(base) if equal(w, law)] == [index]
    degrees = sorted(Counter(v for law in base for v in law).values())
    distinct = []
    for row in selected["isomorphism"]:
        archive = ROOT / row["path"]
        assert file_ref(archive)["sha256"] == row["sha256"]
        old = json.loads(archive.read_bytes())["rows"][row["row"]]["thinned list"]
        old_degrees = sorted(Counter(v for law in old for v in law).values())
        assert old_degrees != degrees
        distinct.append({"seed": row["seed"], "row": row["row"], "old_degrees": old_degrees})
    return {"origin": file_ref(path), "base_sha256": src["base_sha256"], "first_eligible_seed_index": 0,
            "source": file_ref(Path(__file__)), "registered_gate_source": file_ref(GATE),
            "enumeration": "Fix name zero by complementation. For each first and third raw group enumerate every allowed middle group, counting each original and its complement separately.",
            "stages": stages, "signed_single_removal_witnesses_checked": 2 * len(removals),
            "current_degrees": degrees, "distinct_degree_sequences": distinct}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("calibrate", "issue", "verify"))
    args = parser.parse_args()
    if args.mode == "calibrate":
        old = json.loads(PUBLISHED.read_bytes())["rows"][0]
        count = sum(enumerate_upper(old["thinned list"]).values())
        assert count == 78230
        print(json.dumps({"archived_seed": 1, "archived_run": 0, "raw_states": count}))
    else:
        evidence = read()
        encoded = json.dumps(evidence, separators=(",", ":")).encode("ascii") + b"\n"
        path = OUT / "origin_verified.json"
        if args.mode == "issue" and not path.exists():
            with path.open("xb") as handle:
                handle.write(encoded)
        assert path.read_bytes() == encoded
        print(json.dumps({"verified": file_ref(path), "retained_states": evidence["stages"]["retained"]["numeric_raw_states"]}))
