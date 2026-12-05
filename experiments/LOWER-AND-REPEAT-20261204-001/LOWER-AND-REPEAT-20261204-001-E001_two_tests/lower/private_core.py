"""Make a private copy of the pre-use laws needed for two conditional tables.

Names and law indices are zero-based. Ports are ordered as the real reading
followed by the three distinctions in the proposed join. The caller supplies
only the pre-use knots and bin pins. The join never enters the thinning test.
"""

from contextlib import ExitStack
from itertools import product

from pysat.solvers import Solver


FOUR_WORDS = tuple("".join(bits) for bits in product("01", repeat=4))


def _pin(name, bit):
    return name + 1 if bit else -(name + 1)


def _clauses(knots):
    for knot in knots:
        positive = tuple(name + 1 for name in knot)
        yield positive
        yield tuple(-literal for literal in positive)


def conditional_words(knots, bins, ports):
    """Return the lexicographically ordered four-bit words in each bin."""
    if len(ports) != 4 or len(set(ports)) != 4:
        raise ValueError("expected four distinct ports, with the reading first")
    tables = []
    with Solver(name="g4", bootstrap_with=_clauses(knots)) as solver:
        for pins in bins:
            fixed = [_pin(name, bit) for name, bit in sorted(pins.items())]
            words = []
            for word in FOUR_WORDS:
                boundary = [_pin(name, bit == "1") for name, bit in zip(ports, word)]
                if solver.solve(assumptions=fixed + boundary):
                    words.append(word)
            tables.append(tuple(words))
    return tuple(tables)


def private_core(knots, bins, ports, *, shared, fresh_start, order="ascending"):
    """Thin in source order (or reverse) and copy the retained laws privately.

    The reading itself and the explicitly shared input names keep their
    identities. Every joining port receives a fresh name, even a port left
    unconstrained by the retained laws. The caller reserves fresh_start above
    all real names in its comparison. Result indices always refer to the
    supplied pre-use sequence, regardless of the deletion order.
    """
    knots = tuple(tuple(knot) for knot in knots)
    bins = tuple(dict(pins) for pins in bins)
    ports = tuple(ports)
    if len(ports) != 4 or len(set(ports)) != 4:
        raise ValueError("expected four distinct ports, with the reading first")
    if order not in ("ascending", "descending"):
        raise ValueError("order must be ascending or descending")
    if len(bins) != 2 or not bins[0] or bins[0].keys() != bins[1].keys():
        raise ValueError("the two bins must pin the same nonempty set of inputs")
    if any(pins[name] not in (0, 1) for pins in bins for name in pins):
        raise ValueError("bin values must be binary")
    if any(bins[0][name] == bins[1][name] for name in bins[0]):
        raise ValueError("the two bins must be complementary")
    if any(len(knot) != 3 or len(set(knot)) != 3 for knot in knots):
        raise ValueError("each NAE knot must have three distinct names")

    public = set(shared) | {ports[0]}
    if set(ports[1:]) & public or ports[0] in bins[0]:
        raise ValueError("the three join ports must be private and the reading must be unpinned")
    if not bins[0].keys() <= public:
        raise ValueError("every bin input must have the same identity in the private copy")
    raw_names = public | set(ports) | {name for knot in knots for name in knot}
    if any(type(name) is not int or name < 0 for name in raw_names):
        raise ValueError("distinction names must be nonnegative integers")
    largest = max(raw_names)
    if type(fresh_start) is not int or fresh_start <= largest:
        raise ValueError("fresh_start must exceed every raw distinction name")

    tables = conditional_words(knots, bins, ports)
    # A model under these clauses is a word newly admitted by a deletion.
    # Unassumed guards occur only negatively, so each omitted law can turn off.
    guards = [largest + 2 + i for i in range(len(knots))]
    guarded_rules = [
        (-guard, *clause)
        for guard, knot in zip(guards, knots)
        for clause in _clauses((knot,))
    ]
    active = dict.fromkeys(range(len(knots)))
    witnesses = {}
    with ExitStack() as stack:
        readers = []
        cores = []
        for pins, words in zip(bins, tables):
            solver = stack.enter_context(Solver(name="g4", bootstrap_with=guarded_rules))
            for name, bit in sorted(pins.items()):
                solver.add_clause([_pin(name, bit)])
            for word in words:
                solver.add_clause([-_pin(name, bit == "1") for name, bit in zip(ports, word)])
            if solver.solve(assumptions=guards):
                raise AssertionError("the full pre-use laws disagree with their own boundary table")
            readers.append(solver)
            cores.append(set(solver.get_core() or ()))

        indices = range(len(knots))
        if order == "descending":
            indices = reversed(indices)
        for i in indices:
            guard = guards[i]
            # A previous unsatisfiable core that omits this guard remains a
            # proof for its bin. Every guard in a cached core is still active.
            affected = [j for j, core in enumerate(cores) if guard in core]
            if affected:
                remaining = [guards[k] for k in active if k != i]
                for j in affected:
                    solver = readers[j]
                    if solver.solve(assumptions=remaining):
                        positive = {p - 1 for p in solver.get_model() if 0 < p <= largest + 1}
                        word = "".join("1" if name in positive else "0" for name in ports)
                        if word in tables[j] or len({name in positive for name in knots[i]}) != 1:
                            raise AssertionError("invalid boundary witness for a retained law")
                        witnesses[i] = {
                            "bin_index": j,
                            "new_word": word,
                            "raw_state_hex": hex(sum(1 << name for name in positive)),
                        }
                        break
                    cores[j] = set(solver.get_core() or ())
            if i not in witnesses:
                del active[i]

    wholly_shared = [i for i in active if set(knots[i]) <= public]
    if wholly_shared:
        raise ValueError(f"the private comparison would duplicate wholly shared laws {wholly_shared}")
    retained = [knots[i] for i in active]
    private_names = (set(ports) | {name for knot in retained for name in knot}) - public
    rename = {name: fresh_start + i for i, name in enumerate(sorted(private_names))}
    private_knots = [tuple(sorted(rename.get(name, name) for name in knot)) for knot in retained]
    private_ports = tuple(rename.get(name, name) for name in ports)
    private_tables = conditional_words(private_knots, bins, private_ports)
    if private_tables != tables:
        raise AssertionError("private relabelling failed to preserve the conditional boundary")

    return {
        "order": order,
        "ports": ports,
        "bins": bins,
        "shared": sorted(public),
        "unfixed_shared_inputs": sorted(public - bins[0].keys() - {ports[0]}),
        "source_indices": list(active),
        "source_laws": retained,
        "fresh_name_map": rename,
        "private_ports": private_ports,
        "private_laws": private_knots,
        "before_tables": tables,
        "private_before_tables": private_tables,
        "minimality_witnesses": {i: witnesses[i] for i in active},
    }
