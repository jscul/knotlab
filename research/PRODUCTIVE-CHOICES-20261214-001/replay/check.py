"""Exact four-cell physical checks for one and two levels of the same construction."""

import argparse
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
SPEC = spec_from_file_location(
    "productive_physical", RESEARCH / "WHICH-CHOICE-20261212-001/combination/replay.py"
)
R = module_from_spec(SPEC)
SPEC.loader.exec_module(R)
RAW = R.load("productive_raw_menu", RESEARCH / "COMPETING-RETURNS-20261213-001/review/occurrence_control.py")
from diagram import physical_read

BITS = tuple(product((0, 1), repeat=2))


class Numbering:
    def __init__(self, start=9):
        self.next_name = start

    def row(self, role, *inputs):
        birth = R.step(role, inputs, self.next_name)
        self.next_name += 6
        return birth


class Tape:
    def __init__(self, state, rows=()):
        self.state = state
        self.rows = list(rows)

    def copy(self):
        return Tape(self.state, self.rows)

    def pay(self, *rows):
        for row in rows:
            self.state, _ = R.write(self.state, row)
            self.rows.append(row)


def offered(state, requests):
    d, h = R.missing_diagram(state)
    assert all(set(birth.pair) <= state.live for birth in requests)
    return tuple(R.POLICY.joint(d, h, (birth.pair,)) for birth in requests)


def inspect(tape, requests, expected, raw=False):
    requests = tuple(requests)
    actual = offered(tape.state, requests)
    assert actual == tuple(expected), (len(tape.rows), requests, actual, expected)
    if raw:
        query = RAW.MissingQuery(tape.rows)
        assert actual == tuple(query.offered(row.pair) for row in requests)
    return {"after_birth": len(tape.rows), "offers": [row.pair for row, yes in zip(requests, actual) if yes]}


def check_orders(tape, pair, expected=True):
    d, h = R.missing_diagram(tape.state)
    assert R.POLICY.joint(d, h, [row.pair for row in pair]) == expected
    end = []
    for order in (pair, pair[::-1]):
        state = tape.state
        for birth in order:
            state, _ = R.attempt(state, birth)
            if state is None:
                break
        assert (state is not None) == expected
        end.append(state)
    if expected:
        assert R.exact_equality(*end)


def inspect_raw_tape(tape):
    retained = []
    for birth in tape.rows:
        current = RAW.MissingQuery(retained)
        assert set(birth.pair) <= current.live and current.offered(birth.pair), (len(retained), birth)
        retained.append(birth)


def nursery(n):
    new = Numbering()
    tape = Tape(R.POLICY.seed())
    birth = new.row("seed double", 1, 2)
    tape.pay(birth)
    sixes = [tuple(range(3, 9)), birth.output]
    triples = []
    for batch in range(2*n - 2):
        left, right = sixes[-2:]
        sixes[-2:] = []
        for slot in range(3):
            birth = new.row(f"opening cross {batch+1}.{slot+1}", left[slot], right[slot])
            tape.pay(birth)
            sixes.append(birth.output)
        triples.extend((left[3:], right[3:]))
    assert len(sixes) == 2*n
    d, h = R.missing_diagram(tape.state)
    factors = [d.weight(block, range(1, len(block))) for block in (*sixes, *triples)]
    assert h == d.all([d.parity(tape.state.live, len(tape.rows) % 2), *factors])

    new = Numbering(1000)
    rails = tuple((sixes[2*i], sixes[2*i+1]) for i in range(n))
    choices = tuple(tuple(new.row(f"input {i+1} bit {b}", triples[i][b], group[0])
                          for b, group in enumerate(rail)) for i, rail in enumerate(rails))
    for selected in product((0, 1), repeat=n):
        assert R.POLICY.joint(d, h, [options[b].pair for options, b in zip(choices, selected)])
    for alternatives in choices:
        assert not R.POLICY.joint(d, h, [row.pair for row in alternatives])
    return tape, rails, choices


def pay_inputs(tape, choices, bits, held=()):
    child = tape.copy()
    for i, (options, bit) in enumerate(zip(choices, bits, strict=True)):
        assert offered(child.state, options) == (True, True)
        if i not in held:
            child.pay(options[bit])
            assert offered(child.state, (options[1-bit],)) == (False,)
    return child


@dataclass(frozen=True)
class Gate:
    lower: tuple
    meetings: tuple
    decoders: tuple
    votes: tuple
    receiving: tuple
    last_conversion: tuple
    reports: tuple
    rails: tuple
    constraint_sources: tuple


