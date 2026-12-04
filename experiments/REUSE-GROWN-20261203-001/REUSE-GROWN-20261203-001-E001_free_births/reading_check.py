"""Independent fixtures for the reading detector. Run this file directly."""

from itertools import combinations, count, pairwise, product

from pysat.solvers import MinisatGH


ALL_WORDS = frozenset("".join(word) for word in product("01", repeat=3))
NAE_WORDS = ALL_WORDS - {"000", "111"}
FREE_PAIR = {"00", "01", "10", "11"}
EQUAL_PAIR = {"00", "11"}
SMALL_START = ((0, 3, 6), (1, 4, 7), (2, 5, 8))
SMALL_READING = (0, 1, 2)
C_READING = ((18, 19, 20), (21, 22, 23), (24, 25, 26))


def value(bits, expression):
    if isinstance(expression, int):
        return bits[expression]
    return int(sum(value(bits, child) for child in expression) >= 2)


def raw_states(knots, names):
    for bits in product((0, 1), repeat=names):
        if all(bits[a] != bits[b] or bits[b] != bits[c] for a, b, c in knots):
            yield bits


def raw_projection(knots, observations, names=12):
    """Evaluate projected words directly on all raw assignments."""
    return {
        "".join(str(value(bits, expression) ^ (sign < 0)) for expression, sign in observations)
        for bits in raw_states(knots, names)
    }


def sat_projection(knots, observations, names):
    """Use full majority truth tables and a solver separate from the detector."""
    clauses = []
    for knot in knots:
        literals = tuple(x + 1 for x in knot)
        clauses.extend((literals, tuple(-x for x in literals)))
    next_auxiliary = count(names + 1)

    def literal(expression):
        if isinstance(expression, int):
            return expression + 1
        children = tuple(map(literal, expression))
        parent = next(next_auxiliary)
        for word in product((0, 1), repeat=3):
            mismatch = tuple(-x if bit else x for x, bit in zip(children, word))
            clauses.append((*mismatch, parent if sum(word) >= 2 else -parent))
        return parent

    ports = tuple(literal(expression) * sign for expression, sign in observations)
    with MinisatGH(bootstrap_with=clauses) as solver:
        return {
            "".join(word)
            for word in product("01", repeat=len(ports))
            if solver.solve(assumptions=[x if bit == "1" else -x for x, bit in zip(ports, word)])
        }


def holder_record(output, layer, index, sign, introduced_at, held_at):
    return {
        "output": output,
        "layer": layer,
        "index": index,
        "sign": sign,
        "introduced_at": introduced_at,
        "held_at": held_at,
    }


def endpoint_records(event):
    return tuple((port["raw"], port["layer"], port["index"], port["sign"])
                 for port in event["endpoints"])


def check_event(event, endpoints, needed_start):
    assert endpoint_records(event) == endpoints, event
    assert sorted(event["before"]) == sorted(ALL_WORDS), event
    assert sorted(event["after"]) == sorted(NAE_WORDS), event
    assert event["needed_start"] == needed_start, event


def negative_majority(block, output):
    return tuple((*pair, output) for pair in combinations(block, 2))


def check_signed_chronology(analyze_history):
    baseline = analyze_history(SMALL_START, (), base_size=9)
    assert not baseline["holders"] and not baseline["events"] and not baseline["positive"], baseline

    holding = negative_majority(SMALL_READING, 9)
    prior = SMALL_START + holding
    later = (9, 10, 11)
    signed = ((SMALL_READING, -1), (10, 1), (11, 1))
    unsigned = ((SMALL_READING, 1), (10, 1), (11, 1))
    pair = ((SMALL_READING, -1), (9, 1))
    assert raw_projection(SMALL_START + holding[:2], pair) == FREE_PAIR
    assert raw_projection(prior, pair) == EQUAL_PAIR
    assert raw_projection(prior, signed) == ALL_WORDS
    assert raw_projection(prior + (later,), signed) == NAE_WORDS
    assert raw_projection(prior + (later,), unsigned) == ALL_WORDS - {"011", "100"}
    assert raw_projection(holding + (later,), signed) == NAE_WORDS

    expected_holder = holder_record(9, 1, 0, -1, 1, 3)
    one_stage = analyze_history(SMALL_START, holding, base_size=9)
    assert expected_holder in one_stage["holders"], one_stage
    assert not one_stage["events"] and not one_stage["positive"], one_stage

    with_later = analyze_history(SMALL_START, holding + (later,), base_size=9)
    event, = with_later["events"]
    assert event["birth"] == 4, event
    check_event(event, ((9, 1, 0, -1), (10, None, None, 1), (11, None, None, 1)), [])
    assert not with_later["positive"], with_later
    sample = next(raw_states(prior + (later,), 12))
    supplied = sum(bit << i for i, bit in enumerate(sample))
    with_hint = analyze_history(SMALL_START, holding + (later,), base_size=9, terminal_states=(supplied,))
    for field in ("holders", "events", "positive"):
        assert with_hint[field] == with_later[field], with_hint

    early_births = holding[:1] + (later,) + holding[1:]
    assert raw_projection(SMALL_START + early_births[:2], signed) == ALL_WORDS
    early_use = analyze_history(SMALL_START, early_births, base_size=9)
    assert holder_record(9, 1, 0, -1, 1, 4) in early_use["holders"], early_use
    assert not early_use["events"] and not early_use["positive"], early_use


