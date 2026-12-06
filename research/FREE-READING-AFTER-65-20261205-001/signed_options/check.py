"""Evaluate the 54 sealed one-knot filters using literal MiniSat models."""

from argparse import ArgumentParser
from collections import Counter
from contextlib import ExitStack
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from subprocess import check_output
from time import perf_counter

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
FAMILY = f"{TICKET}/{TICKET}-E001_free"
OPTIONS = "bc9202fe010821761868a39f0f74131bf4e39b5d"
SCIENCE = "87dabfb2345147d5e59880035831f36cfa614038"
MARK, NEW, OLD, SLOTS = 65, 46, 44, (1, 3)
S, R, Q = (46, 4, 44, 25), (3, 4, 44, 25), (3, 4, 18, 25)
WORDS = tuple("".join(bits) for bits in product("01", repeat=4))
FLIP = str.maketrans("01", "10")
SIGN_ALIGNMENT = {"0001": "1001", "1110": "0110"}
ROUTES = {"omit_65": (S, ("0001", "1110")), "omit_58": (R, ("0110", "1001")),
          "omit_D": (Q, ("0110", "1001")), "omit_J": (Q, ("0110", "1001"))}
ORIGINALS = tuple(range(27))
ORIGINAL_MASK = (1 << len(ORIGINALS)) - 1
FORK_SHA = "8a1fc17b1cfc84d9096aaf02fc892845bffa9680f0ca6b4fa32572b659c75988"
LOGIC = ("aligned", "all_siblings", "newest_returns", "newest_only_S", "newest_fixed_h_44_reverse_46",
         "older_returns", "older_only_R", "D_returns", "D_only_Q", "J_returns", "J_only_Q")


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def encoded(value):
    return json.dumps(value, separators=(",", ":")).encode("ascii")


def archived(seal, path):
    raw = check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)
    return json.loads(gzip.decompress(raw) if path.endswith(".gz") else raw), {
        "seal": seal, "path": path, "sha256": sha256(raw).hexdigest()}


def word_of(state, names):
    return "".join(str((state >> name) & 1) for name in names)


def pinned(names, word):
    return [name + 1 if bit == "1" else -(name + 1) for name, bit in zip(names, word, strict=True)]


def clauses(law):
    return tuple([sign * (name + 1) for name in law] for sign in (-1, 1))


def solver(stage, width, extra=()):
    sentence = [branch for law in stage for branch in clauses(law)]
    return Minisat22(bootstrap_with=sentence + list(extra) + [[width, -width]])


def witness(board, given):
    if not board.solve(assumptions=given):
        return None
    return sum(1 << (atom - 1) for atom in board.get_model() if atom > 0)


def original_cohort(stage, width, given, extra=()):
    """Keep one full witness per complete original input, blocking only the originals."""
    found = {}
    with solver(stage, width, extra) as board:
        while (state := witness(board, given)) is not None:
            original = state & ORIGINAL_MASK
            need(original not in found, "One complete original input was counted twice")
            found[original] = state
            board.add_clause([-p for p in pinned(ORIGINALS, word_of(original, ORIGINALS))])
    return dict(sorted(found.items()))


def encode_states(states):
    return {hex(original): hex(state) for original, state in states.items()}


def read_words(board, axes):
    return tuple(word for word in WORDS if board.solve(assumptions=pinned(axes, word)))


def aligned_sign(axes, word):
    pins = dict(zip(axes, word, strict=True))
    matching = [sign for sign in SIGN_ALIGNMENT if all(pins[name] == sign[i] for i, name in enumerate(S) if name in pins)]
    need(len(matching) <= 1, "A signed reading leaves both complementary source orientations")
    return matching[0] if matching else None


