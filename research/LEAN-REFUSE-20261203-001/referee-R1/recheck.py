#!/usr/bin/env python3
"""Audit the Lean declarations and read the eight-law system by truth tables."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
LEAN = HERE.parents[2] / "publication/knotlab/lean"
KERNEL = LEAN / "RefusalKernel.lean"
STANDARD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
BIT_WORDS = tuple(product((0, 1), repeat=3))
LAWS = tuple((a, 2 + b, 4 + c) for a, b, c in BIT_WORDS)
LABELS = tuple("".join(map(str, word)) for word in BIT_WORDS)
DISTINCTIONS = ("A0", "A1", "B0", "B1", "C0", "C1")
STATES = tuple(product((0, 1), repeat=len(DISTINCTIONS)))
ALL = (1 << len(LAWS)) - 1
GATE_CONDITIONS = ("allowed", "native", "not_frozen", "no_tie", "no_extra_bond")


def lean_binary():
    owner, version = (LEAN / "lean-toolchain").read_text().strip().split(":")
    elan_home = Path(os.environ.get("ELAN_HOME", Path.home() / ".elan"))
    binary = elan_home / "toolchains" / f"{owner.replace('/', '--')}---{version}" / "bin/lean"
    if not binary.is_file():
        raise FileNotFoundError("The pinned Lean toolchain must already be installed")
    return binary


def source_code(source):
    """Remove line and nested block comments while retaining declaration boundaries."""
    tokens = re.compile(r'/\-|\-/|--|"(?:[^"\\]|\\.)*"|\n|.', re.DOTALL)
    depth = 0
    line_comment = False
    code = []
    for token in tokens.findall(source):
        if token == "\n":
            line_comment = False
            code.append(token)
        elif not line_comment:
            if token == "/-":
                depth += 1
                code.append(" ")
            elif token == "-/" and depth:
                depth -= 1
            elif not depth:
                if token == "--":
                    line_comment = True
                elif token.startswith('"'):
                    code.append(" ")
                else:
                    code.append(token)
    if depth:
        raise ValueError("Unclosed block comment")
    return "".join(code)


def forbidden_tokens(source):
    return sorted(set(re.findall(r"\b(?:sorry|admit|axiom|constant)\b", source_code(source))))


def include_axiom_probes(source, names):
    return source + "\n" + "\n".join(f"#print axioms RefusalKernel.{name}" for name in names) + "\n"


def parse_axioms(output):
    pattern = r"^'RefusalKernel\.(\w+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)$"
    return {
        name: sorted(axiom.strip() for axiom in names.split(",") if axiom.strip())
        for name, names in re.findall(pattern, output, flags=re.MULTILINE)
    }


def run_lean_audit(pilot):
    source = KERNEL.read_text()
    names = re.findall(r"^(?:private )?theorem\s+(\w+)\b", source_code(source), flags=re.MULTILINE)
    if not names or len(names) != len(set(names)) or forbidden_tokens(source):
        raise ValueError("Unexpected declaration syntax or an unchecked declaration in RefusalKernel")
    if pilot:
        names = ["self_forcing_refused_any"]
    binary = lean_binary()
    lean = [str(binary), "-j", "1", "-s", "32768"]

    with TemporaryDirectory(dir=HERE) as directory:
        scratch = Path(directory)
        env = dict(os.environ, TMPDIR=directory, OMP_NUM_THREADS="1", LEAN_NUM_THREADS="1",
                   PYTHONDONTWRITEBYTECODE="1")
        probe = scratch / "Probe.lean"
        probe.write_text(include_axiom_probes(source, names))
        checked = subprocess.run([*lean, str(probe)], cwd=LEAN, env=env, check=True,
                                 capture_output=True, text=True)
        axioms = parse_axioms(checked.stdout)
        used_axioms = {axiom for use in axioms.values() for axiom in use}
        if set(axioms) != set(names) or used_axioms - STANDARD_AXIOMS or "sorry" in checked.stdout + checked.stderr:
            raise AssertionError(checked.stdout + checked.stderr)
        evidence = {
            "file": KERNEL.relative_to(HERE.parents[2]).as_posix(),
            "sha256": sha256(KERNEL.read_bytes()).hexdigest(),
            "forbidden_source_tokens": forbidden_tokens(source),
            "theorem_count": len(axioms),
            "axioms_by_theorem": axioms,
        }
        if pilot:
            return evidence

        unchecked = "namespace RefusalKernel\ntheorem unchecked : False := by sorry\nend RefusalKernel\n"
        probe.write_text(include_axiom_probes(unchecked, ["unchecked"]))
        control = subprocess.run([*lean, str(probe)], cwd=LEAN, env=env, check=True,
                                 capture_output=True, text=True)
        if forbidden_tokens(unchecked) != ["sorry"] or parse_axioms(control.stdout) != {"unchecked": ["sorryAx"]}:
            raise AssertionError(control.stdout + control.stderr)
        evidence["unchecked_proof_control"] = {"source_token": "sorry", "kernel_axiom": "sorryAx"}

        # The registered checker invokes `lean` from PATH. Keep the same compiler settings.
        launcher = scratch / "lean"
        launcher.write_text(f"#!/bin/sh\nexec {shlex.join(lean)} \"$@\"\n")
        launcher.chmod(0o700)
        env["PATH"] = str(scratch) + os.pathsep + env["PATH"]
        registered = subprocess.run([sys.executable, "-B", "check.py"], cwd=LEAN, env=env,
                                    capture_output=True, text=True)
        if registered.returncode:
            raise AssertionError(registered.stdout + registered.stderr)
        evidence["registered_check"] = registered.stdout.splitlines()
    return evidence


def members(mask):
    return tuple(i for i in range(len(LAWS)) if mask & (1 << i))


def labels(mask):
    return [LABELS[i] for i in members(mask)]


def read_gate(mask):
    laws = {LAWS[i] for i in members(mask)}
    held = sorted({d for law in laws for d in law})
    allowed = [x for x in STATES if all(x[a] != x[b] or x[b] != x[c] for a, b, c in laws)]
    projections = {
        distinctions: {tuple(state[d] for d in distinctions) for state in allowed}
        for size in (1, 2, 3)
        for distinctions in combinations(held, size)
    }
    tied = {pair for pair in combinations(held, 2) if len(projections[pair]) != 4}
    hidden = {
        " ".join(DISTINCTIONS[d] for d in triple): sorted(
            "".join(map(str, word)) for word in set(BIT_WORDS) - projections[triple]
        )
        for triple in combinations(held, 3)
        if triple not in laws and tied.isdisjoint(combinations(triple, 2)) and len(projections[triple]) != 8
    }
    result = {
        "allowed": bool(allowed),
        "native": all(tied.isdisjoint(combinations(law, 2)) for law in laws),
        "not_frozen": all(len(projections[d,]) == 2 for d in held),
        "no_tie": not tied,
        "no_extra_bond": not hidden,
    }
    return {
        "kept": all(result.values()),
        "failed_conditions": [condition for condition, passed in result.items() if not passed],
        "allowed_words_on_six_distinctions": len(allowed),
        "held_distinction_count": len(held),
        "extra_bonds_and_missing_words": hidden,
    }


def deletion_controls(stages, deletion_count):
    controls = []
    for removed in combinations(range(len(LAWS)), deletion_count):
        mask = ALL ^ sum(1 << i for i in removed)
        common = set.intersection(*(set(LAWS[i]) for i in removed))
        controls.append({"omitted": [LABELS[i] for i in removed],
                         "omitted_laws_share": sorted(DISTINCTIONS[i] for i in common),
                         **stages[mask]})
    return controls


def grow(stages, founder, max_births):
    """Count ordered sequences of kept stages with unordered laws within a reading."""
    start = 1 << founder
    ways = {start: Counter({0: 1})}
    representative = {start: [start]}
    for mask, verdict in stages.items():
        if mask == start or mask & start == 0 or not verdict["kept"]:
            continue
        for count in range(1, max_births + 1):
            for drop in combinations(members(mask ^ start), count):
                previous = mask ^ sum(1 << i for i in drop)
                if previous in ways:
                    reachable = ways.setdefault(mask, Counter())
                    for readings, paths in ways[previous].items():
                        reachable[readings + 1] += paths
                    route = representative[previous]
                    if mask not in representative or len(route) + 1 < len(representative[mask]):
                        representative[mask] = [*route, mask]
    reached = Counter(mask.bit_count() for mask in ways)
    return {
        "founder": LABELS[founder],
        "distinct_kept_stages_reached_by_size": dict(sorted(reached.items())),
        "full_stage_paths_by_readings_after_founder": dict(sorted(ways.get(ALL, {}).items())),
        "witness_stages": [labels(mask) for mask in representative.get(ALL, [])],
    }


def count_stages(pilot):
    if pilot:
        masks = (0, 1, ALL ^ 129, ALL ^ 65, ALL ^ 17, ALL ^ 1, ALL)
        return [{"laws": labels(mask), **read_gate(mask)} for mask in masks]

    stages = {mask: read_gate(mask) for mask in range(ALL + 1)}
    census = []
    for size in range(len(LAWS) + 1):
        group = [verdict for mask, verdict in stages.items() if mask.bit_count() == size]
        kept = sum(verdict["kept"] for verdict in group)
        conditions = Counter(condition for verdict in group for condition in verdict["failed_conditions"])
        census.append({"size": size, "checked": len(group), "kept": kept, "refused": len(group) - kept,
                       "failure_counts": {condition: conditions[condition] for condition in GATE_CONDITIONS}})
    return {
        "law_order": LIST_LAWS,
        "census_by_size": census,
        "full_stage": stages[ALL],
        "one_omission": deletion_controls(stages, 1),
        "two_omissions": deletion_controls(stages, 2),
        "one_birth_per_reading": [grow(stages, founder, 1) for founder in range(len(LAWS))],
        "at_most_two_births_per_reading": [grow(stages, founder, 2) for founder in range(len(LAWS))],
    }


LIST_LAWS = {label: [DISTINCTIONS[d] for d in law] for label, law in zip(LABELS, LAWS, strict=True)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="read seven stages and probe one theorem")
    parser.add_argument("--only", choices=("counts", "lean"), help="run one part of the audit")
    args = parser.parse_args()
    evidence = {}
    if args.only != "lean":
        evidence["gate"] = count_stages(args.pilot)
    if args.only != "counts":
        evidence["lean"] = run_lean_audit(args.pilot)
    print(json.dumps(evidence, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
