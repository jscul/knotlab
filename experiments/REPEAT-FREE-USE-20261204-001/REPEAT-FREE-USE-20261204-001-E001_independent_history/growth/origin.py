"""Produce one ordered donor from independent height-two PAIR-GROW starts."""

from functools import cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random
import sys
from time import perf_counter

import networkx as nx
import numpy as np
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PAIR_GROW = ROOT / "research/PAIR-GROW-20261203-001"
OUT = ROOT / "artifacts" / HERE.parent.parent.name / HERE.parent.name / "growth/origin.json"
SETTINGS = ("2", "P6", "0", "pair", "s", "k0", "20")
REFERENCES = ((1, 0), (11, 0), (11, 1))
SEEDS = tuple(range(202612041000000, 202612041000008))
WIDTH = 27
BLOCKS = tuple(range(28, 37))
TOP = (37, 38, 39)
THREE_BITS = tuple(product((0, 1), repeat=3))


def _encode(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def _digest(value):
    return sha256(_encode(value)).hexdigest()


def _source(path):
    return {"path": str(path.relative_to(ROOT)), "sha256": sha256(path.read_bytes()).hexdigest()}


@cache
def _program():
    sys.path.insert(0, str(PAIR_GROW))
    import pairgrow

    if Path(pairgrow.__file__).resolve() != PAIR_GROW / "pairgrow.py":
        raise ValueError("wrong PAIR-GROW source module")
    return pairgrow


def _archive(seed, row):
    path = PAIR_GROW / "out" / f"h2_P6_r0_pair_s_k0_R20_{seed}.json"
    archive = json.loads(path.read_bytes())
    record = archive["rows"][row]
    if (tuple(archive["argv"][:7]) != SETTINGS or int(archive["argv"][-1]) != seed
            or record["run"] != row or not record["finished"]
            or not record["thinned"]["strict"] or not record["thinned"]["gate"]):
        raise ValueError("archived comparison is not the specified completed donor")
    return record, {**_source(path), "seed": seed, "row": row}


def _majority(state, width):
    return tuple(sum((state >> x) & 1 for x in range(a, a + 3)) >= 2 for a in range(0, width, 3))


def _mixed(state, knot):
    return 0 < sum((state >> x) & 1 for x in knot) < 3


def _table(clauses, inputs, output):
    for bits in THREE_BITS:
        clause = [-var if bit else var for var, bit in zip(inputs, bits)]
        clauses.append(clause + [output if sum(bits) >= 2 else -output])


def _literals(variables, bits):
    return [var if value else -var for var, value in zip(variables, bits, strict=True)]


def _state(solver):
    return sum(1 << (lit - 1) for lit in solver.get_model() if 0 < lit <= WIDTH)


def _raw_count(knots):
    # Under fixed first and second groups, each knot either fixes a third
    # group bit or leaves it free. Distinction zero is fixed by complementation.
    lower = np.arange(0, 1 << 18, 2, dtype=np.uint32)
    one = np.zeros(len(lower), dtype=np.uint16)
    zero = np.zeros(len(lower), dtype=np.uint16)
    for a, b, c in knots:
        mask = (1 << a) | (1 << b)
        pinned = lower & mask
        one[pinned == 0] |= 1 << (c - 18)
        zero[pinned == mask] |= 1 << (c - 18)
    counts = np.array([1 << (9 - word.bit_count()) for word in range(1 << 9)], dtype=np.uint16)
    return 2 * int(counts[(one | zero)[(one & zero) == 0]].sum(dtype=np.int64))


def _faithful(knots):
    # On a tripartite roster all mixed words follow from group constants.
    # Two opposite constant groups leave the third group completely free,
    # so only equal words on unwritten tripartite triples need a query.
    held = set(v for knot in knots for v in knot)
    written = set(knots)
    clauses = list(_program().nae_clauses(knots))
    tested = 0
    with Solver(name="maplesat", bootstrap_with=clauses) as solver:
        for triple in product(*(sorted(held & set(range(lo, lo + 9))) for lo in (0, 9, 18))):
            if triple in written:
                continue
            tested += 1
            if not solver.solve(assumptions=[-v - 1 for v in triple]):
                return {"passes": False, "unwritten_tested": tested, "first_missing": [triple, "000"]}
    return {"passes": True, "unwritten_tested": tested, "first_missing": None}


def _reading(knots, upper):
    if (not knots or len(set(knots)) != len(knots)
            or any(tuple(v // 9 for v in knot) != (0, 1, 2) for knot in knots)):
        raise ValueError("expected distinct lower knots on the three recorded groups")
    clauses = []
    for i, var in enumerate(BLOCKS):
        _table(clauses, tuple(range(3 * i + 1, 3 * i + 4)), var)
    for i, var in enumerate(TOP):
        _table(clauses, BLOCKS[3 * i:3 * i + 3], var)
    selectors = tuple(range(40, 40 + len(knots)))
    for knot, selector in zip(knots, selectors, strict=True):
        clauses.extend(([-selector] + [x + 1 for x in knot], [-selector] + [-x - 1 for x in knot]))

    with Solver(name="maplesat", bootstrap_with=clauses) as solver:
        def query(level, names, bits, omitted=None):
            active = [var if i != omitted else -var for i, var in enumerate(selectors)]
            variables = tuple((BLOCKS if level == 1 else TOP)[x] for x in names)
            if not solver.solve(assumptions=active + _literals(variables, bits)):
                return None
            state = _state(solver)
            block_bits = _majority(state, WIDTH)
            block_word = sum(value << i for i, value in enumerate(block_bits))
            readings = block_bits if level == 1 else _majority(block_word, 9)
            if (tuple(readings[x] for x in names) != bits
                    or any(not _mixed(state, knot) for i, knot in enumerate(knots) if i != omitted)):
                raise ValueError("reading witness fails its literal replay")
            return state

        def words(level, names):
            return {"".join(map(str, bits)): None if (state := query(level, names, bits)) is None else hex(state)
                    for bits in THREE_BITS}

        top_words = words(0, (0, 1, 2))
        upper_words = [{"knot": knot, "words": words(1, knot)} for knot in upper]
        top_bound = top_words["000"] is None and top_words["111"] is None
        upper_bound = sum(row["words"]["000"] is None and row["words"]["111"] is None for row in upper_words)
        mixed_words = {"001", "010", "011", "100", "101", "110"}
        native_words = ({word for word, state in top_words.items() if state is not None} == mixed_words
                        and all({word for word, state in row["words"].items() if state is not None} == mixed_words
                                for row in upper_words))
        lifts = []
        missing = []
        for bits in product((0, 1), repeat=9):
            word = sum(bit << i for i, bit in enumerate(bits))
            if not all(_mixed(word, knot) for knot in upper):
                continue
            constant = sum(7 << (3 * i) for i, bit in enumerate(bits) if bit)
            state = constant if all(_mixed(constant, knot) for knot in knots) else query(1, tuple(range(9)), bits)
            if state is None:
                missing.append(hex(word))
            else:
                lifts.append([hex(word), hex(state), state == constant])

        removals = []
        for i, knot in enumerate(knots):
            released = [query(0, (0, 1, 2), (sign,) * 3, omitted=i) for sign in (0, 1)]
            if (released[0] is None) != (released[1] is None):
                raise ValueError("opposite top signs disagree after a single deletion")
            if top_bound and any(state is not None and _mixed(state, knot) for state in released):
                raise ValueError("released state must violate the removed knot")
            removals.append({"index": i, "knot": knot,
                             "top_equal_states": [None if state is None else hex(state) for state in released],
                             "removed_knot_words": [None if state is None else
                                                    "".join(str(state >> v & 1) for v in knot) for state in released]})

    needed = sum(row["top_equal_states"][0] is not None for row in removals) if top_bound else None
    faithful = _faithful(knots)
    upper_set = set(upper)
    summary = {"knots": len(knots), "strict": top_bound and needed == len(knots) and upper_bound == len(upper),
               "top bound": top_bound, "knots needed at the top": needed, "crossings bound": {"1": upper_bound},
               "gate": faithful["passes"], "off the crossings": sum(tuple(x // 3 for x in knot) not in upper_set for knot in knots),
               "states of the layer above lost": len(missing)}
    return {"summary": summary, "raw_state_count": _raw_count(knots), "raw_gate": faithful,
            "top_words": top_words, "upper_words": upper_words, "all_seven_readings_nae": native_words,
            "upper_lifts": sorted(lifts, key=lambda row: int(row[0], 16)), "missing_upper_words": missing,
            "upper_allowed": len(lifts) + len(missing), "constant_lifts": sum(row[2] for row in lifts),
            "single_lower_removals": removals}


def _prefixes(knots, upper):
    if not _faithful(knots)["passes"]:
        raise ValueError("the retained chronological endpoint is not faithful")
    with Solver(name="maplesat") as solver:
        rows = []
        held = set()
        before = []
        for i, knot in enumerate(knots):
            fresh = sorted(set(knot) - held)
            state = None
            if not fresh:
                if not solver.solve(assumptions=[-v - 1 for v in knot]):
                    raise ValueError("a retained knot was already hollow before its birth")
                state = _state(solver)
                if any(not _mixed(state, t) for t in before) or any(state >> v & 1 for v in knot):
                    raise ValueError("saved prefix witness fails literal replay")
            if not any(set(u) == {v // 3 for v in knot} for u in upper):
                blocks = tuple(v // 3 for v in knot)
                if any(all(_mixed(w, u) for u in upper) and not _mixed(w, blocks) for w in range(1 << 9)):
                    raise ValueError("a retained knot breaks the k0 condition")
            rows.append({"index": i, "fresh": fresh, "before_equal_zero": None if state is None else hex(state)})
            for clause in _program().nae_clauses([knot]):
                solver.add_clause(clause)
            held.update(knot)
            before.append(knot)
    return rows


def _incidence(knots):
    graph = nx.Graph()
    graph.add_nodes_from(range(WIDTH))
    for i, knot in enumerate(knots, WIDTH):
        graph.add_edges_from((i, name) for name in knot)
    return graph


def _comparisons(knots):
    graph = _incidence(knots)
    result = []
    for seed, row in REFERENCES:
        reference, source = _archive(seed, row)
        other = _incidence(reference["thinned list"])
        matcher = nx.algorithms.isomorphism.GraphMatcher(graph, other)
        same = matcher.is_isomorphic()
        result.append({**source, "knots": len(reference["thinned list"]),
                       "base_sha256": _digest(reference["thinned list"]), "isomorphic": same,
                       "incidence_mapping": sorted(matcher.mapping.items()) if same else None})
    return result


def _attempt(seed):
    pg = _program()
    layers = pg.load_layers(2, "P6", 0)
    upper = layers[1]
    words = pg.A.nae_states(9, upper)
    units = pg.components(upper)
    pools = [pg.unit_pool(unit, 2, "pair") for unit in units]
    layer = pg.Layer(2, upper, units, pools, "k0", words)
    rng = random.Random(seed)
    full, log, completed, _ = pg.grow_layer(layer, rng, np.random.default_rng(seed), "s", 20)
    grown = pg.read(layer, full, layers, words)
    record = {"seed": seed, "run": 0, "finished": completed, "units": log, "knots list": full, "grown": grown}
    if not completed:
        return {"record": record, "qualified": False, "reason": "unfinished"}
    thinned = pg.thin(layer, full, rng, upper)
    record.update({"thinned list": thinned, "thinned": pg.read(layer, thinned, layers, words)})
    retained = set(thinned)
    if [knot for knot in full if knot in retained] != thinned:
        raise ValueError("thinning changed the donor order")

    readouts = [_reading(roster, upper) for roster in (full, thinned)]
    if [_encode(readout["summary"]) for readout in readouts] != [_encode(record[key]) for key in ("grown", "thinned")]:
        raise ValueError("independent donor readings disagree with PAIR-GROW")
    isos = _comparisons(thinned)
    names = sorted({name for knot in thinned for name in knot})
    summary = record["thinned"]
    primary = (names == list(range(WIDTH)) and summary["strict"] and summary["gate"]
               and summary["states of the layer above lost"] == 0 and readouts[1]["all_seven_readings_nae"])
    qualified = primary and not any(item["isomorphic"] for item in isos)
    reason = None if qualified else "archived_isomorph" if primary else "incomplete_start_reading"
    return {"record": record, "qualified": qualified, "reason": reason, "names": names,
            "upper": upper, "raw_pool_sizes": list(map(len, pools)), "k0_pool_sizes": list(map(len, layer.pools)),
            "grown_reading": readouts[0], "thinned_reading": readouts[1], "isomorphism": isos,
            "retained_prefix_check": _prefixes(full, upper)}


def _sources():
    pg = _program()
    modules = (pg, pg.A, pg.G, pg.H3, pg.tied, pg.tied.tk, pg.tied.controls, pg.G.H, pg.G.apart, pg.tied.tk.ka)
    sources = {_source(Path(mod.__file__).resolve())["path"]: mod for mod in modules}
    return {name: sha256(Path(mod.__file__).read_bytes()).hexdigest() for name, mod in sorted(sources.items())}


def calibrate():
    start = perf_counter()
    attempt = _attempt(1)
    archived, source = _archive(1, 0)
    if any(_encode(value) != _encode(archived[key]) for key, value in attempt["record"].items() if key != "seed"):
        raise ValueError("stream one calibration differs from the published archive")
    print(json.dumps({"archive": source, "source_order_and_evidence_equal": True,
                      "full": attempt["record"]["grown"], "thinned": attempt["record"]["thinned"],
                      "raw_states": [attempt[p + "_reading"]["raw_state_count"] for p in ("grown", "thinned")],
                      "reference_matches": [row["isomorphic"] for row in attempt["isomorphism"]],
                      "seconds": perf_counter() - start}, indent=2))


def select():
    contract = HERE.parent / "contract.json"
    if json.loads(contract.read_bytes())["status"] != "Frozen":
        raise ValueError("donor scoring requires the frozen contract")
    if OUT.exists():
        raise FileExistsError(OUT)
    attempts = []
    selected = None
    for index, seed in enumerate(SEEDS):
        attempt = _attempt(seed)
        attempt["index"] = index
        attempts.append(attempt)
        if attempt["qualified"]:
            selected = attempt
            break
    base = None if selected is None else selected["record"]["thinned list"]
    info = {"format": "height-two-pristine-donor-v1", "contract": _source(contract), "producer": _source(Path(__file__)),
            "settings": SETTINGS, "seed_order": SEEDS, "seeds_examined": len(attempts), "one_run_per_seed": True,
            "attempts": attempts, "passed": base is not None, "outcome": "selected" if base is not None else "exhausted",
            "base": base, "base_sha256": None if base is None else _digest(base),
            "source": str((PAIR_GROW / "pairgrow.py").relative_to(ROOT)), "source_digests": _sources(),
            "reference_archives": [_archive(seed, row)[1] for seed, row in REFERENCES],
            "selected_seed": None if selected is None else selected["record"]["seed"],
            "selected_index": None if selected is None else selected["index"],
            "original_names": None if selected is None else selected["names"]}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("xb") as output:
        output.write(_encode(info) + b"\n")
    print(json.dumps({key: info[key] for key in ("selected_seed", "selected_index", "seeds_examined", "base_sha256")}))


if __name__ == "__main__":
    if sys.argv[1:] == ["calibrate"]:
        calibrate()
    elif sys.argv[1:] == ["select"]:
        select()
    else:
        raise SystemExit("Use origin.py calibrate or origin.py select.")
