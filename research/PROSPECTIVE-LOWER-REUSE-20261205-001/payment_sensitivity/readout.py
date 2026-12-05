"""Compare complete states on the selected group-6 payment sensitivity arm."""

from collections.abc import Mapping
from contextlib import ExitStack
from hashlib import sha256
from itertools import islice, product
import json

from pysat.solvers import Cadical195


ARMS = ("actual", "omit_M", "omit_starting")
Q = (0, 8, 9, 21)
AXES = (0, 8, 9, 35)
SIGNS = (("0100", "0101"), ("1011", "1010"))
WORDS = tuple(map("".join, product("01", repeat=4)))
FLIP = str.maketrans("01", "10")
M, D, N = (8, 10, 18), (0, 11, 22), (5, 9, 35)
BIRTH = 62
ORIGINALS = tuple(range(27))
MASK = (1 << len(ORIGINALS)) - 1
R, P, PRIVATE_Q, Z = PRIVATE = (27, 28, 29, 30)
T, H, C = 10, 8, 2
SPONSORS = ((C, T, R), (C, R, P), (R, P, PRIVATE_Q), (H, P, PRIVATE_Q))
SUBSTITUTE = (H, T, PRIVATE_Q)
BEFORE_SHA = "dcffdc9d30cbe22471ab541e8d2ea68d5102e62954ec9676d866d18ebde2b017"
AFTER_SHA = "b378dd45c0e40d85a5ef2b7439caf6d41b40dbcf086faad945abe2d5cb2edc4b"
INPUT_SHAS = {"0100": "fdf206a2750a08c90c4fc5282d5f7834927a2d58e601debc76d07a36b89313eb",
              "1011": "cd743080fa0e01249d9c459d6b62d3df1603ef03f8fa153246af9b4763eb35b8"}


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def _word(state, axes):
    return "".join(str(state >> v & 1) for v in axes)


def _pins(axes, word):
    return [v + 1 if bit == "1" else -v - 1 for v, bit in zip(axes, word, strict=True)]


FORBIDDEN = tuple(word for word, _ in SIGNS)
Q_CLAUSES = tuple(tuple(-lit for lit in _pins(Q, word)) for word in FORBIDDEN)


def _remap(names):
    return tuple(v if v < R else v + len(PRIVATE) for v in names)


def _carry(state):
    return (state & MASK) | ((state >> R) << (Z + 1))


def _read_real(state):
    return (state & MASK) | ((state >> (Z + 1)) << R)


def _lift(state, x):
    return (_carry(state) | (1 - (state >> C & 1)) << R | (state >> H & 1) << P
            | (1 - (state >> H & 1)) << PRIVATE_Q | (1 - (state >> x & 1)) << Z)


def _law(state, knot):
    return len({state >> v & 1 for v in knot}) == 2


def _holds(state, stage, restrictions=()):
    return all(_law(state, knot) for knot in stage) and all(
        any((state >> (abs(lit) - 1) & 1) == (lit > 0) for lit in clause) for clause in restrictions)


def _source(base, private, x):
    _require(type(x) is int and x in (11, 22) and set(private) == set(ARMS), "invalid selected source arm or endpoint")
    paid = {arm: tuple(map(tuple, private[arm])) for arm in ARMS}
    extra = paid["actual"][-2:]
    _require(len(extra) == 2 and all(len(k) == len(set(k)) == 3 for k in extra)
             and extra[1] == (11, 22, Z) and {x, Z} < set(extra[0]), "wrong added sponsor laws")
    companion, = set(extra[0]) - {x, Z}
    _require(companion in set(ORIGINALS) - set(D + M + Q), "wrong new sponsor companion")
    raw = {"actual": base + (M,), "omit_M": base, "omit_starting": base[:1] + base[2:] + (M,)}
    extras = {}
    for arm in ARMS:
        stage = paid[arm]
        additions = SPONSORS + ((SUBSTITUTE,) if arm == "omit_M" else ()) + extra
        _require(stage[-2:] == extra and len(stage) == len(set(stage))
                 and set(stage) == set(raw[arm] + additions), "a supplied arm changes the recorded law set")
        extras[arm] = additions
    return raw, paid, extras, extra, companion


def _prove_lift(additions, x):
    local_names = sorted({v for stage in additions.values() for knot in stage for v in knot if v < R})
    tests = 0
    for bits in product((0, 1), repeat=len(local_names)):
        state = sum(bit << v for bit, v in zip(bits, local_names, strict=True))
        lifted = _lift(state, x)
        _require(_read_real(lifted) == state and all(_holds(lifted, stage) for stage in additions.values()),
                 "the proposed lift fails on an unpinned local state")
        tests += 1
    return {"real_names": local_names, "local_assignments_verified": tests,
            "values_in_private_order": {"r": "1-c", "p": "h", "q": "1-h", "z": "1-x"},
            "literal_projection": "Each paid arm contains exactly the shifted raw laws and the listed private laws. "
                                  "The local lift satisfies every private law with every raw value unchanged. "
                                  "Forgetting private names preserves every shifted raw law."}


