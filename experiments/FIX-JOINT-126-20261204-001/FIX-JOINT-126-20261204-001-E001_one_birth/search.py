"""Search only the frozen ranked prefix of single held-pair offers from birth 1476."""

from collections import Counter
from hashlib import sha256
import importlib.util
from itertools import combinations, product
import json
from math import comb
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

from pysat.solvers import Minisat22, Solver

from search_fibres import equality_classes


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
OUT = ROOT / "artifacts" / TICKET / HERE.name / "search"
PREVIOUS = "RELEASE-SHARED-27-20261204-001"
SOURCE = ROOT / "artifacts" / PREVIOUS / (PREVIOUS + "-E001_endpoint_and_continuation") / "stream/followup.json"
SOURCE_SHA = "c3974655971c44566ab55394618161085b3f9a139b54730f3783c621421ec2e8"
GATE = ROOT / "experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births/growth.py"
TARGETS = (0x000affd, 0x7ff5002)
HOLDER, SIZE, BUDGET = 126, 577, 384
WORDS = tuple(map("".join, product("01", repeat=3)))


def keep(path, value):
    raw = json.dumps(value, indent=2).encode() + b"\n"
    if path.exists():
        if path.read_bytes() != raw:
            raise ValueError(f"Scientific replay differs from {path}")
    else:
        with path.open("xb") as file:
            file.write(raw)
    return sha256(raw).hexdigest()


def decode(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


def get_gate():
    spec = importlib.util.spec_from_file_location("saved_nae_gate", GATE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sort_key(triple):
    packed = ",".join(map(str, triple))
    return sha256(f"{TICKET}|{packed}".encode("ascii")).digest(), triple


def stratum(triple):
    if HOLDER in triple:
        return "C"
    return "B" if triple[0] < 27 else "A"


def menu(stage, fibres):
    pairs = {p for triple in stage for p in combinations(triple, 2)}
    written = set(stage)
    left, right = (row["class_of"] for row in fibres)
    kept = {label: [] for label in "ABC"}
    outcomes = Counter()
    for a, b in pairs:
        for c in range(SIZE):
            if c == a or c == b:
                continue
            if c < a:
                if (c, a) in pairs or (c, b) in pairs:
                    continue
                triple = (c, a, b)
            elif c < b:
                if (a, c) in pairs:
                    continue
                triple = (a, c, b)
            else:
                triple = (a, b, c)
            if triple in written:
                continue
            kill0 = left[a] == left[b] == left[c]
            kill1 = right[a] == right[b] == right[c]
            if kill0 == kill1:
                outcomes["both_disappear" if kill0 else "neither_disappears"] += 1
            else:
                killed = 0 if kill0 else 1
                outcomes[f"only_{killed}_disappears"] += 1
                kept[stratum(triple)].append((triple, killed))
    # Inclusion-exclusion on native held pairs independently establishes the full denominator.
    neighbours = [set() for _ in range(SIZE)]
    for a, b in pairs:
        neighbours[a].add(b)
        neighbours[b].add(a)
    wedges = sum(comb(len(row), 2) for row in neighbours)
    triangles = sum(len(neighbours[a] & neighbours[b]) for a, b in pairs) // 3
    old_total = len(pairs) * (SIZE - 2) - wedges + triangles - len(written)
    assert old_total == sum(outcomes.values())
    for values in kept.values():
        values.sort(key=lambda item: sort_key(item[0]))
    denom = {"old_unwritten_distinct": old_total, "fresh_distinct": len(pairs),
             "all_native_distinct": old_total + len(pairs), "native_held_pairs": len(pairs),
             "old_pair_third_channels_after_repeats_removed": len(pairs) * (SIZE - 2) - 3 * len(written),
             "held_pair_wedges": wedges, "held_pair_triangles": triangles,
             "fresh_cannot_fix_existing_input": len(pairs), "old_exact_screen": dict(outcomes),
             "passing_exact_screen_by_list": {label: len(items) for label, items in kept.items()}}
    return kept, pairs, denom


def turn_order(kept):
    for i in range(max(map(len, kept.values()), default=0)):
        for label in "ABC":
            if i < len(kept[label]):
                triple, bit = kept[label][i]
                yield label, i + 1, triple, bit


def stage_gate(growth, stage, old_states):
    """Keep the exact rejected word from the existing check without changing its solver."""
    failed = []

    class Recorder(Solver):
        def solve(self, assumptions=()):
            verdict = super().solve(assumptions=assumptions)
            if not verdict:
                failed.append(tuple(assumptions))
            return verdict

    counts = Counter()
    with patch.object(growth, "Solver", Recorder):
        reader = growth.ModelBank(304, states=old_states, prefix=len(stage) - 1)
        ok, _ = reader.check(stage, SIZE, counts)
    assert (ok and not failed) or (not ok and len(failed) == 1 and len(failed[0]) == 3)
    return ok, (failed[0] if failed else None), dict(counts)


def model(solver):
    return sum(1 << (lit - 1) for lit in solver.get_model() if 0 < lit <= SIZE)


def is_state(mask, stage):
    return all(len({(mask >> v) & 1 for v in t}) == 2 for t in stage)


def pinned_word(value, bit):
    return [*(v + 1 if (value >> v) & 1 else -v - 1 for v in range(27)), HOLDER + 1 if bit else -HOLDER - 1]


def three_words(solver, stage, triple, pins=()):
    states = {}
    for word in WORDS:
        fixed = [v + 1 if b == "1" else -v - 1 for v, b in zip(triple, word)]
        if solver.solve(assumptions=[*pins, *fixed]):
            mask = model(solver)
            assert is_state(mask, stage) and all(bool((mask >> (abs(p) - 1)) & 1) == (p > 0) for p in [*pins, *fixed])
            states[word] = hex(mask)
    return states


def knot_check():
    command = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", "A B c; -A -B -c",
               "--loops", "A", "B", "--contact", "c", "--erasure", "forgetting", "--json"]
    check = subprocess.run(command, cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT / "tools")},
                           capture_output=True, text=True, check=True)
    result = json.loads(check.stdout)
    assert result["is_knot"] and tuple(result["allowed"]) == WORDS[1:-1]
    return result


