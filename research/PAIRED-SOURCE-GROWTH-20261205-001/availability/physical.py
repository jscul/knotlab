"""Exact physical availability and direct reading opportunities on sealed records."""

import argparse
import gzip
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess

from pysat.solvers import Cadical195


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = "DIRECT-DEEP-REUSE-20261205-001"
CURRENT = "PAIRED-SOURCE-GROWTH-20261205-001"
SOURCE_OLD = "ffce4f21f5d5a473a8d9edc598561c3afd1c6fc2"
LATER_OLD = "fc18fbfec51c7dc89f395eb28b792bc6d3f6120f"
SOURCE = "beb10acf04e50b442364660be9ece2a5e0d7a828"
DONORS = "89ea3155a063b30952846670e4765a7aa3dd2ad2"
REPEATS = "581a98ef4b4ea8eab826f8fdfe0fd73ef6487d7b"
LATER = "55734fa180593362cf7ee8ef0c31ce4f3a72f5ad"
BRANCHES = ("omit_M_K", "omit_D", "omit_J")
WORDS = tuple("".join(bits) for bits in product("01", repeat=4))
ORIGINALS = tuple(range(27))
FULL = 2**27 - 1


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


def blob(ticket, seal, path, receipts):
    family = ticket + ("-E001_direct" if ticket == OLD else "-E001_free")
    path = str(Path("artifacts") / ticket / family / path)
    raw = subprocess.check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)
    receipts[path] = {"revision": seal, "sha256": sha256(raw).hexdigest()}
    return json.loads(raw)


def counterpart(word):
    return "".join("10"[int(b)] for b in word)


def bits(state, axes):
    return "".join(str(state >> x & 1) for x in axes)


def pins(axes, word):
    return [x + 1 if b == "1" else -x - 1 for x, b in zip(axes, word, strict=True)]


def clauses(roster):
    return [tuple(sign * (v + 1) for v in k) for k in roster for sign in (1, -1)]


def check_state(state, roster, requested):
    require(all((state >> (abs(v) - 1) & 1) == (v > 0) for v in requested), "decoded state violates query")
    require(all(0 < sum(state >> v & 1 for v in k) < 3 for k in roster), "decoded state violates a retained knot")


def witness(solver, requested, roster):
    if not solver.solve(assumptions=requested):
        return None
    state = sum(1 << (v - 1) for v in solver.get_model() if v > 0)
    check_state(state, roster, requested)
    return state


def source_states(roster, quartet, excluded):
    with Cadical195(bootstrap_with=clauses(roster)) as solver:
        signed = [witness(solver, pins(quartet, word), roster) for word in excluded]
    require((signed[0] is None) == (signed[1] is None), "signed source asymmetry")
    return [None if state is None else hex(state) for state in signed]


def get_data(group, old, stop_at_k):
    receipts = {}
    ticket, source_seal = (OLD, SOURCE_OLD) if old else (CURRENT, SOURCE)
    base = tuple(map(tuple, blob(ticket, source_seal if old else DONORS, f"donors/group-{group}.json", receipts)["base"]))
    source = blob(ticket, source_seal, f"enrollment/group-{group}.json", receipts)
    source_id, founder = source["decision"]["source"], source["decision"]["founder"]
    if old:
        # This is the fixed, already sealed b99 comparison and preceding b35 contrast.
        repeat_age, end = 22, 22 if stop_at_k else 99
        history = blob(ticket, LATER_OLD, f"later/group-{group}.json", receipts)
    else:
        repeat = blob(ticket, REPEATS, f"repeat/group-{group}.json", receipts)
        repeat_age = repeat["decision"]["birth"]
        require(repeat_age == repeat["terminal_birth"], "enrollment at K differs")
        history = repeat if stop_at_k else blob(ticket, LATER, f"later/group-{group}.json", receipts)
        require(history["births"][:repeat_age] == repeat["births"], "K prefix mismatch")
        end = history["terminal_birth"]
    births = tuple(map(tuple, history["births"][:end]))
    events = history["accepted_events"][:end]
    require(digest(base) == source["whole_source_stage"] == history["whole_source_stage"], "donor digest")
    require(source["births"] == history["births"][:source_id["source_birth"]], "M prefix mismatch")
    require(all(tuple(e["knot"]) == k and e["birth"] == i for i, (k, e) in enumerate(zip(births, events, strict=True), 1)),
            "actual chronology mismatch")
    require(all(e["stage_sha256"] == digest(base + births[:i]) for i, e in enumerate(events, 1)), "prefix SHA mismatch")
    require(tuple(source_id["starting_knot"]) == base[source_id["starting_index"]], "lower knot differs")
    require(tuple(founder["founder_knot"]) == births[founder["founder_birth"] - 1], "introducing knot differs")
    require(tuple(source_id["source_knot"]) == births[source_id["source_birth"] - 1], "selected source differs")
    src = {"M": source_id["source_birth"], "K": repeat_age, "D": source_id["starting_index"],
           "J": founder["founder_birth"], "Q": source_id["quartet"], "excluded": source_id["old_excluded"]}
    require(counterpart(src["excluded"][0]) == src["excluded"][1], "source's forbidden words are not complements")
    return base, births, events, src, receipts


