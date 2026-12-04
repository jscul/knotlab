"""Connect the second determining birth to its already controlled later use of the same holder."""

import gzip
from hashlib import sha256
from itertools import product
import json

from pysat.solvers import Minisat22

from compare_inputs import EXPECTED, HOLDER, ORIGINALS, OUT, PREVIOUS, SOURCE
from original_inputs import MIXED, clauses_for, two_signs


def reduced_table(laws, support):
    result = {}
    with Minisat22(bootstrap_with=clauses_for(laws)) as solver:
        for word in product((0, 1), repeat=len(support)):
            pins = [v + 1 if bit else -(v + 1) for v, bit in zip(support, word, strict=True)]
            signs = sum(1 << i for i, literal in enumerate((-HOLDER - 1, HOLDER + 1))
                        if solver.solve(assumptions=pins + [literal]))
            if signs:
                result["".join(map(str, word))] = signs
    return result


def main():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise ValueError("the recorded history differs")
    history = json.loads(raw)
    control_path = PREVIOUS / "off_catalogue/grown228_paid_pair.json"
    control = json.loads(control_path.read_bytes())
    support = control["support"]
    base, births = history["base"], history["births"]
    if control["births_sha256"] != history["births_sha256"] or control["output"] != HOLDER or control["birth"] != 228:
        raise ValueError("the later intervention belongs to a different history or holder")
    stored = json.loads(gzip.decompress((OUT / "words.json.gz").read_bytes()))
    early = {word: two_signs((zero, one), MIXED) for word, zero, one in stored}
    if not all(mask in (1, 2) for mask in early.values()):
        raise ValueError("expected a single surviving value on each original input")
    steps = {}
    for step in (192, 193, 194, 227, 228):
        laws = base + births[:step]
        short = reduced_table(laws, support)
        steps[step] = {"five_inputs_possible": len(short), "five_inputs_ambiguous": sum(v == 3 for v in short.values()),
                       "reduced_table": short}
        if step >= 193:
            allowed = 0
            with Minisat22(bootstrap_with=clauses_for(laws)) as solver:
                for word, early_mask in early.items():
                    pins = [v + 1 if (word >> v) & 1 else -(v + 1) for v in ORIGINALS]
                    later_mask = sum(1 << i for i, sign in enumerate((-HOLDER-1, HOLDER+1))
                                     if solver.solve(assumptions=pins+[sign]))
                    if later_mask not in (0, early_mask):
                        raise ValueError("the stored holder changed its earlier reading")
                    allowed += int(bool(later_mask))
            steps[step]["full_original_words"] = allowed
    evidence = {"case": control["case"], "seed": history["seed"], "holder": HOLDER,
                "source_sha256": EXPECTED, "prior_control_sha256": sha256(control_path.read_bytes()).hexdigest(),
                "determining_birth": 193, "later_controlled_birth": 228, "later_knot": births[227],
                "paid_private_control_support": support, "stages": steps,
                "meaning": "The full 27-input domain at birth 193 and the fixed five-input reading measured around the later free join are checked separately."}
    (OUT / "later_use.json").write_text(json.dumps(evidence, indent=2)+"\n")
    print([(k, v["five_inputs_possible"], v["five_inputs_ambiguous"], v.get("full_original_words"))
           for k, v in steps.items()])


if __name__ == "__main__":
    main()
