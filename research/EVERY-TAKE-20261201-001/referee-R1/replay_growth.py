"""Regrow census starts and check the recorded meeting-rule takes."""

from bisect import bisect_right
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha1
from itertools import accumulate, combinations
from pathlib import Path
import gzip
import json
import random
import sys


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
ENGINE = (
    ROOT / "experiments" / "PARTS-MEET-AGAIN-20261124-001A"
    / "PARTS-MEET-AGAIN-20261124-001A-E001_meet_again"
)
CENSUS_FILE = ROOT / "research" / "FORBID-EDITS-20261126-001" / "starts.json"
sys.path.insert(0, str(ENGINE))
import pm
sys.path.pop(0)

LAW = pm.Law(ration="FLOOR0", treatment="CANCEL-OFFSHOOT", release="RELEASE", take="MET")
ARMS = ("W1", "ROUTES", "DEV")
SEED = 20261203


@dataclass
class Stage:
    rows: tuple
    n_start: int
    n_distinctions: int
    most_holders: int
    births: tuple

    @property
    def stage_hash(self):
        return sha1(json.dumps(sorted(self.rows)).encode()).hexdigest()[:16]


@dataclass
class Take:
    round: int
    birth_index: int
    kind: str
    parents: tuple
    candidates: tuple
    route_weights: tuple
    chosen: int

    @property
    def distinction(self):
        return self.candidates[self.chosen]

    def recorded_tuple(self):
        return [
            len(self.candidates),
            self.chosen,
            round(1 / len(self.candidates), 6),
            round(self.route_weights[self.chosen] / sum(self.route_weights), 6),
        ]


@dataclass
class Growth:
    stages: dict
    takes: list
    outcome: str


@lru_cache(maxsize=1)
def census():
    return json.loads(CENSUS_FILE.read_text())


def census_stars(start):
    n_knots, shared, loose = census()[start]
    rows = [[] for _ in range(n_knots)]
    for distinction, holders in enumerate(
        [(a, b) for a, b, count in shared for _ in range(count)]
        + [(a,) for a, count in enumerate(loose) for _ in range(count)]
    ):
        for holder in holders:
            rows[holder].append(distinction)
    return tuple(tuple(row) for row in rows)


class BeforeRound:
    """Candidates and route multiplicities from the start-of-round supports."""

    def __init__(self, state):
        self.places = tuple(frozenset(row) for row in state.places)
        self.holders = defaultdict(set)
        self.met = [set() for _ in self.places]
        for knot, row in enumerate(self.places):
            for distinction in row:
                self.holders[distinction].add(knot)
        for holders in self.holders.values():
            for a, b in combinations(holders, 2):
                self.met[a].add(b)
                self.met[b].add(a)

    def candidates(self, parents, inputs):
        held = set(inputs).union(*(self.places[knot] for knot in parents))
        met = self.met[parents[0]].intersection(*(self.met[knot] for knot in parents[1:]))
        routes = defaultdict(int)
        for knot in met.difference(parents):
            for distinction in self.places[knot].difference(held):
                if len(self.holders[distinction]) > 1:
                    routes[distinction] += 1
        names = tuple(sorted(routes))
        return names, tuple(routes[distinction] for distinction in names)


