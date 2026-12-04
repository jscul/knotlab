"""Load the two archived height-2 starts. Run directly to verify them."""

from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
SOURCES = {
    "grown": "research/PAIR-GROW-20261203-001/out/h2_P6_r0_pair_s_k0_R20_11.json",
    "plain": "research/CHECK-ABOVE-20261203-001/out/k2_supplied.json",
}
ROW_INDEX = 0
RUN = 0
Knot = tuple[int, int, int]


def _source(name: str) -> tuple[bytes, list[Knot]]:
    data = (ROOT / SOURCES[name]).read_bytes()
    row = json.loads(data)["rows"][ROW_INDEX]
    if row["run"] != RUN:
        raise ValueError(f"{name} archive row {ROW_INDEX} does not identify run {RUN}")
    return data, [tuple(knot) for knot in row["thinned list"]]


def starts() -> dict[str, list[Knot]]:
    """Return independent copies of both knot lists in archived order."""
    return {name: _source(name)[1] for name in SOURCES}


def _reading_words(tower) -> set[str]:
    literals = tower.layers[1] + tower.top
    words = set()
    while tower.s.solve(assumptions=tower.sel):
        model = tower.s.get_model()
        bits = [int(model[literal - 1] > 0) for literal in literals]
        words.add("".join(map(str, bits)))
        tower.s.add_clause([-literal if bit else literal for bit, literal in zip(bits, literals)])
    return words


def _check() -> dict:
    # The archived reader adjusts import paths. Load it only in the verification CLI.
    import sys

    sys.path.insert(0, str(ROOT / "research/TIED-COPIES-20261203-001"))
    from tied import P6, Tower, faithful

    checks = {}
    expected_blocks = {
        "".join(bits)
        for bits in product("01", repeat=9)
        if all(len({bits[index] for index in knot}) == 2 for knot in P6)
    }
    expected_words = {
        word + "".join("1" if word[i:i + 3].count("1") >= 2 else "0" for i in range(0, 9, 3))
        for word in expected_blocks
    }
    for name in SOURCES:
        data, knots = _source(name)
        gate = faithful(knots, 27)
        tower = Tower(knots, 2, {1: P6})
        try:
            readings = tower.read()
            words = _reading_words(tower)
        finally:
            tower.s.delete()
        if len(set(knots)) != len(knots) or not gate or not readings["strict"]:
            raise ValueError(f"{name} contains duplicate knots or fails strictness or the registered gate")
        if words != expected_words:
            raise ValueError(f"{name} readings do not realise exactly the P6 states and their group majorities")
        checks[name] = {
            "source": SOURCES[name],
            "source_row_index": ROW_INDEX,
            "source_run": RUN,
            "source_sha256": sha256(data).hexdigest(),
            "knots_sha256": sha256(json.dumps(sorted(knots), separators=(",", ":")).encode()).hexdigest(),
            "registered_gate": gate,
            **readings,
        }

    all_triple_words = {"".join(bits) for bits in product("01", repeat=3)}
    signed_triples = []
    unrestricted = 0
    for indices in combinations(range(12), 3):
        present = {"".join(word[index] for index in indices) for word in expected_words}
        missing = sorted(all_triple_words - present)
        if not missing:
            unrestricted += 1
            continue
        if len(missing) != 2 or any(a == b for a, b in zip(*missing)):
            raise ValueError(f"Reading triple {indices} has a projected relation other than signed not-all-equal")
        signed_triples.append({"reading_indices": indices, "excluded_words": missing})

    return {
        "starts": checks,
        "knots_sha256_encoding": "Lexicographically sorted knots, compact UTF-8 JSON",
        "reading_order": "0–8 are consecutive three-member block majorities. 9–11 are majorities of each group's three block readings.",
        "joint_reading_words": len(expected_words),
        "joint_reading_words_sha256": sha256("\n".join(sorted(expected_words)).encode()).hexdigest(),
        "unrestricted_reading_triples": unrestricted,
        "signed_not_all_equal_reading_triples": signed_triples,
    }


if __name__ == "__main__":
    print(json.dumps(_check(), indent=2))