def winner(growth, stage, triple, bit, label, rank, within, pairs, gate_counts):
    after = [*stage, triple]
    with (Minisat22(bootstrap_with=list(growth.clauses(stage))) as pre,
          Minisat22(bootstrap_with=list(growth.clauses(after))) as post):
        raw = {"before": three_words(pre, stage, triple), "after": three_words(post, after, triple)}
        assert tuple(raw["before"]) == WORDS and tuple(raw["after"]) == WORDS[1:-1]
        conditional = {}
        for i, word in enumerate(TARGETS):
            killed = bit ^ i
            by_sign = {}
            for sign in (0, 1):
                pins = pinned_word(word, sign)
                old = three_words(pre, stage, triple, pins)
                new = three_words(post, after, triple, pins)
                assert old and bool(new) == (sign != killed) and set(new) == set(old) - {"000", "111"}
                by_sign[str(sign)] = {"before": old, "after": new}
            conditional[hex(word)] = {"killed_126": killed, "surviving_126": 1 - killed, "by_sign": by_sign}
    return {"source": str(SOURCE.relative_to(ROOT)), "source_sha256": SOURCE_SHA,
            "pre_stage_sha256": decode(stage), "post_stage_sha256": decode(after),
            "rank": rank, "list": label, "rank_within_list": within, "sort_hash": sort_key(triple)[0].hex(),
            "knot": triple, "sponsoring_pairs": [p for p in combinations(triple, 2) if p in pairs],
            "passes_unchanged_whole_stage_gate_before_and_after": True,
            "triple_universe_in_each_check": comb(SIZE, 3), "post_gate_queries": gate_counts,
            "raw_projection_states": raw, "canonical": knot_check(), "fixed_original_input_checks": conditional}


def run():
    raw = SOURCE.read_bytes()
    assert sha256(raw).hexdigest() == SOURCE_SHA
    data = json.loads(raw)
    stage = [tuple(t) for t in data["base"] + data["births"]]
    assert len(stage) == 1508 and {v for t in stage for v in t} == set(range(SIZE))
    assert TARGETS[1] == ((1 << 27) - 1) ^ TARGETS[0]
    growth = get_gate()
    before_counts = Counter()
    before_ok, old_states = growth.ModelBank(304).check(stage, SIZE, before_counts)
    assert before_ok and old_states is not None
    OUT.mkdir(parents=True, exist_ok=True)
    fibres = [equality_classes(stage, TARGETS[0], HOLDER, bit) for bit in (0, 1)]
    assert all(f["satisfiable"] for f in fibres)
    fibre_sha = keep(OUT / "classes.json", {"target_hex": hex(TARGETS[0]),
                                            "holder": HOLDER, "classifications_by_sign": fibres})
    kept, pairs, denom = menu(stage, fibres)
    limit = sum(map(len, kept.values()))
    rows = []
    selected = None
    with Minisat22(bootstrap_with=list(growth.clauses(stage))) as old:
        for rank, (label, within, triple, killed) in enumerate(turn_order(kept), 1):
            if rank > BUDGET:
                break
            after = [*stage, triple]
            ok, pins, counts = stage_gate(growth, after, old_states)
            result = {"rank": rank, "list": label, "within_list": within, "knot": triple,
                      "killed_at_first_target": killed, "gate_pass": ok}
            if ok:
                selected = winner(growth, stage, triple, killed, label, rank, within, pairs, counts)
                selected_sha = keep(OUT / "selection.json", selected)
                print("Sealed first legal candidate", rank, triple, selected_sha, flush=True)
                rows.append(result)
                break
            bad = tuple(abs(v) - 1 for v in pins)
            missing = "".join("1" if v > 0 else "0" for v in pins)
            assert (bad not in after or missing in WORDS[1:-1]) and old.solve(assumptions=pins)
            pre_witness = model(old)
            with Minisat22(bootstrap_with=list(growth.clauses(after))) as other_solver:
                assert not other_solver.solve(assumptions=pins)
            assert is_state(pre_witness, stage)
            result["gate_failure"] = {"triple": bad, "missing_required_word": missing, "written_after": bad in after,
                                      "pre_full_state_hex": hex(pre_witness)}
            rows.append(result)
    reached = Counter(r["list"] for r in rows)
    summary = {"source_sha256": SOURCE_SHA, "gate_source_sha256": sha256(GATE.read_bytes()).hexdigest(),
               "unchanged_1476_stage_gate": {"passed": before_ok, "queries": dict(before_counts)},
               "classes_sha256": fibre_sha, "menu": denom, "registered_gate_budget": BUDGET,
               "ranked_candidates": limit, "reached": len(rows), "remaining_untested": limit - len(rows),
               "reached_by_list": {s: reached[s] for s in "ABC"},
               "untested_by_list": {s: len(kept[s]) - reached[s] for s in "ABC"},
               "registered_checks": rows, "selection_sha256": selected_sha if selected else None,
               "stop_reason": "first legal candidate" if selected else ("exhausted" if len(rows) == limit else "registered budget")}
    keep(OUT / "summary.json", summary)
    return summary


if __name__ == "__main__":
    result = run()
    print("Reached", result["reached"], "of", result["ranked_candidates"], "filtered offers;", result["stop_reason"])
