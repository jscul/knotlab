"""Replay completed meeting-rule rounds and recover the observed roles of their knots."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, product
import json
import math
from pathlib import Path
import random
import resource
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RECORD = HERE.parent
ENGINE = ROOT / "experiments/PARTS-MEET-AGAIN-20261124-001A"
sys.path.insert(0, str(ENGINE / "PARTS-MEET-AGAIN-20261124-001A-E001_meet_again"))
import pm


FORMS = {
    "MO": (0, "OLDEST"),
    "MN": (0, "NEWEST"),
    "MC": (0, "BY-COUNT"),
    "M1": (1, "OLDEST"),
    "N1": (1, "NEWEST"),
}
OUTSIDE = ROOT / "research/OUTSIDE-TAKE-20261201-001"
CENSUS = ROOT / "research/FORBID-EDITS-20261126-001/starts.json"


def read_json(path):
    return json.loads(path.read_text())


def make_law(floor, choice="OLDEST", **changes):
    params = dict(ration=f"FLOOR{floor}", choice=choice, take="MET",
                  treatment="CANCEL-OFFSHOOT", release="RELEASE", fillers=False,
                  no_offshoot=False, knot_law="nae", closing="IMPLIED")
    params.update(changes)
    return pm.Law(**params)


def census_places(entry):
    count, shared, loose = entry
    places = [[] for _ in range(count)]
    next_distinction = 0
    for left, right, multiplicity in shared:
        for _ in range(multiplicity):
            places[left].append(next_distinction)
            places[right].append(next_distinction)
            next_distinction += 1
    for knot, multiplicity in enumerate(loose):
        places[knot].extend(range(next_distinction, next_distinction + multiplicity))
        next_distinction += multiplicity
    return places


def index_holders(places):
    holders = defaultdict(list)
    for knot, distinctions in enumerate(places):
        for distinction in distinctions:
            holders[distinction].append(knot)
    return holders


def old_meetings(places, holders):
    return [{other for d in distinctions for other in holders[d] if other != knot}
            for knot, distinctions in enumerate(places)]


def eligible(places, holders, meetings, parents):
    common = set.intersection(*(meetings[p] for p in parents))
    held_by_parents = set().union(*(places[p] for p in parents))
    return Counter(d for witness in common for d in places[witness]
                   if d not in held_by_parents and len(holders[d]) >= 2)


def check_round(before, after, record, floor, fixed_choice=None):
    """Recover inputs from old supports, then check E1–E5 against the completed round."""
    problems = []
    counts = Counter()

    def require(condition, fact, context):
        if not condition:
            problems.append((fact, context))

    before_places = before.places
    after_places = after.places
    old = index_holders(before_places)
    new = index_holders(after_places)
    meetings = old_meetings(before_places, old)
    dealt = Counter()
    received_by_parent = defaultdict(list)
    took = Counter()
    events = []
    r = before.round + 1
    start_of_round = len(before_places)
    births = record["births"]
    require(r == record["round"] == after.round, "record", "round stamp")
    require(after_places[:start_of_round] == before_places, "record", "older places changed")
    require([row["id"] for row in births] == list(range(start_of_round, len(after_places))),
            "record", "birth roster")
    require(dict(new) == dict(enumerate(after.holders)), "record", "holder lists")
    for birth in births:
        knot = birth["id"]
        support = after_places[knot]
        require(len(set(support)) == len(support), "record", knot)
        loose = {d for d in support if len(old.get(d, ())) == 1}
        taken = {d for d in support if len(old.get(d, ())) >= 2}
        fresh = set(support) - old.keys()
        parents = [old[d][0] for d in loose]
        require(all(before.made[parent] == r - 1 and not before.barred[d]
                    for d in loose for parent in old[d]), "E1", knot)
        require(parents and sorted(parents) == sorted(birth["parents"])
                and tuple(sorted(parents)) == after.parents[knot]
                and len(parents) == len(set(parents)) and loose == set(birth["loose"]), "E2", knot)
        require(after.made[knot] == r, "record", knot)
        require(birth["kind"] == ("join" if len(parents) > 1 else "offshoot"), "record", knot)
        parents = sorted(birth["parents"])
        require(len(taken) <= 1 and taken == set(birth["rule_takes"]) and not birth["given_shared"]
                and all(not set(parents).intersection(old[d]) for d in taken), "E3", knot)
        target_fresh = max(3 - len(loose) - len(taken), floor)
        require(len(fresh) == birth["f"] == birth["usable"] == target_fresh
                and not birth["barred"] and fresh == set(birth["fresh"])
                and all(not after.barred[d] and new[d] == [knot] for d in fresh), "E4", knot)
        options = eligible(before_places, old, meetings, parents)
        require(taken <= options.keys() and bool(taken) == bool(options), "E5", knot)
        if fixed_choice is not None and options:
            available = sorted(options)
            choice_index = {"OLDEST": 0, "NEWEST": -1,
                            "BY-COUNT": len(before_places[parents[0]]) % len(available)}[fixed_choice]
            require(taken == {available[choice_index]}, "choice", knot)

        dealt.update(loose)
        took.update(taken)
        for parent in parents:
            received_by_parent[parent].append(knot)
        counts["births"] += 1
        counts["takes"] += len(taken)
        counts["births_without_candidate"] += not options
        counts["births_with_multiple_candidates"] += len(options) >= 2
        counts["births_with_unequal_route_counts"] += len(set(options.values())) > 1
        counts["takes_with_more_than_two_old_holders"] += sum(len(old[d]) > 2 for d in taken)
        counts["births_with_multiple_parents"] += len(parents) > 1
        counts["joins_taking"] += len(parents) > 1 and bool(taken)
        counts["three_parent_joins"] += len(parents) == 3
        counts["three_parent_joins_taking"] += len(parents) == 3 and bool(taken)
        counts["joins_of_four_or_more"] += len(parents) >= 4
        counts["floor1_kept_fresh_at_three_or_more_inputs"] += floor == 1 and len(loose | taken) >= 3
        counts["floor0_no_fresh_at_three_or_more_inputs"] += floor == 0 and len(loose | taken) >= 3
        counts["offshoots_from_short_members"] += len(parents) == 1 and parents[0] in record["short"]
        events.append(dict(knot=knot, parents=parents, received=sorted(loose), taken=sorted(taken),
                           fresh=sorted(fresh), eligible=sorted(options.items())))

    for distinction, holding in old.items():
        usable_loose = len(holding) == 1 and not before.barred[distinction]
        received = dealt[distinction]
        require(received == int(usable_loose), "E1", distinction)
        if usable_loose:
            require(len(new[distinction]) == 2, "E1", distinction)
            key = "start_loose_dealt_next" if holding[0] < before.n_start else "born_loose_dealt_next"
            counts[key] += 1
    if r == 1:
        for knot, distinctions in enumerate(before_places):
            loose_count = sum(len(old[d]) == 1 and not before.barred[d] for d in distinctions)
            if loose_count == 2:
                counts["starts_with_two_loose"] += 1
                counts["two_loose_dealt_to_distinct_births"] += len(set(received_by_parent[knot])) == 2
            elif loose_count >= 3:
                counts["starts_with_three_or_more_loose"] += 1
                counts["three_or_more_loose_dealt_to_distinct_births"] += (
                    len(set(received_by_parent[knot])) == loose_count)
    counts["short_members"] += len(record["short"])
    counts["cancelled_groups"] += len(record["cancelled"])
    counts["distinct_round_distinctions_taken_more_than_once"] += sum(n > 1 for n in took.values())
    counts["distinct_round_distinctions_taken_more_than_once_from_two"] += sum(
        n > 1 and len(old[d]) == 2 for d, n in took.items())
    counts["rounds_with_simultaneous_takes_of_one_distinction"] += any(n > 1 for n in took.values())
    counts["completed_rounds"] += 1
    counts["closing_rounds"] += record["closing"]
    return problems, counts, events


def replay(stars, law, rounds, *, weighting=None, seed=None, take_indices=None, keep_events=False):
    state = pm.from_stars(stars)
    assert all(len(holders) in (1, 2) for holders in state.holders)
    counts = Counter()
    rng = random.Random(seed)
    indices = iter(take_indices) if take_indices is not None else None
    history = []
    status = "requested rounds reached"
    for _ in range(rounds):
        trial = state.copy()
        used, ctx = [], {}
        fixed_choice = law.choice
        if weighting or indices is not None:
            holders = index_holders(state.places)
            meetings = old_meetings(state.places, holders)
            current = {}

            def see_birth(_state, birth):
                current["parents"] = birth["parents"]

            def choose(_key, candidates):
                routes = eligible(state.places, holders, meetings, current["parents"])
                assert candidates == sorted(routes), (candidates, routes)
                if indices is not None:
                    chosen = next(indices)
                elif weighting == "routes":
                    chosen = rng.choices(range(len(candidates)), weights=[routes[d] for d in candidates])[0]
                else:
                    chosen = rng.randrange(len(candidates))
                used.append((len(candidates), chosen))
                return candidates[chosen]

            ctx = {"choice_of": see_birth, "chooser": choose}
            fixed_choice = None
        try:
            record = pm.round_step(trial, law, ctx)
        except pm.GuardStop:
            counts["guard_stops"] += 1
            status = "guard-stopped round discarded"
            break
        problems, events_count, events = check_round(state, trial, record, int(law.ration[-1]), fixed_choice)
        if problems:
            raise AssertionError((law.name(), record["round"], problems))
        counts.update(events_count)
        if weighting or indices is not None:
            counts["take_choices_logged"] += len(used)
        if keep_events:
            history.append(dict(round=record["round"], short=record["short"], cancelled=record["cancelled"],
                                chooser=used, births=events))
        state = trial
        if not record["births"] or record["stopped"]:
            status = "no birth" if not record["births"] else "no member remains"
            break
    if indices is not None:
        assert next(indices, None) is None
    counts["law_count"] = state.n_knots
    counts["maximum_holders"] = max(map(len, state.holders), default=0)
    return state, dict(sorted(counts.items())), status, history


def project(state, retained, *, floor, whole=False, census=False):
    """First and second refer to the observed full history. -1 is outside and -2 still loose."""
    position = {knot: i for i, knot in enumerate(retained)}
    assert len(position) == len(retained) and position
    places = [tuple(state.places[knot]) for knot in retained]
    rounds = [state.made[knot] for knot in retained]
    real_holders = index_holders(state.places)
    visible_holders = index_holders(places)
    first, second = {}, {}
    for distinction in sorted(visible_holders):
        actual = real_holders[distinction]
        first[distinction] = position.get(actual[0], -1)
        second[distinction] = position.get(actual[1], -1) if len(actual) > 1 else -2
        assert first[distinction] >= 0 or len(actual) >= 2
        if whole:
            assert -1 not in (first[distinction], second[distinction])
        if second[distinction] == -2:
            assert rounds[first[distinction]] == max(rounds)
        if first[distinction] >= 0 and second[distinction] >= 0:
            f_round, s_round = rounds[first[distinction]], rounds[second[distinction]]
            assert (f_round == s_round == 0 or s_round == f_round + 1)
        for knot in visible_holders[distinction]:
            if retained[knot] in actual[2:]:
                assert len(actual) >= 3 and state.made[actual[1]] < rounds[knot]
    return dict(laws=places, rounds=rounds, first=first, second=second,
                floor=floor, whole=whole, census=census, no_outside=whole)


def projection_counts(cert):
    counts = Counter()
    places = cert["laws"]
    holders = index_holders(places)
    first, second, rounds = cert["first"], cert["second"], cert["rounds"]
    counts["outside_first_roles"] = sum(value == -1 for value in first.values())
    counts["outside_second_roles"] = sum(value == -1 for value in second.values())
    counts["distinctions_with_both_roles_outside"] = sum(first[d] == second[d] == -1 for d in first)
    counts["outside_second_with_born_first_and_visible_take"] = sum(
        second[d] == -1 and first[d] >= 0 and rounds[first[d]] > 0 and len(holders[d]) >= 2 for d in first)
    counts["outside_second_with_start_first_and_visible_take"] = sum(
        second[d] == -1 and first[d] >= 0 and rounds[first[d]] == 0 and len(holders[d]) >= 2 for d in first)
    counts["outside_first_with_born_second"] = sum(
        first[d] == -1 and second[d] >= 0 and rounds[second[d]] > 0 for d in first)
    counts["outside_first_with_start_second"] = sum(
        first[d] == -1 and second[d] >= 0 and rounds[second[d]] == 0 for d in first)
    counts["outside_first_roles_without_second_outside"] = sum(first[d] == -1 and second[d] != -1 for d in first)
    counts["outside_second_roles_without_first_outside"] = sum(second[d] == -1 and first[d] != -1 for d in first)
    counts["visible_three_parent_joins"] = sum(r > 0 and sum(second[d] == k for d in places[k]) == 3
                                               for k, r in enumerate(rounds))
    all_starts = (len(places) <= 5 and all(len(h) <= 2 for h in holders.values())
                  and all(len(set(a).intersection(b)) <= 2 for a, b in combinations(places, 2)))
    counts["cuts_admitting_all_visible_knots_as_census_starts_in_out_model"] = int(all_starts)
    counts["cuts_with_at_least_one_observed_birth"] = int(any(rounds))
    return dict(sorted(counts.items()))


def paired_prefix(state, levels):
    """Lift the recorded law sequence from the known beginning on the documented census entry."""
    a, b, c = 2, 5, 8
    first_law = next((i for i in range(state.n_start) if set(state.places[i]) == {a, b, c}), None)
    if first_law is None:
        return None
    old = index_holders(state.places)
    beginnings = [i for i in state.knots() if i != first_law and state.made[i] <= 1
                  and len(state.places[i]) == 3 and b in state.places[i]
                  and all(old[d][0] == i for d in state.places[i] if d != b)]
    for beginning in beginnings:
        i, j = sorted(d for d in state.places[beginning] if d != b)
        sequence = [first_law, beginning]
        pairs = [(i, j)]
        for level in range(1, levels + 1):
            other = (a, a) if level == 1 else pairs[-2][::-1]
            children, fresh = [], []
            for left, right in zip(pairs[-1], other):
                possibilities = [k for k in old[left] if state.made[k] == state.made[beginning] + level
                                 and len(state.places[k]) == 3 and right in state.places[k]]
                options = [(k, d) for k in possibilities for d in state.places[k]
                           if d not in (left, right) and old[d][0] == k]
                if len(options) != 1:
                    break
                k, d = options[0]
                children.append(k)
                fresh.append(d)
            if len(children) != 2:
                break
            pairs.append(tuple(fresh))
            sequence.extend(children)
        if len(sequence) == 2 + 2 * levels:
            return sequence
    return None


def summarize(round_counts, project_counts=()):
    round_counts = list(round_counts)
    project_counts = list(project_counts)
    sums, covered, maxima = Counter(), Counter(), Counter()
    for row in (round_counts + project_counts):
        for key, value in row.items():
            sums[key] += value
            covered[key] += value > 0
            maxima[key] = max(maxima[key], value)
    return {"histories": len(round_counts), "cuts": len(project_counts),
            "event_totals": dict(sorted(sums.items())),
            "cases_seeing_event": dict(sorted(covered.items())),
            "most_per_case": dict(sorted(maxima.items()))}


def row_start(start):
    return {"census_entry": start}


def original_controls(census, pilot, certificates):
    output = {}
    floor_of = lambda name: int(name[-1])

    def attach(key, state, floor, retained=None):
        whole = retained is None
        cert = project(state, state.knots() if whole else retained, floor=floor, whole=whole, census=True)
        certificates.append({"case": key, **cert})
        return cert

    fixed_raw = read_json(RECORD / "out/controls_true_roles.json")
    random_source = random.Random(20261201)
    intended = [(form, random_source.randrange(len(census)), random_source.choice([3, 4, 5, 6]), k)
                for k in range(40) for form in ("FLOOR0", "FLOOR1")]
    fixed = []
    wanted = intended[:2] if pilot else intended
    for form, start, rounds, seed in wanted:
        floor = floor_of(form)
        state, counts, status, _ = replay(census_places(census[start]), make_law(floor), rounds,
                                           weighting="uniform", seed=seed)
        if not 4 <= state.n_knots <= 70:
            continue
        key = f"fixed/{form}/{start}/{rounds}/{seed}"
        attach(key, state, floor)
        archived = [r for r in fixed_raw if (r["form"], r["start"], r["rounds"], r["seed"]) ==
                    (form, start, rounds, seed)]
        assert {r["mode"] for r in archived} == {"out", "whole"} and len(archived) == 2
        assert all((r["laws"], r["takes"]) == (counts["law_count"], counts.get("takes", 0)) for r in archived)
        fixed.append(dict(**row_start(start), rounds=rounds, seed=seed, floor=floor, status=status, counts=counts))
    assert len(fixed) == (2 if pilot else len(fixed_raw) // 2)
    output["original_fixed_whole_stages"] = {
        **summarize(r["counts"] for r in fixed), "rows": fixed,
        "out_mode_checks_with_both_outside_roles_forced_false": len(fixed),
        "note": "The original out-mode check has the same fixed roles as whole mode and drops E5 and the whole-stage census count."}

    cuts, subset_histories = [], []
    archived_cuts = read_json(RECORD / "out/controls_subsets.json")
    random_source = random.Random(7)
    for seed in range(6 if pilot else 60):
        floor = seed % 2
        form = f"FLOOR{floor}"
        start = random_source.randrange(len(census))
        rounds = random_source.choice([4, 5, 6])
        state, counts, status, _ = replay(census_places(census[start]), make_law(floor), rounds,
                                           weighting="uniform", seed=seed)
        if not 8 <= state.n_knots <= 70:
            continue
        subset_histories.append(dict(**row_start(start), rounds=rounds, seed=seed, floor=floor,
                                     status=status, counts=counts))
        for size in (4, 8, 16):
            if size >= state.n_knots:
                continue
            retained = random_source.sample(state.knots(), size)
            cert = attach(f"subset/{form}/{start}/{rounds}/{seed}/{size}", state, floor, retained)
            archived = archived_cuts[len(cuts)]
            assert (form, state.n_knots, size) == (archived["form"], archived["laws"], archived["subset"])
            cuts.append(dict(**row_start(start), rounds=rounds, seed=seed, floor=floor, retained=retained,
                             size=size, counts=projection_counts(cert)))
    if not pilot:
        assert len(cuts) == len(archived_cuts)
    output["original_subsets"] = {
        **summarize((r["counts"] for r in subset_histories), (r["counts"] for r in cuts)),
        "by_floor": {floor: summarize((r["counts"] for r in subset_histories if r["floor"] == floor),
                                       (r["counts"] for r in cuts if r["floor"] == floor)) for floor in (0, 1)},
        "rows": cuts}

    grown = []
    for archived in read_json(RECORD / "out/controls_grown.json"):
        if archived["mode"] != "whole":
            continue
        floor = floor_of(archived["form"])
        start, rounds, seed = (archived[key] for key in ("start", "rounds", "seed"))
        state, counts, status, _ = replay(census_places(census[start]), make_law(floor), rounds,
                                           weighting="uniform", seed=seed)
        assert state.n_knots == archived["laws"]
        attach(f"grown/FLOOR{floor}/{start}/{rounds}/{seed}", state, floor)
        grown.append(dict(**row_start(start), rounds=rounds, seed=seed, floor=floor, status=status, counts=counts))
        if pilot:
            break
    output["original_freely_solved_whole_stages"] = {**summarize(r["counts"] for r in grown), "rows": grown}

    carrier_controls = read_json(OUTSIDE / "out/carrier_kinds.json")
    carrier_cuts = []
    for form, data in carrier_controls.items():
        floor, choice = FORMS[form]
        rows = data["rows"][:1] if pilot else data["rows"]
        for row_no, data_row in enumerate(rows):
            example = data_row["example"]
            start, rounds = example["start"], example["round"]
            state, counts, status, _ = replay(census_places(census[start]), make_law(floor, choice), rounds)
            possible_embeddings = [()]
            for places in example["laws"]:
                possible_embeddings = [prefix + (knot,)
                                       for prefix in possible_embeddings for knot in state.knots()
                                       if (not prefix or knot > prefix[-1]) and state.places[knot] == places]
            assert len(possible_embeddings) == 1, (form, start, rounds, len(possible_embeddings))
            retained, = possible_embeddings
            assert [list(state.places[knot]) for knot in retained] == example["laws"]
            cert = attach(f"carrier/{form}/{row_no}", state, floor, retained)
            carrier_cuts.append(dict(form=form, **row_start(start), rounds=rounds, status=status, retained=retained,
                                     counts=projection_counts(cert), history=counts))
    assert len(carrier_cuts) == (len(FORMS) if pilot else 149)
    output["original_carrier_kind_witnesses"] = {
        **summarize((r["history"] for r in carrier_cuts), (r["counts"] for r in carrier_cuts)),
        "by_form": {form: summarize((r["history"] for r in carrier_cuts if r["form"] == form),
                                     (r["counts"] for r in carrier_cuts if r["form"] == form)) for form in FORMS},
        "rows": carrier_cuts}

    newest = []
    for archived in read_json(RECORD / "out/controls_pattern.json"):
        if archived.get("mode") != "whole":
            continue
        start = int(archived["case"].split(", ")[1].split()[1])
        state, counts, status, _ = replay(census_places(census[start]), make_law(0, "NEWEST"), 8)
        assert (state.n_knots, counts["takes"]) == (archived["laws"], archived["takes"])
        attach(f"newest/{start}/8", state, 0)
        newest.append(dict(**row_start(start), rounds=8, status=status, counts=counts))
        if pilot:
            break
    output["original_newest_whole_stages"] = {**summarize(r["counts"] for r in newest), "rows": newest}

    paired = []
    start = 1598
    for floor, level in product((0, 1), (4, 8, 12)):
        state, counts, status, _ = replay(census_places(census[start]), make_law(floor, "NEWEST"), level)
        retained = paired_prefix(state, level)
        row = dict(**row_start(start), floor=floor, level=level, matched=retained is not None,
                   status=status, history=counts)
        if retained:
            cert = attach(f"paired/FLOOR{floor}/{start}/{level}", state, floor, retained)
            row.update(retained=retained, counts=projection_counts(cert))
        paired.append(row)
    assert all(r["matched"] for r in paired if r["floor"] == 0)
    output["paired_birth_pattern"] = paired
    return output


SHORT = [[1, 6, 7], [2, 4, 8], [3, 4, 9], [0, 1, 2, 3], [0, 10, 11], [10, 12, 13], [11, 12, 13]]
PARITY_CLOSE = [[0, 1, 3, 5], [0, 2, 4], [1, 2, 5]]
SIX_KNOT_START = [[0, 1, 2, 3], [0, 4, 5], [4, 6, 7], [6, 8, 9], [8, 10, 11], [10, 12, 13]]


def join_fixture(parents):
    stars = [[u] for u in range(parents)]
    witnesses = []
    spare_distinctions = []
    for index, (p, q) in enumerate(combinations(range(parents), 2)):
        a, b, c = range(parents + 3 * index, parents + 3 * index + 3)
        stars[p].append(a)
        stars[q].append(b)
        witnesses.append([a, b, c])
        spare_distinctions.append(c)
    return stars + witnesses + [spare_distinctions]


def input_boundaries():
    output = []
    for floor in (0, 1):
        before = pm.from_stars([[0, 1, 2], [3, 4, 5]])
        before.barred[0] = True
        state = before.copy()
        law = make_law(floor)
        record = pm.round_step(state, law)
        problems, _, _ = check_round(before, state, record, floor)
        assert not problems and state.holders[0] == [0]
        output.append(dict(floor=floor, case="initially barred distinction", distinction=0,
                           holders=state.holders[0], made_round=state.made[0], last_round=state.round))

        before = pm.from_stars(SHORT)
        state = before.copy()

        def invalid_choice(key, options):
            if key == ("take", 0):
                assert 1 not in options
                return 1
            return options[0]

        record = pm.round_step(state, law, {"chooser": invalid_choice})
        problems, _, _ = check_round(before, state, record, floor)
        assert set(problems) == {("E3", before.n_knots), ("E5", before.n_knots)}
        output.append(dict(floor=floor, case="chooser returns a distinction its parent holds",
                           distinction=1, violations=problems))
    return output


def guard_controls():
    output = []
    for floor, (kind, limit) in product((0, 1), (("births", 0), ("pairs", 0), ("distinctions", 3))):
        initial = pm.from_stars([[0, 1, 2]])
        law = make_law(floor)
        old_limit = pm.GUARD[kind]
        trial = initial.copy()
        try:
            pm.GUARD[kind] = limit
            try:
                pm.round_step(trial, law)
            except pm.GuardStop as stop:
                stopped = (stop.what, stop.value, stop.where)
            else:
                raise AssertionError("expected a guard to stop the attempted round")
            run = pm.Run(initial, law, rounds=1)
            assert run.stop == "guard" and run.rounds_done == 0 and run.records == []
            assert initial.to_dict() == run.S.to_dict()
        finally:
            pm.GUARD[kind] = old_limit
        before = initial.to_dict()
        attempted = trial.to_dict()
        assert attempted["round"] == before["round"] == 0
        assert stopped[0] == kind
        assert (before != attempted) == (kind != "births")
        output.append(dict(floor=floor, forced_guard=kind, limit=limit, observed_stop=stopped,
                           trial_knots=trial.n_knots, initial_knots=initial.n_knots,
                           raw_argument_changed=before != attempted, records_kept_by_run=len(run.records)))
    return output


def closing_controls():
    output = []
    for floor, closing, knot_law in product((0, 1), ("IMPLIED", "LITERAL"), ("nae", "parity")):
        before = pm.from_stars(PARITY_CLOSE)
        trial = before.copy()
        record = pm.round_step(trial, make_law(floor, closing=closing, knot_law=knot_law))
        issues, _, _ = check_round(before, trial, record, floor)
        parity = knot_law == "parity"
        assert record["closing"] == parity
        assert issues == ([("E4", 3)] if parity else [])
        output.append(dict(floor=floor, closing_setting=closing, knot_law=knot_law,
                           closed=record["closing"], fresh=record["births"][0]["f"], deviations=issues))
    return output


def supplemental_controls(census, pilot, certificates):
    output = {"registered_forms": {}, "branching": {}, "guards": guard_controls(),
              "closing_boundary": closing_controls(), "input_boundary": input_boundaries()}
    fixture_rows = [("three-parent join", join_fixture(3)), ("four-parent join", join_fixture(4)),
                    ("short members and two loose distinctions", SHORT),
                    ("six-knot start with three loose distinctions at one knot", SIX_KNOT_START)]
    for form, (floor, choice) in FORMS.items():
        forms = []
        for label, stars in fixture_rows:
            state, counts, status, history = replay(stars, make_law(floor, choice), 2, keep_events=True)
            cert = project(state, state.knots(), floor=floor, whole=True)
            certificates.append({"case": f"fixture/{form}/{label}", **cert})
            forms.append(dict(case=label, start_knots=len(stars), status=status, counts=counts, history=history))
        for start in (1598,) if pilot else (1598, 1565, 1248, 200, 700):
            state, counts, status, _ = replay(census_places(census[start]), make_law(floor, choice), 8)
            cert = project(state, state.knots(), floor=floor, whole=True, census=True)
            certificates.append({"case": f"supplemental/{form}/{start}", **cert})
            forms.append(dict(**row_start(start), status=status, counts=counts))
        output["registered_forms"][form] = {**summarize(row["counts"] for row in forms), "rows": forms}

    for floor in (0, 1):
        selection = make_law(floor)
        _, _, _, history = replay(SHORT, selection, 1, weighting="uniform", seed=1, keep_events=True)
        counts_by_birth = [count for count, _ in history[0]["chooser"]]
        branch_total = math.prod(counts_by_birth)
        branch_rows = []
        witness = None
        for index, selection_indices in enumerate(product(*(range(n) for n in counts_by_birth))):
            if pilot and index == 4:
                break
            state, counts, _, history = replay(SHORT, selection, 1, take_indices=selection_indices, keep_events=True)
            assert [count for count, _ in history[0]["chooser"]] == counts_by_birth
            cert = project(state, state.knots(), floor=floor, whole=True)
            certificates.append({"case": f"branch/FLOOR{floor}/{index}", **cert})
            branch_rows.append(counts)
            if not witness and counts["distinct_round_distinctions_taken_more_than_once_from_two"]:
                witness = history
        if not pilot:
            assert len(branch_rows) == branch_total and witness
        sampled = []
        for weighting, start, seed in product(("uniform", "routes"), (1598, 1565), range(1 if pilot else 3)):
            state, counts, status, _ = replay(census_places(census[start]), selection, 8,
                                               weighting=weighting, seed=seed)
            cert = project(state, state.knots(), floor=floor, whole=True, census=True)
            certificates.append({"case": f"branch-sample/FLOOR{floor}/{weighting}/{start}/{seed}", **cert})
            sampled.append(dict(weighting=weighting, **row_start(start), seed=seed, status=status, counts=counts))
        output["branching"][floor] = {
            "one_round_short_fixture": {**summarize(branch_rows), "choices_per_taking_birth": counts_by_birth,
                                        "eligible_histories": branch_total, "first_simultaneous_take": witness},
            "drawn_histories": {**summarize(row["counts"] for row in sampled), "rows": sampled}}
    return output


def check_with_target_model(certificates, pilot):
    from solve_histories import check_certificate, solve

    accepted = Counter()
    directly_rejected_when_forced_inside = Counter()
    freely_solved_without_outside = defaultdict(Counter)
    pinned = defaultdict(Counter)
    checked_pinned_groups = set()
    unknown_cases = []
    only_free = {"subset", "carrier", "paired"}
    for cert in certificates:
        group = cert["case"].split("/")[0]
        accepted[group] += 1
        data = {key: cert[key] for key in ("laws", "rounds", "first", "second", "floor", "whole", "census", "no_outside")}
        assert not check_certificate(**data), (cert["case"], check_certificate(**data))
        if not cert["whole"]:
            forced_inside = check_certificate(**(data | {"no_outside": True}))
            observed_outside = (-1 in cert["first"].values() or -1 in cert["second"].values())
            assert bool(forced_inside) == observed_outside
            directly_rejected_when_forced_inside[group] += observed_outside
        if group in only_free:
            options = {key: cert[key] for key in ("whole", "floor", "census")}
            result = solve(cert["laws"], **options, no_outside=True, timeout=0.5)
            freely_solved_without_outside[group][result["status"]] += 1
            if result["status"] == "unknown":
                unknown_cases.append(cert["case"])
        if group in ("carrier", "fixture", "supplemental"):
            model_check_group = (group, cert["case"].split("/")[1])
        else:
            model_check_group = (group, f"FLOOR{cert['floor']}")
        if model_check_group not in checked_pinned_groups:
            checked_pinned_groups.add(model_check_group)
            options = {key: cert[key] for key in ("whole", "floor", "census", "no_outside")}
            encoded = {key: cert[key] for key in ("rounds", "first", "second")}
            for role in ("first", "second"):
                encoded[role] = {str(d): value for d, value in encoded[role].items()}
            result = solve(cert["laws"], **options, certificate=encoded, timeout=3)
            pinned[group][result["status"]] += 1
            assert result["status"] == "sat", (cert["case"], result)
    return {"actual_certificates_accepted": dict(accepted),
            "actual_certificates_rejected_when_outside_roles_are_forbidden": dict(directly_rejected_when_forced_inside),
            "solve_without_outside_roles": {key: dict(counts) for key, counts in freely_solved_without_outside.items()},
            "solve_without_outside_roles_unknown_cases": unknown_cases,
            "solver_checks_with_fixed_actual_certificates": {key: dict(counts) for key, counts in pinned.items()},
            "pilot": pilot}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--certificates", type=Path)
    parser.add_argument("--check-target-model", action="store_true")
    args = parser.parse_args()
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    memory_cap = 2 * 1024**3
    enforced_cap = min(cap for cap in (memory_cap, soft, hard) if cap != resource.RLIM_INFINITY)
    resource.setrlimit(resource.RLIMIT_AS, (enforced_cap, hard))
    start = perf_counter()
    census = read_json(CENSUS)
    certificates = []
    output = original_controls(census, args.pilot, certificates)
    output["supplemental"] = supplemental_controls(census, args.pilot, certificates)
    if args.check_target_model:
        output["target_model_cross_check"] = check_with_target_model(certificates, args.pilot)
    output["census_population"] = len(census)
    output["certificates"] = len(certificates)
    output["run"] = dict(pilot=args.pilot, seconds=round(perf_counter() - start, 3),
                         peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    top_level_counts = {key: len(value["rows"]) for key, value in output.items()
                        if isinstance(value, dict) and "rows" in value}
    if args.pilot:
        output = top_level_counts | {"certificates": len(certificates), "run": output["run"],
                                     "target_model_cross_check": output.get("target_model_cross_check")}
    if args.output:
        args.output.write_text(json.dumps(output, separators=(",", ":")) + "\n")
    if args.certificates:
        args.certificates.write_text(json.dumps(certificates, separators=(",", ":")) + "\n")
    print(json.dumps(top_level_counts | output["run"]))


if __name__ == "__main__":
    main()
