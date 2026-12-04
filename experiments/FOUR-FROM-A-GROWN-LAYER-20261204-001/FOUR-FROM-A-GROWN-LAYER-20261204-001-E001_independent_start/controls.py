"""Exact off-catalogue use screens and finite private fresh-pair comparisons."""

from collections import Counter
from functools import cache
from importlib import import_module
from itertools import combinations, product
from pathlib import Path
import sys
from time import perf_counter
from types import SimpleNamespace

from pysat.solvers import Minisat22


ROOT = Path(__file__).resolve().parents[3]
PRIOR = ROOT / "experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births"
WORDS = tuple("".join(bits) for bits in product("01", repeat=3))
NAE = WORDS[1:-1]
EQUAL = ("000", "111")


@cache
def _prior():
    # The archived experiment uses sibling imports. Do not replace this
    # experiment's job, growth, or determination modules in the runner.
    names = ("growth", "starts", "determination", "job", "referee",
             "off_catalogue", "b06_comparison", "off_witness_check")
    previous = {name: sys.modules.pop(name) for name in names if name in sys.modules}
    old_path = sys.path[:]
    sys.path.insert(0, str(PRIOR))
    try:
        return SimpleNamespace(
            off=import_module("off_catalogue"),
            alternate=import_module("b06_comparison"),
            independent=import_module("off_witness_check"),
            referee=import_module("referee"),
        )
    finally:
        sys.path[:] = old_path
        for name in names:
            sys.modules.pop(name, None)
        sys.modules.update(previous)


def _names(laws):
    return {name for law in laws for name in law}


def _pins(names, word):
    return [name + 1 if bit == "1" else -name - 1 for name, bit in zip(names, word)]


def _bits(mask, names):
    return "".join(str((mask >> name) & 1) for name in names)


def _project_panel(base, previous, join, output, support, reference):
    """Read the fixed intact copy and query both equal words on every deletion."""
    off = _prior().off
    width = max(_names(base + previous + [join] + reference)) + 1
    current = tuple(range(1, width + 1))
    shared = set(support)
    intact = tuple(current[name] if name in shared else width + name + 1 for name in range(width))
    guards = list(range(2 * width + 1, 2 * width + 1 + len(base)))
    join_guard = 2 * width + len(base) + 1
    ports = [intact[output] if name == output else current[name] for name in join]
    other = [name for name in join if name != output]
    cnf = [*off.clauses(previous, current), *off.clauses(reference, intact)]
    for law, guard in zip(base + [join], guards + [join_guard]):
        cnf.extend((-guard, *row) for row in off.clauses([law], current))

    with Minisat22(bootstrap_with=cnf) as solver:
        before = tuple(off.project(solver, ports, guards))
        after = tuple(off.project(solver, ports, guards + [join_guard]))
        panel = {
            "before": before, "after": after, "needed_start": [], "deletions_checked": 0,
            "equal_word_checks": 0, "deletion_witnesses": {},
        }
        if before != WORDS or after != NAE:
            return panel
        for word in EQUAL:
            for index, law in enumerate(base):
                key = str(index)
                active = guards[:index] + guards[index + 1:] + [join_guard]
                signs = [port if word == "111" else -port for port in ports]
                admitted = solver.solve(assumptions=active + signs)
                if word == "111" and admitted != (key in panel["deletion_witnesses"]):
                    raise AssertionError("Complementary deletion queries disagree")
                if not admitted:
                    continue
                if word == "000":
                    row = solver.get_model()
                    left, right = off.model_mask(row, current), off.model_mask(row, intact)
                    panel["needed_start"].append(index)
                else:
                    # Preserve the deterministic first witness under the
                    # law's complement symmetry. The second SAT query checks
                    # that this orientation is independently attainable.
                    chosen = panel["deletion_witnesses"][key]["000"]
                    full = (1 << width) - 1
                    left, right = (int(chosen[side], 16) ^ full for side in ("current_hex", "intact_hex"))
                support_word = _bits(left, support)
                kept = base[:index] + base[index + 1:] + previous + [join]
                if (not off.allowed_raw(left, kept) or off.allowed_raw(left, [law])
                        or not off.allowed_raw(right, reference) or support_word != _bits(right, support)
                        or _bits(left, other) != word[:2] or _bits(right, [output]) != word[:1]
                        or _bits(left, [output]) == word[:1]):
                    raise AssertionError("Invalid fixed-reading deletion witness")
                panel["deletion_witnesses"].setdefault(key, {})[word] = {
                    "law": law, "support_word": support_word,
                    "current_hex": hex(left), "intact_hex": hex(right),
                }
        panel["deletions_checked"] = len(base)
        panel["equal_word_checks"] = len(base) * len(EQUAL)
        panel["after_removing_all_start"] = tuple(off.project(solver, ports, [join_guard]))
        return panel