def branch_rosters(base, births, src):
    i = len(base) - 1
    omission = {"omit_M_K": {i + src["M"], i + src["K"]}, "omit_D": {src["D"]}, "omit_J": {i + src["J"]}}
    return {name: tuple(law for j, law in enumerate(base + births) if j not in cut) for name, cut in omission.items()}


def direct_masks(solver, axes):
    return tuple(word for word in WORDS if solver.solve(assumptions=pins(axes, word)))


def signed_survival(before, after, axes, slot, signs):
    rows, orbits = {}, []
    for w in signs:
        sibling = w[:slot] + counterpart(w[slot]) + w[slot + 1:]
        source_pins = pins(axes, w)
        next_pins = pins(axes, sibling)
        cohort, survivors, examples = set(), set(), {}
        with Cadical195(bootstrap_with=clauses(before)) as before_solver, Cadical195(bootstrap_with=clauses(after)) as after_solver:
            while (s := witness(before_solver, source_pins, before)) is not None:
                u = s & FULL
                require(u not in cohort, "projected enumeration repeated an input")
                cohort.add(u)
                full_pins = [v + 1 if u >> v & 1 else -v - 1 for v in ORIGINALS]
                before_solver.add_clause([-v for v in full_pins])
                t = witness(after_solver, next_pins + full_pins, after)
                reason = "erased" if t is None else "survives"
                if t is not None:
                    survivors.add(u)
                examples.setdefault(reason, {"original_hex": hex(u), "before": hex(s), "after": None if t is None else hex(t)})
        rows[w] = {"before_inputs": len(cohort), "surviving_same_input": len(survivors), "erased": len(cohort - survivors),
                   "examples": examples}
        orbits.append((cohort, survivors))
    require(all({FULL ^ u for u in orbits[0][j]} == orbits[1][j] for j in (0, 1)), "complete-input sign mismatch")
    return rows


def target_cuts(rosters, source, axes, signs):
    forbid = [tuple(-v for v in pins(source["Q"], w)) for w in source["excluded"]]
    result = {}
    for arm, laws in rosters.items():
        row = {}
        for name, extra in (("literal", []), ("Q_reimposed", forbid)):
            cells = {}
            with Cadical195(bootstrap_with=clauses(laws) + extra) as solver:
                for w in signs:
                    s = witness(solver, pins(axes, w), laws)
                    if s is not None:
                        qword = bits(s, source["Q"])
                        require(not extra or qword not in source["excluded"], "restoring state violates reimposed Q")
                        cells[w] = {"state": hex(s), "original_input": hex(s & FULL), "Q": qword}
            require(len(cells) in (0, 2), "cut sign mismatch")
            row[name] = cells
        require(set(row["Q_reimposed"]) <= set(row["literal"]), "reimposing Q expanded a cell")
        result[arm] = row
    return result


def single_source_targets(base, births, src, axes, signs):
    saved = {}
    for label in ("M", "K"):
        index = src[label] - 1
        laws = base + births[:index] + births[index + 1:]
        with Cadical195(bootstrap_with=clauses(laws)) as solver:
            models = {w: witness(solver, pins(axes, w), laws) for w in signs}
        require((models[signs[0]] is None) == (models[signs[1]] is None), "single omission sign mismatch")
        saved["omit_" + label] = {w: hex(state) for w, state in models.items() if state is not None}
    return saved