def plan(label, start, child_rails):
    new = Numbering(start)

    def row(tag, *inputs):
        return new.row(f"{label}/{tag}", *inputs)

    def convert(tag, rails):
        zero, one = rails
        return (row(f"{tag} F", one[1], zero[1]), row(f"{tag} T", one[2], zero[2]),
                row(f"{tag} D0", one[4], one[5]), row(f"{tag} D1", zero[4], zero[5]))

    left, right = (convert(tag, rail) for tag, rail in zip(("left", "right"), child_rails, strict=True))
    left_d, right_e = tuple(b.output for b in left[2:]), tuple(b.output for b in right[2:])
    cells = tuple(row(f"cell {l}{r}", *left_d[l][2*r:2*r+2]) for l, r in BITS)
    meetings = tuple(row(f"J {l}{r}", cell.output[0], right_e[r][l]) for (l, r), cell in zip(BITS, cells))
    decoders = []
    for (l, r), cell in zip(BITS, cells):
        b = row(f"decode {l}{r} first double", *cell.output[2:4])
        c = row(f"decode {l}{r} second double", *cell.output[4:6])
        k = row(f"decode {l}{r} cross", b.output[0], c.output[0])
        decoders.append((b, c, k))

    receiving = tuple(b.output for b in left[:2])
    votes = tuple(row(f"vote from {l}{r}", steps[-1].output[0], receiving[l ^ (1-r)][0])
                  for (l, r), steps in zip(BITS, decoders))
    last = convert("receiver", receiving)
    f, t, d0, d1 = [b.output for b in last]
    reports = row("report 0", d0[0], f[0]), row("report 1", d1[0], t[0])
    sources = tuple(((left[2+l], cell), right[2+r]) for (l, r), cell in zip(BITS, cells))
    return Gate((*left, *right, *cells), meetings, tuple(decoders), votes, receiving,
                last, reports, (f, t), sources)


def prepare(tape, gate, expected, raw=False):
    tape.pay(*gate.lower)
    return inspect(tape, gate.meetings, expected, raw)


def decoded(tape, gate, active_left, contact, raw=False):
    cut = tape.copy()
    if contact is not None:
        cut.pay(gate.meetings[BITS.index(contact)])
    after_contact = len(cut.rows)
    cuts = []
    for i, steps in enumerate(gate.decoders):
        cut.pay(*steps)
        expected = tuple(l in active_left and (l, r) != contact for l, r in BITS[:i+1])
        cuts.append(inspect(cut, gate.votes[:i+1], expected, raw))
    return cut, {"post_contact_birth": after_contact, "decoder_cuts": cuts}


def targets(cells):
    return {l ^ (1-r) for l, r in cells}


def finish(tape, gate, voters, raw=False):
    cut = tape.copy()
    cut.pay(*(gate.votes[BITS.index(cell)] for cell in voters))
    cut.pay(*gate.last_conversion)
    selected = targets(voters)
    expected = tuple(1-bit not in selected for bit in (0, 1))
    test = inspect(cut, gate.reports, expected, raw)
    if raw:
        for row, verdict in zip(gate.reports, expected):
            after, _ = R.attempt(cut.state, row)
            assert (after is not None) == verdict
    return cut, test


def serial(rows):
    return [{"role": row.role, "pair": row.pair, "output": row.output} for row in rows]


def proposals(gate):
    return {name: serial(rows) for name, rows in (("J", gate.meetings), ("vote", gate.votes), ("report", gate.reports))}


class Eight(R.FIRST.DIAGRAM):
    def physical_knot(self, names):
        return self.weight(names, (0, 1, 3, 5, 7, 8))


def raw_allowed(roster, keep):
    counts = Counter(n for row in roster for n in row)
    pending = list(roster)
    while True:
        left = []
        for row in pending:
            # An unkept private name has an extension for every other word by K2.
            if any(n not in keep and counts[n] == 1 for n in row):
                counts.subtract(row)
            else:
                left.append(row)
        if len(left) == len(pending):
            break
        pending = left
    d = Eight()
    return d, physical_read(d, pending, keep), len(pending)


def allow_product(tape, left, right):
    assert left.isdisjoint(right)
    d, joint, remaining = raw_allowed(tape.state.roster, left | right)
    dl, l, _ = raw_allowed(tape.state.roster, left)
    dr, r, _ = raw_allowed(tape.state.roster, right)
    assert joint == d.both(dl.copy_to(l, d), dr.copy_to(r, d))
    return {"left": sorted(left), "right": sorted(right), "counts": [dl.count(l, left), dr.count(r, right)],
            "joint_count": d.count(joint, left | right), "knots_remaining_after_peeling": remaining}


