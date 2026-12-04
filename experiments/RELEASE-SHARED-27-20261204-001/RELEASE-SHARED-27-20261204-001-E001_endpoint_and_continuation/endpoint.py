"""Score the preregistered counterfactual offers, always against the same saved prefix."""

from collections import Counter, defaultdict
import gzip
from hashlib import sha256
import importlib.util
from itertools import combinations, product
import json
from math import comb
import os
from pathlib import Path
import subprocess
import sys

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "endpoint"
SOURCE_ID = "FOLLOW-HOLDER-126-20261204-001"
SOURCE = ROOT / "artifacts" / SOURCE_ID / (SOURCE_ID + "-E001_next_reading") / "growth/history.json"
SOURCE_SHA = "ca9c0afe2b35a5863daa1f0e220ac8347dcfe18c4c1316b323d3573dcd4e49f5"
GROWTH = ROOT / "experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births/growth.py"
REFEREE = ROOT / "experiments/SECOND-BINDING-20261203-001/SECOND-BINDING-20261203-001-E001_free_continuations/referee.py"
HOLDER, OMIT, FRESH = 126, 27, 356
ORIGINALS = tuple(range(27))
WORDS = tuple(map("".join, product("01", repeat=3)))
OLD_LIMIT_IF_FRESH_LEGAL = 48


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def keep(path, data, compressed=False):
    raw = json.dumps(data, indent=None if compressed else 2, separators=(",", ":") if compressed else None).encode() + b"\n"
    blob = gzip.compress(raw, mtime=0) if compressed else raw
    if path.exists():
        if path.read_bytes() != blob:
            raise ValueError(f"Replay differs from {path}")
    else:
        with path.open("xb") as output:
            output.write(blob)
    return sha256(blob).hexdigest()


def offers(stage):
    offered = defaultdict(set)
    held = {p for law in stage for p in combinations(law, 2)}
    written = set(stage)
    members = {v for law in stage for v in law}
    assert members == set(range(FRESH))
    for pair in held:
        if OMIT in pair:
            continue
        thirds = range(FRESH + 1) if HOLDER in pair else [HOLDER]
        for third in thirds:
            if third == OMIT or third in pair:
                continue
            knot = tuple(sorted((*pair, third)))
            if knot not in written:
                offered[knot].add(pair)
    # Independent enumeration over all pairs outside 27 and 126 checks completeness.
    spans = {}
    for a, b in combinations(sorted((members | {FRESH}) - {OMIT, HOLDER}), 2):
        knot = tuple(sorted((a, b, HOLDER)))
        sources = set(combinations(knot, 2)) & held
        if sources and knot not in written:
            spans[knot] = sources
    assert dict(offered) == spans
    return {knot: sorted(spans[knot]) for knot in sorted(spans)}


def state(solver):
    return sum(1 << (lit - 1) for lit in solver.get_model() if lit > 0)


def bit_word(mask, names):
    return "".join(str((mask >> v) & 1) for v in names)


def valid(mask, laws):
    return all(len(set(bit_word(mask, t))) == 2 for t in laws)


def projection(laws, triple, growth):
    realized = {}
    with Minisat22(bootstrap_with=list(growth.clauses(laws))) as solver:
        for word in WORDS:
            pins = [v + 1 if b == "1" else -v - 1 for v, b in zip(triple, word)]
            if solver.solve(assumptions=pins):
                witness = state(solver)
                assert valid(witness, laws) and bit_word(witness, triple) == word
                realized[word] = hex(witness)
    return realized


def input_rows(laws, growth, earlier=None):
    names = (*ORIGINALS, HOLDER)
    realized = set()
    with Minisat22(bootstrap_with=list(growth.clauses(laws))) as solver:
        if earlier is None:
            while solver.solve():
                witness = state(solver)
                code = (witness & ((1 << 27) - 1), (witness >> HOLDER) & 1)
                realized.add(code)
                solver.add_clause([-v - 1 if (witness >> v) & 1 else v + 1 for v in names])
        else:
            # One new law can only remove a prior (full original input, holder value) row.
            for original, holder_bit in sorted(earlier):
                pins = [v + 1 if (original >> v) & 1 else -v - 1 for v in ORIGINALS]
                pins.append(HOLDER + 1 if holder_bit else -HOLDER - 1)
                if solver.solve(assumptions=pins):
                    realized.add((original, holder_bit))
    return realized