def input_mates(after, support, axes, word, slot):
    """Keep all 27 originals fixed and allow grown values to vary."""
    siblings, other, erased = {}, {}, []
    sibling_word = word[:slot] + word[slot].translate(FLIP) + word[slot + 1:]
    for u in support:
        original_pins = pinned(ORIGINALS, word_of(u, ORIGINALS))
        state = witness(after, original_pins + pinned(axes, sibling_word))
        if state is not None:
            siblings[u] = state
        elif (state := witness(after, original_pins)) is not None:
            need(word_of(state, axes) != word, "The lost word is still present after the filter")
            other[u] = state
        else:
            erased.append(u)
    return {"originals_before": encode_states(support), "siblings": encode_states(siblings), "sibling_word": sibling_word,
            "survive_with_retained_change": encode_states(other), "erased_originals": list(map(hex, erased)),
            "count": len(support), "sibling_count": len(siblings), "all_keep_sibling": bool(support) and len(support) == len(siblings)}


def source_return(stage, width, target, sign, role, source, extra):
    coords, missing = ROUTES[role]
    target_pins = pinned(target, sign)
    expected = source if role == "omit_65" or source is None else SIGN_ALIGNMENT[source]
    found = original_cohort(stage, width, target_pins, extra)
    banned = tuple([-lit for lit in pinned(coords, word)] for word in missing)
    with solver(stage, width, extra + banned) as board:
        after_reimpose = witness(board, target_pins)
    wrong = None
    if expected is not None:
        with solver(stage, width, extra + ([-p for p in pinned(coords, expected)],)) as board:
            wrong = witness(board, target_pins)
    exact = bool(found) and expected is not None and wrong is None
    need(not exact or after_reimpose is None, "Blocking both signs did not block the uniquely aligned return")
    examples = {hex(u): {"state": hex(state), **{kind: word_of(state, loc) for kind, loc in (("S", S), ("R", R), ("Q", Q))}}
                for u, state in found.items()}
    return found, {"count": len(found), "expected_source_word": expected, "only_aligned": exact,
                   "after_reimpose": None if after_reimpose is None else hex(after_reimpose),
                   "unaligned_return": None if wrong is None else hex(wrong), "full_originals": examples}


def reversal(after, target, word, originals, moving, held, h=None):
    move_bit = word[target.index(moving)]
    keep_bit = word[target.index(held)]
    opposite = move_bit.translate(FLIP)
    rows, tally = {}, Counter()
    for u, returned in originals.items():
        pins = pinned(ORIGINALS, word_of(u, ORIGINALS)) + pinned((held,), keep_bit)
        with_h = pins + (pinned((h,), word[target.index(h)]) if h is not None else [])
        at_fixed_h = witness(after, with_h + pinned((moving,), opposite))
        old_h = witness(after, with_h + pinned((moving,), move_bit))
        free_h = witness(after, pins + pinned((moving,), opposite))
        free_h_old = witness(after, pins + pinned((moving,), move_bit))
        need(old_h is None, "The fixed complete original still admits the lost grown values")
        tally.update(same_h_reversal=at_fixed_h is not None, released_h_reversal=free_h is not None,
                     forced_even_if_h_released=free_h is not None and free_h_old is None)
        rows[hex(u)] = {"return": hex(returned), "intact_fixed_h": None if at_fixed_h is None else hex(at_fixed_h),
                        "intact_h_released_reversed": None if free_h is None else hex(free_h),
                        "intact_h_released_unchanged": None if free_h_old is None else hex(free_h_old)}
    return {"moving": moving, "held": held, "h": h, "counts": dict(tally), "rows": rows}


def sign_read(before, after, width, target, word, slot, projections, extra, *, include_h=True):
    source = aligned_sign(target, word)
    support = original_cohort(before, width, pinned(target, word))
    sibling = input_mates(after, support, target, word, slot)
    states, by_cut = {}, {}
    for role, stage in projections.items():
        states[role], by_cut[role] = source_return(stage, width, target, word, role, source, extra)
    h = target[slot] if include_h else None
    immediate = reversal(after, target, word, states["omit_65"], NEW, OLD, h)
    older = reversal(after, target, word, states["omit_58"], OLD, NEW, h)
    passes = {"aligned": source is not None, "all_siblings": sibling["all_keep_sibling"],
              "newest_returns": bool(states["omit_65"]), "newest_only_S": by_cut["omit_65"]["only_aligned"],
              "newest_fixed_h_44_reverse_46": immediate["counts"].get("same_h_reversal", 0) > 0,
              "older_returns": bool(states["omit_58"]), "older_only_R": by_cut["omit_58"]["only_aligned"],
              "D_returns": bool(states["omit_D"]), "D_only_Q": by_cut["omit_D"]["only_aligned"],
              "J_returns": bool(states["omit_J"]), "J_only_Q": by_cut["omit_J"]["only_aligned"]}
    return {"source_sign": source, "siblings": sibling, "cuts": by_cut, "newest_fixed_original_reversal": immediate,
            "older_fixed_original_reversal": older, "gates": passes, "all_logical_components": all(passes.values()),
            "strong_older_same_h": older["counts"].get("same_h_reversal", 0) > 0,
            "older_h_released": older["counts"].get("released_h_reversal", 0) > 0}