def nonproduct_of_live_missing(tape, left):
    d, h = R.missing_diagram(tape.state)
    right = tape.state.live - left
    dl, l = R.FIRST.project(d, h, left)
    dr, r = R.FIRST.project(d, h, right)
    extra = d.all((dl.copy_to(l, d), dr.copy_to(r, d), d.negate(h)))
    assert extra
    return {"left": sorted(left), "live": sorted(tape.state.live),
            "word_in_product_absent_in_whole": d.example(extra, tape.state.live)}


def actual_contact_projection(tape, gate, bits):
    i = BITS.index(bits)
    (left_d, cell), right_e = gate.constraint_sources[i]
    source_name = right_e.pair[0]
    right_maker = next((birth.row for birth in tape.rows if source_name in birth.output), range(1, 9))
    assert set(right_e.pair) <= set(right_maker)
    left = set(left_d.row) ^ set(cell.row)
    right = set(right_maker) ^ set(right_e.row)
    assert len(left) == len(right) == 12
    contact = gate.meetings[i]
    assert contact.pair[0] in left and contact.pair[1] in right
    comparison = allow_product(tape, left, right)
    assert comparison["counts"] == [2176, 2176]
    for first, second, exposed in ((left_d.row, cell.row, left), (right_maker, right_e.row, right)):
        first_end = set(first) - set(second)
        second_end = set(second) - set(first)
        d, reading, _ = raw_allowed(tape.state.roster, exposed)
        mixed = (d.weight(group, range(1, len(group))) for group in (first_end, second_end))
        assert reading == d.negate(d.all((d.parity(exposed, 1), *mixed)))

    board = tape.copy()
    board.pay(contact)
    keep = (left | right) - set(contact.pair) | set(contact.output)
    d, word, remaining = raw_allowed(board.state.roster, keep)
    pieces = (left_d.row, cell.row, tuple(right_maker), right_e.row, contact.row)
    own, local, _ = raw_allowed(pieces, keep)
    assert word == own.copy_to(local, d)
    assert word not in (0, 1) and all(d.hide(word, name) == 1 for name in keep)
    for removed in pieces:
        remaining_roster = tuple(row for row in board.state.roster if row != removed)
        assert len(remaining_roster) + 1 == len(board.state.roster)
        _, local, _ = raw_allowed(remaining_roster, keep)
        assert local == 1
    return {"before_J": comparison, "after_J": {"names": sorted(keep), "allowed_count": d.count(word, keep),
            "remaining_knots": remaining, "K1_K2_K3": [True, True, True],
            "erasing_each_of_five_local_knots_frees_the_reading": True}}


def plain_gate(tape, gate, bits, raw=False):
    a, b = bits
    pre = prepare(tape, gate, [pair == bits for pair in BITS], raw)
    board, cell_log = decoded(tape, gate, {a}, bits, raw)
    vote = (a, 1-b)
    ready, reply = finish(board, gate, (vote,), raw)
    assert reply["offers"] == [gate.reports[a ^ b].pair]
    return ready, {"J_cut": pre, "J_paid": gate.meetings[BITS.index(bits)].pair,
                   "decode": cell_log, "vote_cell": vote, "report_cut": reply}


def omitted_contact(tape, gate, bits):
    a, b = bits
    board, cells = decoded(tape, gate, {a}, None, True)
    voters = ((a, 0), (a, 1))
    check_orders(board, tuple(gate.votes[BITS.index(pair)] for pair in voters))
    answers = {}
    for pair in voters:
        final, reply = finish(board, gate, (pair,), True)
        value, = targets((pair,))
        final.pay(gate.reports[value])
        inspect_raw_tape(final)
        answers[str(value)] = {"vote": pair, "report": reply, "history": serial(final.rows)}
    _, both = finish(board, gate, voters, True)
    _, neither = finish(board, gate, (), True)
    assert not both["offers"] and len(neither["offers"]) == 2
    assert answers[str(a ^ b)]["vote"] == (a, 1-b)
    return {"cut_log": cells, "both_vote_orders_legal": True, "one_vote": answers,
            "both_votes": both, "neither_vote": neither}


def fresh_receipt_control(tape, gate, bits):
    issued = gate.meetings[BITS.index(bits)].output
    board, _ = decoded(tape, gate, {bits[0]}, bits)
    d, h = R.missing_diagram(board.state)
    local, words = R.FIRST.project(d, h, set(issued))
    assert words == local.weight(issued, range(1, 6))
    options = tuple(R.step(f"fresh J receipt to {i}", (issued[i], target[0]), 7000 + 6*i)
                    for i, target in enumerate(gate.receiving))
    observation = inspect(board, options, (True, True), True)
    check_orders(board, options)
    observation["joint"] = True
    observation["mixed_words_of_fresh_six"] = local.count(words, issued)
    return observation


