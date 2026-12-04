"""Regenerate the frozen start without writing to its archive and check old controls."""

import argparse
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from itertools import product
import json
from random import Random

import numpy as np
from pysat.solvers import Glucose3

from core import (ALL3, NAE3, HERE, ROOT, Projection, canonical, compatible_reading,
                  gate_and_prefixes, imported, nae, pins, prior, private_panel, raw_knots,
                  reading_rows, reference_panel, shortest, stamp)


PAIR_GROW = ROOT / "research/PAIR-GROW-20261203-001"
SOURCE = PAIR_GROW / "out/h2_P6_r0_pair_s_k0_R20_1.json"
OLD_SOURCE = PAIR_GROW / "out/h2_P6_r0_pair_s_k0_R20_11.json"
EXPECTED = "ff6b0c5dd9c9243212b36334f589c06f2472e60db3eafce1d3ce85cd09bbd299"
BASE_SHA = "2795efbfb057d0114134922cd22abf74d2f4a32f8891be46deb3be906706e781"


def read(path):
    return json.loads(path.read_bytes())


def majority_names(first, n):
    """Truth-table constraints for consecutive three-place readings."""
    clauses = []
    for i in range(n):
        inputs = tuple(range(first + 3 * i, first + 3 * i + 3))
        output = first + 3 * n + i
        for word in ALL3:
            reading = int(word.count("1") >= 2)
            clauses.append(tuple(-p for p in pins(inputs + (output,), word + str(1 - reading))))
    return clauses


def upper_relations(base, prescribed):
    blocks = tuple(range(27, 36))
    groups = tuple(range(36, 39))
    guards = tuple(range(40, 40 + len(base)))
    emitted = [(-guard, *c) for guard, law in zip(guards, base, strict=True) for c in nae((law,))]
    wanted = sorted("".join(w) for w in product("01", repeat=9)
                    if all(len({w[x] for x in k}) == 2 for k in prescribed))
    clauses = majority_names(0, 9) + majority_names(27, 3) + emitted
    with Glucose3(bootstrap_with=clauses) as solver:
        block_words = sorted("".join(w) for w in product("01", repeat=9)
                             if solver.solve(assumptions=guards + pins(blocks, w)))
        top_words = tuple(w for w in ALL3 if solver.solve(assumptions=guards + pins(groups, w)))
        all_deletions = []
        for i in range(len(base)):
            kept = guards[:i] + (-guards[i],) + guards[i + 1:]
            if solver.solve(assumptions=kept + pins(groups, "000")):
                all_deletions.append(i)
    if block_words != wanted or top_words != NAE3 or all_deletions != list(range(len(base))):
        raise ValueError("The archived start fails its prescribed block readings or original top necessity")
    return {"prescribed_six": prescribed, "block_reading_words": len(block_words),
            "block_words_sha256": stamp(block_words), "top_words": top_words, "top_indispensable": all_deletions}


def regenerate():
    archived = SOURCE.read_bytes()
    doc = json.loads(archived)
    row = doc["rows"][0]
    original = raw_knots(row["thinned list"])
    if (sha256(archived).hexdigest() != EXPECTED or stamp(sorted(original)) != BASE_SHA or row["run"] != 0
            or not row["finished"] or doc["argv"] != ["2", "P6", "0", "pair", "s", "k0", "20", "3", "1"]):
        raise ValueError("The prescribed source or thinned start changed")
    code = PAIR_GROW / "pairgrow.py"
    algorithm = imported(code, "archived_seed_one_pair_grow")
    layers = algorithm.load_layers(2, "P6", 0)
    upper = tuple(layers[1])
    units = algorithm.components(upper)
    pools = [algorithm.unit_pool(unit, 2, "pair") for unit in units]
    upper_states = algorithm.A.nae_states(9, upper)
    engine = algorithm.Layer(2, upper, units, pools, "k0", upper_states)
    rng = Random(1)
    with redirect_stdout(StringIO()):
        grown, trace, finished, _ = algorithm.grow_layer(engine, rng, np.random.default_rng(1), "s", 20)
        thinned = algorithm.thin(engine, grown, rng, upper)
    if (not finished or list(map(list, grown)) != row["knots list"] or list(map(list, thinned)) != row["thinned list"]
            or trace != row["units"] or list(map(list, upper)) != doc["layers"]["1"] or SOURCE.read_bytes() != archived):
        raise ValueError("Seed one did not regenerate the exact ordered archived lists without overwriting")
    old = read(OLD_SOURCE)["rows"][0]["thinned list"]
    classes = read(PAIR_GROW / "out/iso_h2.json")["classes"]
    ids = [["out/" + name.name + "#0"] for name in (SOURCE, OLD_SOURCE)]
    if len(old) == len(original) or any(ids1 not in classes for ids1 in ids):
        raise ValueError("The two archived starts do not reproduce the distinct-class evidence")
    upper_check = upper_relations(original, tuple(tuple(k) for k in upper))
    return {"source": str(SOURCE.relative_to(ROOT)), "source_sha256": EXPECTED,
            "source_algorithm_sha256": sha256(code.read_bytes()).hexdigest(), "run": 0, "seed": 1,
            "unit_attempts": [cell["attempts"] for cell in trace],
            "grown_count": len(grown), "thinned_count": len(thinned), "prior_stream_11_count": len(old),
            "ordered_roster_sha256": stamp(original), "sorted_roster_sha256": BASE_SHA,
            "different_singleton_classes": ids, "upper": upper_check,
            "initial_gate": gate_and_prefixes(original, ())}