def open_scope():
    fork, fork_ref = archived(OPTIONS, f"research/{TICKET}/reader/fork.json")
    plan, option_ref = archived(OPTIONS, f"research/{TICKET}/one_birth/options.json")
    fixed = tuple(map(tuple, fork["stage"]))
    cuts = {"omit_65": 34 + 64, "omit_58": 34 + 57, "omit_D": 13, "omit_J": 34 + 19}
    need(len(fixed) == 34 + MARK and sha256(encoded(fixed)).hexdigest() == fork["fork_stage_sha256"] == FORK_SHA
         and [fixed[cuts[r]] for r in ROUTES] == [(3, 44, 46), (6, 15, 44), (4, 13, 21), (14, 23, 28)],
         "The fixed physical fork or one of its four literal omissions has changed")
    options = plan["options"]
    need(plan["release"] == SCIENCE and len(options) == len({(r["stream"], r["birth"], tuple(r["knot"])) for r in options}) == 54,
         "This is not the specified 54-option census")
    return fixed, cuts, options, (fork_ref, option_ref)


def literal_rosters(stage, cuts):
    return {role: stage[:index] + stage[index + 1:] for role, index in cuts.items()}


def calibration(fixed, cuts):
    projections = literal_rosters(fixed, cuts)
    expected = ("0001", "1110")
    with solver(fixed[:-1], 48) as pre, solver(fixed, 48) as post:
        before, after = read_words(pre, S), read_words(post, S)
        need(before == WORDS and tuple(w for w in before if w not in after) == expected,
             "The archived previous-level signed change differs")
        measurements = {word: sign_read(fixed[:-1], post, 48, S, word, 0, projections, (), include_h=False) for word in expected}
    for word, measured in measurements.items():
        need(measured["all_logical_components"] and measured["strong_older_same_h"]
             and measured["siblings"]["sibling_count"] == 137
             and [measured["cuts"][name]["count"] for name in ROUTES] == [137, 12, 1, 2]
             and measured["newest_fixed_original_reversal"]["counts"]["same_h_reversal"] == 137
             and measured["older_fixed_original_reversal"]["counts"]["same_h_reversal"] == 12,
             "A source-calibration cohort changed")
        # The wrong sign must leave the real signed target possible in these cuts.
        for role, stage in projections.items():
            _, wrong = source_return(stage, 48, S, word, role, word.translate(FLIP), ())
            need(not wrong["only_aligned"] and wrong["unaligned_return"] is not None, "A wrong-sign test was inadvertently accepted")
    return {"before": before, "after": after, "signed": measurements}


def prefix_input(fixed, tape, readings, age):
    pos = age - MARK - 1
    event, issued = tape["accepted_events"][pos], readings["prefixes"][pos]
    stage = fixed + tuple(map(tuple, tape["births"][:pos]))
    actual = tuple(event["knot"])
    born = {}
    present = set().union(*fixed)
    for birth, law in enumerate(tape["births"][:pos], MARK + 1):
        born.update({name: birth for name in set(law) - present})
        present.update(law)
    holders = sorted(name for name in actual if name in born)
    digest = sha256(encoded(stage)).hexdigest()
    need(issued["birth"] == event["birth"] == age and tuple(issued["knot"]) == actual == tuple(tape["births"][pos])
         and tuple(event["held_pair"]) == tuple(issued["payer"]) and issued["eligible_holders"] == holders
         and digest == (FORK_SHA if pos == 0 else tape["accepted_events"][pos - 1]["stage_sha256"])
         and sha256(encoded(stage + (actual,))).hexdigest() == event["stage_sha256"],
         "The candidate's chronological prefix or actual next offer differs")
    need([(row["holder"], row["slot"]) for row in issued["panels"]] == [(h, slot) for h in holders for slot in SLOTS],
         "A registered actual holder/slot is missing")
    return stage, digest, actual, event, born, issued["panels"]


