"""Run the canonical knot checker on the exactly projected relations in the replay."""

import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATA = ROOT / "artifacts" / HERE.parent.name / HERE.name / "mechanism"


def check(names, excluded):
    labels = ["n" + str(v) for v in names]
    clauses = []
    for word in excluded:
        clauses.append(" ".join(("~" if bit == "1" else "") + name for name, bit in zip(labels, word, strict=True)))
    proc = subprocess.run([sys.executable, "-B", "-m", "knotlab", "check", "--cnf", ";".join(clauses),
                           "--loops", *labels[:-1], "--contact", labels[-1], "--json"], cwd=ROOT,
                          text=True, capture_output=True, check=True, env={**os.environ, "PYTHONPATH": str(ROOT / "tools")})
    result = json.loads(proc.stdout)
    expected = [format(i, f"0{len(names)}b") for i in range(2 ** len(names))]
    if not result["is_knot"] or result["allowed"] != [word for word in expected if word not in excluded]:
        raise ValueError("canonical checking of the projected relation failed")
    return {"names": names, "excluded": excluded, "allowed_count": len(result["allowed"]),
            **{v:result[v] for v in ("binding", "loss_on_erasure", "coexistence", "is_knot")}}


def main():
    sig = json.loads((DATA / "signature.json").read_bytes())["representative_projection"]
    parent = json.loads((DATA / "mechanism.json").read_bytes())["local_elimination"]
    intact = next(row for row in parent["deletions"] if row["omitted_birth"] is None)
    rec = {"five_place_before_after": [check(sig["name_order"], q["excluded_words"]) for q in sig["before_after"]],
           "six_parents_of_the_four_selected_laws": check(parent["parent_order"], intact["excluded_parent_words"]),
           "single_new_knot": check([55,60,74], ["000","111"])}
    (DATA / "canonical.json").write_text(json.dumps(rec,indent=2) + "\n")
    print("Canonical projected relations passed")


if __name__ == "__main__":
    main()