def input_changes(before, after):
    old, new = defaultdict(set), defaultdict(set)
    for value, bit in before:
        old[value].add(bit)
    for value, bit in after:
        new[value].add(bit)
    categories = Counter()
    changed = []
    for value, pre in sorted(old.items()):
        post = new.get(value, set())
        assert post <= pre
        if post == pre:
            categories["both_still_open" if len(pre) == 2 else "unique_unchanged"] += 1
        else:
            label = ("previously_open_input_lost" if len(pre) == 2 else "previously_unique_input_lost") if not post else f"resolved_to_{next(iter(post))}"
            categories[label] += 1
            changed.append({"original_hex": hex(value), "before": sorted(pre), "after": sorted(post)})
    return {"before_inputs": len(old), "after_inputs": len(new), "before_signed_rows": len(before),
            "after_signed_rows": len(after), "previously_open_inputs": sum(len(bits) == 2 for bits in old.values()),
            "still_open_inputs": sum(len(bits) == 2 for bits in new.values()), "categories": dict(categories),
            "changed_originals": changed}


def opposition(laws, referee, growth):
    incident = [tuple(x for x in knot if x != HOLDER) for knot in laws if HOLDER in knot]
    clauses = list(growth.clauses(laws))
    for a, b in incident:
        clauses.extend(((a + 1, b + 1), (-a - 1, -b - 1)))
    with Minisat22(bootstrap_with=clauses) as solver:
        if solver.solve():
            left = state(solver) & ~(1 << HOLDER)
            states = (left, left | (1 << HOLDER))
        else:
            twin = referee.exact_twin(tuple(laws), ORIGINALS, HOLDER)
            if twin is None:
                return None
            states = tuple(int(w, 16) for w in twin)
    referee.verify_twin(tuple(laws), ORIGINALS, HOLDER, states)
    return {"states_hex": list(map(hex, states)), "common_original_hex": hex(states[0] & ((1 << 27) - 1)),
            "differ_only_on_126": states[0] ^ states[1] == 1 << HOLDER}


def canonical():
    cmd = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", "A B c; -A -B -c",
           "--loops", "A", "B", "--contact", "c", "--erasure", "forgetting", "--json"]
    checked = subprocess.run(cmd, cwd=ROOT, env=dict(os.environ, PYTHONPATH=str(ROOT / "tools")),
                             text=True, capture_output=True, check=True)
    result = json.loads(checked.stdout)
    assert result["is_knot"] and tuple(result["allowed"]) == WORDS[1:-1]
    return result


def one(stage, knot, sponsors, old_states, old_inputs, growth, referee):
    current = [*stage, knot]
    width = FRESH + int(FRESH in knot)
    counts = Counter()
    passed, _ = growth.ModelBank(304, states=old_states, prefix=len(stage)).check(current, width, counts)
    row = {"knot": knot, "sponsoring_pairs": sponsors, "fresh_third": FRESH in knot, "gate_pass": passed,
           "checked_against_875_only": True, "exact_gate_triples_in_stage": comb(width, 3),
           "gate_queries": dict(counts)}
    if not passed:
        independently = referee.endpoint_gate(tuple(current))
        assert not independently["passes"] and "triple" in independently
        bad = tuple(independently["triple"])
        word = "".join(map(str, independently["missing_word"]))
        before, after = projection(stage, bad, growth), projection(current, bad, growth)
        assert word in before and word not in after and (bad not in current or word in WORDS[1:-1])
        row["rejection"] = {"triple": bad, "written_after": bad in current, "required_missing_word": word,
                            "before_state_hex": before[word], "actual_after_words": list(after),
                            "source": "Independent full-stage scanner, then direct projection SAT."}
        return row
    pre, post = projection(stage, knot, growth), projection(current, knot, growth)
    assert tuple(pre) == WORDS and tuple(post) == WORDS[1:-1]
    row["port_states"] = {"before": pre, "after": post}
    new_inputs = input_rows(current, growth, old_inputs)
    row["input_changes"] = input_changes(old_inputs, new_inputs)
    row["opposite_126"] = opposition(current, referee, growth)
    assert bool(row["opposite_126"]) == bool(row["input_changes"]["still_open_inputs"])
    if FRESH in knot:
        assert new_inputs == old_inputs
    return row


