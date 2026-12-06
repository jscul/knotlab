"""Independently re-read the issued tables and lift their complete witnesses."""

from argparse import ArgumentParser
from collections import Counter
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys

from pysat.solvers import Cadical195


ROOT = Path(__file__).resolve().parents[3]


def native_clauses(stage):
    return [[direction * (name + 1) for name in knot] for knot in stage for direction in (1, -1)]


def units(pairs):
    return [(name + 1) if value else -(name + 1) for name, value in pairs]


def satisfies(stage, state):
    value = int(state, 16) if isinstance(state, str) else state
    return all(len({value >> name & 1 for name in knot}) == 2 for knot in stage)


def lifted(state, comparator):
    pivot = comparator["preparation"]["private"][0]
    result = 0
    for bit in range(state.bit_length()):
        if state & 1 << bit:
            result |= 1 << (bit if bit < pivot else bit + 2)
    for new, source, flip in comparator["preparation"]["projection_lift"]:
        result |= ((result >> source & 1) ^ flip) << new
    return result


def clone_witness(row, arm, state):
    repaired = lifted(int(state, 16), row)
    assert satisfies(row["arms"][arm]["stage"], repaired)
    return repaired


def width_and_tables(base, witness):
    axes = witness["table"]["axes"]
    stages = tuple(base) + tuple(e["knot"] for e in witness["events"])
    alphabet = tuple("".join(map(str, w)) for w in product((0, 1), repeat=len(axes)))
    for roster, table in ((stages[:-1], "before"), (stages, "after")):
        with Cadical195(bootstrap_with=native_clauses(roster)) as board:
            actual = tuple(w for w in alphabet if board.solve(assumptions=units(zip(axes, map(int, w), strict=True))))
        assert tuple(witness["table"][table]) == actual
    missing = tuple(w for w in alphabet if w not in witness["table"]["after"])
    names = tuple(f"n{n}" for n in axes)
    small_cnf = "; ".join(" ".join("~" * int(bit) + n for bit, n in zip(w, names, strict=True)) for w in missing)
    raw = subprocess.check_output([sys.executable, "-B", "-m", "knotlab", "check", "--cnf", small_cnf,
                                   "--loops", *names[:-1], "--contact", names[-1], "--json"], cwd=ROOT,
                                  env={"PYTHONPATH": str(ROOT / "tools")})
    verdict = json.loads(raw)
    assert verdict["is_knot"] and verdict["minimum_width"] == len(axes)
    return verdict


def validate_primary(base, rows):
    intact = Counter()
    queries = 0
    for row in rows:
        originals = sorted(set(row["source_pair"]["left"]["feeds"][i][k] for i in (0, 1) for k in ("hidden", "measured"))
                           | set(row["source_pair"]["right"]["feeds"][i][k] for i in (0, 1) for k in ("hidden", "measured")))
        for signrow in row["signed"]:
            assumed = units(signrow["setting"])
            live = signrow["intact_context_originals"]
            with Cadical195(bootstrap_with=native_clauses(base)) as solver:
                assert solver.solve(assumptions=assumed) == bool(live)
            if signrow["sign"] == 1:
                intact[live] += 1
            queries += 1
            for cut in signrow["cuts"]:
                i = cut["lower_index"]
                clauses = native_clauses(base[:i] + base[i + 1:])
                opposite = 1 - signrow["sign"]
                clauses.append(units((v, opposite) for v in originals))
                with Cadical195(bootstrap_with=clauses) as solver:
                    assert solver.solve(assumptions=assumed) == bool(cut["at_least_one_output_can_reverse"]["count"])
                queries += 1
    return {"signed_sat_queries": queries, "cut_assignments_by_intact_original_count_per_sign": intact}


def validate_witness(base, witness):
    knot = width_and_tables(base, witness)
    native = witness["literal_histories"]["contexts"]
    older = witness["matched_histories"]["earlier_matched"]
    tops = witness["matched_histories"]["top_matched"]
    nested = witness["nested_top"]
    signed = []
    for row in witness["signed"]["signed"]:
        before_state = row["before_complete_state"]
        assert satisfies(native["intact"]["stage"][:-1], before_state)
        before_lift = clone_witness(tops["intact"], "neutral", before_state)
        supports = {"intact_paid_neutral": hex(before_lift), "cuts": {}}
        for check in (*row["earlier_close_cuts"], *row["lower_cuts"]):
            if "birth" in check:
                role, restore = f"close_{check['birth']}", check["same_original_restore"]
            else:
                role, restore = f"lower_{check['lower_index']}", check["restored"]
            assert satisfies(native[role]["stage"], restore)
            earlier_real = clone_witness(older[role], "neutral", restore)
            top_real = clone_witness(tops[role], "true", restore)
            nested_real = clone_witness(nested[role + "_neutral"], "true", hex(earlier_real))
            supports["cuts"][role] = {"literal": restore, "earlier_matched_neutral": hex(earlier_real),
                                      "matched_top_true": hex(top_real), "nested_top_true": hex(nested_real)}
        four_to_three = row["other_fixed_original_four_to_three"]
        for before, name in ((True, "before_output_pairs"), (False, "after_output_pairs")):
            stage = native["intact"]["stage"][:-1] if before else native["intact"]["stage"]
            for state in four_to_three[name].values():
                assert satisfies(stage, state)
                clone_witness(tops["intact"], "neutral" if before else "true", state)
        signed.append({"word": row["word"], "signed_paid_complete_states": supports})
    return {"knotlab": knot, "verified_signed_lifts": signed}


def main():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("composition", type=Path)
    args = ap.parse_args()
    blob = args.composition.read_bytes()
    output = json.loads(gzip.decompress(blob))
    lower = ROOT / output["bindings"]["lower"]["path"]
    assert sha256(lower.read_bytes()).hexdigest() == output["bindings"]["lower"]["sha256"]
    base = json.loads(lower.read_bytes())["base"]
    validation = {name: validate_witness(base, output[name]["witness"]) for name in ("overlap_six", "overlap_seven", "prepaid_next_size")}
    print(json.dumps({"composition_sha256": sha256(blob).hexdigest(), "primary": validate_primary(base, output["primary"]["rows"]),
                      "positive": validation}, indent=2))


if __name__ == "__main__":
    main()
