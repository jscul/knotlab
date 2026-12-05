"""Compare a prospectively chosen use with a fully sponsored private source copy."""
import argparse
from dataclasses import dataclass
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from pathlib import Path

from pysat.solvers import Cadical195, Minisat22

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / "artifacts" / HERE.parent.parent.name / HERE.parent.name / "control"
OLD = next((ROOT / "experiments/LOWER-446-20261204-001").glob("*/control/compare.py"))
SPEC = spec_from_file_location("issued_starting_knot_control", OLD)
previous = module_from_spec(SPEC)
SPEC.loader.exec_module(previous)
native, referee = previous.native, previous.REFEREE
WORDS = tuple("".join(x) for x in product("01", repeat=3))


@dataclass(frozen=True)
class Case:
    base: tuple
    births: tuple
    source_age: int
    holder: int
    support: tuple
    anchors: tuple
    sponsor_pair: tuple

    @property
    def reference(self):
        return self.base + self.births[:self.source_age]

    @property
    def raw_pre(self):
        return self.base + self.births[:-1]

    @property
    def raw_post(self):
        return self.base + self.births

    @property
    def join(self):
        return self.births[-1]

    @property
    def width(self):
        return max(native.members(self.raw_pre)) + 1

    def partners(self):
        assert set(self.sponsor_pair) < set(self.join) and self.holder in self.join
        partners = tuple(sorted(set(self.join) - {self.holder}))
        assert len(partners) == 2 and set(partners) <= native.members(self.raw_pre)
        if self.holder in self.sponsor_pair:
            a, = set(self.sponsor_pair) - {self.holder}
        else:
            a = partners[0]
        b, = set(partners) - {a}
        return a, b


def pins(names, state):
    return [native.bits(x, (state >> x) & 1) for x in names]


def renamed_reference(case, width):
    mapping = {v: v if v in case.support else width + v for v in native.members(case.reference)}
    return tuple(tuple(mapping[v] for v in law) for law in case.reference), mapping


def project_signed(case, stage, q):
    """Read actual (q,a,b) and independent (r,a,b) with all unmeasured names free."""
    a, b = case.partners()
    width = max(native.members(stage)) + 1
    mirror, mapping = renamed_reference(case, width)
    with Cadical195(bootstrap_with=native.clauses(tuple(stage) + mirror)) as solver:
        tables = {}
        for tag, first in (("physical", q), ("reference", mapping[case.holder])):
            tables[tag] = [[w for w in WORDS if solver.solve(assumptions=pins(case.support, anchor) +
                            [native.bits(v, bit == "1") for v, bit in zip((first, a, b), w)])]
                           for anchor, _ in case.anchors]
        independent = native.project(stage, (q, a, b))
    return {"unrestricted_physical": list(independent), **tables}


def is_expected(case, tables, after):
    allowed = WORDS[1:-1] if after else WORDS
    expected = [[w for w in allowed if int(w[0]) == t] for _, t in case.anchors]
    return tables == {"unrestricted_physical": list(allowed), "physical": expected, "reference": expected}


def old_companions(case):
    """First the companion supplied by the registered raw sponsor, then the other held companions."""
    a, b = case.partners()
    witnessed = next(law for law in case.raw_pre if set(case.sponsor_pair) <= set(law))
    if case.holder in case.sponsor_pair:
        original_c, = set(witnessed) - set(case.sponsor_pair)
    else:
        original_c = b
    companions = sorted({c for law in case.raw_pre if a in law for c in law if c != a})
    assert original_c in companions
    return [original_c] + [c for c in companions if c != original_c]


def paid_chain(case, stage, q, c):
    a, b = case.partners()
    h = max(native.members(stage)) + 1
    requests = ((a, c, h), (a, h, q), (a, q, b))
    rows, current = [], list(stage)
    for x, y, third in requests:
        pair = tuple(sorted((x, y)))
        new_law = tuple(sorted((x, y, third)))
        held = native.held_pairs(current, new_law)
        fresh = sorted(set(new_law) - native.members(current))
        assert pair in held and (not fresh or fresh == [max(native.members(current)) + 1])
        assert new_law not in current
        current.append(new_law)
        rows.append({"law": new_law, "paid_pair": pair, "third": third, "fresh": fresh})
    return h, rows


