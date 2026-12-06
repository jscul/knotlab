"""Recompute the witnessed tables from physical histories, then run the public KnotLab CLI."""

import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

from pysat.solvers import Minisat22


ROOT = Path(__file__).resolve().parents[2]
EPIC = Path(__file__).resolve().parent.name
DATA = ROOT / "artifacts" / (EPIC + "D") / (EPIC + "D-E001_older_words")
PRIMARY = (
    ("stream-0-51", 48006, 113019),
    ("stream-2-thinned", 232665, 562068),
    ("stream-0-thinned", 672635, 2227288),
)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def missing(stage, axes):
    clauses = [[sign * (v + 1) for v in k] for k in stage for sign in (1, -1)]
    absent = []
    with Minisat22(bootstrap_with=clauses) as board:
        for word in range(1 << len(axes)):
            letters = format(word, "0%db" % len(axes))
            assumptions = [(v + 1) * (1 if b == "1" else -1) for v, b in zip(axes, letters, strict=True)]
            if not board.solve(assumptions=assumptions):
                absent.append(letters)
    return absent


def actual_tape(base, n, proposals):
    stage = list(base)
    for payer, third, fresh in proposals:
        assert any(set(payer) <= set(row) for row in stage)
        row = sorted([*payer, third])
        assert (third == n if fresh else third < n) and row not in stage
        n += int(fresh)
        stage.append(row)
    return stage


def verify(roster, a, b, subdir="paid_native", require_full_before=True):
    source = DATA / f"sample_distance_{roster}-full-{a}-{b}.json.gz"
    record = DATA / subdir / f"{roster}-{a}-{b}.json.gz"
    origin, paid = read(source), read(record)
    first, = origin["passing_candidates"]
    result, = paid["results"]
    witness = result["top"]["winner"]
    assert paid["paid_top"] and witness["independent"]["passes"] and witness["paid"]["passes"]
    tape, axes = (witness["proposal"][key] for key in ("tape", "axes"))
    n, base = origin["n"], origin["base"]
    stage = actual_tape(base, n, tape)
    before, after = missing(stage[:-1], axes), missing(stage, axes)
    newly_missing = sorted(set(after) - set(before))
    assert set(before) <= set(after) and (not require_full_before or not before)
    assert newly_missing == sorted(witness["proposal"]["losses"])
    assert len(newly_missing) == 2 and all(i != j for i, j in zip(*newly_missing, strict=True))
    birth_controls = witness["raw"]["interventions"]
    old_cuts = sorted(x for x,y in birth_controls.values() if x is not None and y is None)
    parent_cuts = sorted(y for x,y in birth_controls.values() if y is not None and x is None)
    assert len(set(old_cuts)) == 8 and len(parent_cuts) == 2
    for signed in witness["raw"]["signs"]:
        sign = signed["word"]
        assert signed["distinct_fixed_original_four_to_three"]["passes"]
        same = (1 << n) - 1
        assert all((int(signed[k],16) & same) == int(signed["original"],16) for k in ("before", "after_sibling"))
        for label,(old,age) in birth_controls.items():
            state = int(signed["cuts"][label]["crossed"],16)
            index = old if old is not None else len(base)+age-1
            obstructed = [i for i,row in enumerate(stage) if len({(state >> v)&1 for v in row}) == 1]
            assert obstructed == [index] and "".join(str(state >> v & 1) for v in axes) == sign
    population = read(DATA / f"sample_distance_{roster}-at-8000000.json.gz")
    selected = next(q for q in population["signed_draws"] if q["variant_indices"] == [a,b])
    labels = origin["base_source"]["physical_name_for_original_index"]
    def physical(i):
        return labels[i] if i < n else max(labels)+1+i-n
    orig = ROOT / "artifacts" / (EPIC+"B") / (EPIC+"B-E001_size_and_supply") / f"growth-{origin['stream']}.json"
    assert sha(orig) == origin["base_source"]["sha256"]
    physical_axes = [physical(v) for v in axes]
    variables = ["v"+str(v) for v in physical_axes]
    clauses = [" ".join(("-" if b == "1" else "") + v for v,b in zip(variables,word,strict=True)) for word in after]
    env = dict(os.environ, PYTHONPATH=str(ROOT/"tools"))
    command = [sys.executable,"-B","-m","knotlab","check","--cnf",";".join(clauses),"--loops",*variables[:-1],"--contact",variables[-1],"--json"]
    canonical = json.loads(subprocess.check_output(command,env=env,cwd=ROOT))
    allowed = canonical.pop("allowed")
    assert len(allowed) == (1 << len(axes))-len(after) and not set(after).intersection(allowed)
    assert canonical["is_knot"] and canonical["minimum_width"] == len(axes)
    paid_groups = {k:len(witness["paid"][k]) for k in ("literal","final_forks","earlier_forks","nested_forks")}
    return {"lower_size":n,"history":roster,"growth_seed":origin["base_source"]["seed"],"lower_retained_knots":len(base),
            "source_family":first["family"],"role_draw":selected["draw"],"original_sources":old_cuts,
            "eight_original_knots":[[physical(v) for v in base[i]] for i in old_cuts],"shared_original":physical(first["shared_public"][0]),
            "hidden_roles":[list(map(physical,names)) for names in selected["hidden_roles"]],
            "steps":selected["profile"],"steps_without_shared_original":selected["profile_avoiding_shared_name"],
            "minimum_steps":selected["steps"],"minimum_without_shared_original":selected["steps_avoiding_shared_name"],
            "parent_widths":[len(p["axes"]) for p in witness["proposal"]["parents"]],"parent_closings":parent_cuts,
            "births":[{"held":[physical(v) for v in pair],"third":physical(v),"fresh":fresh} for pair,v,fresh in tape],
            "measured":physical_axes,"before":(1<<len(axes))-len(before),"after":len(allowed),"lost":newly_missing,"paid_controls":paid_groups,
            "decoded_comparisons":witness["paid"]["decoded_table_comparisons"],"canonical":canonical,
            "source_sha256":{str(p.relative_to(ROOT)):sha(p) for p in (orig,source,record)}}


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    entries=[verify(*x) for x in PRIMARY]
    args.output.write_text(json.dumps(entries,indent=2)+"\n")
    for row in entries:
        print(row["lower_size"],len(row["births"]),row["before"],row["after"],row["minimum_steps"],row["canonical"]["is_knot"])
