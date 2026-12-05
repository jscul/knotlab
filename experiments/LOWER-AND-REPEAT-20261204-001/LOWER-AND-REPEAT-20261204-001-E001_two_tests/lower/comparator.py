"""Check a thinned four-name reading against the actual individual lower deletions.

The four measured names are the real holder followed by the three private
joining names. The three real joined names retain their identities when
checking a full actual state. They are not identified with their private copies.
"""

from collections import Counter
from functools import lru_cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from pathlib import Path
from unittest.mock import patch

from pysat.solvers import Minisat22, Solver

from private_core import conditional_words

ROOT = Path(__file__).resolve().parents[4]
ALL_THREE = tuple("".join(xs) for xs in product("01", repeat=3))
MIXED = tuple(word for word in ALL_THREE if len(set(word)) == 2)


@lru_cache(maxsize=None)
def archived(scope, filename):
    source, = (ROOT / "experiments" / scope).glob(f"*-E001*/{filename}")
    spec = spec_from_file_location(f"lower_{scope}_{source.stem}", source)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def digest(rows):
    return sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def bits(name, bit):
    return name + 1 if bit else -(name + 1)


def clauses(laws):
    for row in laws:
        yield tuple(x + 1 for x in row)
        yield tuple(-x - 1 for x in row)


def members(laws):
    return {name for law in laws for name in law}


def decode_state(model, width):
    return sum(1 << (lit - 1) for lit in model if 0 < lit <= width)


def contains(state, laws):
    return all(len({(state >> name) & 1 for name in law}) == 2 for law in laws)


def project(laws, ports):
    with Minisat22(bootstrap_with=clauses(laws)) as solver:
        return tuple(word for word in ALL_THREE if solver.solve(
            assumptions=[bits(name, symbol == "1") for name, symbol in zip(ports, word)]
        ))


def held_pairs(laws, join):
    return [pair for pair in combinations(join, 2) if any(set(pair) <= set(law) for law in laws)]


def repeat_counts(laws, first_private):
    counts = Counter(pair for law in laws for pair in combinations(law, 2) if pair[0] >= first_private)
    return [{"pair": pair, "core_law_occurrences": n} for pair, n in sorted(counts.items()) if n >= 2]


def sponsors(core, retained, original_before, real_join, first_private):
    copied = [tuple(row) for row in core["private_laws"]]
    join = tuple(core["private_ports"][1:])
    if held_pairs(retained + copied, join):
        return [("already present", None, None)]
    sponsor_index, law = next((i, row) for i, row in enumerate(original_before)
                              if len(set(row) & set(real_join)) >= 2)
    name_map = {int(x): y for x, y in core["fresh_name_map"].items()}
    fresh = max([first_private - 1, *name_map.values()]) + 1
    source_map = dict(name_map)
    for name in law:
        if name not in core["shared"] and name not in source_map:
            source_map[name] = fresh
            fresh += 1
    mapped = tuple(sorted(source_map.get(name, name) for name in law))
    pair = tuple(sorted(name_map[x] for x in law if x in real_join))
    fresh_third = max([first_private - 1, *name_map.values()]) + 1
    origin = {"source_index": sponsor_index, "source_law": law, "paid_private_pair": pair}
    return [("relabeled earliest actual sponsor", mapped, origin),
            ("one fresh sponsor third", tuple(sorted((*pair, fresh_third))), origin)]


