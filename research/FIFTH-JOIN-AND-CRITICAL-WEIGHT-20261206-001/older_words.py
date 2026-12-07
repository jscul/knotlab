"""Retrospective direct blockers on the already rejected 320-name fifth-level pairings."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import gzip
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EPIC = Path(__file__).resolve().parent.name
SOURCE = ROOT / "artifacts" / (EPIC + "D") / (EPIC + "D-E001_fifth_level") / "sources"


def load(path):
    with gzip.open(path, "rt") as stream:
        return json.load(stream)


def bits(names):
    return sum(1 << v for v in set(names))


def measure():
    geometry = SOURCE / "w100-n320-topology.json.gz"
    physical_pairs = SOURCE / "w100-n320-route-failures.json.gz"
    geo, failures = load(geometry), load(physical_pairs)
    assert sha256(geometry.read_bytes()).hexdigest() == failures["source_topology_sha256"]
    bank = ROOT / geo["original_bank"]["file"]
    assert sha256(bank.read_bytes()).hexdigest() == geo["original_bank"]["sha256"]
    knots = load(bank)["base"]
    physical = [bits(k) for k in knots]
    incident = defaultdict(list)
    for i, knot in enumerate(knots):
        for hidden in knot:
            incident[hidden].append((i, bits(set(knot) - {hidden})))
    crossings = []
    for hidden, local in incident.items():
        for (first, a), (second, b) in combinations(local, 2):
            if not (a & b):
                crossings.append((a | b, 1 << hidden, first, second))
    roles = geo["fourth_role_spellings"]
    axes = [bits(role["axes"]) for role in roles]
    classes = Counter()
    examples = {}
    for shared, i, j, known, _, _ in failures["rows"]:
        assert axes[i] & axes[j] == 1 << shared
        joint = axes[i] | axes[j]
        whole = [k for k, members in enumerate(physical) if joint & members == members]
        if whole:
            label = "older measured knot"
            data = {"physical_knot_indices_zero_based": whole, "example_knot": knots[whole[0]]}
        else:
            match = next(((h, a, b) for names, h, a, b in crossings if not joint & h and joint & names == names), None)
            if match is None:
                label, data = "neither direct certificate", {}
            else:
                hidden, first, second = match
                label = "hidden name forced both ways"
                data = {"hidden": hidden.bit_length()-1, "knots": [knots[first], knots[second]], "indices": [first, second]}
        classes[label] += 1
        row = {"shared": shared, "proposed_fourths": [i,j], "measured": joint.bit_count(), **data}
        examples.setdefault(label,row)
        if known:
            examples["includes_paid_fourth"] = row
    assert sum(classes.values()) == 32_051
    return {"population": "Saved 320-name fifth-level structural pairings, all already rejected by the registered directed test.",
            "retrospective": True, "counts": classes, "examples": examples,
            "source_pair_sha256": sha256(physical_pairs.read_bytes()).hexdigest(),
            "label_order": ["older measured knot", "hidden name forced both ways", "neither direct certificate"]}


if __name__ == "__main__":
    print(json.dumps(measure(), indent=2))