def staged_gates(base, augmented, ledger):
    """A failed gate stops this construction before its later offers are measured."""
    stage = list(augmented)
    gates = []
    for entry in ledger:
        stage.append(entry["law"])
        result = native.whole_gate(stage)
        gates.append(result)
        if not result["passes"]:
            return False, gates, None
    end = referee.endpoint_gate(tuple(stage))
    assert end["passes"]
    prefixes = referee.certified_prefixes(tuple(base), tuple(stage[len(base):]), end)
    return prefixes["prefixes_certified"] == len(stage) - len(base), gates, {"endpoint": end, "all_prefixes": prefixes}


def paid_under_omission(case, index, augmented, ledger):
    """Certify the very same three offers in this cut. A blocked offer is an observational result."""
    a, b = case.partners()
    stage = list(augmented)
    available = native.members(stage)
    if not {a, b} <= available:
        return {"passes": False, "cut": index, "reason": "an original partner is no longer present in the supplied stage"}
    details = []
    for number, offer in enumerate(ledger, 1):
        knot, pair, third = offer["law"], offer["paid_pair"], offer["third"]
        held = native.held_pairs(stage, knot)
        fresh = sorted(set(knot) - available)
        ok = (pair in held and knot not in stage and
              (not fresh or fresh == [max(available) + 1]) and fresh == offer["fresh"])
        details.append({"offer": number, "law": knot, "paid_pair": pair, "third": third,
                        "held_pairs": held, "fresh": fresh, "funded": ok})
        if not ok:
            return {"passes": False, "cut": index, "reason": "the same offer is not funded in this cut", "offers": details}
        stage.append(knot)
        available.update(knot)
    return {"passes": True, "cut": index, "offers": details}


def guarded(base, rest, top):
    flags = [top + 1 + i for i in range(len(base))]
    clauses = [(-f, *c) for f, law in zip(flags, base) for c in native.clauses((law,))]
    return flags, clauses + list(native.clauses(rest))


def switches(flags, index):
    return [-f if i == index else f for i, f in enumerate(flags)]


def same_states(case, core, h, ledger, witnesses):
    q, (a, b) = core["q"], case.partners()
    copied = tuple(map(tuple, core["private_laws"]))
    only_copy = native.members(copied) - set(case.support)
    assert all(v >= case.width for v in only_copy) and h not in only_copy
    mask = sum(1 << v for v in only_copy)
    snapshots = {}
    for (_, t), record in zip(case.anchors, core["standalone_checks"], strict=True):
        # The builder uses integer sign keys in memory; JSON preserves them as strings.
        by_sign = {int(k): v for k, v in record["states_by_sign_hex"].items()}
        if record["holder_mask"] != 1 << t or set(by_sign) != {t}:
            raise ValueError("Source witness does not match the frozen sign of its anchor")
        snapshots[t] = int(by_sign[t], 16)
    assert all(native.contains(snapshots[t], copied) and ((snapshots[t] >> q) & 1) == t for t in snapshots)
    fixed_raw = case.births[:-1]
    pre = fixed_raw + copied + tuple(z["law"] for z in ledger[:2])
    upper = ledger[-1]["law"]
    width = h + 1
    mirror, ref_names = renamed_reference(case, width)
    flags, common = guarded(case.base, pre + mirror, max(ref_names.values()) + 1)
    records = []
    with Minisat22(bootstrap_with=common) as before, Cadical195(bootstrap_with=common + list(native.clauses((upper,)))) as after:
        for index, bin_index, raw, ref in witnesses:
            anchor, t = case.anchors[bin_index]
            lower = tuple(k for i, k in enumerate(case.base) if i != index)
            assert raw.bit_length() <= case.width and native.contains(raw, lower + case.births)
            # None is used only for calibration on the issued three-law world,
            # where all remaining raw starting laws are kept.
            assert index is None or not native.contains(raw, (case.base[index],))
            assert native.contains(ref, case.reference)
            assert ((ref >> case.holder) & 1) == t and ((raw >> case.holder) & 1) == 1 - t
            assert all(((raw >> v) & 1) == t for v in (a, b))
            assert all((((raw ^ ref) >> v) & 1) == (((ref ^ anchor) >> v) & 1) == 0 for v in case.support)
            combined = raw | (snapshots[t] & mask) | ((1 - t) << h)
            joint = combined | sum(1 << j for i, j in ref_names.items() if i not in case.support and ((ref >> i) & 1))
            exact_construction = (combined & ((1 << case.width) - 1) == raw and native.contains(combined, lower + pre)
                                  and not native.contains(combined, (upper,)) and native.contains(joint, mirror)
                                  and all(((joint >> j) & 1) == ((ref >> i) & 1) for i, j in ref_names.items()))
            # Every old value of the actual AND reference state is retained.
            fixed = switches(flags, index) + pins(range(case.width), raw) + [
                native.bits(j, (ref >> i) & 1) for i, j in ref_names.items()]
            pre_ok = before.solve(assumptions=fixed + [native.bits(q, t), native.bits(h, 1 - t)])
            post_ok = after.solve(assumptions=fixed)
            unexpected = hex(native.decode_state(after.get_model(), width)) if post_ok else None
            records.append({"cut": index, "bin": bin_index, "t": t, "raw_hex": hex(raw), "reference_hex": hex(ref),
                            "private_extension_hex": hex(combined), "h": 1 - t, "pre_with_q_t_h_opposite_a": pre_ok,
                            "post_with_q_h_free": post_ok, "unexpected_post_state": unexpected,
                            "matches": exact_construction and pre_ok and not post_ok})
    return records


