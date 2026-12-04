"""Check whether the raw determining offers preserve the original input words."""

from itertools import combinations, product
import json
import os
import subprocess
import sys

from pysat.solvers import Glucose4

from census import HERE, OLDER, OUT, ROOT, TARGET, WEIGHTINGS, file_digest, nae, stored_stage


def mask(model):
    return sum(1 << (v - 1) for v in model if v > 0)


def allowed(state, knots):
    return all(len({(state >> v) & 1 for v in k}) == 2 for k in knots)


def read_state(solver, knots, pins):
    if not solver.solve(assumptions=pins):
        return None
    state = mask(solver.get_model())
    if not allowed(state, knots) or any(bool(state & (1 << (abs(x) - 1))) != (x > 0) for x in pins):
        raise AssertionError("solver model failed the raw replay")
    return hex(state)


def table(knots, ports):
    clauses = [c for k in knots for c in nae(tuple(v + 1 for v in k))]
    with Glucose4(bootstrap_with=clauses) as solver:
        return {
            "".join(map(str, bits)): read_state(solver, knots, [v + 1 if b else -v - 1 for v, b in zip(ports, bits)])
            for bits in product((0, 1), repeat=len(ports))
        }


def knotlab_read(projected):
    denied = [word for word, state in projected.items() if state is None]
    cnf = ";".join(" ".join(("~" if bit == "1" else "") + name for name, bit in zip("ABC", word))
                   for word in denied)
    command = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", cnf, "--loops", "A", "B",
               "--contact", "C", "--json"]
    env = dict(os.environ, PYTHONPATH=str(ROOT / "tools"))
    result = json.loads(subprocess.check_output(command, env=env, text=True))
    if set(result["allowed"]) != set(projected) - set(denied):
        raise ValueError("canonical checker differs from the exact post-offer projection")
    return result


def ambiguous_input_pair_values(laws, ports, width):
    # Disjoint raw copies, linked exactly on the original input names.
    clauses = [c for offset in (0, width) for k in laws for c in nae(tuple(v + offset + 1 for v in k))]
    for v in OLDER:
        left, right = v + 1, v + width + 1
        clauses.extend(((-left, right), (left, -right)))
    clauses.extend(((-TARGET - 1,), (width + TARGET + 1,)))
    result = {}
    with Glucose4(bootstrap_with=clauses) as solver:
        for bits in product((0, 1), repeat=2):
            word = "".join(map(str, bits))
            pins = [v + 1 if b else -v - 1 for v, b in zip(ports, bits)]
            result[word] = None
            if solver.solve(assumptions=pins):
                both = mask(solver.get_model())
                left, right = both & ((1 << width) - 1), both >> width
                if (not all(allowed(s, laws) for s in (left, right)) or (left ^ right) & ((1 << len(OLDER)) - 1)
                        or (left >> TARGET) & 1 or not (right >> TARGET) & 1
                        or tuple((left >> v) & 1 for v in ports) != bits):
                    raise AssertionError("invalid ambiguity witness")
                result[word] = [hex(left), hex(right)]
    return result


def outputs_on_words(knots, words):
    clauses = [c for k in knots for c in nae(tuple(v + 1 for v in k))]
    answers = {}
    with Glucose4(bootstrap_with=clauses) as solver:
        for label, encoded in words.items():
            input_mask = int(encoded, 16)
            pins = [v + 1 if input_mask & (1 << v) else -v - 1 for v in OLDER]
            answers[label] = {str(bit): read_state(solver, knots, [*pins, TARGET + 1 if bit else -TARGET - 1])
                              for bit in (0, 1)}
    return answers