def whole_gate(laws):
    """Read every triple with the production gate; verify any missing word by Minisat."""
    if len(set(laws)) != len(laws):
        raise ValueError("a comparator contains a duplicate law")
    names = sorted(members(laws))
    mapping = {name: i for i, name in enumerate(names)}
    compact = [tuple(mapping[x] for x in law) for law in laws]
    growth = archived("REUSE-GROWN-20261203-001", "growth.py")
    failed = []

    class RecordingSolver(Solver):
        def solve(self, assumptions=()):
            answer = super().solve(assumptions=assumptions)
            if not answer:
                failed.append(tuple(assumptions))
            return answer

    stats = Counter()
    with patch.object(growth, "Solver", RecordingSolver):
        passes, _ = growth.ModelBank(304).check(compact, len(names), stats)
    receipt = {"passes": bool(passes), "laws": len(laws), "names": len(names), "counts": dict(stats)}
    if not passes:
        if len(failed) != 1:
            raise ValueError("the gate failed without one registered unavailable word")
        assumption = failed[0]
        examined_names = [names[abs(lit) - 1] for lit in assumption]
        word = [int(lit > 0) for lit in assumption]
        with Minisat22(bootstrap_with=clauses(laws)) as solver:
            if solver.solve(assumptions=[bits(x, b) for x, b in zip(examined_names, word)]):
                raise ValueError("independent solver admits the rejected word")
        is_written = tuple(examined_names) in set(laws)
        if is_written and len(set(word)) <= 1:
            raise ValueError("uniform values may be missing on a written knot")
        receipt.update(missing_names=examined_names, missing_word=word, written=is_written,
                       missing_rechecked_with_minisat22=True)
    return receipt


def original_deletions(base, additions, bins, holder):
    """Test four signs per single lower law, retaining all nonoriginal laws."""
    width = max(members(base + additions)) + 1
    guards = [width + 1 + k for k in range(len(base))]
    wrong = [[], []]
    lost_licensed = []
    rows = []
    with Minisat22(bootstrap_with=clauses(additions)) as solver:
        for guard, law in zip(guards, base):
            for clause in clauses([law]):
                solver.add_clause((-guard, *clause))
        for index, knot in enumerate(base):
            selected = [(-guard if i == index else guard) for i, guard in enumerate(guards)]
            masks, states = [], []
            for bin_index, fixed in enumerate(bins):
                pins = [bits(name, val) for name, val in fixed.items()]
                signs = []
                for value in (0, 1):
                    feasible = solver.solve(assumptions=selected + pins + [bits(holder, value)])
                    signs.append(feasible)
                    if feasible and value != bin_index:
                        state = decode_state(solver.get_model(), width)
                        if not contains(state, base[:index] + base[index + 1:] + additions):
                            raise ValueError("private release does not satisfy the erased system")
                        states.append({"bin": bin_index, "sign": value, "state_hex": hex(state)})
                        wrong[bin_index].append(index)
                if not signs[bin_index]:
                    lost_licensed.append({"index": index, "bin": bin_index})
                masks.append(sum(1 << j for j, yes in enumerate(signs) if yes))
            rows.append({"index": index, "knot": knot, "holder_masks": masks, "restored_states": states})
    result = {"lower_count": len(base), "wrong_sign_laws_by_bin": wrong, "rows": rows}
    if lost_licensed:
        result["lost_licensed_signs"] = lost_licensed
    return result


def preserve_releases(base, extra_before, join, witnesses, old_width):
    """A complete raw assignment is pinned in both systems, including unused raw names."""
    result = []
    for witness in witnesses:
        i = witness["lower_index"]
        raw = int(witness["full_state_hex"], 16)
        pre = base[:i] + base[i + 1:] + extra_before
        row = dict(witness)
        with Minisat22(bootstrap_with=clauses(pre)) as solver:
            pinned = [bits(x, (raw >> x) & 1) for x in range(old_width)]
            admitted = solver.solve(assumptions=pinned)
            row["extends_before"] = admitted
            if admitted:
                width = max(max(members(pre)) + 1, old_width)
                extension = decode_state(solver.get_model(), width)
                if (extension & ((1 << old_width) - 1)) != raw or not contains(extension, pre):
                    raise ValueError("private extension changed a pinned old name or violates a law")
                row["full_private_extension"] = hex(extension)
            for clause in clauses([join]):
                solver.add_clause(clause)
            row["excluded_after"] = not solver.solve(assumptions=pinned)
        result.append(row)
    return result


