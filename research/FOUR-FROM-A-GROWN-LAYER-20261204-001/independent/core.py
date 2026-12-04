"""Exact semantic checks for a held-pair history and a fixed binding."""

from dataclasses import dataclass
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
import os
from pathlib import Path
from random import Random
import subprocess
import sys

from pysat.solvers import Glucose3


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ALL3 = tuple(map("".join, product("01", repeat=3)))
NAE3 = ALL3[1:-1]
PRIOR = ROOT / "research/READING-AND-SPACING-20261204-001/independent/check.py"


def imported(path, name):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@cache
def prior():
    return imported(PRIOR, "prior_independent_knot_checks")


def stamp(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def raw_knots(rows):
    result = tuple(tuple(row) for row in rows)
    if any(len(k) != 3 or k != tuple(sorted(set(k))) or any(type(v) is not int or v < 0 for v in k) for k in result):
        raise ValueError("Invalid raw knot roster")
    if len(set(result)) != len(result):
        raise ValueError("Repeated raw knot")
    return result


def names(knots):
    return tuple(sorted({x for k in knots for x in k}))


def such_pairs(knots):
    return {p for k in knots for p in combinations(k, 2)}


def nae(knots):
    for knot in knots:
        yield tuple(x + 1 for x in knot)
        yield tuple(-x - 1 for x in knot)


def as_word(state, exposed):
    return "".join(str((state >> x) & 1) for x in exposed)


def valid(state, knots):
    return all(as_word(state, k) in NAE3 for k in knots)


def pins(exposed, word):
    return tuple(x + 1 if bit == "1" else -x - 1 for x, bit in zip(exposed, word, strict=True))


def model(solver, held):
    return sum(1 << (lit - 1) for lit in solver.get_model() if 0 < lit <= held)


def gate_and_prefixes(base, births, require_offer_support=True):
    """Check every prefix by exact terminal faithfulness and missing-roster queries."""
    stage = raw_knots(base + births)
    if not base or (require_offer_support and names(base) != tuple(range(len(names(base))))):
        raise ValueError("The declared start has non-consecutive names")
    gate = prior().previous_gate()(stage)
    if not gate["passes"]:
        raise ValueError(f"The terminal stage fails the registered gate: {gate}")
    known = set(names(base))
    held = such_pairs(base)
    n = max(known) + 1
    old = fresh = 0
    law_checks = []
    prefix = list(base)
    with Glucose3(bootstrap_with=list(nae(base))) as solver:
        for index, knot in enumerate(births, 1):
            introduced = set(knot) - known
            if require_offer_support and (introduced not in (set(), {n}) or not any(p in held for p in combinations(knot, 2))):
                raise ValueError(f"Illegal held-pair offer at accepted birth {index}: {knot}")
            if introduced:
                known.update(introduced)
                n = max(n, max(introduced) + 1)
                fresh += 1
            else:
                old += 1
                if not solver.solve(assumptions=pins(knot, "000")):
                    raise ValueError(f"A then-unlaid law was already implied just before birth {index}: {knot}")
                state = model(solver, n)
                if as_word(state, knot) != "000" or not valid(state, prefix):
                    raise ValueError("An independently produced prefix certificate is invalid")
                law_checks.append((index, hex(state)))
            for clause in nae((knot,)):
                solver.add_clause(clause)
            prefix.append(knot)
            held.update(combinations(knot, 2))
    return {"terminal_gate": gate, "prefixes_certified_including_start": len(births) + 1,
            "old_offers": old, "fresh_offers": fresh, "old_predecessor_queries": len(law_checks),
            "certificate_digest": stamp(law_checks), "raw_sha256": stamp(stage), "offer_support_checked": require_offer_support,
            "rule": "Every terminal required mixed word was present at all earlier prefixes. An equal word can matter earlier only for a future written knot, so for each such knot with all names already held its immediate predecessor was checked. Complementation supplies 111 from 000."}


def reading_disagreement(stage, support, output):
    """The same realized reading input has two completions with opposite outputs."""
    n = max(names(stage)) + 1
    shared = set(support)
    if output in shared or not (shared | {output}) <= set(names(stage)):
        raise ValueError("Invalid raw names for the compared reading")
    other = tuple(tuple(x if x in shared else x + n for x in knot) for knot in stage)
    with Glucose3(bootstrap_with=list(nae(stage + other))) as solver:
        if not solver.solve(assumptions=(-output - 1, output + n + 1)):
            return None
        signed = {lit - 1 for lit in solver.get_model() if lit > 0}
    first = sum(1 << x for x in range(n) if x in signed)
    second = sum(1 << x for x in range(n) if (x if x in shared else x + n) in signed)
    if (as_word(first, support) != as_word(second, support) or as_word(first, (output,)) != "0"
            or as_word(second, (output,)) != "1" or not valid(first, stage) or not valid(second, stage)):
        raise ValueError("The reading disagreement pair failed raw validation")
    return hex(first), hex(second)


def reading_varies(stage, support, output):
    return reading_disagreement(stage, support, output) is not None


def reading_rows(stage, support, holder):
    """Enumerate realized words with blockers only on the requested boundary."""
    cols = (*support, holder)
    table = {}
    width = max(names(stage)) + 1
    with Glucose3(bootstrap_with=list(nae(stage))) as solver:
        while solver.solve():
            state = model(solver, width)
            word = as_word(state, cols)
            table[word] = hex(state)
            solver.add_clause(tuple(-sign for sign in pins(cols, word)))
    return dict(sorted(table.items()))


def compatible_reading(rows):
    table = {word[:-1]: int(word[-1]) for word in rows}
    if len(table) != len(rows) or set(table.values()) != {0, 1}:
        raise ValueError("The proposed reading is not a determined, nonconstant holder")
    return table


def table_clauses(laws, support, table, joining):
    """Encode the same partial reading with a disjunction of realized word selectors."""
    n = max(names(laws + (joining,))) + 1
    ref = n
    next_id = n + 2
    selectors = range(next_id, next_id + len(table))
    clauses = [tuple(selectors)]
    for selector, (word, output) in zip(selectors, sorted(table.items()), strict=True):
        clauses.extend((-selector, lit) for lit in pins((*support, ref), word + str(output)))
    return ref, clauses, next_id + len(table)


def reference_panel(base, prebirths, joining, support, holder, table):
    """Project the intact binding and remove each original knot separately."""
    raw = base + prebirths
    ref, encoding, next_id = table_clauses(raw, support, table, joining)
    ports = tuple(ref if x == holder else x for x in joining)
    guards = tuple(range(next_id, next_id + len(base)))
    post_guard = next_id + len(base)
    flags = [(-g, *clause) for g, knot in zip(guards, base, strict=True) for clause in nae((knot,))]
    flags.extend((-post_guard, *clause) for clause in nae((joining,)))
    deleted = {}
    with Glucose3(bootstrap_with=encoding + list(nae(prebirths)) + flags) as solver:
        before = tuple(w for w in ALL3 if solver.solve(assumptions=guards + (-post_guard,) + pins(ports, w)))
        after = tuple(w for w in ALL3 if solver.solve(assumptions=guards + (post_guard,) + pins(ports, w)))
        for i, dropped in enumerate(base):
            kept = guards[:i] + (-guards[i],) + guards[i + 1:] + (post_guard,)
            for word in ("000", "111"):
                if not solver.solve(assumptions=kept + pins(ports, word)):
                    continue
                state = model(solver, ref)
                scope = base[:i] + base[i + 1:] + prebirths + (joining,)
                input_word = as_word(state, support)
                if (not valid(state, scope) or valid(state, (dropped,)) or table.get(input_word) != int(word[0])
                        or as_word(state, tuple(x for x in joining if x != holder)) != word[:2]
                        or as_word(state, (holder,)) == word[0]):
                    raise ValueError("The independent deletion state does not retain all real laws")
                deleted.setdefault(i, {})[word] = {"state_hex": hex(state), "support_word": input_word}
    return {"before": before, "after": after, "indispensable": sorted(deleted), "deletions": len(base), "released": deleted}


def private_panel(base, original_births, control_births, joining, support, holder, table, releases, strict_prefix=True):
    """The intervention must preserve each fixed real deletion witness before use."""
    pre_control = raw_knots(base + control_births)
    sponsors = sorted(such_pairs((joining,)) & such_pairs(pre_control))
    if not sponsors or joining in pre_control:
        raise ValueError("The private join is already written or has no genuinely earlier held pair")
    rows = reading_rows(pre_control, support, holder)
    for word, bit in table.items():
        if word + str(bit) not in rows or word + str(1 - bit) in rows:
            raise ValueError("The control does not hold the same reading on the original realized words")
    panel = reference_panel(base, control_births, joining, support, holder, table)
    if panel["before"] != ALL3 or panel["after"] != NAE3 or panel["indispensable"]:
        raise ValueError("The control does not reproduce eight-to-six with zero lower releases")
    other_names = tuple(x for x in names(base + original_births + (joining,)) if x != holder)
    actual_others = tuple(x for x in joining if x != holder)
    preserved = {}
    for index, released in releases.items():
        fixed = int(released["state_hex"], 16)
        without = base[:index] + base[index + 1:] + original_births + (joining,)
        word = as_word(fixed, support)
        bit = table.get(word)
        if (not valid(fixed, without) or valid(fixed, (base[index],)) or released["support_word"] != word
                or bit is None or as_word(fixed, actual_others) != str(bit) * 2
                or as_word(fixed, (holder,)) != str(1 - bit)):
            raise ValueError("A fixed original deletion witness is invalid")
        kept_control = base[:index] + base[index + 1:] + control_births
        assignment = pins(other_names, as_word(fixed, other_names))
        with Glucose3(bootstrap_with=list(nae(kept_control))) as solver:
            if not solver.solve(assumptions=assignment + pins((holder,), str(bit))):
                raise ValueError("A fixed real release no longer extends before the private join")
            for clause in nae((joining,)):
                solver.add_clause(clause)
            if solver.solve(assumptions=assignment):
                raise ValueError("A fixed real release still extends after the private join")
        preserved[index] = word
    if strict_prefix:
        gate_receipt = gate_and_prefixes(base, control_births + (joining,), require_offer_support=False)
    else:
        stages = [prior().previous_gate()(f) for f in (pre_control, pre_control + (joining,))]
        if not all(stage["passes"] for stage in stages):
            raise ValueError("At least one endpoint gate fails for the archived comparator")
        gate_receipt = {"pre_and_post": stages}
    return {"held_pairs_at_join": sponsors, "all_real_deletions_retained_before_private_join": preserved,
            "actual_words_matched": len(table), "other_words_realized": sorted({w[:-1] for w in rows} - table.keys()),
            "gate": gate_receipt, "panel": panel}


def canonical(support, allowed):
    labels = [f"v{i}" for i in range(len(support))]
    denied = sorted({"".join(w) for w in product("01", repeat=len(support))} - set(allowed))
    cnf = "; ".join(" ".join(label if bit == "0" else f"-{label}" for label, bit in zip(labels, w, strict=True)) for w in denied)
    case = subprocess.run([sys.executable, "-B", "-m", "knotlab", "check", "--cnf", cnf,
                           "--loops", *labels[:-1], "--contact", labels[-1], "--erasure", "forgetting", "--json"],
                          cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT / "tools")},
                          capture_output=True, text=True, check=True)
    verdict = json.loads(case.stdout)
    if verdict["allowed"] != list(allowed) or not verdict["is_knot"]:
        raise ValueError("The exact projected word list failed canonical knotlab")
    return {k: verdict[k] for k in ("binding", "loss_on_erasure", "coexistence", "is_knot")}


