"""Replay the three sampled forms of rule Q and cross-check the archived stages.

Import load_sample and iter_stages for an independent stream of supports.
The sample uses the archived census order and the study's seed. The earlier
independent referee supplies the common-witness group selector and conversion
of census rows to starts. Meetings, re-reading and fresh counts are computed
here. The frozen engine is used only for the comparison in the command line.
"""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from importlib.util import module_from_spec, spec_from_file_location
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random
import resource
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CENSUS = ROOT / "research/FORBID-EDITS-20261126-001/starts.json"
EARLIER_RULE = ROOT / "research/NAE-LAYER-20261127-001/referee-R1/growth_rule.py"
FROZEN_ENGINE = ROOT / "research/ONE-PARENT-REREAD-20261123-001/thread_checks/rule_q_engine.py"
FORMS = ("QO", "QN", "QB")
SEED = 20261201
SAMPLE_SIZE = 1000
ROUNDS = 6
CHUNKS = 12
CAP = 22


def load_module(name, path):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


independent = load_module("holder_law_referee_group_selector", EARLIER_RULE)


@dataclass(frozen=True)
class Birth:
    parents: tuple[int, ...]
    inputs: tuple[int, ...]
    fresh: tuple[int, ...]
    demand: int

    @property
    def reread(self):
        return len(self.inputs) > len(self.parents)


@dataclass(frozen=True)
class Turn:
    status: str
    supports: tuple[tuple[int, ...], ...]
    births: tuple[Birth, ...] = ()


def load_sample():
    """Return the thousand starts, in increasing order of census index."""
    census = json.loads(CENSUS.read_text())
    order = sorted(Random(SEED).sample(range(len(census)), SAMPLE_SIZE))
    return {index: independent.supports_of(census[index]) for index in order}


def holders(supports):
    ownership = defaultdict(set)
    for knot, support in enumerate(supports):
        for distinction in support:
            ownership[distinction].add(knot)
    return ownership


def required_for_all_laws(supports):
    """Return distinctions every reading making every law necessary must use.

    An unread loose distinction can be set to satisfy its lone law. If an
    unread distinction has two holders that also share another distinction,
    taking its opposite satisfies both laws without changing the reading.
    """
    supports = tuple(map(frozenset, supports))
    ownership = holders(supports)
    required = set()
    for distinction, knots in ownership.items():
        if len(knots) == 1:
            required.add(distinction)
        elif len(knots) == 2:
            first, second = knots
            if len(supports[first] & supports[second]) >= 2:
                required.add(distinction)
    return frozenset(required)


def cycle_rank(supports, required):
    """Count further two-holder distinctions needed to break all unread cycles.

    A cycle of unread two-holder distinctions makes each of its laws
    dispensable in the read relation. Alternate the values on an even cycle.
    On an odd cycle arrange one equality and set that pair opposite a fixed
    third value at the law where they agree. Outside laws are unaffected.
    """
    parent = list(range(len(supports)))

    def root(knot):
        while parent[knot] != knot:
            parent[knot] = parent[parent[knot]]
            knot = parent[knot]
        return knot

    rank = 0
    for distinction, knots in holders(supports).items():
        if len(knots) == 2 and distinction not in required:
            first, second = sorted(knots)
            first, second = root(first), root(second)
            if first == second:
                rank += 1
            else:
                parent[second] = first
    return rank


def screen_all_laws(supports, distinctions):
    if distinctions < 9:
        return "fewer than nine distinctions"
    require = required_for_all_laws(supports)
    if len(require) > 9:
        return "more than nine required distinctions"
    if any(len(require.intersection(support)) > 3 for support in supports):
        return "more than three required places at one law"
    if len(require) + cycle_rank(supports, require) > 9:
        return "required distinctions and unread cycles exceed nine"
    return "survives these checks"


def size_band(distinctions):
    if distinctions <= 21:
        return "at most 21 distinctions"
    if distinctions <= CAP:
        return "22 distinctions"
    return "above cap"


def roster_for(ownership, available):
    meets = defaultdict(set)
    for knots in ownership.values():
        for knot in knots:
            meets[knot].update(knots - {knot})
    joined = independent.groups(meets, set(available))
    spent = Counter(knot for group in joined for knot in group)
    spare = {knot: len(available[knot]) - spent[knot] for knot in available}
    if any(count < 0 for count in spare.values()):
        return ()
    return tuple(joined) + tuple((knot,) for knot in sorted(spare) for _ in range(spare[knot]))


