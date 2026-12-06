"""Read the actual repeat's three values before and after each literal deletion."""

from hashlib import sha256
from itertools import chain, product
import json
from pathlib import Path
from subprocess import check_output

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STUDY = HERE.name
FAMILY = Path("artifacts") / STUDY / f"{STUDY}-E001_free"
SEALED = "70351455420c28a06ea1e0289e7e5de5a7c7c54c"
ORIGINALS = tuple(range(27))
WORDS = tuple("".join(v) for v in product("01", repeat=3))
MIXED = set(WORDS) - {"000", "111"}


def recorded(revision, path):
    return json.loads(check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT))


def pins(names, word):
    return [(name + 1) * (1 if bit == "1" else -1) for name, bit in zip(names, word, strict=True)]


def flip(word):
    return word.translate(str.maketrans("01", "10"))


def originals(stage, fixed, width):
    clauses = [[width, -width]]
    for law in stage:
        positive = [v + 1 for v in law]
        clauses.extend((positive, [-v for v in positive]))
    inputs = set()
    example = None
    with Minisat22(bootstrap_with=clauses) as solver:
        while solver.solve(assumptions=fixed):
            assignment = {v - 1 for v in solver.get_model() if v > 0}
            value = sum(1 << i for i in ORIGINALS if i in assignment)
            assert value not in inputs
            inputs.add(value)
            if example is None:
                example = hex(sum(1 << i for i in assignment))
            solver.add_clause([-(i + 1) if i in assignment else i + 1 for i in ORIGINALS])
    return inputs, example


def signature(values):
    # Distinct inputs can support more than one triple word, so compare their union.
    message = json.dumps(sorted(values), separators=(",", ":")).encode()
    return {"originals": len(values), "input_sha256": sha256(message).hexdigest()}


def read_cut(old, roles, repeat, width):
    result = {}
    for word in roles["Q_words"]:
        fixed = pins(roles["Q"], word)
        before, _ = originals(old, fixed, width)
        after, _ = originals(old + [repeat], fixed, width)
        cells = {}
        by_word = {}
        for triple in WORDS:
            members, state = originals(old, fixed + pins(repeat, triple), width)
            if members:
                by_word[triple] = members
                cells[triple] = {**signature(members), "example_state": state}
        assert set().union(*by_word.values()) == before
        assert set().union(*(v for k, v in by_word.items() if k in MIXED)) == after
        result[word] = {"before": signature(before), "after": signature(after), "triple_before": cells}
    small, large = roles["Q_words"]
    assert flip(small) == large
    left, right = result[small], result[large]
    assert {flip(w): v["originals"] for w, v in left["triple_before"].items()} == {
        w: v["originals"] for w, v in right["triple_before"].items()}
    return result


def read_case(label, base, births, marks):
    source = marks["M"]
    m, k, j = source["birth"], marks["K"]["birth"], source["J"]
    before = base + births[:k - 1]
    repeat = births[k - 1]
    width = 1 + max(chain.from_iterable(before + [repeat]))
    cuts = {"omit_first": len(base) + m - 1, "omit_introducing": len(base) + j - 1,
            "omit_lower": source["D_index"]}
    rows = {name: read_cut(before[:idx] + before[idx + 1:], source, repeat, width)
            for name, idx in cuts.items()}
    for side in rows["omit_first"].values():
        assert side["before"]["originals"] > 0 and side["after"]["originals"] == 0
    return {"case": label, "M": m, "K": k, "J": j, "D": base[source["D_index"]],
            "Q": source["Q"], "Q_words": source["Q_words"], "repeat": repeat, "cuts": rows}


def main():
    summary = recorded(SEALED, FAMILY / "summary.json")
    rows = []
    for group in summary["groups"]:
        if "K" not in group["marks"]:
            continue
        filename = f"group-{group['group']}.json"
        base = recorded(SEALED, FAMILY / "donors" / filename)["base"]
        births = recorded(SEALED, FAMILY / "repeat" / filename)["births"]
        marks = recorded(SEALED, FAMILY / "stops" / filename)["marks"]
        rows.append(read_case(f"registered group {group['group']}", base, births, marks))
    examples = json.loads((HERE / "source/calibration.json").read_bytes())["calibrations"]
    for item in examples:
        donor, tape = [recorded(v["seal"], v["path"]) for v in item["references"]]
        marks = {m["phase"]: m for m in item["marks"]}
        label = f"archived intermediate at {marks['N']['birth']}"
        rows.append(read_case(label, donor["base"], tape["births"], marks))
    return {"status": "post-run explanation on sealed physical prefixes",
            "data_seal": SEALED, "fresh_offers": 0, "cases": rows}


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
