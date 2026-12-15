"""Correct first narrowing on the archived keeper tapes and fixed loss probes.

Only the original loss sampler consumes randomness. The corrected detector
can change probe eligibility and keeper candidates but never changes the tape
or draws replacement probes. Birth numbers and closure origins are one-based.
"""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

from narrowing_census import band, draw_pair, first_name, narrow
from replay_tapes import EVENTS, HERE, SEED, WINDOW, State, fresh, read_menus, sample_losses
from law import IllegalMove


RESULTS = HERE.parent / "results"
CHECKPOINT_INTERVAL = 32


def archives():
    records = {}
    hashes = {}
    for draw in ("first", "pairs"):
        for first, past in ((1, 51), (51, 101)):
            path = RESULTS / f"keeper_{draw}_{first}_{past}_1600_L3_W40.json"
            raw = path.read_bytes()
            hashes[path.name] = sha256(raw).hexdigest()
            for seed in range(first, past):
                records[(draw, seed)] = defaultdict(list)
            for row in json.loads(raw):
                records[(draw, row["seed"])][row["t"]].append(row)
    return records, hashes


def recent_minimal(at, now, inside, ancestors):
    recent = {origin for origin, birth in at.items() if now - birth <= WINDOW and inside[origin]}
    containing = {ancestor for origin in recent for ancestor in ancestors[origin]}
    return recent - containing


def replay(tape, checkpoints, inside, now):
    checkpoint = (inside[0] - 1) // CHECKPOINT_INTERVAL * CHECKPOINT_INTERVAL
    world = checkpoints[checkpoint].copy()
    omitted = []
    names_missing = set()
    direct = set(inside)
    for birth in range(checkpoint + 1, now + 1):
        x, y, *issued = tape[birth]
        if birth in direct or x in names_missing or y in names_missing:
            omitted.append(birth)
            names_missing.update(issued)
            continue
        try:
            world.step(x, y, issued)
        except IllegalMove:
            return None, omitted, birth
    return world, omitted, None


def meets(world, x, y):
    part = world.part_of(x)
    return part is not None and part is world.part_of(y)


def score(draw, seed, birth, rows, old_candidates, true_candidates, departures,
          contents, inside, tape, checkpoints, old_at, true_at, reference, stats):
    queries = [tuple(row["pair"]) for row in rows]
    eligible = []
    for x, y in queries:
        both = (1 << x) | (1 << y)
        eligible.append(not any(contents[origin] & both == both for origin in departures))

    # Unchanged withholdings have the same effect on a fixed tape. Recheck all
    # old candidates on every reported two-keeper birth as a positive control.
    verify_old = any(row["k"] >= 2 for row in rows) or reference is not None
    to_replay = (true_candidates - old_candidates if any(eligible) else set())
    if verify_old:
        to_replay |= old_candidates
    outcomes = {}
    for origin in sorted(to_replay):
        world, omitted, illegal_at = replay(tape, checkpoints, inside[origin], birth)
        effects = ["replay illegal" if world is None else "keeper" if meets(world, *pair)
                   else "not a keeper" for pair in queries]
        if world is not None and (reference is not None or origin not in old_candidates
                                  and "keeper" in effects):
            withheld = set(omitted)
            menu = read_menus([row for t, row in enumerate(tape) if t not in withheld])
            assert set(menu.values()) == {part.name_mask for part in world.parts}
            stats["incidence_withholdings_checked"] += 1
        outcomes[origin] = (effects, omitted, illegal_at)
        stats["withholdings_replayed"] += 1

    seen = set()
    results = []
    for i, (pair, row) in enumerate(zip(queries, rows)):
        advertised = {item["closure"]: item for item in row["keepers"]}
        assert set(advertised) == old_candidates, (draw, seed, birth, advertised, old_candidates)
        old = {o for o, item in advertised.items() if item["outcome"] == "keeper"}
        assert row["k"] == len(old)
        if verify_old:
            for origin, item in advertised.items():
                effects, omitted, _ = outcomes[origin]
                assert effects[i] == item["outcome"], (draw, seed, birth, pair, origin)
                assert sum(t not in inside[origin] for t in omitted) == item["dropped_users"]
                if "inside_births" in item:
                    assert len(inside[origin]) == item["inside_births"]

        corrected = None
        if eligible[i]:
            corrected = old & true_candidates
            corrected |= {origin for origin in true_candidates - old_candidates
                          if outcomes[origin][0][i] == "keeper"}

        stats["fixed_ordered_rows"] += 1
        key = tuple(sorted(pair))
        if key in seen:
            stats["reverse_duplicates"] += 1
            continue
        seen.add(key)
        stats["fixed_unordered_probes"] += 1
        stats["old_max"] = max(stats["old_max"], len(old))
        stats["old_two_plus"] += len(old) >= 2
        stats["changed_candidate_set_probes"] += old_candidates != true_candidates
        if corrected is None:
            stats["ineligible_unordered_probes"] += 1
            stats["old_two_plus_now_ineligible"] += len(old) >= 2
        else:
            stats["eligible_unordered_probes"] += 1
            stats["corrected_max"] = max(stats["corrected_max"], len(corrected))
            stats["corrected_two_plus"] += len(corrected) >= 2
            stats["new_two_plus"] += len(old) < 2 <= len(corrected)
            stats["old_two_plus_now_below_two"] += len(corrected) < 2 <= len(old)
            stats["keeper_count_changed"] += len(corrected) != len(old)
            stats["keeper_identity_changed"] += corrected != old

        if reference is not None or len(old) >= 2 or corrected is None or corrected != old:
            relevant = old_candidates | true_candidates
            results.append({
                "birth": birth, "pair": pair, "eligible": eligible[i],
                "eligible_exclusions": sorted(origin for origin in departures
                                              if all(contents[origin] & (1 << n) for n in pair)),
                "old_candidates": sorted(old_candidates), "corrected_candidates": sorted(true_candidates),
                "old_narrowing_births": {o: old_at[o] for o in sorted(relevant & old_at.keys())},
                "corrected_narrowing_births": {o: true_at[o] for o in sorted(relevant)},
                "old_keepers": sorted(old),
                "corrected_keepers": None if corrected is None else sorted(corrected),
                "withholdings_replayed": {o: {"effect": effects[i], "omitted_births": len(omitted),
                                             "dividing_birth_omitted": birth in omitted,
                                             "first_illegal_birth": illegal_at}
                                           for o, (effects, omitted, illegal_at) in outcomes.items()},
            })
    return results