def demand_for(supports, inputs):
    takers = defaultdict(set)
    for birth, distinctions in enumerate(inputs):
        for distinction in distinctions:
            takers[distinction].add(birth)

    def shared_births(distinctions):
        return set().union(*(takers[distinction] for distinction in distinctions))

    witnesses = {knot: shared_births(support) for knot, support in enumerate(supports)}
    for birth, distinctions in enumerate(inputs):
        witnesses[len(supports) + birth] = shared_births(distinctions) - {birth}
    return Counter(birth for group in independent.groups(witnesses, set(range(len(inputs)))) for birth in group)


def fresh_count(form, parents, inputs, demand):
    if form == "literal floor" or (form == "QB" and len(parents) >= 3):
        return max(0, 3 - len(inputs))
    return max(demand, 3 - len(inputs), 1)


def advance(supports, form):
    """Apply a full round, with all meetings taken from current holdings."""
    ownership = holders(supports)
    loose = {
        knot: [distinction for distinction in support if len(ownership[distinction]) == 1]
        for knot, support in enumerate(supports)
    }
    available = {knot: distinctions for knot, distinctions in loose.items() if distinctions}
    if not available:
        return Turn("closed", supports)
    roster = roster_for(ownership, available)
    if not roster:
        return Turn("stall", supports)

    inputs_by_birth = []
    for parents in roster:
        inputs = [available[parent].pop() for parent in parents]
        if len(parents) == 1 and form != "ordinary":
            shared = [distinction for distinction in supports[parents[0]] if len(ownership[distinction]) > 1]
            if shared:
                inputs.append(max(shared) if form == "QN" else min(shared))
        inputs_by_birth.append(tuple(inputs))
    demand = demand_for(supports, inputs_by_birth)

    first_fresh = max(ownership) + 1
    births = []
    for index, (parents, inputs) in enumerate(zip(roster, inputs_by_birth, strict=True)):
        count = fresh_count(form, parents, inputs, demand[index])
        fresh = tuple(range(first_fresh, first_fresh + count))
        first_fresh += count
        births.append(Birth(parents, inputs, fresh, demand[index]))
    return Turn("funded", supports + tuple(birth.inputs + birth.fresh for birth in births), tuple(births))


def iter_rounds(start_supports, form, rounds=ROUNDS):
    if form not in FORMS + ("ordinary", "literal floor"):
        raise ValueError(f"Unknown form {form!r}")
    supports = tuple(map(tuple, start_supports))
    for _ in range(rounds):
        turn = advance(supports, form)
        yield turn
        if turn.status != "funded":
            break
        supports = turn.supports


def iter_stages(start_supports, form, rounds=ROUNDS):
    """Yield (round, supports), including round zero and every funded round."""
    supports = tuple(map(tuple, start_supports))
    yield 0, supports
    for number, turn in enumerate(iter_rounds(supports, form, rounds), start=1):
        if turn.status == "funded":
            yield number, turn.supports


def check_frozen(frozen, start, form, turns):
    """Compare supports, all ordered birth data, and the terminal decision."""
    reference = frozen.Q(start, "N" if form == "QN" else "O")
    for number, turn in enumerate(turns, start=1):
        top = reference.top
        assert reference.round() == (turn.status == "funded"), (form, number, start)
        if turn.status != "funded":
            assert reference.outcome == turn.status, (form, number, start)
            continue
        births = reference.births[-1]
        # Apply the three-or-more-parent cut to the frozen Q plan before its next round.
        if form == "QB":
            supports = reference.stars[:-len(births)]
            for birth in births:
                if len(birth["parents"]) >= 3:
                    birth["fresh"] = 0
                supports.append(birth["inputs"] + tuple(range(top, top + birth["fresh"])))
                top += birth["fresh"]
            reference.stars, reference.top = supports, top
        assert tuple(reference.stars) == turn.supports, (form, number, start)
        assert births == [
            {"parents": birth.parents, "inputs": birth.inputs, "fresh": len(birth.fresh), "reread": birth.reread}
            for birth in turn.births
        ], (form, number, start)