def chains():
    chain = ((0, 1, 5), (2, 5, 6), (3, 4, 6))
    disconnected = ((7, 8, 9),)
    with Projection(chain) as reader:
        distant = shortest(reader, (0, 4), named_five=(0, 1, 2, 3, 4))
        near = shortest(reader, (0, 2))
        screened = reader.table((0, 1, 2, 5))
    with Projection(chain + disconnected) as reader:
        free = shortest(reader, (0, 7), 5)
    wanted = {"00100", "11011"}
    actual = {"".join(w) for w in product("01", repeat=5)} - set(distant["bond"]["words"])
    if (distant["bond_distance"] != 4 or actual != wanted or near["bond_distance"] >= 4
            or free["kind"] != "bound only" or screened["kind"] != "screened"):
        raise ValueError("Known five-place minimum, nearer pair or screened/disconnected control failed")
    return {"five_place": distant, "nearer": near, "screened": screened, "disconnected": free}


def archived_binding():
    ref = prior()
    known = ref.load_witness("grown228")
    before = known["before"]
    base = known["lower"]
    births = known["births"][:227]
    holder = known["holder"]
    join = known["join"]
    private_archive = ref.ARCHIVE / "off_catalogue"
    fixed = read(private_archive / "grown228_paid_pair.json")
    support = tuple(fixed["support"])
    table = compatible_reading(reading_rows(before, support, holder))
    actual = reference_panel(base, births, join, support, holder, table)
    if (actual["before"] != ALL3 or actual["after"] != NAE3 or actual["deletions"] != 33
            or actual["indispensable"] != [3, 10, 22, 31, 32]):
        raise ValueError("The archived actual deletion panel did not reproduce")
    matched = next(x for x in read(private_archive / "panels.json")["cases"]["h0078"]["events"] if x["birth"] == 228)
    claimed = next(x for x in matched["panels"] if tuple(x["support"]) == support)
    releases = {int(i): {"state_hex": row["current_hex"], "support_word": row["support_word"]}
                for i, row in claimed["deletion_witnesses"].items()}
    if sorted(releases) != actual["indispensable"]:
        raise ValueError("One archived actual release is missing")
    retained = tuple(k for k in births if holder not in k)
    fresh_block = tuple(k for k in raw_knots(fixed["private_laws"]) if k not in base + retained)
    private_additions = retained + fresh_block + raw_knots(sorted(k) for k in fixed["paid_private_anchors"])
    private = private_panel(base, births, private_additions, join, support, holder, table, releases, strict_prefix=False)
    approved = {int(i): w for i, w in private["all_real_deletions_retained_before_private_join"].items()}
    if len(approved) != 5 or private["panel"]["indispensable"]:
        raise ValueError("The archived private pair did not preserve the five released assignments")
    try:
        private_panel(base, births, births, join, support, holder, table, releases, strict_prefix=False)
    except ValueError as error:
        bypass = str(error)
    else:
        raise ValueError("Wrong control replaced by the original growth was accepted")
    return {"holder": holder, "use": 228, "support": support, "actual": actual, "private": private,
            "declared_scope": "The old control used pre/post gates. The new design additionally checks every written diagnostic prefix.",
            "invalid_original_as_control_rejected": bypass, "canonical_actual": canonical(join, actual["after"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", action="store_true")
    parsed = parser.parse_args()
    receipt = {"regenerated_start": regenerate(), "spacing_controls": chains(), "historical_binding_control": archived_binding()}
    if parsed.record:
        (HERE / "calibration.json").write_text(json.dumps(receipt, indent=2) + "\n")
    start = receipt["regenerated_start"]
    old = receipt["historical_binding_control"]
    print(json.dumps({"source_sha256": start["source_sha256"], "raw_knots": start["thinned_count"],
                      "top_necessities": len(start["upper"]["top_indispensable"]),
                      "archived_actual_necessities": old["actual"]["indispensable"],
                      "archived_private_necessities": old["private"]["panel"]["indispensable"],
                      "chain_minimum": receipt["spacing_controls"]["five_place"]["bond_distance"]}, indent=2))


if __name__ == "__main__":
    main()