def main():
    laws, width, _, _ = stored_stage("case-007")
    catalogue_file = OUT / "census.json"
    census = json.loads(catalogue_file.read_text())
    if tuple(map(tuple, census["stage"])) != laws:
        raise ValueError("primary census stage differs from the archives")
    all_held_pairs = {p for k in laws for p in combinations(k, 2)}
    rows = []
    for record in census["determinations"]:
        offer = tuple(record["offer"])
        gate = record["gate"]
        if gate["passes"] or not set(gate["missing_triple"]) <= set(OLDER):
            raise ValueError("this check requires the saved earlier-only refusal certificates")
        ports = tuple(gate["missing_triple"])
        modified = (*laws, offer)
        before = table(laws, ports)
        after = table(modified, ports)
        lost = {w: hex(int(s, 16) & ((1 << len(OLDER)) - 1))
                for w, s in before.items() if s is not None and after[w] is None}
        if gate["missing_word"] not in lost:
            raise AssertionError("the purported gate word did not disappear")
        by_output = table(modified, (TARGET,))
        if any(s is None for s in by_output.values()):
            raise AssertionError("a raw positive was constant or vacuous")
        earlier_pair = tuple(v for v in offer if v != TARGET)
        if len(earlier_pair) != 2 or not set(earlier_pair) <= set(OLDER):
            raise ValueError("the forced-value explanation requires two earlier names and the target")
        pair_table = ambiguous_input_pair_values(laws, earlier_pair, width)
        if {w for w, states in pair_table.items() if states} != {"00", "11"}:
            raise AssertionError("the proposed determining pair is unequal on an ambiguous input")
        old_outputs = outputs_on_words(laws, lost)
        new_outputs = outputs_on_words(modified, lost)
        for label, input_hex in lost.items():
            input_mask = int(input_hex, 16)
            a, b = ((input_mask >> v) & 1 for v in earlier_pair)
            if (a != b or {int(y) for y, s in old_outputs[label].items() if s} != {a}
                    or any(new_outputs[label].values())):
                raise AssertionError("a disappeared input had a different prior or later value")
        eligible_pairs = [p for p in combinations(offer, 2) if p in all_held_pairs]
        rows.append({"offer": offer, "earlier_ports": ports, "pre_allowed_states_hex": before,
                     "post_allowed_states_hex": after, "lost_patterns_with_an_explicit_92_bit_input_hex": lost,
                     "post_allowed_states_by_output": by_output, "full_pre200_input_support_preserved": False,
                     "knotlab_on_the_post_projection": knotlab_read(after), "earlier_pair_in_offer": earlier_pair,
                     "held_pairs_that_can_offer_this_triple": eligible_pairs,
                     "probability_per_raw_draw": {str(float(b)): str(b * len(eligible_pairs) / (len(all_held_pairs) * width))
                                                  for b in WEIGHTINGS},
                     "prior_ambiguous_twins_by_earlier_pair_values": pair_table,
                     "prior_models_at_lost_full_inputs_by_output": old_outputs,
                     "post_models_at_lost_full_inputs_by_output": new_outputs})
    result = {"stage_sha256": census["stage_sha256"], "census_sha256": file_digest(catalogue_file),
              "source_sha256": file_digest(HERE / "raw_support.py"), "older_name_order": OLDER, "rows": rows,
              "witness_encoding": "Bit i of each full state or input is the value of name i, starting at i=0.",
              "pointwise_explanation": "For an earlier input, if the offered earlier pair is unequal, both output values pass the new NAE. If the pair equals v,v, exactly output 1-v passes. Each previously ambiguous input has an equal pair, so survives with that forced output. Every disappeared earlier input was previously unambiguous with output v.",
              "limit": "A lost three-name pattern excludes each full earlier input with that pattern. The total count of lost 92-bit inputs is not measured."}
    destination = OUT / "raw_support.json"
    destination.write_text(json.dumps(result, indent=2) + "\n")
    print(destination.relative_to(ROOT))
    for row in rows:
        print(row["offer"], row["earlier_ports"], list(row["lost_patterns_with_an_explicit_92_bit_input_hex"]))


if __name__ == "__main__":
    main()