def grow(start, *, mode="NEWEST", history=0, deviation=None, rounds=12, seed=SEED):
    """Follow one seeded or named history and check the hook as it runs."""
    if mode not in (*ARMS, "NEWEST") or (deviation is not None and mode != "DEV"):
        raise ValueError((mode, deviation))
    state = pm.from_stars(census_stars(start))
    rng = random.Random(f"{seed}-{mode}-{start}-{history}")
    takes, stages = [], {}
    outcome = "rounds done"
    departure_used = False
    for stage_round in range(1, rounds + 1):
        before = BeforeRound(state)
        choice_calls, taken_in_round = [], {}

        def choice_of(current_state, birth):
            assert current_state is state
            assert len(current_state.places) == len(before.places)
            parents = tuple(birth["parents"])
            candidates, routes = before.candidates(parents, birth["inputs"])
            choice_calls.append((birth["kind"], parents, candidates, routes))

        def chooser(key, candidates):
            nonlocal departure_used
            birth_index = len(choice_calls) - 1
            assert key == ("take", birth_index), key
            kind, parents, expected, routes = choice_calls[birth_index]
            assert tuple(candidates) == expected, (candidates, expected)
            count = len(expected)
            if mode == "W1":
                chosen = rng.randrange(count)
            elif mode == "ROUTES":
                ends = list(accumulate(routes))
                chosen = bisect_right(ends, rng.random() * ends[-1], 0, count - 1)
            elif deviation is not None and deviation[0] == len(takes):
                chosen = deviation[1]
                assert 0 <= chosen < count - 1, (deviation, expected)
                departure_used = True
            else:
                chosen = count - 1
            take = Take(stage_round, birth_index, kind, parents, expected, routes, chosen)
            takes.append(take)
            assert birth_index not in taken_in_round
            taken_in_round[birth_index] = take.distinction
            return take.distinction

        try:
            record = pm.round_step(state, LAW, {"choice_of": choice_of, "chooser": chooser})
        except pm.GuardStop:
            outcome = "guard"
            break
        births = tuple(record["births"])
        assert len(choice_calls) == len(births)
        for birth_index, (birth, expected) in enumerate(zip(births, choice_calls)):
            assert (birth["kind"], tuple(birth["parents"])) == expected[:2]
            if expected[2]:
                assert birth["rule_takes"] == [taken_in_round[birth_index]]
            else:
                assert not birth["rule_takes"] and birth_index not in taken_in_round
        stages[stage_round] = Stage(
            tuple(tuple(sorted(state.places[knot])) for knot in state.knots()),
            state.n_start,
            state.n_distinctions,
            max(map(len, state.holders)),
            births,
        )
        if record["stopped"] or record["residual_stall"] or not births:
            outcome = "stopped"
            break
    assert departure_used == (deviation is not None), (start, deviation)
    return Growth(stages, takes, outcome)


def deviations(start, rounds=12):
    """All one-take departures, in order, excluding the newest control."""
    return [
        (take_index, alternate)
        for take_index, take in enumerate(grow(start, rounds=rounds).takes)
        for alternate in range(len(take.candidates) - 1)
    ]


def iter_file(path):
    """Return complete saved rows and allow interrupted DEV gzip streams."""
    try:
        with gzip.open(path, "rt") as handle:
            for line in handle:
                if not line.endswith("\n"):
                    raise EOFError(f"Incomplete final record in {path.name}")
                yield json.loads(line)
    except EOFError:
        if not (path.name.startswith("DEV_") and path.parent.name == "run"):
            raise


def iter_saved(arms=ARMS):
    for mode in arms:
        paths = (STUDY / "out" / "run").glob(f"{mode}_*.jsonl.gz")
        for path in sorted(paths, key=lambda p: int(p.name.split("_")[1].split(".")[0])):
            yield from iter_file(path)


def replay(record, *, rounds=12, seed=SEED):
    """Verify saved per-take chances, seeded indices, round counts and hashes."""
    name = (record["mode"], record["start"], record["history"])
    growth = grow(
        record["start"], mode=record["mode"], history=record["history"],
        deviation=record["deviation"], rounds=rounds, seed=seed,
    )
    assert growth.outcome == record["outcome"], name
    assert len(growth.takes) == len(record["takes"]), name
    for take_index, (take, logged) in enumerate(zip(growth.takes, record["takes"])):
        assert take.recorded_tuple() == logged, (name, take_index, take, logged)
    assert list(growth.stages) == [row["round"] for row in record["rounds"]], name
    for row in record["rounds"]:
        stage = growth.stages[row["round"]]
        assert stage.stage_hash == row["stage hash"], (name, row["round"])
        assert (len(stage.rows), stage.n_distinctions, stage.most_holders) == (
            row["knots"], row["distinctions"], row["most holders"],
        ), (name, row["round"])
        if "stage" in row:
            assert stage.rows == tuple(tuple(knot) for knot in row["stage"]), (name, row["round"])
    return growth