def projection(age, base, births, src, rosters, event, potential, fresh):
    # A sole fresh operand extends each old state on all previous names, in particular every old target word.
    if not potential or fresh:
        return []
    before, after = base + births[:age - 1], base + births[:age]
    cases = []
    with Cadical195(bootstrap_with=clauses(before)) as a, Cadical195(bootstrap_with=clauses(after)) as b:
        for h in potential:
            for slot in range(4):
                axes = list(src["Q"])
                axes[slot] = h
                after_mask = direct_masks(b, axes)
                if len(after_mask) != 14:
                    continue
                if len(direct_masks(a, axes)) != 16:
                    continue
                lost = sorted(set(WORDS) - set(after_mask))
                require(lost[1] == counterpart(lost[0]), "loss is not complementary")
                require(all(len({w[:j] + w[j+1:] for w in after_mask}) == 8 for j in range(4)), "not a canonical target")
                support = signed_survival(before, after, axes, slot, lost)
                require(all(s["before_inputs"] > 0 for s in support.values()), "no supporting original")
                singles = single_source_targets(base, births[:age], src, axes, lost)
                cuts = target_cuts(rosters, src, axes, lost)
                exclusive = (not any(singles.values())
                             and all(v["literal"] and not v["Q_reimposed"] for v in cuts.values()))
                complete = all(s["erased"] == 0 for s in support.values())
                cases.append({"holder": h, "in_drawn_pair": h in event["held_pair"], "slot_zero_based": slot, "axes": axes,
                              "lost": lost, "inputs": support, "complete_survival": complete,
                              "any_survival": all(s["surviving_same_input"] > 0 for s in support.values()),
                              "single_source_models": singles, "cuts": cuts, "all_raw_except_survival": exclusive,
                              "full_raw": bool(exclusive and complete)})
    return cases


def run(group, old=False, stop_at_k=False, direct_age=None):
    base, births, events, src, refs = get_data(group, old, stop_at_k)
    prev_alive = {name: True for name in BRANCHES}
    first_closed, receipts = {}, []
    for age in range(src["M"], len(births) + 1):
        e = events[age-1]
        branches = branch_rosters(base, births[:age], src)
        signed = {name: source_states(laws, src["Q"], src["excluded"]) for name, laws in branches.items()}
        live = {name: all(s is not None for s in states) for name, states in signed.items()}
        for name, v in live.items():
            require(prev_alive[name] or not v, "original word returned to a fixed omission")
            if not v and prev_alive[name]:
                first_closed[name] = {"birth": age, "knot": births[age - 1], "actual_stage_sha256": e["stage_sha256"],
                                      "omitted_stage_sha256": digest(branches[name]), "signed_status": signed[name]}
            prev_alive[name] = v
        if age < src["K"]:
            continue
        width = 1 + max(max(law) for law in base + births[:age-1])
        knot = births[age-1]
        require(max(knot) <= width, "unregistered fresh name")
        fresh = max(knot) == width
        holders = sorted(v for v in knot if 27 <= v < width) if age > src["K"] else []
        cases = projection(age, base, births, src, branches, e, holders, fresh) if direct_age in (None, age) else []
        receipts.append({"birth": age, "knot": knot, "drawn_pair": e["held_pair"], "fresh": fresh, "original_Q_in_cuts": signed,
                         "all_three_raw": all(live.values()), "old_direct_holders": holders, "direct_readings": 4 * len(holders),
                         "full_to_fourteen": cases})
    counts = Counter()
    for row in receipts[1:]:
        counts["post_K_births"] += 1
        counts["all_three_raw"] += row["all_three_raw"]
        counts["births_with_direct_opportunity"] += bool(row["old_direct_holders"])
        counts["direct_readings"] += row["direct_readings"]
        counts["direct_16_to_14"] += len(row["full_to_fourteen"])
        counts["direct_complete_survival"] += sum(c["complete_survival"] for c in row["full_to_fourteen"])
    return {"study": OLD if old else CURRENT, "group": group, "source": src, "end": len(births), "sources": refs,
            "all_final_cuts": BRANCHES, "first_original_Q_cut_closure": first_closed, "counts": dict(counts), "prefixes": receipts}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dataset", choices=("archived", "fresh", "fresh_k"))
    p.add_argument("--group", type=int)
    p.add_argument("--direct-age", type=int, help="pilot only; limit direct masks while retaining all Q feasibility checks")
    p.add_argument("--write", type=Path)
    a = p.parse_args()
    old = a.dataset == "archived"
    if old:
        groups = [6]
    else:
        refs = {}
        summary = blob(CURRENT, REPEATS, "repeat-summary.json", refs)
        groups = [v["group"] for v in summary["groups"] if v.get("K") is not None]
    if a.group is not None:
        require(a.group in groups, "this group lacks an enrolled K")
        groups = [a.group]
    result = [run(group, old, a.dataset == "fresh_k", a.direct_age) for group in groups]
    if a.write:
        raw = (json.dumps(result, separators=(",", ":")) + "\n").encode()
        a.write.write_bytes(gzip.compress(raw, mtime=0) if a.write.suffix == ".gz" else raw)
    print(json.dumps([{"group": r["group"], "K": r["source"]["K"], "raw_at_K": r["prefixes"][0]["all_three_raw"],
                       "first_closed": {n: c["birth"] for n, c in r["first_original_Q_cut_closure"].items()},
                       "counts": r["counts"]} for r in result]))


if __name__ == "__main__":
    main()