@dataclass
class Projection:
    """Arbitrary finite boundary projections with raw model certificates."""

    laws: tuple
    seed: int = 435907

    def __post_init__(self):
        self.scope = names(self.laws)
        self.width = max(self.scope) + 1
        self.true = [0] * self.width
        self.all_models = 0
        self.states = set()
        self.queries = 0
        self.solver = Glucose3(bootstrap_with=list(nae(self.laws)))
        rng = Random(self.seed)
        for _ in range(48):
            self.solver.set_phases([x + 1 if rng.getrandbits(1) else -x - 1 for x in self.scope])
            if not self.solver.solve():
                raise ValueError("The whole stage failed the allowed-state gate")
            self.remember()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.solver.delete()

    def remember(self):
        raw = model(self.solver, self.width)
        if raw in self.states:
            return
        if not valid(raw, self.laws):
            raise ValueError("A projected certificate violates a raw knot")
        self.states.add(raw)
        lane = 1 << (len(self.states) - 1)
        for x in self.scope:
            if (raw >> x) & 1:
                self.true[x] |= lane
        self.all_models |= lane

    def words(self, support):
        first, *remaining = support
        found = []
        for w in product("01", repeat=len(remaining)):
            possible = self.all_models
            for x, bit in zip(remaining, w, strict=True):
                difference = self.true[first] ^ self.true[x]
                possible &= difference if bit == "1" else self.all_models ^ difference
            small = "0" + "".join(w)
            if not possible:
                self.queries += 1
                if not self.solver.solve(assumptions=pins(support, small)):
                    continue
                if as_word(model(self.solver, self.width), support) != small:
                    raise ValueError("Wrong word in a supplemental projection witness")
                self.remember()
            found.extend((small, "".join(str(1 - int(b)) for b in small)))
        return tuple(sorted(found))

    def table(self, support):
        allowed = self.words(support)
        erasures = [len({w[:i] + w[i + 1:] for w in allowed}) for i in range(len(support))]
        bound = 0 < len(allowed) < (1 << len(support))
        good = bound and all(n == 1 << (len(support) - 1) for n in erasures) and len(support) >= 3
        return {"support": support, "words": allowed, "erasures": erasures,
                "kind": "bond" if good else "screened" if bound else "free"}