def held_input(seed, choices, gate, bits, index):
    a, b = bits
    active_l, active_r = ({0, 1}, {b}) if index == 0 else ({a}, {0, 1})
    pre = pay_inputs(seed, choices, bits, (index,))
    eligible = tuple((l, r) for l, r in BITS if l in active_l and r in active_r)
    cut = prepare(pre, gate, [pair in eligible for pair in BITS], True)
    check_orders(pre, tuple(gate.meetings[BITS.index(pair)] for pair in eligible))
    summaries = []
    for given in eligible:
        board, dec = decoded(pre, gate, active_l, given, True)
        # One literal retained J can guide the opposite cell in its own row.
        selected = given[0], 1-given[1]
        carrier, reply = finish(board, gate, (selected,), True)
        value, = targets((selected,))
        carrier.pay(gate.reports[value])
        summaries.append({"J": given, "cuts": dec, "selected_vote": selected, "report": reply})
    return {"held_input": index+1, "J_cut": cut, "matched": summaries}


def one_level(bits, raw):
    seed, rails, choices = nursery(2)
    gate = plan("gate", 2000, rails)
    initial = pay_inputs(seed, choices, bits)
    ready, result = plain_gate(initial, gate, bits, raw)
    ready.pay(gate.reports[bits[0] ^ bits[1]])
    if raw:
        inspect_raw_tape(ready)
    contact = actual_contact_projection(initial, gate, bits)
    return {**result, "named_proposals": proposals(gate), "physical_product_and_contact": contact, "history": serial(ready.rows),
            "contact_omitted": omitted_contact(initial, gate, bits),
            "fresh_receipt": fresh_receipt_control(initial, gate, bits),
            "input_omissions": [held_input(seed, choices, gate, bits, i) for i in range(2)]}


def child_report_product(board, children, bits, explicit):
    local = tuple(offered(board.state, child.reports) for child in children)
    pairs = tuple((children[0].reports[a], children[1].reports[b]) for a, b in BITS)
    d, h = R.missing_diagram(board.state)
    allowed = tuple(R.POLICY.joint(d, h, [birth.pair for birth in pair]) for pair in pairs)
    assert allowed == tuple(local[0][a] and local[1][b] for a, b in BITS)
    survivors = [pair for pair, yes in zip(BITS, allowed) if yes]
    assert survivors == ([bits] if bits is not None else list(BITS))
    if explicit:
        for births, yes in zip(pairs, allowed):
            check_orders(board, births, yes)
    return {"before_both_children_pay": len(board.rows), "child_menus": local, "joint_values": survivors}


def both_child_votes_omitted(start, children, inputs):
    tape = start.copy()
    for gate, bits in zip(children, (inputs[:2], inputs[2:]), strict=True):
        prepare(tape, gate, [pair == bits for pair in BITS])
        decoded_tape, _ = decoded(tape, gate, {bits[0]}, bits)
        tape, _ = finish(decoded_tape, gate, ())
    return {**child_report_product(tape, children, None, True), "history": serial(tape.rows)}


def missing_child_controls(board, children, root, values):
    answer = []
    for i in (0, 1):
        stage = board.copy()
        stage.pay(children[1-i].reports[values[1-i]])
        eligible = tuple(pair for pair in BITS if pair[1-i] == values[1-i])
        pre = prepare(stage, root, [pair in eligible for pair in BITS], True)
        check_orders(stage, tuple(root.meetings[BITS.index(pair)] for pair in eligible))
        readings = []
        for pair in eligible:
            active_left = {0, 1} if i == 0 else {values[0]}
            after, cell_log = decoded(stage, root, active_left, pair, True)
            vote = pair[0], 1-pair[1]
            done, report = finish(after, root, (vote,), True)
            done.pay(root.reports[pair[0] ^ pair[1]])
            readings.append({"chosen_J": pair, "decode": cell_log, "vote": vote, "report": report,
                             "root_payments": serial(done.rows[len(board.rows)+1:])})
        answer.append({"omitted_child_report": i, "J_cut": pre, "continuations": readings})
    return answer