def _table(prefix, output, support, max_words):
    """Enumerate realized boundary rows, with one further SAT call at the cap."""
    off = _prior().off
    if len(support) <= 12 and (1 << len(support)) <= max_words:
        return off.support_table(prefix, output, support)

    boundary = (*support, output)
    clauses = _prior().independent.laws_as_clauses
    rows = {}
    with Minisat22(bootstrap_with=list(clauses(prefix))) as solver:
        while solver.solve():
            truth = {literal - 1 for literal in solver.get_model() if literal > 0}
            word = "".join("1" if name in truth else "0" for name in boundary)
            if word[:-1] in rows:
                raise AssertionError("A fixed intact support map has two outputs")
            if len(rows) == max_words:
                return {
                    "exhaustive": False, "reachable_lower_bound": max_words + 1,
                    "input_count": 1 << len(support), "reason": "reachable boundary row limit",
                }
            rows[word[:-1]] = int(word[-1])
            solver.add_clause([-literal for literal in _pins(boundary, word)])
    return {"exhaustive": True, "words": dict(sorted(rows.items())), "reachable": len(rows),
            "input_count": 1 << len(support)}


def _boundary_match(laws, support, output, table):
    """Compare both outputs on the intact domain, then test for any added row."""
    clauses = _prior().independent.laws_as_clauses
    with Minisat22(bootstrap_with=list(clauses(laws))) as solver:
        for word, bit in table.items():
            inputs = _pins(support, word)
            same = output + 1 if bit else -output - 1
            if not solver.solve(assumptions=inputs + [same]):
                return {"matches_on_intact_domain": False, "example": {"word": word, "expected": bit, "kind": "lost"}}
            if solver.solve(assumptions=inputs + [-same]):
                return {"matches_on_intact_domain": False,
                        "example": {"word": word, "expected": bit, "kind": "opposite output"}}
        for word, bit in table.items():
            solver.add_clause([-literal for literal in _pins((*support, output), word + str(bit))])
        if not solver.solve():
            return {"matches_on_intact_domain": True, "exact_domain": True}
        truth = {literal - 1 for literal in solver.get_model() if literal > 0}
        return {
            "matches_on_intact_domain": True, "exact_domain": False,
            "outside_word": "".join("1" if x in truth else "0" for x in support),
        }


def _port_alignment(actual, comparator, join, output, support, table):
    """Compare the joint support-and-port rows without strengthening the acceptance gate."""
    clauses = _prior().independent.laws_as_clauses
    other = [x for x in join if x != output]
    rows = {stage: {phase: 0 for phase in ("before", "after")} for stage in ("actual", "private")}
    differences = {}
    with (Minisat22(bootstrap_with=list(clauses(actual))) as left,
          Minisat22(bootstrap_with=list(clauses(comparator))) as right):
        for inputs, output_bit in table.items():
            pins = _pins(support, inputs)
            for pair in ("00", "01", "10", "11"):
                fixed = pins + _pins(other, pair)
                word = "".join(str(output_bit) if x == output else pair[other.index(x)] for x in join)
                phases = ("before", "after") if word in NAE else ("before",)
                present = left.solve(assumptions=fixed), right.solve(assumptions=fixed)
                for phase in phases:
                    rows["actual"][phase] += present[0]
                    rows["private"][phase] += present[1]
                    if present[0] != present[1] and phase not in differences:
                        differences[phase] = {"support_word": inputs, "ports": word,
                                              "actual": present[0], "private": present[1]}
    return {"before_equal": "before" not in differences, "after_equal": "after" not in differences,
            "row_counts": rows, "differences": differences}