def qualify(case, core_bundle, witnesses, directory):
    """Only call on a sealed actual-positive use, before reading any private deletion scores."""
    assert {t for _, t in case.anchors} == {0, 1} and len(case.anchors) == 2
    assert 1 <= case.source_age < len(case.births) and case.holder in native.members(case.reference)
    assert len(set(case.raw_post)) == len(case.raw_post) and witnesses
    hits = {(i, j) for i, j, _, _ in witnesses}
    assert all(isinstance(i, int) and 0 <= i < len(case.base) and (i, 1 - j) in hits for i, j in hits)
    own_before = project_signed(case, case.raw_pre, case.holder)
    own_after = project_signed(case, case.raw_post, case.holder)
    assert is_expected(case, own_before, False) and is_expected(case, own_after, True)
    trials = []
    credited = sorted({i for i, _ in hits})
    for core in core_bundle["orders"]:
        order = core["order"]
        if core["duplicate_of"] is not None or not core["structural_eligible"]:
            trials.append({"order": order, "reason": "duplicate or failed private-pair/lower-copy test"})
            continue
        q = core["q"]
        copy = tuple(map(tuple, core["private_laws"]))
        assert native.members(copy) & set(range(case.width)) <= set(case.support) and core["q_component_repeated_pairs"]
        stage = case.raw_pre + copy
        if len(stage) != len(set(stage)):
            trials.append({"order": order, "reason": "copied law duplicates retained law"})
            continue
        stages = []
        for cut in [None, *credited]:
            lower = tuple(k for i, k in enumerate(case.base) if i != cut)
            raw = lower + case.births[:-1]
            augmented = raw + copy
            precheck = native.whole_gate(list(augmented))
            stages.append((cut, raw, augmented, precheck))
            if not precheck["passes"]:
                break
        if not stages[-1][3]["passes"]:
            trials.append({"order": order, "reason": "source plus raw stage fails the whole gate",
                           "checked_contexts": [{"cut": i, "gate": g} for i, _, _, g in stages]})
            continue
        for c in old_companions(case):
            h, ledger = paid_chain(case, stage, q, c)
            checks = []
            arm = {"order": order, "companion": c, "q": q, "h": h, "paid_chain": ledger,
                   "registered_credited_cuts": credited, "intact_and_credited_contexts": checks}
            for cut, raw, augmented, gate in stages:
                result = paid_under_omission(case, cut, augmented, ledger)
                result["supplied_gate"] = gate
                checks.append(result)
                if not result["passes"]:
                    break
                # The raw prefix is supplied under this static intervention.
                # Verify each subsequent copied law and all three paid offers.
                passed, offers, end = staged_gates(raw, augmented, ledger)
                result.update(passes=passed, offer_gates=offers, independent_gates=end)
                if not passed:
                    result["reason"] = "an unpinned stage or written construction prefix fails"
                    break
                private_pre = augmented + tuple(entry["law"] for entry in ledger[:2])
                private_post = private_pre + (ledger[2]["law"],)
                result.update(private_pre_sha256=native.digest(private_pre), private_post_sha256=native.digest(private_post))
                if cut is None:
                    reads = {"before": project_signed(case, private_pre, q), "after": project_signed(case, private_post, q)}
                    result["intact_tables"] = reads
                    if not (is_expected(case, reads["before"], False) and is_expected(case, reads["after"], True)):
                        result.update(passes=False, reason="intact signed or unrestricted tables differ")
                        break
            if not checks[-1]["passes"]:
                trials.append({**arm, "reason": checks[-1]["reason"], "first_failing_context": checks[-1]["cut"]})
                continue
            if len(checks) != 1 + len(credited):
                raise ValueError("incomplete coverage of returning cuts")
            examples = same_states(case, core, h, ledger, witnesses)
            if not all(x["matches"] for x in examples):
                trials.append({**arm, "reason": "complete same-cut assignments fail the universal construction or SAT replay",
                               "same_cut_full_states": examples})
                continue
            arm.update({"matched": True, "tables": checks[0]["intact_tables"], "canonical_after": referee._canonical_check(WORDS[1:-1]),
                        "source_funding": previous.source_funding(list(case.raw_pre), copy, core["source_indices"]),
                        "private_pre_sha256": checks[0]["private_pre_sha256"], "private_post_sha256": checks[0]["private_post_sha256"],
                        "same_cut_full_states": examples, "universal_extension": "Set h opposite the shared actual partner a. "
                        "Both sponsor knots accept irrespective of c and q. On the signed bin the disjoint source copy "
                        "forces q=t. With a=b=t every released complete state extends before and none after the final join."})
            answer = {"matched": True, "selected": arm, "earlier_trials": trials}
            previous.save(directory / "selection.json", answer)
            return answer
    answer = {"matched": False, "selected": None, "earlier_trials": trials}
    previous.save(directory / "selection.json", answer)
    return answer