def check_history(draw, seed, stop, records, reference, transitions_only):
    started = perf_counter()
    rng = Random(seed)
    state = State.seed()
    tape = [SEED]
    checkpoints = {0: state.copy()}
    contents = {}
    origins = dict.fromkeys(SEED, frozenset())
    ancestors = {}
    inside = defaultdict(list)
    old_at = {}
    true_at = {}
    transition_at = {}
    issuance_narrowings = 0
    stats = defaultdict(Counter)
    details = []
    scoring_seconds = 0.0
    for birth in range(1, stop + 1):
        counters = stats[band(birth)]
        counters["births"] += 1
        x, y = draw_pair(rng, state, draw, birth)
        if reference is not None:
            assert [x, y] == reference["ordered_pairs"][birth - 1], (draw, seed, birth)
        paid = (1 << x) | (1 << y)
        x_origins, y_origins = origins.pop(x), origins.pop(y)
        # A nonempty narrow closure is a union of whole parts. Future legal
        # payments cannot take just one of their inputs from it. In particular,
        # an origin narrow at issue cannot later make a wide-to-narrow change.
        assert (x_origins ^ y_origins).isdisjoint(true_at), (draw, seed, birth)
        spent = x_origins | y_origins
        common = x_origins & y_origins
        ancestors[birth] = common
        issued = fresh(birth)
        six = 63 << issued[0]
        contents[birth] = six
        for origin in spent:
            contents[origin] &= ~paid
        for origin in common:
            contents[origin] |= six
            inside[origin].append(birth)
        origins.update(dict.fromkeys(issued, common | {birth}))
        tape.append((x, y, *issued))
        move = state.step(x, y, issued)
        if birth % CHECKPOINT_INTERVAL == 0:
            checkpoints[birth] = state.copy()

        # A closure can first become narrow only by losing paid names or by
        # containing a whole successor part. A representative finds every
        # closure that contains that successor, with other candidates checked
        # against the full predicate. This also covers births without division.
        touching = set().union(*(origins[first_name(part)] for part in move.parts))
        departures = {o for o in (spent | touching) - true_at.keys() if narrow(state, contents[o])}
        if reference is not None:
            masks = [part.name_mask for part in state.parts]
            brute = {origin for origin, names in contents.items() if origin not in true_at and names
                     and not any(mask & names and mask & ~names for mask in masks)}
            assert departures == brute, (draw, seed, birth, departures, brute)
            counters["full_predicate_births_checked"] += 1
        true_at.update(dict.fromkeys(departures, birth))
        issuance_narrowings += birth in departures
        transition_at.update(dict.fromkeys(departures - {birth}, birth))

        rows = records.get(birth, [])
        if len(move.parts) == 1:
            assert not rows, (draw, seed, birth)
            continue
        counters["divisions"] += 1
        # The original detector only sees divisions and closures containing
        # a live name in the changed part. A first narrowing among them must
        # contain a whole successor, so the same representatives suffice.
        old_departures = {o for o in touching - old_at.keys() if narrow(state, contents[o])}
        assert old_departures <= true_at.keys(), (draw, seed, birth)
        old_at.update(dict.fromkeys(old_departures, birth))
        old_survivors = set(sorted(move.old.names)) - {x, y}
        menu = {name: part.name_mask for part in move.parts for name in part.names}
        excluded = [mask_members(contents[o]) for o in sorted(old_departures)]
        sampled, _ = sample_losses(rng, list(old_survivors), menu, excluded)
        assert sampled == [tuple(row["pair"]) for row in rows], (draw, seed, birth, sampled, rows)
        if not rows:
            continue
        counters["divisions_with_fixed_probes"] += 1
        window_at = transition_at if transitions_only else true_at
        # A closure newly issued at this birth cannot exclude a fixed probe,
        # which consists of two surviving, previously issued names.
        assert all(origin != birth or not contents[origin] & move.old.name_mask for origin in departures)
        eligible_departures = departures - {birth} if transitions_only else departures
        before_score = perf_counter()
        details.extend(score(draw, seed, birth, rows, recent_minimal(old_at, birth, inside, ancestors),
                             recent_minimal(window_at, birth, inside, ancestors), eligible_departures, contents,
                             inside, tape, checkpoints, old_at, true_at,
                             reference if birth == stop else None, counters))
        scoring_seconds += perf_counter() - before_score

    assert sum(c["fixed_ordered_rows"] for c in stats.values()) == sum(
        len(rows) for t, rows in records.items() if t <= stop)
    early = {o for o, t in true_at.items() if o not in old_at or old_at[o] > t}
    return {"draw": draw, "seed": seed, "stop": stop,
            "first_narrowings": {"old": len(old_at), "corrected": len(true_at),
                                 "narrow_at_issue": issuance_narrowings, "wide_to_narrow": len(transition_at),
                                 "missed_or_late": len(early), "missed": len(early - old_at.keys())},
            "by_birth_upper_bound": stats, "notable_probes": details,
            "elapsed_seconds": perf_counter() - started, "scoring_seconds": scoring_seconds}