def test_roster(base, original_before, actual, core, context, funding, sponsor, sponsor_source, bins):
    baseline = original_before if context == "full pre-use context" else base
    width = max(members(original_before)) + 1
    core_laws = [tuple(x) for x in core["private_laws"]]
    private_ports = tuple(core["private_ports"])
    holder, *private_join = private_ports
    join = tuple(sorted(private_join))
    if tuple(private_join) != join or set(join) & members(original_before):
        raise ValueError("the three private joining names must be distinct new names in source order")
    lower_copies = sorted(set(core_laws) & set(base))
    if lower_copies or set(core_laws) & set(baseline):
        raise ValueError("a private law duplicates a retained law")
    additions = list(baseline[len(base):]) + core_laws + ([sponsor] if sponsor else [])
    before = base + additions
    after = before + [join]
    if len(set(after)) != len(after):
        raise ValueError("the sponsorship or final knot would repeat an earlier law")
    checked_pairs = held_pairs(before, join)
    if not checked_pairs:
        raise ValueError("the registered alternative has no prior pair at its proposed join")
    repetitions = repeat_counts(core_laws, width)
    active_old = sorted(n for n in members(before) if n < width)
    result = {
        "context": context, "sponsorship": funding, "sponsor": sponsor, "source_of_sponsor": sponsor_source,
        "kept_original_starting_indices": list(range(len(base))),
        "retained_original_births": len(baseline) - len(base), "real_name_count": width,
        "active_old_names": active_old, "inactive_old_names": sorted(set(range(width)) - set(active_old)),
        "prefix_laws": len(before), "prefix_roster_sha256": digest(before), "final_roster_sha256": digest(after),
        "joined_private_names": join, "held_pairs_before_use": checked_pairs,
        "repeated_fresh_pairs_before_any_sponsor": repetitions, "core_copies_of_original_laws": lower_copies,
        "scope": "two specified input bins; complete exact four-place tables in holder, then joined-name order",
    }
    referee = archived("SECOND-BINDING-20261203-001", "referee.py")
    expected = actual["intact_four_place_words"]
    tables = {"before": [list(words) for words in conditional_words(before, bins, private_ports)],
              "after": [list(words) for words in conditional_words(after, bins, private_ports)]}
    three_before, three_after = project(before, join), project(after, join)
    gates = {"before": whole_gate(before), "after": whole_gate(after)}
    if gates["after"]["passes"]:
        independent = referee.endpoint_gate(tuple(after))
        if not independent["passes"]:
            raise ValueError("independent and production whole-stage readers disagree")
        prefixes = referee.certified_prefixes(tuple(base), tuple(additions + [join]), independent)
    else:
        independent = {"passes": False, "by_independent_unavailable_word": gates["after"]["missing_names"]}
        prefixes = {"prefixes_certified": None, "reason": "terminal whole-stage gate failed"}
    if not gates["before"]["passes"] and gates["after"]["passes"] and not prefixes["failures"]:
        raise ValueError("whole-stage and interval prefix gates disagree")
    panel = original_deletions(base, additions + [join], bins, holder)
    states = preserve_releases(base, additions, join, actual["release_witnesses"], width)
    success = {
        "same_four_place_tables": tables == expected,
        "same_unconditional_eight_to_six": three_before == ALL_THREE and three_after == MIXED,
        "canonical_final_knot": bool(referee._canonical_check(three_after)["is_knot"]) if three_after == MIXED else False,
        "repeated_genuinely_fresh_pair": bool(repetitions), "upper_pair_already_held": bool(checked_pairs),
        "no_private_copy_of_a_lower_law": not lower_copies,
        "both_whole_stages_and_every_prefix_pass": (gates["before"]["passes"] and gates["after"]["passes"] and
                                                     independent["passes"] and not prefixes["failures"]),
        "zero_private_releases_on_both_bins": (panel["wrong_sign_laws_by_bin"] == [[], []]
                                              and not panel.get("lost_licensed_signs")),
        "every_real_released_state_extends_before_and_is_excluded_after": all(
            w["extends_before"] and w["excluded_after"] for w in states),
    }
    result.update(conditional_four_place=tables, unconditioned_three_place={"before": three_before, "after": three_after},
                  whole_gates=gates, independent_terminal_gate=independent, prefix_certificate=prefixes,
                  all_lower_deletions=panel, real_releases_to_preserve=len(states), real_state_checks=states,
                  conditions=success, matched=all(success.values()))
    return result
