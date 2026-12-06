"""Test stricter hidden-name returns on an already paid, fixed upper history."""

from pysat.solvers import Minisat22

from paid_top import lift, rename
from role_menu import laws, realizes, signed_word, without


def value(state, name):
    return state >> name & 1


def pin(name, bit):
    return (name + 1) * (2 * bit - 1)


def model(board, assumptions=()):
    if not board.solve(assumptions=list(assumptions)):
        return None
    return {literal - 1 for literal in board.get_model() if literal > 0}


def encoded(stage, mapper):
    return [[polarity * (mapper(name) + 1) for name in knot] for knot in stage for polarity in (-1, 1)]


def lift_through(real_stage, state, fork, arm):
    lifted = lift(state, fork)
    prepared = tuple(tuple(row["knot"]) for row in fork["sponsors"])
    moves = tuple(tuple(row["knot"]) for row in fork["arms"][arm]["trace"])
    roster = real_stage + prepared + moves
    assert realizes(roster, lifted)
    return lifted, roster


def paid_cut_witness(before_lower, cut_stage, state, paid, label, axes, word, n):
    final = paid["final_forks"][label]
    earlier = paid["earlier_forks"][label]
    nested = paid["nested_forks"][label + "_fresh"]
    at_final, _ = lift_through(cut_stage[:-1], state, final, "true")
    at_earlier, earlier_stage = lift_through(before_lower, state, earlier, "fresh")
    at_nested, _ = lift_through(earlier_stage[:-1], at_earlier, nested, "true")
    final_axes = rename(axes, final["private"][0])
    earlier_axes = rename(axes, earlier["private"][0])
    nested_axes = rename(earlier_axes, nested["private"][0])
    assert all(signed_word(got, names) == word for got, names in (
        (at_final, final_axes), (at_earlier, earlier_axes), (at_nested, nested_axes)
    ))
    original = state & ((1 << n) - 1)
    assert all(got & ((1 << n) - 1) == original for got in (at_final, at_earlier, at_nested))
    return {"literal_state_hex": hex(state), "fixed_original_hex": hex(original),
            "paid_final_true_state_hex": hex(at_final), "paid_earlier_fresh_state_hex": hex(at_earlier),
            "paid_nested_true_state_hex": hex(at_nested)}


def solve_signed(n, base, proposal, holder_for_cut, signed_row, *, fixed_reference):
    tape = laws(proposal["tape"])
    axes = tuple(proposal["axes"])
    word = signed_row["word"]
    lost = int(word[-1])
    outputs = tuple(proposal["outputs"])
    width = max(name for knot in tape for name in knot) + 1
    clauses = encoded(base + tape[:-1], lambda name: name)
    clauses += [[pin(name, int(bit))] for name, bit in zip(axes, word, strict=True)]
    clauses.extend([pin(name, lost)] for name in outputs)

    # The actual intact sibling uses the same complete original, and independently
    # chooses the grown values in the post state.
    def sibling(name):
        return name if name < n else name + width

    clauses += encoded(base + tape, sibling)
    alternative = word[:-1] + str(1 - lost)
    clauses += [[pin(sibling(name), int(bit))] for name, bit in zip(axes, alternative, strict=True)]
    if fixed_reference:
        published = int(signed_row["original"], 16)
        clauses.extend([pin(name, value(published, name))] for name in range(n))

    offsets = {}
    for index, cut in enumerate(holder_for_cut, 2):
        offset = index * width
        offsets[cut] = offset
        clauses += encoded(without(base, cut) + tape, lambda name: name + offset)
        clauses += [[pin(name + offset, int(bit))] for name, bit in zip(axes, word, strict=True)]
        cut_row = signed_row["cuts"][f"lower_{cut}"]
        clauses += [[pin(name + offset, 1 - lost if side == cut_row["nominal_parent"] else lost)]
                    for side, name in enumerate(outputs)]
        for role, hidden in holder_for_cut.items():
            first = pin(hidden, 1)
            second = pin(hidden + offset, int(role != cut))
            clauses.extend(([-first, second], [first, -second]))

    with Minisat22(bootstrap_with=clauses) as board:
        positive = model(board)
    if positive is None:
        return None
    before = sum(1 << name for name in range(width) if name in positive)
    sibling_state = sum(1 << name for name in range(width) if sibling(name) in positive)
    returns = {cut: sum(1 << name for name in range(width) if name + offset in positive) for cut, offset in offsets.items()}
    assert realizes(base + tape[:-1], before) and realizes(base + tape, sibling_state)
    assert signed_word(before, axes) == word and signed_word(sibling_state, axes) == alternative
    assert ((before ^ sibling_state) & ((1 << n) - 1)) == 0
    return before, sibling_state, returns


def inspect(n, base, criterion, holder_for_cut):
    proposal = criterion["proposal"]
    tape = laws(proposal["tape"])
    paid = criterion["paid"]
    results = []
    for row in criterion["raw"]["signs"]:
        result = {"word": row["word"], "published_sibling_original_hex": row["original"],
                  "published_four_to_three_original_hex": row["distinct_fixed_original_four_to_three"].get("complete_original")}
        found = solve_signed(n, base, proposal, holder_for_cut, row, fixed_reference=True)
        result["strict_at_published_sibling_original"] = found is not None
        if found is None:
            found = solve_signed(n, base, proposal, holder_for_cut, row, fixed_reference=False)
        if found is not None:
            before, sibling, returns = found
            result["reference_before_state_hex"] = hex(before)
            result["reference_sibling_state_hex"] = hex(sibling)
            result["strict_reference_original_hex"] = hex(before & ((1 << n) - 1))
            controls = []
            for cut, state in returns.items():
                mask = (state ^ before) & sum(1 << h for h in set(holder_for_cut.values()))
                assert mask == (1 << holder_for_cut[cut])
                reduced = without(base, cut)
                stage = reduced + tape
                assert realizes(stage, state) and not realizes((base[cut],), state)
                proof = paid_cut_witness(reduced, stage, state, paid, f"lower_{cut}",
                                         tuple(proposal["axes"]), row["word"], n)
                controls.append({"lower_index": cut, **proof})
            result["paid_strict_lower_returns"] = controls
        result["passes"] = found is not None
        results.append(result)
    return {"solver": "Minisat22", "same_actual_upper_and_raw_signed_conditions": True,
            "alternative_reference_also_keeps_intact_fixed_original_sibling": True,
            "signs": results, "passes": all(row["passes"] for row in results)}