def score(case, core, selected, actual_cuts):
    q = selected["q"]
    a, b = case.partners()
    copied = tuple(map(tuple, core["private_laws"]))
    offers = tuple(tuple(z["law"]) for z in selected["paid_chain"])
    additions = case.births[:-1] + copied + offers
    assert core["q"] == q and native.digest(case.base + additions) == selected["private_post_sha256"]
    width = max(native.members(case.base + additions)) + 1
    mirror, ref_names = renamed_reference(case, width)
    flags, formula = guarded(case.base, additions[:-1] + mirror, max(ref_names.values()) + 1)
    rows = []
    with Minisat22(bootstrap_with=formula) as pre, Cadical195(bootstrap_with=formula + list(native.clauses((offers[-1],)))) as post:
        for i, knot in enumerate(case.base):
            observed = []
            for word, t in case.anchors:
                fixed = switches(flags, i) + pins(case.support, word)
                phases = {}
                recovered = None
                for phase, solver in (("before", pre), ("after", post)):
                    allowed = []
                    for w in WORDS:
                        measured = [native.bits(v, x == "1") for v, x in zip((ref_names[case.holder], a, b), w)]
                        if solver.solve(assumptions=fixed + measured):
                            allowed.append(w)
                            if phase == "after" and w == str(t) * 3:
                                model = solver.get_model()
                                truth = {lit - 1 for lit in model if lit > 0}
                                recovered = {"current_hex": hex(native.decode_state(model, width)),
                                             "reference_hex": hex(sum(1 << x for x, j in ref_names.items() if j in truth))}
                    phases[phase] = allowed
                expected = [w for w in WORDS if int(w[0]) == t]
                observed.append({"t": t, "reference_and_actual_other_ports": phases,
                                 "equal_released": recovered is not None, "released_state": recovered,
                                 "matches_standalone_and_join": phases["before"] == expected and
                                 phases["after"] == [w for w in expected if w != str(t) * 3]})
            rows.append({"starting_index": i, "law": knot, "actual_equal_released": i in actual_cuts, "private": observed})
    returning = [r["starting_index"] for r in rows if any(b["equal_released"] for b in r["private"])]
    return {"number_of_singletons": len(rows), "private_positive_singletons": len(returning),
            "private_positive_indices": returning, "real_positive_singletons": actual_cuts,
            "consistent_with_standalone_source": all(b["matches_standalone_and_join"] for r in rows for b in r["private"]),
            "measured_name_order": ["intact-source holder", a, b],
            "unmeasured_free_names": [case.holder, q, selected["h"]], "rows": rows}