def examine(fixed, cuts, option, tape, readings):
    age, trial = option["birth"], tuple(option["knot"])
    stage, digest, actual, event, born, registered = prefix_input(fixed, tape, readings, age)
    actual_terms, trial_terms = clauses(actual), clauses(trial)
    n = max(map(max, stage)) + 1
    actual_n = max(n, max(actual) + 1)
    need(trial not in stage and trial == tuple(sorted(set(trial))) and len(trial) == 3 and max(trial) < n,
         "A catalog choice is not an unwritten all-existing triple")
    rosters = literal_rosters(stage, cuts)
    promised = {(row["holder"], row["slot"]): tuple(row["words"]) for row in option["panels"]}
    records, used = [], set()
    with ExitStack() as stack:
        before = stack.enter_context(solver(stage, n))
        actual_board = stack.enter_context(solver(stage, actual_n, actual_terms))
        filtered = stack.enter_context(solver(stage, n, trial_terms))
        for panel in registered:
            h, slot, axes = panel["holder"], panel["slot"], tuple(panel["axes"])
            need(axes == S[:slot] + (h,) + S[slot + 1:] and MARK < born[h] < age, "A proposed panel changes the registered holder or slot")
            observed = read_words(before, axes)
            after_actual = read_words(actual_board, axes)
            future = read_words(filtered, axes)
            need(sum(1 << int(w, 2) for w in observed) == panel["before_mask"]
                 and sum(1 << int(w, 2) for w in after_actual) == panel["after_mask"] and observed == after_actual,
                 "The original observed next offer changed the registered relation")
            lost = tuple(w for w in observed if w not in future)
            need(set(future) <= set(observed) and all(w.translate(FLIP) in lost for w in lost),
                 "One mixed-triple filter reopened a word or violated complement symmetry")
            predicted = promised.get((h, slot))
            if predicted is not None:
                used.add((h, slot))
                need(h in trial and len(observed) == 16 and set(predicted) <= set(lost), "A promised target sign did not disappear")
            exact = len(observed) == 16 and len(lost) == 2
            canonical = bool(future) and len(future) != 16 and all(len({w[:i] + w[i + 1:] for w in future}) == 8 for i in range(4))
            need(not exact or canonical, "An exact loss pair failed the finite K1–K3 check")
            signed = {w: sign_read(stage, filtered, n, axes, w, slot, rosters, trial_terms) for w in lost}
            for word, row in signed.items():
                opposite = signed[word.translate(FLIP)]
                need(row["gates"] == opposite["gates"] and row["strong_older_same_h"] == opposite["strong_older_same_h"]
                     and {int(u, 16) ^ ORIGINAL_MASK for u in row["siblings"]["originals_before"]} ==
                         {int(u, 16) for u in opposite["siblings"]["originals_before"]},
                     "The two complementary signed cohorts differ")
            all_signed = exact and all(row["all_logical_components"] for row in signed.values())
            records.append({"holder": h, "holder_birth": born[h], "slot": slot, "axes": axes, "promised_words": predicted,
                            "candidate_contains_holder": h in trial, "before": observed, "after_actual": after_actual,
                            "after_filter": future, "lost": lost, "canonical": canonical, "exact": exact,
                            "signed": signed, "raw_signed_exact": all_signed, "direct_raw_primary": all_signed and h in trial})
    need(set(promised) == used, "The static list contains a panel outside the actually reached holder/slot scope")
    return {"stream": option["stream"], "before_birth": age, "prefix_sha256": digest, "candidate": trial, "actual_knot": actual,
            "actual_payer": event["held_pair"], "actual_raw_draw": event["raw_draw"], "panels": records}