def load_archive(directory, form, order):
    """Validate that each saved shard is a prefix of its allotted starts."""
    rows = {}
    chunks = []
    for chunk in range(CHUNKS):
        path = directory / f"{form}_{chunk}.jsonl"
        records = [json.loads(line) for line in path.read_text().splitlines()]
        matching = order[chunk::CHUNKS]
        assert [row["start"] for row in records] == matching[:len(records)], path
        rows.update((row["start"], row) for row in records)
        chunks.append({"chunk": chunk, "start_records": len(records), "allotted": len(matching),
                       "recorded_start_seconds_sum": round(sum(row["seconds"] for row in records), 1)})
    return rows, chunks


READING_FIELDS = {"strict bound triples", "every law needed", "a birth needed",
                  "two triples sharing a block", "example"}


def reading_status(row, distinctions, first_pass):
    if row is None:
        return "cut-off start"
    marker = row.get("not read")
    if distinctions > CAP:
        assert marker is True and not (READING_FIELDS & row.keys()), row
        return "size limit"
    if marker == "time":
        assert not first_pass and not (READING_FIELDS & row.keys()), row
        return "time limit"
    assert "not read" not in row and READING_FIELDS <= row.keys(), row
    return "read"


def count_archived_stage(tally, row, metadata, first_pass):
    if row is not None:
        assert all(row[key] == value for key, value in metadata.items()), (row, metadata)
    status = reading_status(row, metadata["distinctions"], first_pass)
    tally["coverage"][status] += 1
    tally["coverage_by_round"][metadata["round"]][status] += 1
    tally["coverage_by_distinctions"][metadata["distinctions"]][status] += 1
    if status == "cut-off start" and metadata["distinctions"] > CAP:
        tally["counts"]["cut-off start stages also over the size cap"] += 1
    if status == "read":
        tally["counts"]["read stages with at least three holders"] += metadata["most holders"] >= 3
        tally["counts"]["read stages with at least nine distinctions"] += metadata["distinctions"] >= 9
        tally["counts"]["read stages with a re-reading birth so far"] += metadata["reread so far"]
        for field in READING_FIELDS - {"example"}:
            tally["reading_totals"][field] += row[field]
        tally["reading_totals"]["stages with a strict bound triple"] += row["strict bound triples"] > 0
    return status


def stage_metadata(number, turn, reread):
    ownership = holders(turn.supports)
    return {"round": number, "knots": len(turn.supports), "distinctions": len(ownership),
            "most holders": max(map(len, ownership.values())), "reread so far": reread}


def outcome_of(turns):
    return "horizon" if turns[-1].status == "funded" else turns[-1].status


def update_archived_starts(tally, record, turns, funded, reread):
    if record is None:
        tally["counts"]["cut-off starts"] += 1
        return
    outcome = outcome_of(turns)
    assert record.get("outcome") == (None if outcome == "horizon" else outcome), record
    assert len(record["rounds"]) == len(funded), record
    categories = tally["counts"]
    categories["start records"] += 1
    categories["funded starts"] += bool(funded)
    categories["starts with at least one re-reading birth"] += reread
    categories["starts with at least one read stage"] += any("not read" not in row for row in record["rounds"])
    categories["starts with at least one time-limited stage"] += any(row.get("not read") == "time" for row in record["rounds"])
    tally["outcomes"][outcome] += 1
    timeouts = sum(row.get("not read") == "time" for row in record["rounds"])
    if timeouts:
        assert record["seconds"] >= 59.9 * timeouts, record
    if record["seconds"] >= tally["maxima"]["most recorded seconds per start"]:
        tally["maxima"]["most recorded seconds per start"] = record["seconds"]
        tally["maxima"]["census index of the slowest recorded start"] = record["start"]
    if funded:
        tally["maxima"]["most holders in a recorded start"] = max(
            tally["maxima"]["most holders in a recorded start"],
            max(row["most holders"] for row in record["rounds"]),
        )


def pass_tally(chunks):
    return {"counts": Counter(), "maxima": Counter(), "reading_totals": Counter(), "coverage": Counter(),
            "outcomes": Counter(), "coverage_by_round": defaultdict(Counter),
            "coverage_by_distinctions": defaultdict(Counter), "chunks": chunks}


def history_key(turns):
    return tuple((turn.status, turn.supports) for turn in turns)