def _release_matches(base, added, join, output, support, original, releases):
    """Retain each released assignment either whole or on its support and other ports."""
    clauses = _prior().independent.laws_as_clauses
    other = sorted(set(join) - {output})
    focused = sorted(set(support) | set(other))
    whole = sorted(_names(original + [join]) - {output})
    matches = {}
    for omitted, words in releases.items():
        index = int(omitted)
        kept = base[:index] + base[index + 1:] + added
        with Minisat22(bootstrap_with=list(clauses(kept))) as before:
            with Minisat22(bootstrap_with=list(clauses(kept + [join]))) as after:
                for equal, proof in words.items():
                    state = int(proof["current_hex"], 16)
                    pins = _pins(focused, _bits(state, focused)) + _pins([output], equal[:1])
                    all_pins = _pins(whole, _bits(state, whole)) + _pins([output], equal[:1])
                    focused_before = before.solve(assumptions=pins)
                    if focused_before:
                        focused_state = sum(1 << (lit - 1) for lit in before.get_model() if lit > 0)
                    whole_before = before.solve(assumptions=all_pins)
                    if whole_before:
                        whole_state = sum(1 << (lit - 1) for lit in before.get_model() if lit > 0)
                    focused_after = after.solve(assumptions=pins)
                    whole_after = after.solve(assumptions=all_pins)
                    matches.setdefault(omitted, {})[equal] = {
                        "support_word": proof["support_word"],
                        "whole_before": whole_before, "whole_after": whole_after,
                        "support_ports_before": focused_before, "support_ports_after": focused_after,
                        "whole_extension_hex": hex(whole_state) if whole_before else None,
                        "support_ports_extension_hex": hex(focused_state) if focused_before else None,
                    }
    return matches


def _paid_anchor(before, join, pair, fresh, faithful):
    a, b = pair
    companions = sorted({x for law in before if a in law for x in law} - {a, b})
    for x in companions:
        first = tuple(sorted((a, x, fresh)))
        second = tuple(sorted((a, b, fresh)))
        if (faithful(before + [first]) and faithful(before + [first, second])
                and faithful(before + [first, second, join])):
            return [first, second]
    return None


def _sponsors(base, kept, private, join, recorded, fresh, faithful):
    pairs = _prior().alternate.join_pairs
    if pairs(base + kept + private, join):
        yield "existing", None, []
        return
    if not recorded:
        return
    first_index, first = recorded[0]
    first_pair = tuple(sorted(set(join) & set(first)))
    yield "first_original", first, []
    yield "fresh_third", None, [tuple(sorted((*first_pair, fresh)))]
    paid = _paid_anchor(base + kept + private, join, first_pair, fresh, faithful)
    if paid is not None:
        yield "paid_two_births", None, paid
    for index, law in recorded:
        if index != first_index:
            yield f"archived_birth_{index}", law, []


