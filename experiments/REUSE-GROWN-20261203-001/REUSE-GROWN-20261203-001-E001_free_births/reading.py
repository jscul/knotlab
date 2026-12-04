"""Signed readings in histories of accepted, zero-based NAE births.

Laws accumulate. Every terminal counterexample excludes a signed holding in
all prefixes. Only terminal holdings need an exact search for the first prefix.
"""

from collections import Counter, defaultdict
from functools import lru_cache
import importlib.util
from itertools import combinations, product
from pathlib import Path
import random
import sys

from pysat.solvers import Solver


WORDS = tuple("".join(bits) for bits in product("01", repeat=3))
NAE_WORDS = tuple(word for word in WORDS if word not in ("000", "111"))


def _raw_clauses(knots):
    for knot in knots:
        positive = tuple(x + 1 for x in knot)
        yield positive
        yield tuple(-x for x in positive)


def _readers(base_size, raw_count):
    previous = tuple(range(1, base_size + 1))
    readers = {}
    clauses = []
    level = 0
    while len(previous) > 3:
        if len(previous) % 3:
            raise ValueError("the base must consist of three equal ternary reading trees")
        level += 1
        current = []
        for i in range(0, len(previous), 3):
            output = raw_count + len(readers) + 1
            readers[level, i // 3] = output
            current.append(output)
            for a, b in combinations(previous[i:i + 3], 2):
                clauses.extend(((-a, -b, output), (a, b, -output)))
        previous = current
    if len(previous) != 3:
        raise ValueError("expected exactly three top readings")
    return readers, clauses


def _model_mask(model, count):
    bits = 0
    for literal in model:
        if 0 < literal <= count:
            bits |= 1 << (literal - 1)
    return bits


def _checked_model(mask, knot_masks):
    if not isinstance(mask, int) or mask < 0:
        raise ValueError("a terminal state must be a nonnegative bit mask")
    if any(mask & triple in (0, triple) for triple in knot_masks):
        raise ValueError("supplied terminal witness violates an accepted knot")


def _terminal_holders(knots, names, base_size, raw_count, supplied):
    readers, reader_clauses = _readers(base_size, raw_count)
    knot_masks = [sum(1 << x for x in knot) for knot in knots]
    supplied = tuple(supplied)
    for mask in supplied:
        _checked_model(mask, knot_masks)
    candidates = {(x, key, sign) for x in names for key in readers for sign in (-1, 1)}
    stats = {"signed_pairs": len(candidates), "supplied_states": len(supplied),
             "terminal_models_used": 0, "terminal_pin_queries": 0, "separating_states_hex": []}

    def screen(mask):
        _checked_model(mask, knot_masks)
        old_count = len(candidates)
        values = [bool(mask & (1 << i)) for i in range(base_size)]
        reading_bits = {}
        for key in readers:
            if key[1] == 0:
                values = [sum(values[i:i + 3]) >= 2 for i in range(0, len(values), 3)]
            reading_bits[key] = values[key[1]]
        for x, key, sign in tuple(candidates):
            same = bool(mask & (1 << x)) == reading_bits[key]
            if same != (sign == 1):
                candidates.discard((x, key, sign))
        stats["terminal_models_used"] += 1
        if len(candidates) < old_count:
            stats["separating_states_hex"].append(hex(mask))

    for mask in supplied:
        if not candidates:
            break
        screen(mask)
    if candidates:
        with Solver(name="g4", bootstrap_with=[*_raw_clauses(knots), *reader_clauses]) as solver:
            randomizer = random.Random(790447)
            for _ in range(12):
                solver.set_phases([v if randomizer.getrandbits(1) else -v for v in range(1, raw_count + 1)])
                if not solver.solve():
                    raise ValueError("a recorded terminal stage has no allowed state")
                screen(_model_mask(solver.get_model(), raw_count))
                if not candidates:
                    break
            # All laws and readings commute with global complementation.
            for x, key, sign in sorted(candidates):
                if (x, key, sign) not in candidates:
                    continue
                stats["terminal_pin_queries"] += 1
                if solver.solve(assumptions=[-readers[key], (x + 1) * sign]):
                    screen(_model_mask(solver.get_model(), raw_count))
                    if (x, key, sign) in candidates:
                        raise AssertionError("a separating state must separate the two values")
    stats["failed_signed_holds_by_state"] = stats["signed_pairs"] - len(candidates)
    return sorted(candidates), stats


class PrefixQueries:
    """Law switches read exact prefixes and single original-law deletions."""

    def __init__(self, knots, raw_count, base_size):
        self.raw_count = raw_count
        self.readers, clauses = _readers(base_size, raw_count)
        first = raw_count + len(self.readers) + 1
        self.guards = list(range(first, first + len(knots)))
        for knot, guard in zip(knots, self.guards):
            clauses.extend([(-guard, *clause) for clause in _raw_clauses((knot,))])
        self.solver = Solver(name="g4", bootstrap_with=clauses)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.solver.delete()

    def word(self, ports, bits, active):
        pins = [port if bit == "1" else -port for port, bit in zip(ports, bits)]
        return self.solver.solve(assumptions=[*active, *pins])

    def words(self, ports, active):
        return [word for word in WORDS if self.word(ports, word, active)]

    def first_holding(self, nstart, birth, output, key, sign):
        left, right = birth, len(self.guards) - nstart
        while left < right:
            mid = (left + right) // 2
            pins = [*self.guards[:nstart + mid], -self.readers[key], (output + 1) * sign]
            if self.solver.solve(assumptions=pins):
                left = mid + 1
            else:
                right = mid
        return left

    def deletions(self, ports, active, nstart, *, witnesses=False):
        needed = []
        states = {}
        for i in range(nstart):
            if self.word(ports, "000", active[:i] + active[i + 1:]):
                needed.append(i)
                if witnesses:
                    states[str(i)] = hex(_model_mask(self.solver.get_model(), self.raw_count))
        return needed, states


def _audit_positive(start, history, base_size, raw_count, event):
    """Independent unswitched model, eight-row majority encoding and raw witness replay."""
    readers = {}
    majority = []
    inputs = list(range(1, base_size + 1))
    level = 0
    while len(inputs) > 3:
        level += 1
        following = []
        for i in range(0, len(inputs), 3):
            v = raw_count + len(readers) + 1
            readers[level, i // 3] = v
            following.append(v)
            for bits in product((0, 1), repeat=3):
                mismatch = [(-x if bit else x) for x, bit in zip(inputs[i:i + 3], bits)]
                majority.append([*mismatch, v if sum(bits) >= 2 else -v])
        inputs = following
    ports = [p["raw"] + 1 if p["layer"] is None else p["sign"] * readers[p["layer"], p["index"]]
             for p in event["endpoints"]]

    def projection(knots, *, holders=False, only_equal=False):
        words = []
        with Solver(name="m22", bootstrap_with=[*_raw_clauses(knots), *majority]) as s:
            if holders:
                for p, port in zip(event["endpoints"], ports):
                    if p["layer"] is not None:
                        raw = p["raw"] + 1
                        if s.solve(assumptions=[raw, -port]) or s.solve(assumptions=[-raw, port]):
                            raise AssertionError("proposed output did not already hold its signed reading")
            for word in ("000", "111") if only_equal else WORDS:
                pins = [x if bit == "1" else -x for x, bit in zip(ports, word)]
                if s.solve(assumptions=pins):
                    words.append(word)
        return words

    if projection(start + history[:-1], holders=True) != event["before"] or projection(start + history) != event["after"]:
        raise AssertionError("independent full-word replay disagreed")
    needed = []
    for i in range(len(start)):
        kept = start[:i] + start[i + 1:] + history
        words = projection(kept, only_equal=True)
        if words:
            if words != ["000", "111"]:
                raise AssertionError("deletion must preserve complement symmetry")
            needed.append(i)
            mask = int(event["equal_word_deletion_witnesses_hex"][str(i)], 16)
            _checked_model(mask, [sum(1 << x for x in knot) for knot in kept])
            for p in event["endpoints"]:
                if p["layer"] is None:
                    bit = (mask >> p["raw"]) & 1
                else:
                    width = 3 ** p["layer"]
                    values = [(mask >> x) & 1 for x in range(p["index"] * width, (p["index"] + 1) * width)]
                    while len(values) > 1:
                        values = [int(sum(values[j:j + 3]) >= 2) for j in range(0, len(values), 3)]
                    bit = values[0] ^ (p["sign"] == -1)
                if bit != 0:
                    raise AssertionError("raw deletion witness did not give the reported equal word")
    if needed != event["needed_start"]:
        raise AssertionError("the independent deletion panel disagreed")
    return {"full_words_match": True, "verified_prior_holders": sum(p["layer"] is not None for p in event["endpoints"]),
            "individual_starting_deletions": len(start), "checked_raw_witnesses": len(needed)}


def _panel(start, births, base_size, raw_count, birth, replacements, query):
    endpoints = []
    ports = []
    for raw, choice in zip(births[birth - 1], replacements):
        key, sign = choice if choice else ((None, None), 1)
        endpoints.append({"raw": raw, "layer": key[0], "index": key[1], "sign": sign})
        ports.append(query.readers[key] * sign if choice else raw + 1)
    if len({abs(port) for port in ports}) != 3:
        return None
    stop = len(start) + birth
    before = query.words(ports, query.guards[:stop - 1])
    active = query.guards[:stop]
    after = query.words(ports, active)
    is_new = tuple(before) == WORDS and tuple(after) == NAE_WORDS
    needed, states = query.deletions(ports, active, len(start), witnesses=True) if is_new else ([], {})
    seen = {v for knot in start + births[:birth - 1] for v in knot}
    just_introduced = [p["raw"] for p in endpoints if p["raw"] not in seen]
    old_unsubstituted = [p["raw"] for p in endpoints
                         if p["layer"] is None and p["raw"] >= base_size and p["raw"] in seen]
    event = {"birth": birth, "endpoints": endpoints, "before": before, "after": after,
             "new_binding": is_new, "needed_start": needed, "equal_word_deletion_witnesses_hex": states,
             "all_three_readings": all(replacements), "all_start_needed": bool(needed) and len(needed) == len(start),
             "fresh_at_join": just_introduced, "prior_fresh_raw_ports": old_unsubstituted,
             "all_ports_are_start_values_or_registered_readings": not (just_introduced or old_unsubstituted),
             "controlled_positive": False, "private_control": None}
    if needed:
        event["without_start"] = query.words(ports, active[len(start):])
        event["independent_replay"] = _audit_positive(start, births[:birth], base_size, raw_count, event)
        control = _private_control(start, births[:birth], base_size, raw_count, endpoints)
        event["private_control"] = control
        event["controlled_positive"] = (control["before"] == before and control["after"] == after
                                        and not control["needed_start"] and control["gate_before"]["passed"]
                                        and control["gate_after"]["passed"])
    return event


def _partial_holders(knots, names, base_size):
    partial = Counter()
    for knot in knots:
        for a, b in combinations(knot, 2):
            if max(a, b) >= base_size or a // 3 != b // 3:
                continue
            out = next(x for x in knot if x not in (a, b))
            if out in names:
                partial[out, a // 3] += 1
    counts = Counter(partial.values())
    best = max(counts, default=0)
    example = min((key for key, score in partial.items() if score == best), default=None)
    return {"bottom_pairs_histogram": [len(names) * (base_size // 3) - len(partial),
                                       counts[1], counts[2], counts[3]],
            "max_pairs": best, "example_output_block": example}


@lru_cache(maxsize=None)
def _private_plan(layer, sign):
    """Build and certify an independent signed holder on local names.

    A positive nine-member reading uses the referee's 27-certificate private
    pairs. The second form excludes agreement of a winning certificate with
    the output through private witnesses. Each control gets its own gate check.
    """
    if layer not in (1, 2) or sign not in (-1, 1):
        raise ValueError("private controls support three- and nine-member readings")
    size = 3 ** layer
    output = size
    next_name = size + 1
    knots = []

    def allocate(count):
        nonlocal next_name
        names = tuple(range(next_name, next_name + count))
        next_name += count
        return names

    pairs = tuple(combinations(range(3), 2))
    if layer == 1:
        certificates = pairs
    else:
        certificates = [tuple(3 * i + a for a in first) + tuple(3 * j + b for b in second)
                        for i, j in pairs for first, second in product(pairs, repeat=2)]
    if layer == 2 and sign == 1:
        kind = "all 27 winning certificates on private row pairs"
        rows = []
        for certificate in certificates:
            pair = allocate(2)
            rows.append(pair)
            knots.extend((*pair, x) for x in certificate)
            knots.append((*pair, output))
        for tag, cycle in enumerate(((*range(13), 0), (0, *range(13, 27), 0))):
            for step, (a, b) in enumerate(zip(cycle, cycle[1:])):
                side = (tag + step) % 2
                knots.append((rows[a][side], rows[b][side], output))
    elif sign == 1:
        kind = "private pair for each two-input certificate"
        for a, b in certificates:
            p, q = allocate(2)
            knots.extend(((a, b, p), (a, b, q), (p, q, output)))
    else:
        kind = "private witnesses for each forbidden monochrome certificate"
        for certificate in certificates:
            # The three pairs cover every public place. The private NAE
            # excludes exactly the two monochrome public assignments.
            members = (*certificate, output)
            if len(members) == 3:
                cover = tuple(combinations(members, 2))
            else:
                a, b, c, d, e = members
                cover = ((a, b), (c, d), (a, e))
            witnesses = allocate(3)
            knots.extend((*pair, v) for pair, v in zip(cover, witnesses))
            knots.append(witnesses)
            if layer == 1:
                knots.append(members)  # Implied, required by the registered gate.
    # Check all public inputs and both output values with no starting law.
    with Solver(name="m22", bootstrap_with=_raw_clauses(knots)) as solver:
        for bits in product((0, 1), repeat=size):
            read = bits
            while len(read) > 1:
                read = tuple(int(sum(read[i:i + 3]) >= 2) for i in range(0, len(read), 3))
            expected = read[0] ^ (sign == -1)
            pins = [x + 1 if bit else -(x + 1) for x, bit in enumerate(bits)]
            good = output + 1 if expected else -(output + 1)
            if not solver.solve(assumptions=[*pins, good]) or solver.solve(assumptions=[*pins, -good]):
                raise AssertionError("private certificate changed an input or its signed reading")
    return kind, tuple(knots), next_name


@lru_cache(maxsize=1)
def _gate_reader():
    path = Path(__file__).resolve().parents[3] / "research/HOLD-STRICT-20261203-001/referee-R1/gate.py"
    name = "_reuse_grown_referee_gate"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module.check_gate


def _control_gate(knots):
    count = len({x for knot in knots for x in knot})
    if count > 128:
        from growth import faithful

        return {"passed": bool(faithful(knots)), "reader": "registered packed-word reader", "names": count}
    result = _gate_reader()(knots, stop_on_failure=True)
    return {"passed": result.passed, "reason": result.reason,
            "names": count, "first_missing": result.missing[:1], "first_tie": result.ties[:1],
            "first_other_shape": result.bonds[:1]}


def _private_control(start, births, base_size, raw_count, endpoints):
    """Replace prior incidence of the selected holders, preserving the join.

    Reuse the output identity to avoid a tied duplicate. Lay back removed
    historical laws if they are already implied by the replacement.
    """
    selected = [p for p in endpoints if p["layer"] is not None]
    selected_names = {p["raw"] for p in selected}
    removed = [i for i, knot in enumerate(births[:-1]) if selected_names.intersection(knot)]
    remove = set(removed)
    previous = [knot for i, knot in enumerate(births[:-1]) if i not in remove]
    plans = []
    next_name = raw_count
    for p in selected:
        layer, index, sign = p["layer"], p["index"], p["sign"]
        size = 3 ** layer
        kind, knots, count = _private_plan(layer, sign)
        local = [*range(index * size, (index + 1) * size), p["raw"],
                 *range(next_name, next_name + count - size - 1)]
        next_name += count - size - 1
        previous.extend(tuple(local[x] for x in k) for k in knots)
        plans.append({"output": p["raw"], "kind": kind, "input_words_verified": 2 ** size,
                      "private_names": count - size - 1, "private_knots": len(knots)})
    stage = [*start, *previous]
    already = {tuple(sorted(knot)) for knot in stage}
    anchors = []
    with Solver(name="m22", bootstrap_with=_raw_clauses(stage)) as solver:
        for i in removed:
            knot = births[i]
            if tuple(sorted(knot)) not in already and not solver.solve(assumptions=[-(v + 1) for v in knot]):
                anchors.append(i)
    before = [*stage, *(births[i] for i in anchors)]
    after = [*before, births[-1]]
    with PrefixQueries(after, next_name, base_size) as query:
        ports = [p["raw"] + 1 if p["layer"] is None else query.readers[p["layer"], p["index"]] * p["sign"]
                 for p in endpoints]
        before_words = query.words(ports, query.guards[:-1])
        after_words = query.words(ports, query.guards)
        needed, _ = query.deletions(ports, query.guards, len(start))
        without_start = query.words(ports, query.guards[len(start):])
    return {"before": before_words, "after": after_words, "needed_start": needed,
            "without_start": without_start, "plans": plans,
            "replaced_births": [i + 1 for i in removed], "implied_births_relaid": [i + 1 for i in anchors],
            "gate_before": _control_gate(before), "gate_after": _control_gate(after),
            "prefix_gate": "not claimed: matched intervention replaces earlier births"}


def analyze_history(start, births, *, base_size=27, terminal_states=()):
    """Read an ordered history. Admission of its singleton prefixes is checked by the runner."""
    start = tuple(tuple(k) for k in start)
    births = tuple(tuple(k) for k in births)
    knots = start + births
    for knot in knots:
        if len(knot) != 3 or len(set(knot)) != 3 or min(knot) < 0:
            raise ValueError("a raw knot requires three distinct nonnegative names")
    if any(x >= base_size for knot in start for x in knot):
        raise ValueError("starting names must belong to the registered reading groups")
    if len({tuple(sorted(knot)) for knot in knots}) != len(knots):
        raise ValueError("duplicate accepted knot")
    raw_count = max([base_size, *(x + 1 for knot in births for x in knot)])
    introduced = {}
    for i, knot in enumerate(births, 1):
        for x in knot:
            if x >= base_size:
                introduced.setdefault(x, i)
    terminal, screen = _terminal_holders(knots, introduced, base_size, raw_count, terminal_states)
    holders, events = [], []
    by_output = defaultdict(list)
    candidate_births = []
    reuse = {"by_prior_fresh_count": [0] * 4, "without_holder_by_prior_fresh_count": [0] * 4,
             "by_prior_unheld_fresh_count": [0] * 4,
             "by_prior_fresh_and_holding_count": [[0] * 4 for _ in range(4)],
             "by_just_introduced_count": [0] * 4, "by_start_name_count": [0] * 4,
             "first_raw_only_reuse": None, "raw_deletion_calibration": None}
    query = PrefixQueries(knots, raw_count, base_size) if terminal else None
    try:
        for output, key, sign in terminal:
            born = introduced[output]
            held = query.first_holding(len(start), born, output, key, sign)
            by_output[output].append((held, key, sign))
            holders.append({"output": output, "layer": key[0], "index": key[1], "sign": sign,
                            "introduced_at": born, "held_at": held})
        for birth, knot in enumerate(births, 1):
            earlier = sum(x in introduced and introduced[x] < birth for x in knot)
            new = sum(introduced.get(x) == birth for x in knot)
            reuse["by_prior_fresh_count"][earlier] += 1
            reuse["by_just_introduced_count"][new] += 1
            reuse["by_start_name_count"][3 - new - earlier] += 1
            options = [[(key, sign) for when, key, sign in by_output.get(x, ()) if when < birth] for x in knot]
            holding_count = sum(bool(choices) for choices in options)
            reuse["by_prior_unheld_fresh_count"][earlier - holding_count] += 1
            reuse["by_prior_fresh_and_holding_count"][earlier][holding_count] += 1
            if not any(options):
                reuse["without_holder_by_prior_fresh_count"][earlier] += 1
                if earlier and reuse["first_raw_only_reuse"] is None:
                    reuse["first_raw_only_reuse"] = birth
                continue
            candidate_births.append(birth)
            for replacements in product(*([None, *choices] for choices in options)):
                if any(replacements):
                    event = _panel(start, births, base_size, raw_count, birth, replacements, query)
                    if event is not None:
                        events.append(event)
        # The surviving written birth forbids both constant raw words for
        # every starting deletion. Check one actual single-law omission.
        chosen = reuse["first_raw_only_reuse"]
        if chosen is not None and start:
            knot = births[chosen - 1]
            with Solver(name="g4", bootstrap_with=_raw_clauses(start[1:] + births[:chosen])) as s:
                pins = [x + 1 for x in knot]
                zero = s.solve(assumptions=[-p for p in pins])
                one = s.solve(assumptions=pins)
                if zero or one:
                    raise AssertionError("a written NAE knot admitted a constant raw word")
            reuse["raw_deletion_calibration"] = {"birth": chosen, "start_deleted": 0,
                                                "permits_000": zero, "permits_111": one}
    finally:
        if query is not None:
            query.solver.delete()
    return {"positive": any(event["controlled_positive"] for event in events),
            "has_lower_deletion": any(event["needed_start"] for event in events),
            "positive_all_three_readings": any(e["controlled_positive"] and e["all_three_readings"] for e in events),
            "positive_all_start_needed": any(e["controlled_positive"] and e["all_start_needed"] for e in events),
            "holders": holders, "events": events, "candidate_births": candidate_births,
            "raw_reuse": reuse, "partial_holders": _partial_holders(knots, introduced, base_size), "screen": screen}