def shortest(reader, pair, ceiling=4, named_five=None):
    pair = tuple(sorted(pair))
    pair_words = reader.words(pair)
    if len(pair_words) != 4:
        return {"pair": pair, "pair_words": pair_words, "kind": "screened pair"}
    rest = tuple(x for x in reader.scope if x not in pair)
    listed = set(reader.laws)
    counts = {}
    for size in range(3, ceiling + 1):
        free = screened = examined = 0
        for extra in combinations(rest, size - 2):
            support = tuple(sorted((*pair, *extra)))
            examined += 1
            if size > 3 and any(t in listed for t in combinations(support, 3)):
                screened += 1
                continue
            trial = reader.table(support)
            if trial["kind"] == "bond":
                return {"pair": pair, "kind": "bond", "bond_distance": size - 1,
                        "smaller_sizes": counts, "bond": trial | {"canonical": canonical(support, trial["words"])}}
            free += trial["kind"] == "free"
            screened += trial["kind"] == "screened"
        counts[size] = {"full": free, "screened": screened, "checked": examined}
        if free + screened != examined:
            raise ValueError("Support census is incomplete")
    if named_five is not None:
        support = tuple(named_five)
        if ceiling != 4 or len(support) != 5 or not set(pair) <= set(support) <= set(reader.scope):
            raise ValueError("Malformed claimed size-five witness or smaller-size census")
        trial = reader.table(support)
        if trial["kind"] != "bond":
            raise ValueError("The supplied five-place relation fails K1–K3")
        return {"pair": pair, "kind": "bond", "bond_distance": 4, "smaller_sizes": counts,
                "bond": trial | {"canonical": canonical(support, trial["words"])}}
    return {"pair": pair, "kind": "bound only", "no_bond_through_arity": ceiling, "checked_sizes": counts}
