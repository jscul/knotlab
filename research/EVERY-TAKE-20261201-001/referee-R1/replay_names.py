"""Transport sampled takes through alternative naming and ordering conventions."""

from argparse import ArgumentParser
from collections import Counter
from itertools import islice
import json

from replay_growth import ARMS, HERE, LAW, STUDY, census_stars, iter_file, iter_saved, pm, replay


def references(stage):
    counters = Counter()
    index = {}
    for birth in stage.births:
        parents = tuple(birth["parents"])
        key = (birth["kind"], parents)
        index[key + (counters[key],)] = birth
        counters[key] += 1
    return index


def check_transport(start, growth, reverse_names=False, **law_change):
    stars = census_stars(start)
    law = LAW.replace(**law_change)
    state = pm.from_stars(stars, reverse_names=reverse_names)
    old_knots = {knot: knot for knot in range(len(stars))}
    new_distinctions = {old: new for new, old in enumerate(state.labels)}
    orig_rows = stars
    choices = {(take.round, take.birth_index): take for take in growth.takes}
    checked = Counter()
    for round_num, stage in growth.stages.items():
        before_n = len(orig_rows)
        reference = references(stage)
        seen = []
        mapped_to_original_knot = {new: old for old, new in old_knots.items()}
        old_holder = {d: knot for knot, row in enumerate(orig_rows) for d in row}
        new_old_holders = {
            d: mapped_to_original_knot[holders[0]]
            for d, holders in enumerate(state.holders) if len(holders) == 1
        }
        other_met = {
            knot: set().union(*(set(state.holders[d]) for d in row)) - {knot}
            for knot, row in enumerate(state.places)
        }

        def choice_of(current, birth):
            assert current is state
            old_parents = tuple(sorted(mapped_to_original_knot[p] for p in birth["parents"]))
            key = (birth["kind"], old_parents, birth.get("off_index", 0))
            seen.append(reference[key])

        def chooser(key, candidates):
            index = key[1]
            original = seen[index]
            take = choices[(round_num, original["id"] - before_n)]
            mapped_candidates = {new_distinctions[d] for d in take.candidates}
            assert set(candidates) == mapped_candidates
            parents = [old_knots[knot] for knot in take.parents]
            met = other_met[parents[0]].intersection(*(other_met[knot] for knot in parents[1:]))
            for d, expected in zip(take.candidates, take.route_weights):
                count = len(met.intersection(state.holders[new_distinctions[d]]))
                assert count == expected
            checked["transported_takes"] += 1
            return new_distinctions[take.distinction]

        current = pm.round_step(state, law, {"choice_of": choice_of, "chooser": chooser})
        assert len(seen) == len(reference) == len(current["births"])
        assert len(set(birth["id"] for birth in seen)) == len(seen)
        for original, new in zip(seen, current["births"]):
            assert [new_distinctions[d] for d in original["rule_takes"]] == new["rule_takes"]
            old_knots[original["id"]] = new["id"]
            new_by_parent = {new_old_holders[d]: d for d in new["loose"]}
            assert len(new_by_parent) == len(original["loose"])
            for d in original["loose"]:
                new_distinctions[d] = new_by_parent[old_holder[d]]
            assert len(original["fresh"]) == len(new["fresh"])
            new_distinctions.update(zip(original["fresh"], new["fresh"]))
        assert set(new_distinctions.values()) == set(range(stage.n_distinctions))
        assert len(new_distinctions) == state.n_distinctions == stage.n_distinctions
        assert len(old_knots) == len(set(old_knots.values())) == len(stage.rows)
        for knot, row in enumerate(stage.rows):
            assert {new_distinctions[d] for d in row} == set(state.places[old_knots[knot]])
        stopped = bool(current["stopped"] or current["residual_stall"] or not current["births"])
        assert stopped == (round_num == len(growth.stages) and growth.outcome == "stopped")
        orig_rows = stage.rows
        checked["transported_stages"] += 1
    assert checked["transported_takes"] == len(growth.takes)
    return checked


def records(limit):
    for arm in ARMS:
        selected = (r for r in iter_saved((arm,)) if any(
            stage.get("sign pairs", 0) > 0 for stage in r.get("rounds", ())
        ))
        yield from islice(selected, limit if limit is not None else 16)
    yield from islice(iter_file(STUDY / "out" / "check_newest.jsonl.gz"), limit)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    settings = {
        "reverse_initial_distinction_names": {"reverse_names": True},
        "reverse_birth_order": {"order_reversed": True},
        "reverse_loose_assignment_order": {"loose_order": "desc"},
    }
    statistics = {variant: {} for variant in settings}
    for record in records(args.limit):
        growth = replay(record)
        for variant, options in settings.items():
            counter = statistics[variant].setdefault(record["mode"], Counter())
            counter.update(check_transport(record["start"], growth, **options))
            counter["histories"] += 1
    path = HERE / ("replay_names_counts.json" if args.limit is None else "replay_names_smoke.json")
    path.write_text(json.dumps(statistics, indent=2) + "\n")
    print(json.dumps(statistics))


if __name__ == "__main__":
    main()
