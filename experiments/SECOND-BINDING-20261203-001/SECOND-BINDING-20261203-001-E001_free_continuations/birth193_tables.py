"""Read the exact effect of the 193rd birth on the five fixed inputs and on the original names."""
from itertools import product
import json
from pathlib import Path

from pysat.solvers import MinisatGH

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREDECESSOR = "REUSE-GROWN-20261203-001"
HISTORY = ROOT / "artifacts" / PREDECESSOR / (PREDECESSOR + "-E001_free_births") / "witness_grown.json"
DESTINATION = ROOT / "artifacts" / HERE.parent.name / HERE.name / "birth193" / "tables.json"
INPUTS = (4, 8, 13, 14, 16)
OUTPUT = 37
BIRTH = (43, 51, 64)
WORDS = ("000", "001", "010", "011", "100", "101", "110", "111")


def rules(knots, offset=0):
    for knot in knots:
        positive = tuple(n + 1 + offset for n in knot)
        yield positive
        yield tuple(-n for n in positive)


def pins(names, word):
    return [n + 1 if bit == "1" else -(n + 1) for n, bit in zip(names, word, strict=True)]


def bits(state, names):
    return "".join(str((state >> n) & 1) for n in names)


def get_state(model, size, offset=0):
    positive = set(model)
    return sum(1 << n for n in range(size) if n + 1 + offset in positive)


def valid(state, knots):
    return all(bits(state, knot) not in ("000", "111") for knot in knots)


def project(pre, post):
    size = 1 + max(n for knot in post for n in knot)
    rows = []
    with MinisatGH(bootstrap_with=rules(pre)) as old, MinisatGH(bootstrap_with=rules(post)) as new:
        for w in map("".join, product("01", repeat=len(INPUTS))):
            before, after, details, states = [], [], {}, {}
            for val in "01":
                p = pins(INPUTS, w) + pins((OUTPUT,), val)
                if old.solve(assumptions=p):
                    before.append(val)
                if new.solve(assumptions=p):
                    after.append(val)
                options = []
                for q in WORDS:
                    if old.solve(assumptions=p + pins(BIRTH, q)):
                        options.append(q)
                        key = "agreement" if q in ("000", "111") else "unequal"
                        state = get_state(old.get_model(), size)
                        assert valid(state, pre) and bits(state, INPUTS) == w and bits(state, (OUTPUT,)) == val
                        assert bits(state, BIRTH) == q
                        states.setdefault(val + "_" + key, hex(state))
                details[val] = options
            predicted = sorted(v for v, qs in details.items() if any(q not in ("000", "111") for q in qs))
            assert predicted == after
            if len(before) == 2 and len(after) == 1:
                discarded = next(v for v in before if v not in after)
                winning = after[0]
                pair = {"rejected_hex": states[discarded + "_agreement"],
                        "retained_hex": states[winning + "_unequal"]}
            else:
                pair = None
            rows.append({"inputs": w, "before": before, "after": after, "triple_words_before": details,
                         "opposite_outputs_on_same_input": pair})
    return rows


def shared_start(pre, post):
    size = 1 + max(n for knot in post for n in knot)
    shared = tuple(range(27))
    result = {}
    for tag, first, second in (("both_before", pre, pre), ("one_before_one_after", pre, post),
                               ("both_after", post, post)):
        with MinisatGH(bootstrap_with=[*rules(first), *rules(second, size)]) as solver:
            for n in shared:
                solver.add_clause((-(n + 1), size + n + 1))
                solver.add_clause((n + 1, -(size + n + 1)))
            if not solver.solve(assumptions=(-(OUTPUT + 1), size + OUTPUT + 1)):
                result[tag] = None
                continue
            model = solver.get_model()
            left, right = get_state(model, size), get_state(model, size, size)
            assert valid(left, first) and valid(right, second)
            assert bits(left, shared) == bits(right, shared) and bits(left, (OUTPUT,)) != bits(right, (OUTPUT,))
            result[tag] = {"left_hex": hex(left), "right_hex": hex(right),
                           "same_starting_values": bits(left, shared), "five_inputs": bits(left, INPUTS),
                           "left_193": bits(left, BIRTH), "right_193": bits(right, BIRTH)}
    assert result["both_before"] and result["both_after"] is None
    return result


def main():
    d = json.loads(HISTORY.read_text())
    base, births = tuple(map(tuple, d["base"])), tuple(map(tuple, d["births"]))
    assert births[192] == BIRTH and len(base) == 33
    pre = base + births[:192]
    post = pre + (BIRTH,)
    rows = project(pre, post)
    groups = {}
    for row in rows:
        key = f"{len(row['before'])}_to_{len(row['after'])}"
        groups.setdefault(key, []).append(row["inputs"])
    result = {"original_history": str(HISTORY.relative_to(ROOT)), "join": BIRTH, "input_names_in_order": INPUTS,
              "output_name": OUTPUT, "before_laws": len(pre), "after_laws": len(post),
              "inputs_by_number_of_allowed_outputs": groups,
              "states_agreeing_on_all_27_original_names_and_differing_on_37": shared_start(pre, post),
              "rows": rows}
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    DESTINATION.write_text(json.dumps(result, indent=2) + "\n")
    print({k: len(v) for k, v in groups.items()})
    print(result["states_agreeing_on_all_27_original_names_and_differing_on_37"])


if __name__ == "__main__":
    main()