def short_panel(panel):
    signs = {}
    for word, note in panel["signed"].items():
        signs[word] = {"gates": note["gates"], "strong_older_same_h": note["strong_older_same_h"], "older_h_released": note["older_h_released"],
                       "sibling_count": note["siblings"]["sibling_count"], "original_support": note["siblings"]["count"],
                       "cut_counts": {key: value["count"] for key, value in note["cuts"].items()},
                       "reimposition_bypasses": {key: row["after_reimpose"] for key, row in note["cuts"].items()},
                       "newest_reversal": note["newest_fixed_original_reversal"]["counts"],
                       "older_reversal": note["older_fixed_original_reversal"]["counts"]}
    return {**panel, "signed": signs}


def tally(rows):
    counts, shapes, stage_counts, isolated_failures = Counter(), Counter(), Counter(), Counter()
    successes, strongest = [], []
    failed_max = -1
    for option in rows:
        counts["prefix_and_knot_candidates"] += 1
        counts["candidates_with_primary"] += any(panel["direct_raw_primary"] for panel in option["panels"])
        for panel in option["panels"]:
            masked = {key: value for key, value in option.items() if key != "panels"}
            shape = f"{len(panel['before'])}->{len(panel['after_filter'])}"
            promised, direct = panel["promised_words"] is not None, panel["candidate_contains_holder"]
            shapes[shape] += 1
            if promised:
                shapes[f"promised {shape}"] += 1
            if direct:
                shapes[f"incident {shape}"] += 1
            counts["actual_changed_panels"] += panel["before"] != panel["after_actual"]
            if not panel["exact"] or not direct:
                continue
            counts["exact_incident_panels"] += 1
            if promised:
                counts["exact_promised_panels"] += 1
            if panel["direct_raw_primary"]:
                strongest_older = all(s["strong_older_same_h"] for s in panel["signed"].values())
                counts.update(raw_primary_panels=1, stronger_raw_primary_panels=strongest_older)
                successes.append({**masked, "panel": short_panel(panel)})
            for word, note in panel["signed"].items():
                for name, passed in note["gates"].items():
                    stage_counts[f"pass {name}"] += passed
                    stage_counts[f"fail {name}"] += not passed
                if promised:
                    blockers = tuple(name for name, passed in note["gates"].items() if not passed)
                    isolated_failures[" + ".join(blockers) or "all_pass"] += 1
            if not panel["direct_raw_primary"]:
                score = min(sum(note["gates"].values()) for note in panel["signed"].values())
                if score > failed_max:
                    strongest, failed_max = [], score
                if score == failed_max:
                    strongest.append({**masked, "panel": short_panel(panel)})
    return {"counts": dict(counts), "shapes": dict(shapes), "independent_gates_for_incident_exact_signs": dict(stage_counts),
            "joint_failures_for_promised_exact_signs": dict(isolated_failures), "raw_primary_cases": successes,
            "closest_incident_exact": {"sign_gates_passed": max(failed_max, 0), "cases": strongest}}


def audit(fixed, cuts, catalog):
    references, output = {}, []
    by_stream = {}
    for option in catalog:
        stream = option["stream"]
        if stream not in by_stream:
            path = f"artifacts/{FAMILY}/streams/stream-{stream}"
            tape, tape_ref = archived(SCIENCE, f"{path}/physical.json")
            readings, readings_ref = archived(SCIENCE, f"{path}/readings.json.gz")
            need(tape["group"] == stream and tape["birth_offset"] == MARK and tape["whole_source_stage"] == FORK_SHA
                 and readings["fork_stage_sha256"] == FORK_SHA and readings["start"] == MARK and readings["end"] == 112
                 and not readings["losses"], "The actual source, accepted cap or zero-loss control differs")
            by_stream[stream] = tape, readings
            references[stream] = (tape_ref, readings_ref)
        output.append(examine(fixed, cuts, option, *by_stream[stream]))
    return output, references