def check_alternate_readings(analyze_history):
    second_reading = (3, 4, 5)
    holding = negative_majority(SMALL_READING, 9) + negative_majority(second_reading, 9)
    later = (9, 10, 11)
    pair = ((second_reading, -1), (9, 1))
    assert raw_projection(SMALL_START + holding[:-1], pair) == FREE_PAIR
    assert raw_projection(SMALL_START + holding, pair) == EQUAL_PAIR
    for reading in (SMALL_READING, second_reading):
        observations = ((reading, -1), (10, 1), (11, 1))
        assert raw_projection(SMALL_START + holding, observations) == ALL_WORDS
        assert raw_projection(SMALL_START + holding + (later,), observations) == NAE_WORDS

    result = analyze_history(SMALL_START, holding + (later,), base_size=9)
    assert holder_record(9, 1, 0, -1, 1, 3) in result["holders"], result
    assert holder_record(9, 1, 1, -1, 1, 6) in result["holders"], result
    events = [event for event in result["events"] if event["birth"] == 7]
    by_reading = {event["endpoints"][0]["index"]: event for event in events}
    assert len(events) == 2 and set(by_reading) == {0, 1}, events
    for index, event in by_reading.items():
        check_event(event, ((9, 1, index, -1), (10, None, None, 1), (11, None, None, 1)), [])


def tower_fixture(*, fresh):
    """The recorded P6² own-pair and fresh-pair C holdings with one later knot.

    Construction: HOLD-STRICT-20261203-001/referee-R1/upper_check.py.
    """
    digits = tuple((i, i, (i + step) % 3) for step, i in product(range(2), range(3)))
    height_one = tuple((i, 3 + j, 6 + k) for i, j, k in digits)
    start = tuple(tuple(3 * a + b for a, b in zip(knot, letter))
                  for knot, letter in product(height_one, digits))
    own_pairs = tuple(zip(range(9), range(9, 18)))
    holding = []
    if fresh:
        pairs = tuple(zip(range(27, 36), range(36, 45)))
        output = 45
        holding.extend((c, *pairs[a]) for a, _, c in start)
        holding.extend((*pair, output) for pair in pairs)
    else:
        output = 27
        pairs = own_pairs
    holding.extend((*pair, output) for pair in own_pairs)
    orders = ((0, 1, 4, 5, 6, 0), (0, 2, 3, 7, 8, 0))
    for order_index, order in enumerate(orders):
        for step, (left, right) in enumerate(pairwise(order)):
            member = (order_index + step) % 2
            holding.append(tuple(sorted((pairs[left][member], pairs[right][member], output))))
    return start, tuple(holding), (output, output + 1, output + 2)


def check_starting_law_dependence(analyze_history, *, fresh):
    start, holding, later = tower_fixture(fresh=fresh)
    assert len(start) == 36 and len(holding) == (64 if fresh else 19)
    output, left, right = later
    names = right + 1
    before = start + holding
    observations = ((C_READING, 1), (left, 1), (right, 1))
    pair = ((C_READING, 1), (output, 1))
    assert sat_projection(before[:-1], pair, names) == FREE_PAIR
    assert sat_projection(before, pair, names) == EQUAL_PAIR
    assert sat_projection(before, observations, names) == ALL_WORDS
    assert sat_projection(before + (later,), observations, names) == NAE_WORDS
    expected_without_start = NAE_WORDS if fresh else ALL_WORDS
    assert sat_projection(holding + (later,), observations, names) == expected_without_start
    for omitted in range(len(start)):
        reduced = start[:omitted] + start[omitted + 1:] + holding + (later,)
        assert sat_projection(reduced, observations, names) == expected_without_start, omitted

    result = analyze_history(start, holding + (later,))
    first_name = next(i for i, knot in enumerate(holding, 1) if output in knot)
    assert holder_record(output, 2, 2, 1, first_name, len(holding)) in result["holders"], result
    endpoints = ((output, 2, 2, 1), (left, None, None, 1), (right, None, None, 1))
    event, = (event for event in result["events"]
              if event["birth"] == len(holding) + 1 and endpoint_records(event) == endpoints)
    check_event(event, endpoints, [] if fresh else list(range(36)))
    if not fresh:
        assert result["positive"], result
        witnesses = event["equal_word_deletion_witnesses_hex"]
        assert set(witnesses) == {str(i) for i in range(len(start))}, event
        for index, serialized in witnesses.items():
            omitted = int(index)
            mask = int(serialized, 16)
            assert 0 <= mask < 1 << names, (index, serialized)
            bits = tuple(mask >> x & 1 for x in range(names))
            reduced = start[:omitted] + start[omitted + 1:] + holding + (later,)
            assert all(bits[a] != bits[b] or bits[b] != bits[c] for a, b, c in reduced), index
            assert value(bits, C_READING) == bits[left] == bits[right], index
        private = event["private_control"]
        assert private is not None, event
        assert sorted(private["before"]) == sorted(ALL_WORDS), private
        assert sorted(private["after"]) == sorted(NAE_WORDS), private
        assert private["needed_start"] == [], private
        assert sorted(private["without_start"]) == sorted(NAE_WORDS), private
        assert private["gate_before"]["passed"] and private["gate_after"]["passed"], private


def main():
    from reading import analyze_history

    check_signed_chronology(analyze_history)
    check_alternate_readings(analyze_history)
    check_starting_law_dependence(analyze_history, fresh=False)
    check_starting_law_dependence(analyze_history, fresh=True)
    print("Passed reading chronology, signed substitution, alternate readings and starting-law controls.")


if __name__ == "__main__":
    main()