class _World:
    def __init__(self, stack, stage, restrictions=()):
        self.stage = stage
        self.restrictions = restrictions
        formula = [[sign * (v + 1) for v in knot] for knot in stage for sign in (1, -1)]
        self.solver = stack.enter_context(Cadical195(bootstrap_with=formula + list(restrictions)))

    def state(self, axes, word, original=None):
        pins = _pins(axes, word)
        if original is not None:
            pins.extend(v + 1 if original >> v & 1 else -v - 1 for v in ORIGINALS)
        if not self.solver.solve(assumptions=pins):
            return None
        state = sum(1 << (lit - 1) for lit in self.solver.get_model() if lit > 0)
        _require(_holds(state, self.stage, self.restrictions) and _word(state, axes) == word
                 and (original is None or state & MASK == original), "a decoded SAT witness changes a pinned value or law")
        return state

    def table(self, axes):
        found = {word: hex(state) for word in WORDS if (state := self.state(axes, word)) is not None}
        _require({w.translate(FLIP) for w in found} == set(found), "a table loses complement symmetry")
        return found


def _tables(raw, paid, x):
    output, lift_count = {}, 0
    for arm in ARMS:
        row = output[arm] = {}
        with ExitStack() as stack:
            for suffix, q in (("", ()), ("_with_Q", Q_CLAUSES)):
                ordinary, private = _World(stack, raw[arm], q), _World(stack, paid[arm], q)
                physical = {"target": ordinary.table(AXES), "Q": ordinary.table(Q)}
                mapped = {"target": private.table(_remap(AXES)), "Q": private.table(Q)}
                row["raw" + suffix], row["paid" + suffix] = physical, mapped
                for table in physical.values():
                    for value in table.values():
                        state = int(value, 16)
                        lifted = _lift(state, x)
                        _require(_read_real(lifted) == state and _holds(lifted, paid[arm], q),
                                 "a complete raw table witness fails to lift with all real values fixed")
                        lift_count += 1
        row["matches"] = all(set(row["raw" + suffix][table]) == set(row["paid" + suffix][table])
                             for suffix in ("", "_with_Q") for table in ("target", "Q"))
    return output, lift_count


def _fixed_switches(known, raw_after, paid_before, paid_after, physical_width, x):
    if isinstance(known, Mapping):
        known = known["actual_witnesses"]
    aliases = {"omit_source": "omit_M", "omit_lower": "omit_starting", "omit_M": "omit_M", "omit_starting": "omit_starting"}
    data = {}
    for row in known:
        arm, word = aliases[row.get("cut", row.get("omitted"))], row["reading_word"]
        value = row["actual_state_hex"]
        state = int(value, 16) if isinstance(value, str) else value
        _require((arm, word) not in data and type(state) is int and 0 <= state < 1 << physical_width,
                 "duplicate or malformed fixed restoration")
        data[arm, word] = state
    _require(set(data) == set(product(ARMS[1:], FORBIDDEN)), "expected both fixed restorations for each cut")

    checks = []
    for arm, word in product(ARMS[1:], FORBIDDEN):
        state = data[arm, word]
        erased = M if arm == "omit_M" else D
        original_q = _word(state, Q)
        _require(_holds(state, raw_after[arm]) and _word(state, AXES) == word and original_q in FORBIDDEN
                 and not _law(state, erased), "an archived fixed restoration fails its literal cut")
        rows = []
        for bits in WORDS:
            value = _carry(state) | sum(int(bit) << v for bit, v in zip(bits, PRIVATE, strict=True))
            row = {"private_word": bits, "state_hex": hex(value)}
            for phase, paid in (("before", paid_before), ("after", paid_after)):
                row[phase] = {"off": _holds(value, paid[arm]), "on": _holds(value, paid["actual"]),
                              "off_with_Q": _holds(value, paid[arm], Q_CLAUSES)}
            rows.append(row)
        lift = _lift(state, x)
        counts = {phase: {part: sum(row[phase][part] for row in rows) for part in ("off", "on", "off_with_Q")}
                  for phase in ("before", "after")}
        passes = all(v["off"] and not v["on"] and not v["off_with_Q"] for v in counts.values()) and _holds(lift, paid_after[arm])
        checks.append({"arm": arm, "word": word, "raw_state_hex": hex(state), "Q_word": original_q,
                       "erased_law": list(erased), "erased_word": _word(state, erased),
                       "constructive_lift_hex": hex(lift), "counts": counts, "private_assignments": rows, "passes": passes})
    return checks


def _project_inputs(stage, lost):
    with ExitStack() as stack:
        world = _World(stack, stage)
        found = {}
        while (state := world.state(AXES, lost)) is not None:
            original = state & MASK
            _require(original not in found, "projected blocking returned a repeated original input")
            found[original] = state
            world.solver.add_clause([-v - 1 if original >> v & 1 else v + 1 for v in ORIGINALS])
        return found