def two_levels(opened, choices, children, root, bits, audit=False):
    initial = pay_inputs(opened, choices, bits)
    held_votes = both_child_votes_omitted(initial, children, bits) if audit else None
    first, l_reading = plain_gate(initial, children[0], bits[:2])
    second, r_reading = plain_gate(first, children[1], bits[2:])
    values = bits[0] ^ bits[1], bits[2] ^ bits[3]
    evidence = {"children": [l_reading, r_reading], "paid_children": values,
                "allowed_child_report_product": child_report_product(second, children, values, audit)}
    reports = tuple(gate.reports[bit] for gate, bit in zip(children, values, strict=True))
    paid = second.copy()
    paid.pay(*reports)
    child_receipts = set().union(*(set(row.output) for row in reports))

    if audit:
        evidence["both_child_votes_omitted"] = held_votes
        eight = tuple(frozenset(birth.row) for birth in reports)
        fourteen = tuple(names ^ set(gate.last_conversion[2+bit].row)
                         for gate, names, bit in zip(children, eight, values, strict=True))
        assert [len(group) for group in fourteen] == [14, 14]
        evidence["raw_allowed_products"] = [allow_product(paid, *scopes) for scopes in (eight, fourteen)]
        left_queries = frozenset(n for branch in children[0].reports for n in branch.pair)
        evidence["live_missing_words_fail_product"] = nonproduct_of_live_missing(second, left_queries)
        evidence["child_omissions"] = missing_child_controls(second, children, root, values)
        before_j = paid.copy()
        prepare(before_j, root, [pair == values for pair in BITS], True)
        evidence["raw_parent_contact_product"] = actual_contact_projection(before_j, root, values)
        for i, receipt in enumerate(reports):
            options = tuple(R.step(f"fresh child receipt {i+1} to {j}", (receipt.output[j], target[0]),
                                   8000 + 12*i + 6*j) for j, target in enumerate(root.receiving))
            inspect(before_j, options, (True, True), True)
            check_orders(before_j, options)
        evidence["fresh_child_receipts_both_receiver_options_joint"] = True

    prepared, parent_reading = plain_gate(paid, root, values, audit)
    bit = values[0] ^ values[1]
    prepared.pay(root.reports[bit])
    assert not any(child_receipts.intersection(row.pair) for row in prepared.rows[len(second.rows)+2:])
    assert len(prepared.rows) == 116
    return {**evidence, "parent": parent_reading, "paid_report": bit, "history": serial(prepared.rows)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--balanced", action="store_true")
    parser.add_argument("--all-four-bit-words", action="store_true")
    parser.add_argument("--menus", action="store_true", help="check the exact draw cost at the direct J cuts")
    options = parser.parse_args()
    if options.menus:
        seed, rails, choices = nursery(2)
        gate = plan("gate", 2000, rails)
        result = {}
        for bits in (BITS[:1] if options.pilot else BITS):
            stage = pay_inputs(seed, choices, bits)
            prepare(stage, gate, [pair == bits for pair in BITS], True)
            paid = gate.meetings[BITS.index(bits)].pair
            query = RAW.MissingQuery(stage.rows)
            d, missing = R.missing_diagram(stage.state)
            menu = R.FIRST.READER.meeting_pairs(d, missing, stage.state.live)
            assert {name for pair in menu for name in pair} == query.live
            degrees = []
            for name in paid:
                others = sorted(query.live - {name})
                candidates = [R.step("degree trial", (name, target), 8500) for target in others]
                exact = offered(stage.state, candidates)
                assert exact == tuple(query.offered(c.pair) for c in candidates)
                degrees.append(sum(exact))
            assert degrees == [67, 67] and len(query.live) == 92
            probability = sum((Fraction(1, len(query.live)*degree) for degree in degrees), Fraction(0))
            result["".join(map(str, bits))] = {"eligible": len(query.live), "payer_pair": paid,
                                               "payer_degrees": degrees, "draw_probability": str(probability)}
    elif options.balanced:
        opened, rails, leaves = nursery(4)
        children = plan("left", 2000, rails[:2]), plan("right", 3000, rails[2:])
        upper = plan("parent", 4000, tuple(child.rails for child in children))
        if options.all_four_bit_words:
            cases = tuple(product((0, 1), repeat=4))
        else:
            cases = ((1, 1, 1, 1),) if options.pilot else tuple(bits for bits in product((0, 1), repeat=4) if sum(bits) >= 3)
        result = {"balanced": {"".join(map(str, bits)): two_levels(opened, leaves, children, upper, bits, sum(bits) == 4)
                               for bits in cases},
                  "named_proposals": {tag: proposals(gate) for tag, gate in zip(("left", "right", "parent"), (*children, upper), strict=True)}}
    else:
        cases = ((0, 0),) if options.pilot else BITS
        result = {"direct": {"".join(map(str, bits)): one_level(bits, True) for bits in cases}}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