def mask_members(mask):
    names = set()
    while mask:
        bit = mask & -mask
        names.add(bit.bit_length() - 1)
        mask ^= bit
    return names


def summarize(histories):
    totals = {draw: defaultdict(Counter) for draw in ("first", "pairs")}
    for h in histories:
        for upper, counters in h["by_birth_upper_bound"].items():
            target = totals[h["draw"]][upper]
            for key, value in counters.items():
                if key in ("old_max", "corrected_max"):
                    target[key] = max(target[key], value)
                else:
                    target[key] += value
    return totals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("literal", "positive-prefixes", "positive-histories", "all"), required=True)
    parser.add_argument("--transitions-only", action="store_true",
                        help="exclude closures already narrow when their six was issued")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--case", type=int, choices=range(1, len(EVENTS) + 1))
    args = parser.parse_args()
    assert args.case is None or args.mode == "literal"
    records, hashes = archives()
    references = {(x["draw"], x["seed"], x["birth"]): x
                  for x in json.loads((HERE / "replay_tapes.json").read_bytes())["events"]}
    if args.mode == "literal":
        plan = EVENTS if args.case is None else (EVENTS[args.case - 1],)
    else:
        plan = []
        for (draw, seed), rows in records.items():
            positives = [t for t, group in rows.items() if any(row["k"] >= 2 for row in group)]
            if args.mode == "all" or positives:
                stop = max(positives) if args.mode == "positive-prefixes" else 1600
                plan.append((draw, seed, stop))

    histories = []
    for draw, seed, stop in plan:
        h = check_history(draw, seed, stop, records[draw, seed], references.get((draw, seed, stop)),
                          args.transitions_only)
        histories.append(h)
        compact = [f"{upper}:{counts['old_two_plus']}→{counts['corrected_two_plus']}"
                   for upper, counts in h["by_birth_upper_bound"].items()]
        print(draw, seed, stop, " ".join(compact), round(h["elapsed_seconds"], 3), "seconds", flush=True)
    with args.output.open("x") as output:
        json.dump({"mode": args.mode, "comparison": "fixed archived probes, corrected eligibility and keeper window",
                   "narrowing_rule": "wide-to-narrow transition" if args.transitions_only
                                     else "first narrow, including at issue",
                   "window": WINDOW, "archive_sha256": hashes, "summary": summarize(histories),
                   "peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss, "histories": histories}, output, indent=2)
        output.write("\n")


if __name__ == "__main__":
    main()
