"""Unpinned quartet and complete-state comparisons after one private repair."""
from contextlib import ExitStack
from functools import cache
from hashlib import sha256
import importlib.util
from itertools import product
import json
from pathlib import Path

from pysat.solvers import Cadical195, Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUTPUT = ROOT / "artifacts" / HERE.parent.parent.name / HERE.parent.name / HERE.name
OLDER = "UNPINNED-PAID-24-20261205-001"
PRIOR_PATH = ROOT / "experiments" / OLDER / f"{OLDER}-E001_quartet" / "compare.py"
spec = importlib.util.spec_from_file_location("repair_quartet_archived_comparison", PRIOR_PATH)
PRIOR = importlib.util.module_from_spec(spec)
spec.loader.exec_module(PRIOR)

ORDER, SHARED, WINNER = PRIOR.ORDER, PRIOR.SHARED, PRIOR.WINNER
REAL = tuple(range(31))
REAL_MASK = (1 << len(REAL)) - 1
WORDS = tuple("".join(bits) for bits in product("01", repeat=len(ORDER)))
MISSING = ("0001", "1110")
SIGNED_PATTERNS = (("010", 1), ("101", 0))
PHASES, COMPARISONS = PRIOR.PHASES, PRIOR.COMPARISONS
CONTEXTS = {
    "intact": ("private_off", "private_on", "omit_23"),
    "cut13": ("private_lower_off", "private_lower_on", "omit_lower"),
}
SINGLE_SHARED = tuple(name for name in REAL if name not in {*ORDER, *SHARED, 30})


def require(condition, message):
    if not condition:
        raise ValueError(message)


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def digest(value):
    return sha256(encoded(value)).hexdigest()