def _private_comparison(base, previous, join, output, support, table, panel):
    legacy = _prior()
    off, alternate = legacy.off, legacy.alternate
    original = base + previous
    native = set(base)
    kept = [law for law in previous if output not in law]
    observed_sponsors = [(i, law) for i, law in enumerate(previous, 1)
                         if output in law and len(set(join) & set(law)) == 2]
    initial_fresh = max(_names(original + [join])) + 1
    attempts = []
    seen_cores = set()
    seen_rosters = set()
    for domain_exact in (True, False):
        for reverse in (True, False):
            template = {"core": "exact_domain" if domain_exact else "intact_outputs",
                        "core_order": "descending" if reverse else "ascending"}
            indices = off.private_part(original, support, output, table,
                                       preserve_domain=domain_exact, reverse=reverse)
            key = tuple(indices)
            if key in seen_cores:
                continue
            seen_cores.add(key)
            hidden = sorted(_names(original[i] for i in indices) - set(support) - {output})
            rename = dict(zip(hidden, range(initial_fresh, initial_fresh + len(hidden))))
            private = [tuple(sorted(rename.get(name, name) for name in original[i])) for i in indices]
            fresh_pairs = Counter(pair for law in private for pair in combinations(law, 2)
                                  if pair[0] >= initial_fresh and pair[1] >= initial_fresh)
            repeated = [[*pair, count] for pair, count in sorted(fresh_pairs.items()) if count >= 2]
            if not repeated or native.intersection(private):
                attempts.append({**template, "reason": "no repeated fresh pair or a literal starting law survives"})
                continue
            standalone = _boundary_match(private, support, output, table["words"])
            if not standalone["matches_on_intact_domain"] or (domain_exact and not standalone["exact_domain"]):
                raise AssertionError("Relabelled private core changes its registered boundary")

            existing = set(base + kept)
            private_new = [law for law in private if law not in existing]
            for mode, sponsor, anchors in _sponsors(
                    base, kept, private_new, join, observed_sponsors,
                    initial_fresh + len(rename), alternate.faithful):
                attempt = {**template, "funding": mode}
                retained = kept + ([sponsor] if sponsor is not None else [])
                added = retained + [law for law in private if law not in set(base + retained)] + anchors
                roster = tuple(added)
                if roster in seen_rosters:
                    continue
                seen_rosters.add(roster)
                before = base + added
                if len(before) != len(set(before)) or join in before:
                    attempts.append({**attempt, "reason": "repeated comparator law"})
                    continue
                pairs = alternate.join_pairs(before, join)
                extra = [law for law in added if law not in set(previous) and law not in anchors]
                if not pairs:
                    attempts.append({**attempt, "reason": "missing held pair at comparator use"})
                    continue
                gates = {"before": alternate.faithful(before), "after": alternate.faithful(before + [join])}
                if not all(gates.values()):
                    attempts.append({**attempt, "reason": "comparator gate failure", "gates": gates})
                    continue
                context = _boundary_match(before, support, output, table["words"])
                if not context["matches_on_intact_domain"] or not context["exact_domain"]:
                    attempts.append({**attempt, "reason": "comparator context changes the intact function", "boundary": context})
                    continue
                changed = _project_panel(base, added, join, output, support, original)
                if (changed["before"] != WORDS or changed["after"] != NAE or changed["needed_start"]):
                    attempts.append({**attempt, "reason": "comparator projection or deletion failure",
                                     "before": changed["before"], "after": changed["after"],
                                     "needed_start": changed["needed_start"]})
                    continue
                matches = _release_matches(base, added, join, output, support, original, panel["deletion_witnesses"])
                witnesses = [row for words in matches.values() for row in words.values()]
                retained_words = sum(row["support_ports_before"] and not row["support_ports_after"] for row in witnesses)
                retained_whole = sum(row["whole_before"] and not row["whole_after"] for row in witnesses)
                if retained_words != len(witnesses) or retained_whole != len(witnesses):
                    attempts.append({**attempt, "reason": "comparator changes a released assignment",
                                     "matched_support_ports": retained_words, "matched_whole": retained_whole,
                                     "required": len(witnesses)})
                    continue
                written = alternate.prefix_verdicts(base, added + [join])
                if written["prefixes_certified"] != len(added) + 1:
                    attempts.append({**attempt, "reason": "comparator written prefix fails", "prefixes": written})
                    continue
                return {
                    "matched": True, "template": attempt, "attempts": attempts,
                    "private_source_indices": indices, "private_name_map": rename, "private_laws": private,
                    "privately_repeated_pairs": repeated, "retained_sponsor": sponsor, "paid_or_fresh_anchors": anchors,
                    "retained_previous_births": len(retained), "added_comparator_laws": added,
                    "previous_held_pairs_at_use": pairs, "gates": gates, "panel": changed,
                    "standalone_boundary": standalone, "context_boundary": context,
                    "release_matches": matches, "support_port_releases_preserved": retained_words,
                    "whole_releases_preserved": retained_whole, "written_prefixes": written,
                    "unreachable_listed_laws_after_retained_births":
                        legacy.independent.pair_reachability(base + retained, extra + anchors + [join]),
                    "joint_support_ports": _port_alignment(original, before, join, output, support, table["words"]),
                }
    return {"matched": False, "attempts": attempts}


