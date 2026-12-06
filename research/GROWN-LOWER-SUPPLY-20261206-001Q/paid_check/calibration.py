"""Independent MiniSat checks on the sealed two-copy history and small controls."""

from argparse import ArgumentParser
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys

from pysat.solvers import Minisat22


ROOT = Path(__file__).resolve().parents[3]
REFERENCE = ROOT / "research/DEEPER-GROWN-JOINS-20261206-001/recursive"
REAL_SHA256 = "89d800ddfd8712b5c613995fe5575422c4ef81132e0583bd34313e2125f2c67b"


def bind(names, values):
    return tuple(zip(names, map(int, values), strict=True))


def clauses(rows):
    return [[sign * (name + 1) for name in row] for row in rows for sign in (1, -1)]


def solve(board, pins=()):
    return board.solve(assumptions=[(2 * value - 1) * (name + 1) for name, value in pins])


def witness(rows, pins):
    with Minisat22(bootstrap_with=clauses(rows)) as board:
        if not solve(board, pins):
            return None
        return hex(sum(1 << (value - 1) for value in board.get_model() if value > 0))


def project(rows, names):
    missing = []
    with Minisat22(bootstrap_with=clauses(rows)) as board:
        for word in product((0, 1), repeat=len(names)):
            if not solve(board, bind(names, word)):
                missing.append("".join(map(str, word)))
    return {"count": (1 << len(names)) - len(missing), "missing": missing}


def remove(rows, index):
    return rows[:index] + rows[index + 1 :]


def paid_pairs(rows):
    return {pair for row in rows for pair in combinations(row, 2)}


def cooccurrence_steps(rows, starts, ends, omitted=()):
    omitted = set(omitted)
    walks = {name: [name] for name in starts}
    live = set(walks)
    neighbors = {}
    for a, b in sorted(paid_pairs(rows)):
        if a not in omitted and b not in omitted:
            neighbors.setdefault(a, set()).add(b)
            neighbors.setdefault(b, set()).add(a)
    while live:
        hit = live.intersection(ends)
        if hit:
            return walks[min(hit)]
        nxt = set()
        for a in sorted(live):
            for b in sorted(neighbors.get(a, ())):
                if b not in walks:
                    walks[b] = walks[a] + [b]
                    nxt.add(b)
        live = nxt
    return None


def strict_returns(rows, axes, signs, cuts, hidden):
    values = []
    for sign in signs:
        # The shown sign fixes the common original at axes[2].
        nominal = str(1 - int(sign[2]))
        expected = nominal * len(hidden)
        public = bind(axes, sign)
        intact = witness(rows, public + bind(hidden, expected))
        assert intact and all(
            witness(rows, public + ((name, 1 - int(nominal)),)) is None for name in hidden
        )
        returns = []
        for at, index in enumerate(cuts):
            flipped = expected[:at] + str(1 - int(nominal)) + expected[at + 1 :]
            cut = witness(remove(rows, index), public + bind(hidden, flipped))
            assert cut
            assert all((int(cut, 16) >> name & 1) == int(sign[2]) for name in rows[index])
            returns.append({"lower_index": index, "hidden_values": flipped, "input_hex": cut})
        values.append({"original_word": sign, "intact_hex": intact, "intact_hidden": expected, "returns": returns})
    return values