def store(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = encoded(value)
    if path.exists():
        require(path.read_bytes() == data, f"Existing artifact differs at {path}")
    else:
        with path.open("xb") as out:
            out.write(data)
    return {"path": str(path.relative_to(ROOT)), "sha256": sha256(data).hexdigest()}


def words(width):
    return tuple("".join(bits) for bits in product("01", repeat=width))


def clause_pairs(laws):
    for law in laws:
        row = [name + 1 for name in law]
        yield row
        yield [-literal for literal in row]


def names(laws):
    return {name for law in laws for name in law}


def rename(laws, mapping):
    return tuple(tuple(sorted(mapping[name] for name in law)) for law in laws)


def canonical_stage(laws):
    stage = PRIOR.laws(laws)
    require(all(len(law) == len(set(law)) == 3 and tuple(sorted(law)) == law and min(law) >= 0 for law in stage),
            "Expected ordered mixed-value laws on distinct identities")
    return stage


@cache
def archived():
    """Read only the frozen B356 material and its source seal."""
    return PRIOR.material()


def construct(layout):
    source, _, old_stages = archived()
    base = canonical_stage(layout["base"])
    births = canonical_stage(layout["births"])
    require(base + births[:-1] == old_stages["before_24"]["actual"] and base + births[:21] == source
            and births[-2:] == (PRIOR.OLD, WINNER) and base[13] == (3, 14, 22), "Layout changed the real history")
    require(tuple(layout["winner"]) == WINNER, "Layout changed real birth 24")
    holder, extra = layout["holder"], layout["extra_shared"]
    require((holder == 14 and extra is None) or (holder == 30 and (extra is None or extra in SINGLE_SHARED)),
            "Unexpected holder or enlarged sharing")
    shared = tuple(layout["shared"])
    expected_shared = tuple(sorted((*SHARED, extra))) if extra is not None else SHARED
    require(shared == expected_shared, "Incorrect real names shared with the private source")
    mapping = {int(name): mapped for name, mapped in layout["renaming"].items()}
    require(set(mapping) == set(REAL) and len(set(mapping.values())) == len(REAL)
            and all(mapping[name] == name for name in shared)
            and set(mapping.values()) & set(REAL) == set(shared), "Private source identities are not disjoint as declared")
    copy = canonical_stage(layout["copied"])
    require(copy == rename(source, mapping), "Private source is not the declared rename of all 53 original laws")
    q, h = layout["q"], layout["h"]
    require(q == mapping[holder] and q not in REAL and h not in {*REAL, *mapping.values()} and h >= 0,
            "The copied holder or helper is not a fresh identity")
    paid = canonical_stage(layout["paid"])
    expected_paid = tuple(tuple(sorted(triple)) for triple in ((5, 24, h), (5, q, h), (5, 24, q)))
    require(paid == expected_paid, "Private sponsors or final join changed")
    private = {"off": copy + paid[:2], "on": copy + paid}
    stages = {phase: {key: old_stages[phase][key] for key in ("actual", "omit_23", "omit_lower")} for phase in PHASES}
    retained = {phase: {} for phase in PHASES}
    for context, (off, on, _) in CONTEXTS.items():
        raw = canonical_stage(layout["raw"][context])
        expected_raw = (base if context == "intact" else base[:13] + base[14:]) + births[:22]
        require(raw == expected_raw and PRIOR.OLD not in raw, "Wrong retained raw stage for chronological control")
        for phase in PHASES:
            keep = raw + ((WINNER,) if phase == "after_24" else ())
            retained[phase][off] = retained[phase][on] = keep
            extra_offer = (WINNER,) if phase == "after_24" else ()
            stages[phase][off] = raw + private["off"] + extra_offer
            stages[phase][on] = raw + private["on"] + extra_offer
    require(all(PRIOR.OLD in stages[phase]["omit_lower"] for phase in PHASES),
            "The raw lower-only intervention must keep the real birth-23 law")

    # The independent old reference has an unchanged interface even when the
    # separate comparison source shares one additional real name.
    offset = 1 + max({*REAL, *mapping.values(), h})
    ref_map = {name: name if name in SHARED else offset + name for name in REAL}
    ref = rename(source, ref_map)
    require(set(ref_map.values()) & {*REAL, *mapping.values(), h} == set(SHARED),
            "The intact reference shares more than the three old names")
    iface = tuple(sorted(names(private["on"]) & set(REAL)))
    require(set(iface) == {*shared, 5, 24}, "The complete-state interface omits a reused real identity")
    return source, stages, retained, private, ref, ref_map, iface


class World:
    """An exact conjunction with a separate intact reference and decoded states."""

    def __init__(self, stack, stage, ref, ref_map, *, restrictions=()):
        self.stage = stage
        self.ref_map = ref_map
        self.restrictions = tuple(restrictions)
        self.real_private_mask = sum(1 << name for name in names(stage))
        self.all_mask = sum(1 << name for name in names(stage + ref))
        self.masks = tuple(sum(1 << name for name in law) for law in stage + ref)
        self.formula = [*clause_pairs(stage + ref), *self.restrictions]
        self.sat = stack.enter_context(Cadical195(bootstrap_with=self.formula))

    def state(self, assumptions):
        if not self.sat.solve(assumptions=assumptions):
            return None
        state = sum(1 << (v - 1) for v in self.sat.get_model() if v > 0) & self.all_mask
        require(all((state & mask) not in (0, mask) for mask in self.masks)
                and all(((state >> (abs(lit) - 1)) & 1) == (lit > 0) for lit in assumptions)
                and all(any(((state >> (abs(lit) - 1)) & 1) == (lit > 0) for lit in clause)
                        for clause in self.restrictions), "A decoded state violates its laws or requested values")
        return state

    def parts(self, state):
        if state is None:
            return None
        ref = sum(((state >> label) & 1) << old for old, label in self.ref_map.items())
        return {
            "actual_state_hex": hex(state & REAL_MASK),
            "private_state_hex": hex(state & self.real_private_mask & ~REAL_MASK),
            "reference_state_hex": hex(ref),
        }

    def hold(self, parts):
        actual, ref = int(parts["actual_state_hex"], 16), int(parts["reference_state_hex"], 16)
        return [*PRIOR.indicators(REAL, PRIOR.bits(actual, REAL)),
                *PRIOR.indicators(tuple(self.ref_map.values()), PRIOR.bits(ref, REAL))]


def compare_tables(worlds):
    tables = {phase: {} for phase in PHASES}
    for phase in PHASES:
        for name, world in worlds[phase].items():
            states = {
                word: world.parts(world.state(PRIOR.indicators(ORDER, word)))
                for word in WORDS
            }
            tables[phase][name] = {
                "available": [word for word in WORDS if states[word] is not None],
                "states": states,
                "stage_sha256": digest(world.stage),
            }
        expected = [word for word in WORDS if phase == "before_24" or word not in MISSING]
        require(tables[phase]["actual"]["available"] == expected
                and all(tables[phase][cut]["available"] == list(WORDS) for cut in ("omit_23", "omit_lower")),
                "The archived 16/14 actual and two restoring baselines do not replay")
    rows = []
    for word in WORDS:
        differences = []
        available = {}
        for phase in PHASES:
            observed = {name: tab["states"][word] is not None for name, tab in tables[phase].items()}
            available[phase] = observed
            for private, actual in COMPARISONS:
                if observed[private] != observed[actual]:
                    differences.append({
                        "phase": phase, "private": private, "actual": actual,
                        "private_allows": observed[private], "actual_allows": observed[actual],
                    })
        rows.append({"word": word, "available": available, "differences": differences})
    first = next((row for row in rows if row["differences"]), None)
    if first is not None:
        assumptions = PRIOR.indicators(ORDER, first["word"])
        for row in first["differences"]:
            for side in ("private", "actual"):
                with Minisat22(bootstrap_with=worlds[row["phase"]][row[side]].formula) as solver:
                    require(solver.solve(assumptions=assumptions) == row[side + "_allows"],
                            "An independent solver disagrees on the first quartet difference")
    return tables, rows, first


def signed_calibration(worlds, ref_only, ref_map, q):
    """Reproduce the earlier fixed-pattern reading without pinning an extra shared name."""
    observable = (28, 24)
    evidence = {}
    for pattern, sign in SIGNED_PATTERNS:
        fixed = PRIOR.indicators(SHARED, pattern)
        require(not ref_only.solve(assumptions=[
            *fixed, *PRIOR.indicators((ref_map[30],), str(1 - sign))
        ]), "The unchanged signed reference does not determine its historical value")
        phases = {}
        for phase in PHASES:
            phases[phase] = {}
            for name, world in worlds[phase].items():
                table = {}
                for word in words(len(observable)):
                    state = world.state([*fixed, *PRIOR.indicators(observable, word)])
                    if state is not None:
                        table[word] = world.parts(state)
                row = {"available": list(table), "states": table}
                if name.startswith("private"):
                    row["private_holder_possible"] = [
                        value for value in ("0", "1")
                        if world.sat.solve(assumptions=[*fixed, *PRIOR.indicators((q,), value)])
                    ]
                phases[phase][name] = row
        expected_lost = "01" if sign else "10"
        require(phases["before_24"]["actual"]["available"] == list(words(2))
                and phases["after_24"]["actual"]["available"] == [word for word in words(2) if word != expected_lost]
                and all(phases[phase][name]["available"] == list(words(2)) for name in ("omit_23", "omit_lower")
                        for phase in PHASES), "The earlier signed calibration changed in the real history")
        matches = all(
            phases[phase][control]["available"] == phases[phase][raw]["available"]
            and phases[phase][control]["private_holder_possible"] == [str(sign)]
            for phase in PHASES for control, raw in COMPARISONS
        )
        evidence[pattern] = {"reference_holder": sign, "matches": matches, "tables": phases}
    return {"observable": observable, "patterns": evidence,
            "matches": all(row["matches"] for row in evidence.values())}


def projected_interface(world, iface, restrictions=()):
    states = {}
    for value in words(len(iface)):
        fixed = [*PRIOR.indicators(iface, value), *restrictions]
        model = world.state(fixed)
        if model is not None:
            states[value] = world.parts(model)
    return states


def evaluate_extension(states, private_words, control, *, expect_extension):
    """Use the exact shared interface and also test one complete state per word."""
    rows = []
    for word, raw in states.items():
        full = control.state(control.hold(raw))
        candidate = control.parts(full)
        extendible = word in private_words
        require((candidate is not None) == extendible, "Literal full-state test disagrees with the interface join")
        if extendible:
            require(candidate["actual_state_hex"] == raw["actual_state_hex"]
                    and candidate["reference_state_hex"] == raw["reference_state_hex"],
                    "The private comparison overwrote a real or independently referenced value")
        rows.append({
            "interface_word": word, "raw_state": raw, "private_extension": candidate,
            "extends": extendible, "passes": extendible == expect_extension,
        })
    first_fail = next((item for item in rows if not item["passes"]), None)
    return {"passes": first_fail is None, "expected_extension": expect_extension,
            "reachable_words": list(states), "queried_complete_states": rows, "first_mismatch": first_fail}


def full_state_checks(worlds, retained, private_words, iface):
    checks = {}
    for phase in PHASES:
        result = checks[phase] = {}
        projected = {name: projected_interface(worlds[phase][name], iface)
                     for name in ("actual", "omit_23", "omit_lower")}
        for control_name, matched in COMPARISONS:
            world = worlds[phase][matched]
            require(projected[matched] and set(retained[phase][control_name]) <= set(world.stage),
                    "A matched raw assignment need not satisfy the real laws retained by its private control")
            switch = "on" if control_name.endswith("_on") else "off"
            evidence = evaluate_extension(projected[matched], private_words[switch], worlds[phase][control_name],
                                          expect_extension=True)
            result[control_name] = {"matched_raw_arm": matched, **evidence}
    return checks


def restoration_checks(after_worlds, retained, private_words, iface):
    by_context = {}
    for context, (off, on, cut) in CONTEXTS.items():
        raw = after_worlds[cut]
        require(set(retained[off]) == set(retained[on]) <= set(raw.stage),
                "Restoration comparison replaced a retained real law")
        result = by_context[context] = {}
        for missing in MISSING:
            states = projected_interface(raw, iface, PRIOR.indicators(ORDER, missing))
            require(states, "The historical single omission does not restore this word")
            keep = evaluate_extension(states, private_words["off"], after_worlds[off], expect_extension=True)
            forbid = evaluate_extension(states, private_words["on"], after_worlds[on], expect_extension=False)
            result[missing] = {
                "raw_cut_arm": cut, "passes": keep["passes"] and forbid["passes"],
                "off_preserves_each_restored_state": keep, "on_excludes_each_restored_state": forbid,
            }
    return by_context


def allowed_cut_diagnostic(stack, after_worlds, ref, ref_map, private_words, iface):
    """Check allowed-quartet cut states separately from preservation of intact states."""
    restrict = [[-lit for lit in PRIOR.indicators(ORDER, missing)] for missing in MISSING]
    result = {}
    for context, (_, on, cut) in CONTEXTS.items():
        allowed_raw = World(stack, after_worlds[cut].stage, ref, ref_map, restrictions=restrict)
        states = projected_interface(allowed_raw, iface)
        require(states, "Expected cut states with an intact-allowed quartet word")
        result[context] = evaluate_extension(states, private_words["on"], after_worlds[on], expect_extension=True)
    return result


def score_variant(layout, *, cut_allowed_diagnostic=True):
    """Score an externally admitted layout with all original values free.

    Interface equivalence is exact for full assignments: a matched raw state
    already satisfies the real laws retained on that arm. The remaining
    control laws intersect its names precisely at `interface`. The unchanged
    independently quantified reference intersects only the original three
    shared names. Thus private existence at the interface is sufficient and
    necessary for extension of every full real/reference state with that word.
    """
    source, stages, retained, private, ref, ref_map, iface = construct(layout)
    with ExitStack() as stack:
        worlds = {
            phase: {name: World(stack, stage, ref, ref_map) for name, stage in stages[phase].items()}
            for phase in PHASES
        }
        ref_domain = {}
        ref_only = stack.enter_context(Cadical195(bootstrap_with=clause_pairs(ref)))
        for value in words(len(SHARED)):
            require(ref_only.solve(assumptions=PRIOR.indicators(SHARED, value)),
                    "The unchanged reference would itself delete some shared inputs")
            state = {lit - 1 for lit in ref_only.get_model() if lit > 0}
            raw_reference = sum(1 << name for name, label in ref_map.items() if label in state)
            require(PRIOR.obeys(raw_reference, source) and PRIOR.bits(raw_reference, SHARED) == value,
                    "An unchanged-reference model is invalid")
            ref_domain[value] = hex(raw_reference)
        tables, word_rows, first = compare_tables(worlds)
        signed = signed_calibration(worlds, ref_only, ref_map, layout["q"])
        private_words = {}
        for switch, laws in private.items():
            solver = stack.enter_context(Cadical195(bootstrap_with=clause_pairs(laws)))
            private_words[switch] = [
                value for value in words(len(iface)) if solver.solve(assumptions=PRIOR.indicators(iface, value))
            ]
        full_state = full_state_checks(worlds, retained, private_words, iface)
        restorations = restoration_checks(worlds["after_24"], retained["after_24"], private_words, iface)
        diagnostic = allowed_cut_diagnostic(stack, worlds["after_24"], ref, ref_map, private_words, iface
                                           ) if cut_allowed_diagnostic else None
    first_full = next((
        {"phase": phase, "private": name, "matched_raw_arm": result["matched_raw_arm"],
         **result["first_mismatch"]}
        for phase in PHASES for name, result in full_state[phase].items() if not result["passes"]
    ), None)
    switch = all(
        tables["before_24"][on]["available"] == list(WORDS)
        and tables["after_24"][on]["available"] == [word for word in WORDS if word not in MISSING]
        for _, on, _ in CONTEXTS.values()
    )
    return {
        "holder": layout["holder"], "extra_shared": layout["extra_shared"], "shared": list(layout["shared"]),
        "q": layout["q"], "h": layout["h"], "order": ORDER, "interface": iface, "joint_laws": layout["paid"],
        "source_sha256": digest(source), "reference_mapping": ref_map, "reference_domain_witnesses": ref_domain,
        "signed_calibration": signed,
        "projected_exact": first is None, "on_switch_16_to_14": switch,
        "full_state_preserves": first_full is None,
        "restorations_pass": all(row["passes"] for context in restorations.values() for row in context.values()),
        "first_difference": first, "first_full_state_mismatch": first_full,
        "tables": tables, "word_rows": word_rows, "full_state": full_state, "restorations": restorations,
        "private_interface_words": private_words, "allowed_cut_states_diagnostic": diagnostic,
        "direct_quartet_decisions": len(WORDS) * sum(map(len, tables.values())),
    }