def recount(form, sample, final, initial, frozen, baselines):
    counts = Counter()
    maxima = Counter()
    outcomes = Counter()
    stages_by_round = defaultdict(Counter)
    stages_by_size = Counter()
    birth_counts = defaultdict(Counter)
    both_passes = Counter()
    screen = defaultdict(Counter)
    form_histories = {}
    start_examples = {}
    for index, start in sample.items():
        turns = tuple(iter_rounds(start, form))
        check_frozen(frozen, start, form, turns)
        outcomes[outcome_of(turns)] += 1
        form_histories[index] = history_key(turns)
        for baseline, histories in baselines.items():
            counts[f"starts differing from {baseline}"] += form_histories[index] != histories[index]
        funded = tuple(turn for turn in turns if turn.status == "funded")
        counts["starts funded at round one"] += bool(funded)
        counts["frozen engine round decisions checked"] += len(turns)

        source_size = len(holders(start))
        reread = zero_fresh = False
        arch = [final[0].get(index), initial[0].get(index)]
        for number, turn in enumerate(funded, start=1):
            reread |= any(birth.reread for birth in turn.births)
            zero_fresh |= any(not birth.fresh for birth in turn.births)
            shape = stage_metadata(number, turn, reread)
            size = shape["distinctions"]
            counts["formed stages after round zero"] += 1
            stages_by_round[number]["formed"] += 1
            stages_by_round[number]["with at least three holders"] += shape["most holders"] >= 3
            stages_by_round[number]["with a zero-fresh birth so far"] += zero_fresh
            stages_by_round[number]["within size cap"] += size <= CAP
            stages_by_size[size] += 1
            for key in ("knots", "distinctions", "most holders"):
                maxima[key] = max(maxima[key], shape[key])

            for birth in turn.births:
                roster_size = len(birth.parents)
                row = birth_counts[roster_size]
                row["births"] += 1
                row["re-reading births"] += birth.reread
                row["zero-fresh births"] += not birth.fresh
                counts["ordered births checked against frozen engine"] += 1
                if len(birth.fresh) > max(0, 3 - len(birth.inputs)):
                    row["above literal arity floor"] += 1
                    if form == "QB":
                        start_examples.setdefault("QB birth above the literal arity floor", {
                            "census index": index, "round": number, "parents": birth.parents, "inputs": birth.inputs,
                            "fresh": birth.fresh, "demand": birth.demand,
                        })
                if not birth.fresh:
                    start_examples.setdefault("zero-fresh birth", {
                        "census index": index, "round": number, "parents": birth.parents, "inputs": birth.inputs,
                    })
                assert len(birth.inputs + birth.fresh) >= 3

            status_final, status_initial = (
                count_archived_stage(tally, record["rounds"][number - 1] if record is not None else None,
                                     shape, first_pass=first_pass)
                for first_pass, (record, tally) in enumerate(zip(arch, (final[1], initial[1]), strict=True))
            )
            both_passes[f"final {status_final}, first {status_initial}"] += 1
            screen[f"{size_band(size)}, final {status_final}"][screen_all_laws(turn.supports, size)] += 1
            total_fresh = size - source_size
            if total_fresh <= 9:
                stages_by_round[number]["with at most nine new distinctions"] += 1
                counts[f"at most nine new distinctions, final {status_final}"] += 1
            if size > 21 and zero_fresh:
                counts[f"above 21 distinctions with a zero-fresh birth, final {status_final}"] += 1

        counts["starts with a re-reading birth"] += reread
        counts["starts with a zero-fresh birth"] += zero_fresh
        if any(len(birth.fresh) > max(0, 3 - len(birth.inputs))
               for turn in funded for birth in turn.births):
            counts["starts with a birth above the literal arity floor"] += 1
        for record, (_, tally) in zip(arch, (final, initial), strict=True):
            update_archived_starts(tally, record, turns, funded, reread)

    return ({"sample": counts, "maxima": maxima, "outcomes": outcomes, "stages_by_round": stages_by_round,
             "stage_size_counts": stages_by_size, "birth_counts_by_parent_count": birth_counts,
             "final_pass": final[1], "first_pass": initial[1], "stages_in_both_passes": both_passes,
             "all_laws_needed_structural_screen": screen, "examples": start_examples}, form_histories)


