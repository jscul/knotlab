"""Replay uniform draws and compare closed-degree populations from physical histories."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
from itertools import combinations
import json
from math import isclose, sqrt
from pathlib import Path
from random import Random
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
OLD = RESEARCH / "ROUGH-WEAVE-20261206-001A"
DOUBLE = RESEARCH / "ROUGH-JOINS-AND-CLOSINGS-20261206-001B"
sys.path.insert(0, str(RESEARCH / "ROUGH-WEAVE-20261206-001/referee"))
from local_check import Words


class Slots:
    def __init__(self):
        self.ordered = []
        self.positions = {}

    def put(self, key):
        assert key not in self.positions
        self.positions[key] = len(self.ordered)
        self.ordered.append(key)

    def drop(self, key):
        location = self.positions.pop(key)
        other = self.ordered.pop()
        if location < len(self.ordered):
            self.ordered[location] = other
            self.positions[other] = location


class Replay(Words):
    def __init__(self):
        super().__init__()
        self.single_neighbors = defaultdict(set)
        self.singles = Slots()
        self.old_options = Slots()
        self.center_rows = {}
        self.born = {}

    def touched(self, row):
        return set(row).union(*(self.single_neighbors[v] for v in row))

    def write(self, row, age):
        affected = self.touched(row)
        if age != 1:
            assert self.offered(row, True)
        for a, b in combinations(row, 2):
            if self.pairs[a, b] == 1:
                self.singles.drop((a, b))
                self.single_neighbors[a].remove(b)
                self.single_neighbors[b].remove(a)
            else:
                assert self.pairs[a, b] == 0
                self.singles.put((a, b))
                self.single_neighbors[a].add(b)
                self.single_neighbors[b].add(a)
        super().add(row)
        for v in row:
            self.born.setdefault(v, age)
        order = sorted(affected | self.touched(row))
        for x in order:
            if x in self.center_rows:
                self.old_options.drop(self.center_rows.pop(x))
        for x in order:
            if len(self.single_neighbors[x]) == 2:
                t = tuple(sorted((x, *self.single_neighbors[x])))
                if self.offered(t, True):
                    self.center_rows[x] = t
                    self.old_options.put(t)

    def cohorts(self, age):
        distributions = defaultdict(Counter)
        for v, time in self.born.items():
            labels = ["all"]
            if v < 3:
                labels.append("seed")
            else:
                labels.append(f"birth_quarter_{1 + (time - 1) * 4 // age}")
                if 16 * time <= age:
                    labels.append("first_sixteenth")
                if time <= 256:
                    labels.append("first_256_knots")
            degree = 0 if self.single_neighbors[v] else self.incident[v]
            for label in labels:
                distributions[label][degree] += 1
        return distributions


def measurements(histogram):
    pop = sum(histogram.values())
    hist = {q: cnt for q, cnt in histogram.items() if q}
    count = sum(hist.values())
    result = {"closed": count, "population": pop, "closed_fraction": count/pop}
    if count:
        mean_q = sum(q*c for q,c in hist.items()) / count
        sq = sum((q-6)**2*c for q,c in hist.items()) / count
        result.update(mean=mean_q, signed_from_six=mean_q-6, rms_from_six=sqrt(sq),
                      mean_abs_from_six=sum(abs(q-6)*c for q,c in hist.items())/count,
                      sd=sqrt(max(0, sq-(mean_q-6)**2)), share_six=hist.get(6,0)/count, maximum=max(hist))
        for threshold in (10,12,16):
            result[f"share_at_least_{threshold}"] = sum(c for q,c in hist.items() if q>=threshold)/count
    return result


def read_json(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def close_fields(expected, measured):
    for key, value in measured.items():
        assert isclose(expected[key], value, rel_tol=1e-11, abs_tol=1e-11), (key, expected[key], value)


def run(last_seed, limit):
    detail = read_json(DOUBLE / "receipts/degrees_and_menus.json.gz")
    pub = json.loads((DOUBLE / "result.json").read_bytes())
    totals = defaultdict(Counter)
    sign = []
    result = []
    for i in range(last_seed+1):
        entry = detail[i]
        assert entry["seed"] == i
        paired = {}
        spelling = f"ROUGH-WEAVE-20261206-001A|uniform-written-knot|seed_{i:02d}"
        digest = sha256(spelling.encode()).hexdigest()
        for arm, directory, weight in (("equal", OLD, 1), ("doubled", DOUBLE, 2)):
            source = read_json(directory / "samples" / f"seed_{i:02d}.json.gz")
            assert source.get("integer_seed_hex", source.get("seed_sha256")) == digest
            rows = source["knots"]
            assert sha256(json.dumps(rows,separators=(",", ":")).encode()).hexdigest() == source["knots_sha256"]
            history = Replay()
            rng = Random(int(digest, 16))
            paid_index = 0
            snapshots = 0
            for age, raw in enumerate(rows[:limit], 1):
                t = tuple(raw)
                if age > 1:
                    fresh = history.singles.ordered
                    old = history.old_options.ordered
                    slot = rng.randrange(len(fresh)+weight*len(old))
                    if slot < len(fresh):
                        assert t == (*fresh[slot], len(history.born))
                    else:
                        rank, payer_index = divmod(slot - len(fresh), weight)
                        assert t == old[rank]
                        if weight == 2:
                            candidates = [p for p in combinations(t,2) if history.pairs[p] == 1]
                            assert len(candidates) == 2
                            assert str(payer_index) == source["old_payer_bits"][paid_index]
                        paid_index += 1
                history.write(t, age)
                if str(age) not in entry[arm]:
                    continue
                snapshots += 1
                expected = entry[arm][str(age)]
                assert len(history.born) == expected["names"] and len(history.singles.ordered) == expected["selvage"]
                for group, histogram in history.cohorts(age).items():
                    numbers = measurements(histogram)
                    reported = expected["cohorts"][group]
                    assert {str(q):c for q,c in histogram.items() if q} == reported["histogram"]
                    close_fields(reported, numbers)
                    totals[(arm, age, group)].update(histogram)
                    if group == "all" and age == limit:
                        paired[arm] = numbers["mean_abs_from_six"]
            if weight == 2 and limit == len(rows):
                assert len(source["old_payer_bits"]) == paid_index
            result.append({"seed": i, "weight": weight, "writes_including_seed": limit,
                           "old_writes": paid_index, "published_cohort_checkpoints": snapshots,
                           "source_hash": source["knots_sha256"]})
        if paired:
            sign.append(paired["doubled"] - paired["equal"])
    comparison = {}
    if last_seed == 15:
        for (arm, age, group), histogram in totals.items():
            expected = pub["comparison"][str(age)][group]["pooled"][arm]
            actual = measurements(histogram)
            close_fields(expected, actual)
            assert {str(q):c for q,c in histogram.items() if q} == expected["histogram"]
            if group == "all" and age == limit:
                comparison[arm] = actual
        if sign:
            expected = pub["comparison"][str(limit)]["all"]["matched_seeds"]["mean_abs_from_six"]
            check = [sum(d>0 for d in sign), sum(d==0 for d in sign), sum(d<0 for d in sign)]
            assert check == expected["doubled_higher_equal_lower"]
            assert isclose(mean(sign), expected["diff_mean"])
            comparison["deviation_greater_equal_smaller"] = check
            comparison["deviation_mean_paired_difference"] = mean(sign)
    return {"physical_draws": result, "full_size": comparison}


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--last-seed", type=int, default=15)
    p.add_argument("--limit", type=int, default=65536)
    args = p.parse_args()
    print(json.dumps(run(args.last_seed, args.limit), indent=2))
