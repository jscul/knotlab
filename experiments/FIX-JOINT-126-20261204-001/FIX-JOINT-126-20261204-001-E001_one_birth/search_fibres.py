"""Certify equality of live names over one fixed original input and holder bit."""

from collections import defaultdict

from pysat.solvers import MinisatGH


ORIGINALS = tuple(range(27))
KINDS = ("constant0", "constant1", "nonconstant")


def _original_bits(word):
    if isinstance(word, str):
        if word.startswith("0x"):
            return _original_bits(int(word, 16))
        if len(word) != len(ORIGINALS) or set(word) - {"0", "1"}:
            raise ValueError("expected 27 original bits in ascending name order")
        return tuple(map(int, word))
    if type(word) is int and 0 <= word < 1 << len(ORIGINALS):
        return tuple((word >> name) & 1 for name in ORIGINALS)
    raise ValueError("expected a 27-bit word or an unsigned raw-name bit mask")


def equality_classes(stage, original_word, holder, sign):
    """Return the exact equality partition and replay obligations for its fibre.

    Names outside the live roster have null entries in class_of. An empty fibre
    has no reported classes. Each saved mask is one checked state separating
    representative values or certifying that a class takes both bits.
    """
    if isinstance(sign, str) and sign in ("0", "1"):
        sign = int(sign)
    if type(sign) not in (int, bool) or sign not in (0, 1):
        raise ValueError("holder sign must be zero or one")
    sign = int(sign)
    knots = [tuple(knot) for knot in stage]
    if not knots or any(len(knot) != 3 or any(type(x) is not int or x < 0 for x in knot)
                        or len(set(knot)) != 3 for knot in knots):
        raise ValueError("expected nonempty unsigned NAE triples on distinct nonnegative names")
    knots = sorted(tuple(sorted(knot)) for knot in knots)
    names = sorted({x for knot in knots for x in knot})
    roster = set(names)
    if not set(ORIGINALS) <= roster or type(holder) is not int or holder in ORIGINALS or holder not in roster:
        raise ValueError("the stage must contain all originals and the distinct holder")
    bits = _original_bits(original_word)
    boundary = dict(zip(ORIGINALS, bits, strict=True))
    boundary[holder] = sign
    law_masks = [sum(1 << x for x in knot) for knot in knots]
    names_mask = sum(1 << x for x in names)
    clauses = [tuple(polarity * (x + 1) for x in knot) for knot in knots for polarity in (1, -1)]
    clauses.extend((x + 1 if bit else -x - 1,) for x, bit in boundary.items())
    signatures = {x: 0 for x in names}
    samples = []
    sample_set = set()
    queries = 0
    same = set()
    constants = []
    groups = []
    classes = []
    class_of = [None] * (names[-1] + 1)

    def save(mask):
        if mask not in sample_set:
            index = len(samples)
            samples.append(mask)
            sample_set.add(mask)
            for name in names:
                signatures[name] |= ((mask >> name) & 1) << index

    with MinisatGH(bootstrap_with=clauses) as solver:
        def query(*assumptions):
            nonlocal queries
            queries += 1
            if not solver.solve(assumptions=list(assumptions)):
                return None
            state = sum(1 << (lit - 1) for lit in solver.get_model() if lit > 0) & names_mask
            if (any((state & mask) in (0, mask) for mask in law_masks)
                    or any(((state >> x) & 1) != bit for x, bit in boundary.items())
                    or any(((state >> (abs(lit) - 1)) & 1) != (lit > 0) for lit in assumptions)):
                raise AssertionError("the SAT witness fails a raw law, fixed bit or query pin")
            return state

        def separator():
            for representative, *members in groups:
                for name in members:
                    if (representative, name) in same:
                        continue
                    # Conditioning on the fixed word breaks complement symmetry.
                    model = query(representative + 1, -name - 1)
                    if model is None:
                        model = query(-representative - 1, name + 1)
                    if model is not None:
                        return model
                    same.add((representative, name))
            return None

        initial = query()
        if initial is not None:
            save(initial)
            while True:
                buckets = defaultdict(list)
                for name in names:
                    buckets[signatures[name]].append(name)
                groups = list(buckets.values())
                model = separator()
                if model is None:
                    break
                if model in sample_set:
                    raise AssertionError("a separating state must refine at least one class")
                save(model)

            for representative, *members in groups:
                lanes = signatures[representative]
                full = (1 << len(samples)) - 1
                kind = "nonconstant"
                if lanes in (0, full):
                    seen = int(lanes != 0)
                    opposite = 1 - seen
                    model = query(representative + 1 if opposite else -representative - 1)
                    if model is None:
                        kind = f"constant{seen}"
                        constants.append([representative, opposite])
                    else:
                        save(model)
                group = [representative, *members]
                for name in group:
                    if signatures[name] != signatures[representative]:
                        raise AssertionError("a proven equality fails on a saved state")
                    class_of[name] = representative
                classes.append({"representative": representative, "members": group, "kind": kind})

    proof_pairs = [[group[0], name] for group in groups for name in group[1:]]
    if any(tuple(pair) not in same for pair in proof_pairs):
        raise AssertionError("the returned partition lacks a final equality proof")
    counts = {"active_names": len(names), "classes": len(classes), "sat_queries": queries, "samples": len(samples)}
    for kind in KINDS:
        matching = [row for row in classes if row["kind"] == kind]
        counts[f"{kind}_classes"] = len(matching)
        counts[f"{kind}_names"] = sum(len(row["members"]) for row in matching)
    return {
        "satisfiable": initial is not None,
        "class_of": class_of,
        "classes": classes,
        "counts": counts,
        "sample_masks_hex": [hex(mask) for mask in samples],
        "exhaustion": {"unsat_disagreement_pairs": proof_pairs, "unsat_opposite_values": constants},
    }