def control_facts():
    controls = {
        "G5 five-knot open control": ((1, 4, 7), (2, 5, 8), (0, 4, 8), (0, 5, 7), (0, 3, 6)),
        "C6 six-knot open control": ((0, 3, 6), (1, 3, 6), (1, 4, 8), (1, 5, 7), (2, 4, 8), (2, 5, 7)),
    }
    findings = {}
    for name, supports in controls.items():
        profile = {}
        for distinction, knots in holders(supports).items():
            if len(knots) < 3:
                continue
            profile[distinction] = {f"{left},{right}": sorted(set(supports[left]) & set(supports[right]))
                                    for left, right in combinations(sorted(knots), 2)}
        # Increasing the holder count above two would have left a permanent
        # pair of knots sharing that distinction and a former loose one.
        findings[name] = {"shared_distinctions_of_each_pair_of_holders": profile,
                          "passes_necessary_condition_for_growth_from_two_holder_start": all(
                              any(len(overlap) > 1 for overlap in pairs.values()) for pairs in profile.values()
                          )}
    candidate = controls["C6 six-knot open control"][0]
    preparation = controls["C6 six-knot open control"][1:]
    ownership = holders(preparation)
    findings["C6 six-knot open control"]["proposed_birth"] = candidate
    findings["C6 six-knot open control"]["proposed_old_inputs_and_preparation_holders"] = {
        distinction: sorted(ownership[distinction]) for distinction in candidate if distinction in ownership
    }
    findings["C6 six-knot open control"]["actual_first_round_births"] = {
        form: [birth.inputs + birth.fresh for birth in advance(preparation, form).births] for form in FORMS
    }
    return findings


def sample_facts(sample):
    sources = Counter()
    for start in sample.values():
        ownership = holders(start)
        assert all(len(support) >= 3 and len(support) == len(set(support)) for support in start)
        assert all(len(knots) in (1, 2) for knots in ownership.values())
        reached = {0}
        pending = [0]
        while pending:
            neighbors = set.union(*(ownership[distinction] for distinction in start[pending.pop()])) - reached
            reached.update(neighbors)
            pending.extend(neighbors)
        assert len(reached) == len(start)
        if all(len(knots) == 2 for knots in ownership.values()):
            assert len(start) < 6
            sources["closed two-holder starts with fewer than six laws"] += 1
        else:
            sources["connected two-holder starts with a loose distinction"] += 1
    return {"census": str(CENSUS.relative_to(ROOT)), "census_sha256": sha256(CENSUS.read_bytes()).hexdigest(),
            "census_size": len(json.loads(CENSUS.read_text())), "seed": SEED, "sample_size": SAMPLE_SIZE,
            "replayed": len(sample), "rounds": ROUNDS, "size_cap": CAP,
            "start_law_counts": Counter(map(len, sample.values())),
            "start_distinction_counts": Counter(len(holders(start)) for start in sample.values()),
            "initially_closed_starts": sources["closed two-holder starts with fewer than six laws"],
            "round_zero_profiles": sources}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=SAMPLE_SIZE, help="Use this prefix of the sampled starts per form")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not 1 <= args.limit <= SAMPLE_SIZE:
        parser.error("--limit must be between 1 and the sample size")

    started = perf_counter()
    frozen = load_module("holder_law_frozen_engine", FROZEN_ENGINE)
    full_sample = load_sample()
    order = list(full_sample)
    sample = {index: full_sample[index] for index in order[:args.limit]}
    baselines = {
        "ordinary growth": {index: history_key(iter_rounds(start, "ordinary")) for index, start in sample.items()},
        "rule Q with literal arity floor": {
            index: history_key(iter_rounds(start, "literal floor")) for index, start in sample.items()
        },
    }

    out = HERE.parent / "out"
    totals = {}
    by_form = {}
    for form in FORMS:
        final_rows, final_chunks = load_archive(out, form, order)
        first_rows, first_chunks = load_archive(out / "first_pass", form, order)
        totals[form], by_form[form] = recount(form, sample, (final_rows, pass_tally(final_chunks)),
                                             (first_rows, pass_tally(first_chunks)), frozen, baselines)
    totals = {
        "inputs": sample_facts(sample), "forms": totals, "control_facts": control_facts(),
        "pairwise_history_differences": {
            f"{left} versus {right}": sum(by_form[left][index] != by_form[right][index] for index in sample)
            for left, right in combinations(FORMS, 2)
        },
        "wall_seconds": round(perf_counter() - started, 3),
        "peak_resident_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }
    result = json.dumps(totals, indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(result, end="")
    else:
        args.output.write_text(result)


if __name__ == "__main__":
    main()
