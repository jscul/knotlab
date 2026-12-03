"""Replay the registered checker and inspect dependencies of every named tower theorem."""

import os
import re
import resource
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from time import monotonic


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
KERNELS = ROOT / "publication/knotlab/lean"
STANDARD = {"propext", "Quot.sound", "Classical.choice"}


def run(command, env, source=None):
    begin = monotonic()
    process = subprocess.run(
        command, cwd=KERNELS, env=env, input=source, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    )
    if process.returncode:
        raise RuntimeError(process.stdout)
    return process.stdout, monotonic() - begin


def inspect_theorems(source, env):
    names = re.findall(r"^theorem ([\w.]+)", source, re.MULTILINE)
    if not names or len(names) != len(set(names)):
        raise ValueError("Expected a nonempty list of distinct theorem names")
    if re.search(r"\b(?:sorry|admit|sorryAx|native_decide)\b|^(?:import|axiom)\s", source, re.MULTILINE):
        raise ValueError("Unexpected placeholder, import, axiom or native decision")
    probes = "".join(f"\n#print axioms TowerKernel.{name}" for name in names)
    output, duration = run(["lean", "--stdin"], env, source + probes + "\n")
    pattern = r"'TowerKernel\.([\w.]+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)"
    dependencies = {
        name: {item.strip() for item in axioms.split(",") if item.strip()}
        for name, axioms in re.findall(pattern, output)
    }
    if set(dependencies) != set(names) or "sorry" in output:
        raise ValueError(f"Incomplete or admitted proof: {set(names) ^ set(dependencies)}")
    used = set().union(*dependencies.values())
    if used - STANDARD:
        raise ValueError(f"Unexpected dependencies: {used - STANDARD}")
    print(f"{len(names)} distinct named theorems checked in {duration:.2f}s. Dependencies: {sorted(used)}")


def main():
    # The registered script calls lean on its PATH. Limit every one of its
    # compilations to one thread and keep all temporary sources in this folder.
    executable = shutil.which("lean")
    if executable is None:
        raise SystemExit("lean missing from PATH")
    resource.setrlimit(resource.RLIMIT_AS, (12 << 30, 12 << 30))
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    with tempfile.TemporaryDirectory(dir=HERE) as scratch:
        wrapper = Path(scratch) / "lean"
        wrapper.write_text(f'#!/bin/sh\nexec {shlex.quote(executable)} -j1 -M8500 "$@"\n')
        wrapper.chmod(0o700)
        env = {
            **os.environ, "PATH": scratch + os.pathsep + os.environ["PATH"],
            "TMPDIR": scratch, "PYTHONDONTWRITEBYTECODE": "1", "OMP_NUM_THREADS": "1",
        }
        pilot = (KERNELS / "ForgettingKernel.lean").read_text()
        _, duration = run(["lean", "--stdin"], env, pilot)
        print(f"Pilot, one short kernel: {duration:.2f}s", flush=True)
        tower = (KERNELS / "TowerKernel.lean").read_text()
        first_part = tower.split("/-! ## The gate on any stage", 1)[0]
        if first_part == tower:
            raise ValueError("Pilot source boundary missing")
        inspect_theorems(first_part + "\nend TowerKernel\n", env)
        output, duration = run([sys.executable, "check.py"], env)
        print(output, end="")
        print(f"Registered check: {duration:.2f}s", flush=True)
        inspect_theorems(tower, env)


if __name__ == "__main__":
    main()
