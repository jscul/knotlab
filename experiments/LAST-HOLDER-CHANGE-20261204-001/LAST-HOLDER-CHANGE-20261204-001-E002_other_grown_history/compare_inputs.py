"""Find the comparable actual birth and repeat the fixed-original-input census."""

from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "inputs"
sys.path.append(str(HERE.parent / (HERE.parent.name + "-E001_determining_birth")))
from original_inputs import ORIGINALS, compute

STUDY = "REUSE-GROWN-20261203-001"
PREVIOUS = ROOT / "artifacts" / STUDY / (STUDY + "-E001_free_births")
SOURCE = PREVIOUS / "witness_grown.json"
EXPECTED = "21a8c7d8882aa33205f4cfe5c750def5518efbac52a4e6cc010717aef84e7751"
HOLDER = 37


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise ValueError("the preregistered comparison history differs")
    archive = json.loads(raw)
    base, births = archive["base"], archive["births"]
    if archive["cadence"] != 2 or archive["seed"] != 202612030078 or len(base) != 33:
        raise ValueError("wrong history or registered cadence")
    reader_path = ROOT / "research/FOUR-FROM-A-GROWN-LAYER-20261204-001/independent/core.py"
    spec = spec_from_file_location("replay_reading_disagreement", reader_path)
    core = module_from_spec(spec)
    spec.loader.exec_module(core)
    def opposing(step):
        return core.reading_disagreement(tuple(map(tuple, base + births[:step])), ORIGINALS, HOLDER)
    first = next(i for i, t in enumerate(births, 1) if HOLDER in t)
    lo, hi = first, min(archive["using_births_one_based"]) - 1
    if opposing(lo) is None or opposing(hi) is not None:
        raise ValueError("introduction and pre-use do not bracket a determining birth")
    while hi - lo > 1:
        middle = (lo + hi) // 2
        if opposing(middle) is None:
            hi = middle
        else:
            lo = middle
    states = opposing(lo)
    if states is None or opposing(hi) is not None:
        raise ValueError("first determining transition failed its bracket")
    paired = ((hi + 1) // 2) * 2
    if opposing(paired - 2) is None or opposing(paired) is not None:
        raise ValueError("registered pair endpoints disagree with first determination")
    OUT.mkdir(exist_ok=True, parents=True)
    summary = {"selection_sha256": EXPECTED, "holder": HOLDER, "introduced": first,
               "last_ambiguous": lo, "before_states": states, "determining_birth": hi,
               "joining": births[hi-1], "holder_is_in_new_knot": HOLDER in births[hi-1],
               "previous_registered_endpoint": paired - 2, "first_determined_registered_endpoint": paired}
    (OUT / "transition.json").write_text(json.dumps(summary, indent=2)+"\n")
    print(summary, flush=True)
    compute(base, base + births[:lo], HOLDER, births[hi-1], OUT, EXPECTED)


if __name__ == "__main__":
    main()
