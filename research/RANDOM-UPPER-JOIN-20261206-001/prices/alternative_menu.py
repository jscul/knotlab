"""Check all present thirds on each registered old payer against the entire physical stage."""

from argparse import ArgumentParser
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import gzip
import json
from pathlib import Path
import resource
import sys
from time import perf_counter

from price import HERE, ROOT, menu, read, sources


sys.path.insert(0, str(ROOT / "research/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001/paid_cost"))
import fast_ternary as gate

AMBIENT = ROOT / "research/ALMOST-SURE-JOIN-SUPPLY-20261206-001/ambient/actual_three_full.json.gz"
AMBIENT_SHA = "7c6ac52c1614ad5d60641974c7bbf040b4599b8599e1164d51afeafc9c4a5e65"
AGES = {47: (4, 8, 10), 139: (4, 8, 10, 14, 18, 20, 22)}


def stages(size):
    if size == 47:
        base, tape = sources()
        cover = ()
    else:
        assert sha256(AMBIENT.read_bytes()).hexdigest() == AMBIENT_SHA
        data = read(AMBIENT)
        base, tape = tuple(map(tuple, data["lower"])), data["physical_upper"]
        cover = tuple(int(s, 16) for s in data["terminal_direct_cover"]["full_states_hex"])
    stage = list(base)
    for age, (pair, third, fresh) in enumerate(tape, 1):
        if not fresh:
            assert age in AGES[size]
            yield age, tuple(stage), tuple(sorted(pair)), third, cover
        stage.append(tuple(sorted((*pair, third))))


def gate_at(stage, knot, inherited):
    no = len(gate.TRACE)
    result, models = gate.exact_gate((*stage, knot), inherited)
    assert len(gate.TRACE) == no + 1
    gate.TRACE.pop()
    return result, models


def split_menu(size, age, stage, payer, intended, cover):
    names, pairs, fresh_pairs = menu(stage)
    n = len(names)
    assert names == set(range(n)) and payer in pairs
    donors = [i for i, q in enumerate(stage) if set(payer) <= set(q)]
    excluded = {z: "payer_endpoint" for z in payer}
    for i in donors:
        third, = set(stage[i]) - set(payer)
        excluded[third] = "previously_written"
    base, first_models = gate.exact_gate(stage, cover)
    gate.TRACE.pop()
    assert base["passes"]
    start = perf_counter()
    passed, refused, pool = [], {}, set()
    for z in range(n):
        if z in excluded:
            continue
        knot = tuple(sorted((*payer, z)))
        result, models = gate_at(stage, knot, first_models)
        if result["passes"]:
            passed.append(z)
            pool.update(models)
        else:
            refused[z] = {"triple": result["triple"], "missing_word": result["word"]}
    assert intended in passed
    fresh, fresh_models = gate_at(stage, (*payer, n), ())
    assert fresh["passes"] == (payer in fresh_pairs)
    if fresh["passes"]:
        assert len(fresh_models)
    other = [z for z in passed if z != intended]
    assert len(other) + len(refused) + len(excluded) + 1 == n
    row = {
        "lower_names": size, "age": age, "current_names": n, "current_knots": len(stage),
        "stage_sha256": sha256(json.dumps(stage, separators=(",", ":")).encode()).hexdigest(),
        "designated_payer": payer, "prior_payer_holders_zero_based": donors,
        "prior_payer_holder_knots": [stage[i] for i in donors], "intended_old_third": intended,
        "intended_knot": sorted((*payer, intended)),
        "other_legal_old_thirds": other, "L": len(other), "L_over_n": str(Fraction(len(other), n)),
        "other_legal_same_payer_raw_mass": str(Fraction(9 * len(other), 10 * n * len(pairs))),
        "syntax_excluded": excluded, "gate_refused_old_thirds": refused,
        "fresh_alternative_legal": fresh["passes"], "fresh_alternative_name": n,
        "fresh_spelling_raw_mass": str(Fraction(1, 10 * len(pairs))),
        "held_pairs": len(pairs), "union_of_legal_old_full_models": len(pool),
        "seconds": perf_counter() - start,
    }
    proof = {"legal_old_full_states": sorted(map(hex, pool)),
             "fresh_full_states": [hex(s) for s in fresh_models] if fresh["passes"] else []}
    return row, proof


def atom(path, value):
    encoded = (json.dumps(value, separators=(",", ":")) + "\n").encode()
    temp = path.with_name(path.name + ".part")
    temp.write_bytes(gzip.compress(encoded, mtime=0) if path.suffix == ".gz" else encoded)
    temp.replace(path)


def main():
    parser = ArgumentParser()
    parser.add_argument("action", choices=["pilot", "panel"])
    parser.add_argument("size", choices=(47, 139), type=int)
    args = parser.parse_args()
    start = perf_counter()
    if args.action == "pilot":
        age, stage, payer, z, cover = next(stages(args.size))
        result, states = gate_at(stage, tuple(sorted((*payer, z))), cover)
        assert result["passes"] and states
        print(f"Known lawful {args.size}-name source, age {age}: direct whole gate, "
              f"{len(states)} full states, {perf_counter()-start:.4f}s incl. setup", flush=True)
        return
    rows, proofs = [], {}
    for age, stage, payer, third, cover in stages(args.size):
        row, proof = split_menu(args.size, age, stage, payer, third, cover)
        rows.append(row)
        proofs[str(age)] = proof
        atom(HERE / f"alternative_{args.size}.json", rows)
        print(args.size, age, row["current_names"], row["L"], row["seconds"], flush=True)
    atom(HERE / f"alternative_witnesses_{args.size}.json.gz", proofs)
    other = 139 if args.size == 47 else 47
    other_path = HERE / f"alternative_{other}.json"
    if other_path.exists():
        other_rows = read(other_path)
        if len(other_rows) == len(AGES[other]):
            together = sorted((*rows, *other_rows), key=lambda r: (r["lower_names"], r["age"]))
            atom(HERE / "alternative_menu.json", {"source_139_sha256": AMBIENT_SHA, "rows": together})
    print(f"Completed {args.size} in {perf_counter()-start:.4f}s, "
          f"peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss} KiB", flush=True)


if __name__ == "__main__":
    main()