def test_use(base, births, output, use, order, *, support=None, compare=True, max_boundary_words=4096):
    """Use one fixed intact reading before one accepted birth, with an optional finite comparison."""
    started = perf_counter()
    legacy = _prior()
    if order not in ("ascending", "descending") or type(use) is not int or not 1 <= use <= len(births):
        raise ValueError("Expected an ascending/descending support order and a one-based use")
    if type(max_boundary_words) is not int or max_boundary_words < 1:
        raise ValueError("Expected a positive boundary enumeration limit")
    base = list(legacy.referee._triples(base))
    previous, join = list(legacy.referee._triples(births[:use - 1])), legacy.referee._triples([births[use - 1]])[0]
    original = base + previous
    names = _names(base)
    if not base or len(set(original + [join])) != len(original) + 1:
        raise ValueError("Expected a nonempty start and no repeated laws through the use")
    result = {"candidate": False, "verified": False, "unresolved": False, "reason": None,
              "use": use, "output": output, "join": join, "order": order, "support": None,
              "panel": None, "private": None}

    def finish(reason):
        return {**result, "reason": reason, "seconds": round(perf_counter() - started, 6)}

    if type(output) is not int or output in names or output not in join or output not in _names(previous):
        return finish("the using birth does not reuse a distinction made earlier")
    actual_pairs = legacy.alternate.join_pairs(original, join)
    result["actual_held_pairs"] = actual_pairs
    if not actual_pairs:
        return finish("the recorded use has no prior held pair")

    if support is None:
        if names == set(range(legacy.off.NBASE)):
            if legacy.independent.varies(tuple(original), tuple(sorted(names)), output):
                return finish("the output still varies at fixed starting values")
            chosen, _ = legacy.off.choose_support(original, output, order == "descending")
            support = tuple(chosen)
        else:
            if not names:
                raise ValueError("Cannot choose a support on an empty roster")
            support = tuple(sorted(names))
            if legacy.independent.varies(tuple(original), support, output):
                return finish("the output still varies at fixed starting values")
            for name in sorted(support, reverse=order == "descending"):
                kept = tuple(x for x in support if x != name)
                if not legacy.independent.varies(tuple(original), kept, output):
                    support = kept
    else:
        support = tuple(sorted(support))
        if any(type(x) is not int for x in support) or not set(support) <= names or len(set(support)) != len(support):
            raise ValueError("The support must contain distinct original names")
        if legacy.independent.varies(tuple(original), support, output):
            return finish("the supplied support does not determine the output on the intact prefix")
    result["support"] = support

    panel = _project_panel(base, previous, join, output, support, original)
    result["panel"] = panel
    if panel["before"] != WORDS or panel["after"] != NAE or not panel["needed_start"]:
        return finish("the fixed reading does not give a new not-all-equal binding with a lower release")
    result["candidate"] = True
    if not compare:
        return finish("exact direct panel qualifies for a private comparison")

    _, proposal_failures, _ = legacy.referee._proposal_scan(base, previous + [join], "pair")
    if proposal_failures:
        result["actual_proposal_failures"] = proposal_failures
        return finish("a recorded birth through the use lacks a legal held-pair offer")
    prefixes = legacy.alternate.prefix_verdicts(base, previous + [join])
    result["actual_prefixes"] = prefixes
    if not prefixes.get("end_gate") or prefixes["prefixes_certified"] != use:
        return finish("a recorded individual prefix through the use fails the gate")
    canonical = legacy.referee._knotlab(panel["after"])
    result["canonical_knot"] = canonical
    if not canonical["is_knot"]:
        return finish("canonical K1 to K3 check refused the observed relation")

    table = _table(original, output, support, max_boundary_words)
    result["intact_function"] = table
    if not table["exhaustive"]:
        result["unresolved"] = True
        return finish("the exact direct panel qualifies but the private domain exceeds its registered row limit")
    result["private"] = private = _private_comparison(base, previous, join, output, support, table, panel)
    result["verified"] = private["matched"]
    return finish("matched private fresh-pair comparison" if private["matched"]
                  else "no comparator in the finite template roster passed")