def integer(x):
    return int(x, 0) if isinstance(x, str) else int(x)


def read_actual(path, expected):
    raw = previous.load(path, expected)
    base = tuple(map(tuple, raw["base"]))
    births = tuple(map(tuple, raw["births"]))
    assert len(births) == raw["use"] and len(base) > 0
    anchors = tuple((integer(word), int(t)) for word, t in zip(raw["anchors"], raw["licensed_signs"], strict=True))
    case = Case(base, births, raw["source_birth"], raw["holder"], tuple(raw["support"]), anchors,
                tuple(raw["sponsor_pair"]))
    n_orig = max(native.members(base)) + 1
    assert native.members(base) == set(range(n_orig))
    assert len(anchors) == 2 and anchors[0][0] ^ anchors[1][0] == (1 << n_orig) - 1
    assert set(raw["ports"]) == set(case.partners())
    cuts = raw["qualifying_raw_cut_indices"]
    labels = raw["signed_equal_allowed_by_zero_based_start_index"]
    assert len(labels) == len(base) and all(len(x) == 2 and x[0] == x[1] for x in labels)
    assert [i for i, pair in enumerate(labels) if pair[0]] == cuts and cuts
    states = [(r["deleted_start_indices"][0], r["bin_index"], integer(r["actual_state_hex"]),
               integer(r["reference_state_hex"])) for r in raw["actual_witnesses"]]
    assert all(len(r["deleted_start_indices"]) == 1 for r in raw["actual_witnesses"])
    assert {(i, j) for i, j, _, _ in states} == {(i, j) for i in cuts for j in (0, 1)}
    return case, cuts, states


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("match", "score"))
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--sha", required=True, help="Published SHA-256 of the sealed raw-positive artifact")
    parser.add_argument("--selection-sha", help="Published digest of non-score qualification; required to score")
    args = parser.parse_args()
    case, cuts, states = read_actual(args.candidate, args.sha)
    directory = OUT / f"birth-{len(case.births):04d}-holder-{case.holder:04d}-{args.sha}"
    if args.phase == "match":
        # Build the same source forms before any private deletion is scored.
        import cores
        n_orig = max(native.members(case.base)) + 1
        bundle = cores.build_all(case.base, case.births[:-1], case.holder, case.source_age,
                                 case.support, case.anchors, original_count=n_orig)
        roster = cores.write_reports(bundle, directory / "cores", source_receipt={"actual_sha256": args.sha})
        result = qualify(case, bundle, states, directory)
        provenance = {"candidate_sha256": args.sha, "directory": str(directory.relative_to(ROOT)),
                      "source_registry_sha256": roster["sha256"],
                      "source_registry_file": Path(roster["file"]).name,
                      "selected_sha256": sha256((directory / "selection.json").read_bytes()).hexdigest(),
                      "matched": result["matched"], "actual_releasing_start_indices": cuts,
                      "actual_signed_releases": len(states)}
        previous.save(directory / "qualification.json", provenance)
        print(json.dumps(provenance))
    else:
        if not args.selection_sha:
            parser.error("--selection-sha is required before scoring")
        result = previous.load(directory / "selection.json", args.selection_sha)
        provenance = json.loads((directory / "qualification.json").read_bytes())
        assert provenance["selected_sha256"] == args.selection_sha and provenance["candidate_sha256"] == args.sha
        if not result["matched"]:
            raise ValueError("No qualified arm. Its private deletions are untested.")
        chosen = result["selected"]
        registry = previous.load(directory / "cores" / provenance["source_registry_file"], provenance["source_registry_sha256"])
        desc, = [d for d in registry["orders"] if d["order"] == chosen["order"]]
        core = previous.load(directory / "cores" / desc["file"], desc["sha256"])
        measured = score(case, core, chosen, cuts)
        previous.save(directory / "deletions.json", {"candidate_sha256": args.sha,
                      "selection_sha256": args.selection_sha, **measured})
        print("private singleton releases", measured["private_positive_singletons"], "of", len(case.base))


if __name__ == "__main__":
    main()