def shared_mechanism(fixed, rows):
    winning = [(r, panel) for r in rows for panel in r["panels"] if panel["direct_raw_primary"]]
    if not winning:
        return None
    roots = {(r["stream"], r["before_birth"], panel["axes"]) for r, panel in winning}
    need(len(roots) == 1 and len(winning) == 3, "The planned three-option shared-mechanism comparison has a different scope")
    stream, age, target = roots.pop()
    path = f"artifacts/{FAMILY}/streams/stream-{stream}"
    tape, reference = archived(SCIENCE, f"{path}/physical.json")
    pos = age - MARK - 1
    stage = fixed + tuple(map(tuple, tape["births"][:pos]))
    actual = tuple(tape["births"][pos])
    w = max(map(max, stage)) + 1
    comparisons = {}
    for sign in ("0000", "1111"):
        bit = sign[0]
        opposite = bit.translate(FLIP)
        units = pinned(target, sign)
        before = original_cohort(stage, w, units)
        after_actual = original_cohort(stage, w, units, clauses(actual))
        with solver(stage, w) as board:
            need(witness(board, units + pinned((25,), opposite)) is None,
                 "The intact sign does not force its hidden original 25")
        all_reads = [panel["signed"][sign] for _, panel in winning]
        comparison = all_reads[0]
        for row in all_reads:
            need(all(row["cuts"][name]["full_originals"].keys() == comparison["cuts"][name]["full_originals"].keys()
                     for name in ROUTES)
                 and row["siblings"]["siblings"].keys() == comparison["siblings"]["siblings"].keys(),
                 "The three filters use different complete signed cohorts")
            need(all(((int(u, 16) >> 25) & 1) == int(opposite) for name in ROUTES for u in row["cuts"][name]["full_originals"]),
                 "A returning original failed to reverse the hidden 25 value between sectors")
        comparisons[sign] = {"intact_forces_original_25": bit, "every_restored_original_25": opposite,
                             "intact_before_actual": encode_states(before), "intact_after_actual": encode_states(after_actual),
                             "intact_before_count": len(before), "intact_after_actual_count": len(after_actual),
                             "originals_erased_by_actual_for_this_sign": list(map(hex, sorted(before.keys() - after_actual.keys())))}
    return {"stream": stream, "before_birth": age, "target": target, "holder_born": winning[0][1]["holder_birth"],
            "tape": reference, "actual": actual, "actual_payer": tape["accepted_events"][pos]["held_pair"],
            "actual_raw_draw": tape["accepted_events"][pos]["raw_draw"], "candidate_knots": [r["candidate"] for r, _ in winning],
            "same_complete_original_cohorts_under_each_filter": True, "actual_signed_comparison": comparisons}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", type=int)
    args = parser.parse_args()
    fixed, cuts, options, refs = open_scope()
    need(args.pilot is None or 1 <= args.pilot <= len(options), "The pilot must be a nonempty prefix of the fixed options")
    start = perf_counter()
    component = calibration(fixed, cuts)
    component_seconds = round(perf_counter() - start, 4)
    start = perf_counter()
    rows, tapes = audit(fixed, cuts, options[:args.pilot])
    elapsed = round(perf_counter() - start, 4)
    summary = tally(rows)
    report = {"scope": "only the sealed choices, as filters of complete states on already reached prefixes",
              "receipts": (*refs, tapes), "pilot": args.pilot, "new_draws": 0, "new_histories": 0,
              "whole_stage_and_payment_gate": "independent payment audit", "options": len(rows), "seconds": elapsed,
              "previous_level_calibration_seconds": component_seconds, **summary}
    if args.pilot is None:
        mechanism = shared_mechanism(fixed, rows)
        report["shared_mechanism"] = mechanism
        details = gzip.compress(encoded({"source_calibration": component, "options": rows}), mtime=0)
        (HERE / "evidence.json.gz").write_bytes(details)
        report["evidence_sha256"] = sha256(details).hexdigest()
    (HERE / ("result.json" if args.pilot is None else "pilot.json")).write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("options", "seconds", "counts", "shapes", "joint_failures_for_promised_exact_signs")},
                     indent=2))


if __name__ == "__main__":
    main()