def _same_original_inputs(raw_before, raw_after, paid_before, paid_after, x):
    result, signed_sets = {}, []
    for lost, sibling in SIGNS:
        before = _project_inputs(raw_before["actual"], lost)
        domains = {arm: {phase: [] for phase in ("before_lost", "after_sibling")} for arm in ARMS}
        example = None
        with ExitStack() as stack:
            post = _World(stack, raw_after["actual"])
            for original, prior in sorted(before.items()):
                found = post.state(AXES, sibling, original)
                lifted = {}
                for arm in ARMS:
                    for phase, state, stage in (("before_lost", prior, paid_before[arm]), ("after_sibling", found, paid_after[arm])):
                        if state is None:
                            continue
                        extended = _lift(state, x)
                        _require(_read_real(extended) == state and state & MASK == original and _holds(extended, stage),
                                 "a complete state fails the fixed-original paid comparison")
                        domains[arm][phase].append(original)
                        lifted.setdefault(arm, {})[phase] = hex(extended)
                if example is None and found is not None:
                    example = {"original_input_hex": hex(original), "raw_before_hex": hex(prior),
                               "raw_after_hex": hex(found), "paid_lifts": lifted}
        digest = _digest(sorted(before))
        passes = len(before) == 68 and digest == INPUT_SHAS[lost] and all(
            len(values) == len(before) for phases in domains.values() for values in phases.values())
        result[lost] = {"sibling": sibling, "original_count": len(before), "original_sha256": digest,
                        "arms": {arm: {phase: {"count": len(values), "original_sha256": _digest(values)}
                                      for phase, values in phases.items()} for arm, phases in domains.items()},
                        "example": example, "passes": passes}
        signed_sets.append(set(before))
    complements = {u ^ MASK for u in signed_sets[0]} == signed_sets[1]
    return {"signed": result, "complementary_originals": complements,
            "passes": complements and all(row["passes"] for row in result.values())}


def check(base, births, paid_source, x, known):
    """Replay the fixed semantic comparison through 62 using supplied source rosters."""
    base, births = tuple(map(tuple, base)), tuple(map(tuple, islice(births, BIRTH)))
    _require(len(base) == 32 and len(births) == BIRTH and base[1] == D and births[0] == M and births[-1] == N
             and (_digest(base + births[:-1]), _digest(base + births)) == (BEFORE_SHA, AFTER_SHA), "wrong sealed group-6 prefix")
    raw, paid, additions, new_laws, companion = _source(base, paid_source, x)
    suffix = births[1:]
    shifted = tuple(_remap(knot) for knot in suffix)
    raw_before, raw_after = ({arm: raw[arm] + tail for arm in ARMS} for tail in (suffix[:-1], suffix))
    paid_before, paid_after = ({arm: paid[arm] + tail for arm in ARMS} for tail in (shifted[:-1], shifted))
    lift = _prove_lift(additions, x)
    prior, prior_lifts = _tables(raw_before, paid_before, x)
    post, post_lifts = _tables(raw_after, paid_after, x)
    controls = _fixed_switches(known, raw_after, paid_before, paid_after, 1 + max(map(max, raw_after["actual"])), x)
    inputs = _same_original_inputs(raw_before, raw_after, paid_before, paid_after, x)
    tables_match = all(row["matches"] for panel in (prior, post) for row in panel.values())
    signed_loss = all(w in prior["actual"]["raw"]["target"] and w not in post["actual"]["raw"]["target"]
                      and s in post["actual"]["raw"]["target"] for w, s in SIGNS)
    reimposed = all(w in post[arm]["raw"]["target"] and w not in post[arm]["raw_with_Q"]["target"]
                    and w in post[arm]["paid"]["target"] and w not in post[arm]["paid_with_Q"]["target"]
                    for arm, w in product(ARMS[1:], FORBIDDEN))
    return {"scope": "static_semantic_replay", "group": 6, "birth": BIRTH, "knot": list(N),
            "axes": list(AXES), "mapped_axes": list(_remap(AXES)), "old_Q": list(Q), "Q_forbidden": list(FORBIDDEN),
            "Q_reimposition_clauses": [list(c) for c in Q_CLAUSES], "x": x, "companion": companion,
            "added_sponsors": [list(k) for k in new_laws], "private_order": list(PRIVATE),
            "paid_source_sha256": {arm: _digest(paid[arm]) for arm in ARMS},
            "constructive_lift": {**lift, "complete_table_states_lifted": prior_lifts + post_lifts},
            "tables": {"before": prior, "after": post}, "tables_match": tables_match, "signed_loss": signed_loss,
            "cuts_reexcluded_by_Q": reimposed, "fixed_switches": controls, "same_original_inputs": inputs,
            "passes": tables_match and signed_loss and reimposed and all(row["passes"] for row in controls) and inputs["passes"]}