def toy_controls():
    # Measured names a,b,c are 0,1,2; hidden x,y are 3,4.
    sources = ((0, 1, 3), (1, 2, 4))
    bridge = (1, 3, 4)
    full = sources + (bridge,)
    axes = (0, 1, 2)
    assert project(full, axes) == {"count": 8, "missing": []}
    assert cooccurrence_steps(full, (3,), (4,)) == [3, 4]
    for triple in combinations(range(5), 3):
        assert project(full, triple)["count"] == (6 if triple in full else 8)
    strict = []
    for sign in (0, 1):
        pins = tuple((name, sign) for name in axes)
        assert witness(full, pins + ((3, 1-sign), (4, 1-sign)))
        for index, own, other in ((0, 3, 4), (1, 4, 3)):
            restored = witness(remove(full, index), pins + ((own, sign), (other, 1-sign)))
            assert restored
            strict.append({"sign": sign, "cut": index, "witness_hex": restored})

    # The additional held pair (2,5) lets a bridge with an otherwise independent
    # measured third be written. Its third sign can contradict both hidden values.
    disjoint = ((0, 1, 5), (3, 4, 6), (2, 5, 7))
    restricted_bridge = (2, 5, 6)
    assert (2, 5) in paid_pairs(disjoint)
    bad = disjoint + (restricted_bridge,)
    measured = tuple(range(5))
    assert project(disjoint, measured) == {"count": 32, "missing": []}
    assert project(bad, measured) == {"count": 30, "missing": ["00100", "11011"]}
    for triple in combinations(range(8), 3):
        assert project(bad, triple)["count"] == (6 if triple in bad else 8)

    # The two omitted rows can each free one and the same hidden name 4.
    # The stronger return asking that name to both change and stay has no model.
    repeated = ((0, 1, 3), (2, 3, 4))
    shared_id = []
    for word in ("001", "110"):
        pins = bind((0, 1, 2), word)
        expected = int(word[0])
        assert witness(repeated, pins + ((4, expected),))
        assert witness(repeated, pins + ((4, 1-expected),)) is None
        for index in (0, 1):
            cut = remove(repeated, index)
            restored = witness(cut, pins + ((4, 1-expected),))
            assert restored
            both = witness(cut, pins + ((4, 1-expected), (4, expected)))
            assert both is None
            shared_id.append({"word": word, "cut": index, "uncrossed_return_hex": restored})
    return {
        "shared_third": {"rows": full, "payer": (1, 3), "original_size": 8, "strict_signed_returns": strict,
                         "whole_stage_all_ternary_words": True},
        "independent_measured_third": {"rows": bad, "payer": (2, 5), "original_size": 30,
                                       "missing": ["00100", "11011"], "whole_stage_all_ternary_words": True},
        "repeated_hidden_name": {"rows": repeated, "uncrossed_returns": shared_id,
                                 "crossed_returns": 0},
    }


def supplied():
    blob = (REFERENCE / "two_copies.json").read_bytes()
    assert sha256(blob).hexdigest() == REAL_SHA256
    saved = json.loads(blob)
    sys.path.insert(0, str(REFERENCE))
    import check

    base, tape, axes, words, cuts, _, _ = check.fixture()
    assert saved["tape"] == json.loads(json.dumps(tape))
    assert tuple(saved["axes"]) == axes and tuple(saved["expected_signed_holes"]) == words
    measured = axes[:-1]
    hidden = tuple(next(v for v in base[index] if v not in measured) for index in cuts)
    assert len(set(hidden)) == len(cuts) == 8 and measured[2] == 11 and len(base) == 62
    split = len(hidden) // 2
    left, right = hidden[:split], hidden[split:]
    lower_projection = project(base, measured)
    assert lower_projection == {"count": 2048, "missing": []}
    side_counts = []
    for local, visible, local_hidden in (
        (base[:31], measured[:6], left),
        (base[31:], (11, *measured[6:]), right),
    ):
        with Minisat22(bootstrap_with=clauses(local)) as board:
            for name in local_hidden:
                bits = product((0, 1), repeat=len(visible))
                number = sum(
                    solve(board, bind(visible, word) + ((name, 1 - word[visible.index(11)]),))
                    for word in bits
                )
                assert number == 64
                side_counts.append({"hidden_name": name, "possible_opposite_shared_name": number})
    prefix = base + check.laws(tape[:-1])
    finished = prefix + check.laws(tape[-1:])
    pre, post = project(prefix, axes), project(finished, axes)
    assert pre == {"count": 4096, "missing": []}
    assert post == {"count": 4094, "missing": sorted(words)}
    steps = cooccurrence_steps(base, left, right)
    assert steps and len(steps) == 3 and steps[1] == 11
    hidden_only = cooccurrence_steps(base, left, right, measured)
    assert hidden_only is None
    return {
        "source": str((REFERENCE / "two_copies.json").relative_to(ROOT)),
        "source_sha256": REAL_SHA256,
        "original_axes": measured,
        "hidden_by_parent": (left, right),
        "shortest_cross_cooccurrence": steps,
        "cross_cooccurrence_excluding_measured_intermediaries": hidden_only,
        "original_projection": lower_projection,
        "side_projections_allowing_hidden_opposite_shared_original": side_counts,
        "strict_original_returns": strict_returns(base, measured, tuple(w[:-1] for w in words), cuts, hidden),
        "archived_top_before": pre,
        "archived_top_after": post,
    }


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    receipt = {"solver": "Minisat22", "small_controls": toy_controls(), "archived_calibration": supplied()}
    arguments.output.write_text(json.dumps(receipt, indent=2) + "\n")