def run():
    raw = SOURCE.read_bytes()
    assert sha256(raw).hexdigest() == SOURCE_SHA
    data = json.loads(raw)
    stage = [tuple(t) for t in data["base"] + data["births"]]
    assert len(stage) == 907 and len(data["births"]) == 875
    growth, referee = load(GROWTH), load(REFEREE)
    roster = offers(stage)
    fresh = [t for t in roster if FRESH in t]
    old = [t for t in roster if FRESH not in t]
    assert fresh == [(3, HOLDER, FRESH), (28, HOLDER, FRESH)]
    before_counts = Counter()
    passed, old_states = growth.ModelBank(304).check(stage, FRESH, before_counts)
    assert passed and old_states is not None
    old_inputs = input_rows(stage, growth)
    baseline = input_changes(old_inputs, old_inputs)
    assert baseline["before_inputs"] == 644 and baseline["previously_open_inputs"] == 230
    fresh_rows = [one(stage, t, roster[t], old_states, old_inputs, growth, referee) for t in fresh]
    any_fresh = any(row["gate_pass"] for row in fresh_rows)
    old_limit = OLD_LIMIT_IF_FRESH_LEGAL if any_fresh else len(old)
    old_rows = []
    for t in old[:old_limit]:
        row = one(stage, t, roster[t], old_states, old_inputs, growth, referee)
        old_rows.append(row)
        if row["gate_pass"]:
            break
    old_winner = next((r["knot"] for r in old_rows if r["gate_pass"]), None)
    roster_data = [{"knot": t, "fresh": FRESH in t, "sponsoring_pairs": p} for t, p in roster.items()]
    OUT.mkdir(parents=True, exist_ok=True)
    roster_sha = keep(OUT / "roster.json.gz", roster_data, compressed=True)
    witness = {"source": str(SOURCE.relative_to(ROOT)), "source_sha256": SOURCE_SHA,
               "gate_code_sha256": sha256(GROWTH.read_bytes()).hexdigest(), "canonical_six_word_check": canonical(),
               "old_stage": {"knots": len(stage), "distinct_names": FRESH, "gate_pass": passed,
                             "total_triples": comb(FRESH, 3), "gate_queries": dict(before_counts),
                             "starting_input_and_holder_projection": baseline},
               "roster": {"fresh": len(fresh), "old": len(old), "pair_channels_fresh": sum(len(roster[t]) for t in fresh),
                          "pair_channels_old": sum(len(roster[t]) for t in old), "file": "roster.json.gz",
                          "file_sha256": roster_sha},
               "fresh_iff": {"criterion": "A disjoint old pair co-written with both prospective old ports would forbid two mixed words on that pair and the fresh name.",
                             "only_possible_common_old_law_in_this_case": [3, 27, 28],
                             "that_law_is_written": (3, 27, 28) in stage},
               "fresh": fresh_rows, "old": old_rows, "old_limit_this_branch": old_limit,
               "old_actually_examined": len(old_rows), "old_unexamined": len(old) - len(old_rows),
               "first_legal_old": old_winner, "first_legal_old_lexicographic_rank": len(old_rows) if old_winner else None}
    assert all(row["gate_pass"] == ((3, 27, 28) not in stage) for row in fresh_rows)
    keep(OUT / "summary.json", witness)
    return witness


if __name__ == "__main__":
    data = run()
    print("Roster", data["roster"]["fresh"], "fresh,", data["roster"]["old"], "old.")
    print("First legal old", data["first_legal_old"], "at", data["first_legal_old_lexicographic_rank"])
