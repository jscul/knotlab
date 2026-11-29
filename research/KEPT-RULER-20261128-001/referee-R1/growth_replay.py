"""Replay the disc growth and recount its record independently.

Allowed states witness full projections. Missing patterns are checked by
satisfiability. The ruler uses the same pair and completion order as the study.
The optional smoke run times one full pair of growths and the short stall.
"""

import argparse
import gzip
import hashlib
import itertools
import json
import math
import random
import resource
import time
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np
from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parent.parent
CENSUS_PATH = Path("GROW-COUNT-20261111-001A/GROW-COUNT-20261111-001A-E001_count_from_growth/census.json")
CAP = 80
STALL = 400
ARMS = ("kept ruler", "free growth")
PATTERNS = {n: tuple((0, *tail) for tail in itertools.product((0, 1), repeat=n - 1)) for n in (2, 3, 4)}


def ordered_knots(knots):
    return sorted(tuple(t) for t in knots)


class Pattern:
    def __init__(self, knots):
        self.knots = frozenset(knots)
        self.at = defaultdict(list)
        self.pairs = Counter()
        self.neighbors = defaultdict(set)
        for knot in self.knots:
            for v in knot:
                self.at[v].append(knot)
            for x, y in itertools.combinations(knot, 2):
                self.pairs[x, y] += 1
                self.neighbors[x].add(y)
                self.neighbors[y].add(x)
        self.names = sorted(self.at)
        self.index = {v: i for i, v in enumerate(self.names)}

    def kind(self, v):
        joins = defaultdict(set)
        for knot in self.at.get(v, ()):
            x, y = (u for u in knot if u != v)
            joins[x].add(y)
            joins[y].add(x)
        if not joins:
            return "absent"
        seen = set()
        pending = [next(iter(joins))]
        while pending:
            x = pending.pop()
            if x not in seen:
                seen.add(x)
                pending.extend(joins[x] - seen)
        degrees = [len(ns) for ns in joins.values()]
        if seen != set(joins) or max(degrees) > 2:
            return "other"
        if min(degrees) == 2:
            return "closed"
        return "selvage"

    def steps(self, limit):
        by_count = {i: [] for i in range(1, limit + 1)}
        for x in self.names:
            seen, latest = {x}, {x}
            for count in by_count:
                latest = set().union(*(self.neighbors[i] for i in latest)) - seen
                by_count[count].extend((x, y) for y in sorted(latest) if x < y)
                seen.update(latest)
        return by_count

    def inventory(self):
        kinds = {v: self.kind(v) for v in self.names}
        counts = {kind: Counter(len(self.at[v]) for v in self.names if kinds[v] == kind)
                  for kind in ("closed", "selvage")}
        return {"distinctions": len(self.names), "knots": len(self.knots),
                "euler count": len(self.names) - len(self.pairs) + len(self.knots),
                "closed distinctions by count of knots": counts["closed"],
                "selvage distinctions by count of knots": counts["selvage"],
                "other distinctions (split or branching)": list(kinds.values()).count("other"),
                "pairs by count of knots": Counter(self.pairs.values())}

    def closing_counts(self, before, proposed):
        return [len(self.at[v]) for v in proposed if self.kind(v) == "closed" and before.kind(v) != "closed"]


def index_subsets(size, width):
    combinations = itertools.combinations(range(size), width)
    return np.fromiter(itertools.chain.from_iterable(combinations), dtype=np.int16,
                       count=math.comb(size, width) * width).reshape(-1, width)


small_index_subsets = lru_cache(maxsize=12)(index_subsets)


def rosters(size, width, fresh=None):
    if fresh is None:
        return small_index_subsets(size, width) if width <= 3 else index_subsets(size, width)
    other = np.delete(np.arange(size, dtype=np.int16), fresh)
    subsets = other[small_index_subsets(size - 1, width - 1)]
    return np.column_stack((np.full(len(subsets), fresh, dtype=np.int16), subsets))


class Projections:
    def __init__(self, pattern, solver):
        self.solver = solver
        self.size = len(pattern.names)
        self.knot = np.zeros((self.size,) * 3, dtype=np.bool_)
        for triple in pattern.knots:
            names = tuple(pattern.index[v] for v in triple)
            for order in itertools.permutations(names):
                self.knot[order] = True
        self.states = set()
        self.literals = [[0] * self.size for _ in (0, 1)]

    def remember(self):
        values = tuple(int(lit > 0) for lit in self.solver.get_model())
        # The not-all-equal law is invariant under flipping every distinction.
        representative = tuple(v ^ values[0] for v in values)
        if representative not in self.states:
            column = 1 << (2 * len(self.states))
            self.states.add(representative)
            for v, value in enumerate(representative):
                self.literals[value][v] |= column
                self.literals[1 - value][v] |= column << 1

    def sample(self, seed):
        rng = random.Random(seed)
        for _ in range(120):
            pins = rng.sample(range(1, self.size + 1), max(1, self.size // 3))
            if self.solver.solve(assumptions=[i if rng.getrandbits(1) else -i for i in pins]):
                self.remember()
            if len(self.states) == 96:
                break

    def extends(self, indices, values):
        witness = -1
        for i, value in zip(indices, values):
            witness &= self.literals[value][i]
        if witness:
            return True
        pins = [int(i) + 1 if v else -int(i) - 1 for i, v in zip(indices, values)]
        if self.solver.solve(assumptions=pins):
            self.remember()
            return True
        return False

    def first_excluded(self, test_rosters):
        patterns = PATTERNS[test_rosters.shape[1]]
        for start in range(0, len(test_rosters), 4096):
            batch = test_rosters[start:start + 4096]
            word_bytes = 8 * ((len(self.states) * 2 + 63) // 64)
            packed = b"".join(mask.to_bytes(word_bytes, "little") for word in self.literals for mask in word)
            packed = np.frombuffer(packed, dtype="<u8").reshape(2, self.size, -1)
            unseen = np.zeros(len(batch), dtype=np.uint8)
            for shift, values in enumerate(patterns):
                hits = packed[values[0], batch[:, 0]].copy()
                for k, value in enumerate(values[1:], start=1):
                    hits &= packed[value, batch[:, k]]
                unseen |= np.uint8(1 << shift) * ~hits.any(axis=1)
            for which in np.flatnonzero(unseen):
                indices = batch[which]
                for shift, values in enumerate(patterns):
                    if int(unseen[which]) & (1 << shift) and not self.extends(indices, values):
                        return tuple(int(i) for i in indices)
        return None

    def faithful(self, fresh):
        pairs = rosters(self.size, 2, fresh)
        if self.first_excluded(pairs) is not None:
            return False
        triples = rosters(self.size, 3, fresh)
        return self.first_excluded(triples[~self.knot[tuple(triples.T)]]) is None

    def shortcut(self, pattern, proposed, fresh):
        near = set(proposed)
        for _ in range(2):
            near.update(*(pattern.neighbors[v] for v in near))
        pairs = sorted(pattern.steps(3)[3], key=lambda q: (not near.intersection(q), q))
        if not pairs:
            return None
        rank = np.full((self.size, self.size), len(pairs), dtype=np.int32)
        for order, (a, b) in enumerate(pairs):
            i, j = pattern.index[a], pattern.index[b]
            rank[i, j] = rank[j, i] = order

        four = rosters(self.size, 4, fresh)
        first_pair = np.full(len(four), len(pairs), dtype=np.int32)
        for i, j in itertools.combinations(range(4), 2):
            np.minimum(first_pair, rank[four[:, i], four[:, j]], out=first_pair)
        eligible = first_pair < len(pairs)
        for ids in itertools.combinations(range(4), 3):
            eligible &= ~self.knot[tuple(four[:, i] for i in ids)]
        four, first_pair = four[eligible], first_pair[eligible]
        order = np.argsort(first_pair, kind="stable")
        indices = self.first_excluded(four[order])
        if indices is None:
            return None
        pair = pairs[min(rank[i, j] for i, j in itertools.combinations(indices, 2))]
        completion = sorted(pattern.names[i] for i in indices if pattern.names[i] not in pair)
        return [*pair, *completion]


def tests(pattern, prior, proposed, ruler):
    fresh_distinctions = set(pattern.names) - set(prior.names)
    fresh = pattern.index[fresh_distinctions.pop()] if fresh_distinctions else None
    clauses = []
    for triple in sorted(pattern.knots):
        lits = [pattern.index[v] + 1 for v in triple]
        clauses += [lits, [-i for i in lits]]
    with Minisat22(bootstrap_with=clauses) as solver:
        if not solver.solve():
            return False, None
        checks = Projections(pattern, solver)
        checks.remember()
        checks.sample(97103 + len(pattern.knots))
        # Forgetting a fresh distinction leaves every old state allowed. The
        # new distinction joins a pair already co-knotted, so all old step
        # counts also survive. Only projections containing it can change.
        faithful = checks.faithful(fresh)
        return faithful, checks.shortcut(pattern, proposed, fresh) if faithful and ruler else None


def grow(bias, seed, ruler, restore=True):
    """Reconstruct proposals including the counter's provisional changes."""
    bias_index = (0.3, 0.6, 0.9).index(bias)
    rng = random.Random(20261115 + 2000 + 100 * bias_index + seed)
    kept = Pattern({(0, 1, 2)})
    next_label = 3
    rejections = Counter()
    closings = defaultdict(Counter)
    refusal_events = []
    label_raises = Counter()
    first_ruler_label_raise = None
    proposals = 0
    consecutive = 0
    tested = {}
    while len(kept.knots) < CAP and consecutive < STALL:
        offered = sorted(pair for pair, count in kept.pairs.items() if count == 1)
        if not offered:
            break
        proposals += 1
        consecutive += 1
        x, y = rng.choice(offered)
        z = rng.randrange(next_label) if rng.random() < bias and next_label > 3 else next_label
        proposed = tuple(sorted((x, y, z)))
        old_label = next_label
        if z in (x, y) or proposed in kept.knots or any(
                kept.pairs[pair] >= 2 for pair in itertools.combinations(proposed, 2)):
            rejections["rule"] += 1
            continue
        # The census tentatively inserts the knot before checking these
        # distinctions. Undoing it leaves its label counted until restored.
        next_label = max(next_label, max(proposed) + 1)
        candidate = Pattern(kept.knots | {proposed})
        if any(candidate.kind(v) == "other" for v in proposed):
            rejections["rule"] += 1
            label_raises["rule"] += next_label > old_label
            continue
        would_close = candidate.closing_counts(kept, proposed)
        if proposed not in tested:
            tested[proposed] = tests(candidate, kept, proposed, ruler)
        faithful, shortcut = tested[proposed]
        if not faithful:
            rejections["faithfulness"] += 1
            closings["faithfulness"].update(would_close)
            label_raises["faithfulness"] += next_label > old_label
            continue
        if shortcut is not None:
            rejections["ruler"] += 1
            closings["ruler"].update(would_close)
            label_raises["ruler"] += next_label > old_label
            if first_ruler_label_raise is None and next_label > old_label:
                first_ruler_label_raise = {"proposal": proposals, "knot": proposed, "previous label limit": old_label,
                                           "provisional label limit": next_label,
                                           "label limit after refusal": old_label if restore else next_label}
            refusal_events.append({"knots": len(kept.knots), "knot": list(proposed), "would close": would_close,
                                   "shortcut": shortcut, "candidate": [list(t) for t in sorted(candidate.knots)]})
            if restore:
                next_label = old_label
            continue
        kept = candidate
        closings["kept"].update(would_close)
        consecutive = 0
        tested.clear()
    return {"T": [list(t) for t in sorted(kept.knots)], "knots": len(kept.knots),
            "accepted": len(kept.knots) - 1, "proposals": proposals, "end of label range": next_label,
            "unused distinction labels": next_label - len(kept.names), "label raises at refusal": dict(label_raises),
            "first ruler refusal raising the label limit": first_ruler_label_raise,
            "rejected by rule": rejections["rule"], "rejected by faithfulness": rejections["faithfulness"],
            "rejected by the ruler": rejections["ruler"], "ruler refusals": refusal_events,
            "closings kept by count": closings["kept"], "closings refused by faithfulness by count": closings["faithfulness"],
            "closings refused by the ruler by count": closings["ruler"], "holds": kept.inventory(),
            "faithful at end": True, "stalled": len(kept.knots) < CAP,
            "stop": "knot cap" if len(kept.knots) == CAP else "proposal cap" if consecutive == STALL else "no offered pair"}


def json_match(a, b):
    return json.loads(json.dumps(a)) == json.loads(json.dumps(b))


def compare_growth(observed, study, census=None):
    shared = study.keys() - {"rule", "bias", "seed", "ruler", "SAT calls of the ruler", "seconds"}
    differences = {"study": sorted(field for field in shared if not json_match(observed[field], study[field]))}
    if census is not None:
        equivalents = {"V": observed["end of label range"], "T": observed["T"], "knots": observed["knots"],
                       "accepted": observed["accepted"], "stalled": observed["stalled"],
                       "rejected by rule": observed["rejected by rule"],
                       "rejected by faithfulness": observed["rejected by faithfulness"],
                       "faithful at end": observed["faithful at end"],
                       "closings accepted by degree": observed["closings kept by count"],
                       "closings rejected by degree": observed["closings refused by faithfulness by count"],
                       "closed degrees": observed["holds"]["closed distinctions by count of knots"],
                       "pairs by count": observed["holds"]["pairs by count of knots"],
                       "pinched links": 0, "branching links": 0,
                       "euler": observed["holds"]["euler count"] + observed["unused distinction labels"],
                       "closed surface": not observed["unused distinction labels"] and
                       not observed["holds"]["selvage distinctions by count of knots"]}
        differences["census"] = sorted(field for field in census.keys() - {"rule", "bias", "seed", "law"}
                                       if not json_match(equivalents[field], census[field]))
    return differences


def check_record(results, archive):
    by_bias = {}
    mismatches = []
    refusal_counts = Counter()
    matched_archive = 0
    by_arm = {name: {"closed counts (bases over four knots)": Counter(), "short cycles": 0,
                     "short cycles with every co-knotted distinction closed": 0,
                     "co-knotted distinctions on selvage and total at short cycles": [0, 0],
                     "unused labels (bases over four knots)": 0, "unused labels (all bases)": 0,
                     "stopped at four knots": 0, "stalls above four knots": 0,
                     "recorded three- and four-step shortcuts": [0, 0],
                     "three- and four-step pairs (reconstructed)": [0, 0], "four-step core cycle classes": Counter(),
                     "cycles used by four-step cores by count (excluding six)": Counter(),
                     "four-step cores using even counts above six": 0} for name in ARMS}
    p1_short = 0
    p2_off_prefreeze = [0, 0]
    for row in results:
        key = row["bias"], row["seed"]
        totals = by_bias.setdefault(key[0], Counter())
        if key in archive:
            matched_archive += archive[key]["T"] == row["free growth"]["T"]
            if archive[key]["T"] != row["free growth"]["T"]:
                mismatches.append([*key, "archived knots"])
        kept = row["kept ruler"]
        counts = Counter()
        refusals = kept["ruler refusals"]
        assert len(refusals) == len(row["refusal cores"]) == kept["rejected by the ruler"]
        previous_refusal = set()
        for event, core in zip(refusals, row["refusal cores"]):
            proposed = tuple(event["knot"])
            candidate = Pattern(ordered_knots(event["candidate"]))
            prior = Pattern(candidate.knots - {proposed})
            assert previous_refusal <= prior.knots <= frozenset(ordered_knots(kept["T"]))
            assert len(prior.knots) == event["knots"]
            previous_refusal = prior.knots
            closes = candidate.closing_counts(prior, proposed)
            assert closes == event["would close"] == core["would close"]
            counts.update(closes)
            fresh = set(proposed) - set(prior.names)
            refusal_counts["proposals"] += 1
            refusal_counts["with a distinction absent from the prior pattern"] += bool(fresh)
            refusal_counts["with an absent label below the prior pattern maximum"] += any(v < max(prior.names) for v in fresh)
            refusal_counts["would close at least one distinction"] += bool(closes)
            refusal_counts["would close no distinction"] += not closes
            refusal_counts["distinctions that would close"] += len(closes)
            totals["ruler refusals"] += 1
            totals["ruler refusals with at least one closing"] += bool(closes)
            used = cycle_counts(candidate, core)
            if used != core["counts of the cycles other than six it uses"]:
                mismatches.append([*key, "refusal core cycle counts", core["knot"]])
            p1_short += any(k < 6 for k in used)
            assert ("uses a cycle under six" in core["used"]) == any(k < 6 for k in used)
        assert json_match(counts, kept["closings refused by the ruler by count"])
        for name in ARMS:
            record = row[name]
            pattern = Pattern(ordered_knots(record["T"]))
            inventory = pattern.inventory()
            if not json_match(inventory, record["holds"]):
                mismatches.append([*key, name, "final inventory"])
            counts = by_arm[name]
            counts["unused labels (all bases)"] += record["unused distinction labels"]
            if len(pattern.knots) == 4:
                assert inventory["closed distinctions by count of knots"] == {3: 4}
                assert record["T"] == row[ARMS[0]]["T"] == row[ARMS[1]]["T"]
                counts["stopped at four knots"] += 1
            else:
                totals[f"{name} bases over four knots"] += 1
                counts["closed counts (bases over four knots)"].update(inventory["closed distinctions by count of knots"])
                counts["unused labels (bases over four knots)"] += record["unused distinction labels"]
                counts["stalls above four knots"] += len(pattern.knots) < CAP
                for v in pattern.names:
                    if pattern.kind(v) == "closed" and len(pattern.at[v]) < 6:
                        n_selvage = sum(pattern.kind(w) == "selvage" for w in pattern.neighbors[v])
                        counts["short cycles"] += 1
                        counts["short cycles with every co-knotted distinction closed"] += n_selvage == 0
                        counts["co-knotted distinctions on selvage and total at short cycles"][0] += n_selvage
                        counts["co-knotted distinctions on selvage and total at short cycles"][1] += len(pattern.neighbors[v])
            steps = pattern.steps(4)
            reading = row[f"{name} read"]
            for step in (3, 4):
                pair_count = len(steps[step])
                counts["three- and four-step pairs (reconstructed)"][step - 3] += pair_count
                totals[f"{name} pairs at {step} steps"] += pair_count
                if reading is None:
                    assert pair_count == 0
                    continue
                logged = reading["by steps"][str(step)]
                shortcut_count = len(logged["shortcuts"])
                counts["recorded three- and four-step shortcuts"][step - 3] += shortcut_count
                totals[f"{name} recorded shortcuts at {step} steps"] += shortcut_count
                assert logged["pairs"] == pair_count
                assert len({(q["x"], q["y"]) for q in logged["shortcuts"]} & set(steps[step])) == shortcut_count
            for core in row[f"{name} four-step cores"]:
                used = cycle_counts(pattern, core)
                if used != core["counts of the cycles other than six it uses"]:
                    mismatches.append([*key, name, "four-step core cycle counts", core["x"], core["y"]])
                short, odd = any(k < 6 for k in used), any(k > 6 and k % 2 for k in used)
                group = {(True, True): "both", (True, False): "short only", (False, True): "odd above six only",
                         (False, False): "neither"}[short, odd]
                counts["four-step core cycle classes"][group] += 1
                counts["cycles used by four-step cores by count (excluding six)"].update(used)
                counts["four-step cores using even counts above six"] += any(k > 6 and k % 2 == 0 for k in used)
                if not (name == ARMS[1] and key in {(0.6, 2), (0.9, 9)}):
                    p2_off_prefreeze[0] += 1
                    p2_off_prefreeze[1] += short or odd
    assert matched_archive == len(archive) == 20
    assert not mismatches, mismatches
    for counts in by_arm.values():
        histogram = counts["closed counts (bases over four knots)"]
        counts["closed distinctions (bases over four knots)"] = total = sum(histogram.values())
        counts["share at six (bases over four knots)"] = histogram[6] / total
    return {"matched census entries": matched_archive, "archive entries in scope": len(archive),
            "by closing bias": by_bias, "by growth arm": by_arm, "refusal geometry": refusal_counts,
            "stored refusal cores using a short cycle": p1_short,
            "stored four-step cores and positives outside the two pre-freeze bases": p2_off_prefreeze,
            "mismatches": mismatches}


def cycle_counts(pattern, core):
    at = Counter(v for t in core["core"] for v in t)
    return sorted(len(pattern.at[v]) for v, count in at.items() if count >= 2 and pattern.kind(v) == "closed"
                  and len(pattern.at[v]) != 6)


def check_summary(counts, summary):
    arms = [counts["by growth arm"][arm] for arm in ARMS]
    p1 = summary["P1"]
    assert p1["refusals"] == counts["refusal geometry"]["proposals"]
    assert p1["refusal cores not using a cycle of fewer than six"] == p1["refusals"] - counts[
        "stored refusal cores using a short cycle"]
    p2 = summary["P2"]
    by_core = [arm["four-step core cycle classes"] for arm in arms]
    assert p2["four-step shortcut cores"] == sum(sum(arm.values()) for arm in by_core)
    assert p2["of them on kept-ruler bases"] == sum(by_core[0].values())
    assert p2["not using a cycle of fewer than six or of an odd count"] == sum(arm["neither"] for arm in by_core)
    count, positive = counts["stored four-step cores and positives outside the two pre-freeze bases"]
    assert p2["without the two free-growth bases read at four steps before the freeze: cores, misses"] == [count, count - positive]
    assert p2["using an odd count above six and none below six, kept ruler / free growth"] == [
        arm["odd above six only"] for arm in by_core]
    assert json_match(p2["counts of the cycles other than six used, kept ruler / free growth"],
                      [arm["cycles used by four-step cores by count (excluding six)"] for arm in arms])

    p3 = summary["P3 (measured): what the ruler keeps"]
    assert json_match(p3["closed distinctions by count of knots, kept ruler / free growth (one vote per closed distinction, pooled)"],
                      [arm["closed counts (bases over four knots)"] for arm in arms])
    assert p3["share at six, kept ruler / free growth"] == [round(arm["share at six (bases over four knots)"], 3) for arm in arms]
    assert p3["distinctions at a cycle of fewer than six, kept ruler / free growth"] == [arm["short cycles"] for arm in arms]
    assert p3["of them with every co-knotted distinction closed, kept ruler / free growth"] == [
        arm["short cycles with every co-knotted distinction closed"] for arm in arms]
    assert p3["co-knotted distinctions on the selvage over all co-knotted, kept ruler / free growth"] == [
        arm["co-knotted distinctions on selvage and total at short cycles"] for arm in arms]
    assert p3["unused distinction labels at the end, kept ruler / free growth"] == [
        arm["unused labels (bases over four knots)"] for arm in arms]

    for bias, published in summary["P4 (measured): by closing bias, kept ruler against free growth"].items():
        observed = counts["by closing bias"][float(bias)]
        assert published["ruler refusals"] == observed["ruler refusals"]
        assert published["three-step shortcuts, kept ruler / free growth"] == [
            observed[f"{arm} recorded shortcuts at 3 steps"] for arm in ARMS]
        for arm in ARMS:
            assert published["growths; grown past four knots"][1] == observed[f"{arm} bases over four knots"]
            assert published[f"four-step shortcuts / four-step pairs, {arm}"] == [
                observed[f"{arm} recorded shortcuts at 4 steps"], observed[f"{arm} pairs at 4 steps"]]


def compare_restoration(original, changed):
    original_knots = set(map(tuple, original["T"]))
    changed_knots = set(map(tuple, changed["T"]))
    return {"knots only in the restored run": len(original_knots - changed_knots),
            "knots only in the unrestored run": len(changed_knots - original_knots),
            "restored final closed counts": original["holds"]["closed distinctions by count of knots"],
            "unrestored final closed counts": changed["holds"]["closed distinctions by count of knots"]}


def run_replay(rows, archive, keys):
    records = []
    fields = ("knots", "stop", "proposals", "label raises at refusal", "end of label range", "unused distinction labels",
              "rejected by rule", "rejected by faithfulness", "rejected by the ruler", "first ruler refusal raising the label limit")
    for key in keys:
        row = rows[key]
        current = {"closing bias": key[0], "seed": key[1]}
        for name in ARMS:
            start = time.monotonic()
            actual = grow(*key, ruler=name == ARMS[0])
            differences = compare_growth(actual, row[name], archive.get(key) if name == ARMS[1] else None)
            assert not any(differences.values()), (key, name, differences)
            current[name] = {**{field: actual[field] for field in fields}, "differences": differences}
            print(f"{key[0]} seed {key[1]:2} {name}: {actual['knots']} knots in {time.monotonic() - start:.2f}s", flush=True)
            if name == ARMS[0]:
                changed = grow(*key, ruler=True, restore=False)
                current["ruler with provisional label counts retained"] = {
                    **{field: changed[field] for field in fields}, **compare_restoration(actual, changed)}
        records.append(current)
    return records


def restoration_totals(replay):
    totals = Counter()
    cycles = {"restored final closed counts": Counter(), "unrestored final closed counts": Counter()}
    for row in replay:
        restored = row[ARMS[0]]
        unrestored = row["ruler with provisional label counts retained"]
        label_raises = restored["label raises at refusal"].get("ruler", 0)
        totals["actual increases undone by ruler refusals"] += label_raises
        totals["seeds with an actual increase undone"] += bool(label_raises)
        totals["seeds with different final named knots without restoration"] += bool(
            unrestored["knots only in the restored run"] or unrestored["knots only in the unrestored run"])
        totals["seeds with a different number of final knots without restoration"] += restored["knots"] != unrestored["knots"]
        totals["seeds with a different final cycle profile without restoration"] += (
            unrestored["restored final closed counts"] != unrestored["unrestored final closed counts"])
        for arm, field in ((restored, "restored final closed counts"), (unrestored, "unrestored final closed counts")):
            if arm["knots"] > 4:
                cycles[field].update(unrestored[field])
    return {**totals, "counterfactual closed distinctions pooled over bases above four knots": cycles}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    source = ROOT / "artifacts" / CENSUS_PATH
    results_source = STUDY / "results.json.gz"
    summary_source = STUDY / "summary.json"
    archive = {(r["bias"], r["seed"]): r for r in json.loads(source.read_bytes())["runs"]
               if r["rule"] == "disc" and r["law"] == "NAE" and r["bias"] in (0.6, 0.9)}
    results = json.loads(gzip.decompress(results_source.read_bytes()))
    rows = {(row["bias"], row["seed"]): row for row in results}
    assert set(rows) == set(itertools.product((0.6, 0.9), range(20))) and len(results) == 40
    assert set(archive) == set(itertools.product((0.6, 0.9), range(10)))
    start = time.monotonic()
    record_counts = check_record(results, archive)
    check_summary(record_counts, json.loads(summary_source.read_bytes()))
    replay = run_replay(rows, archive, ((0.6, 0), (0.9, 9)) if args.smoke else sorted(rows))
    print(f"{len(replay)} seeds visited in {time.monotonic() - start:.1f}s", flush=True)
    if args.smoke:
        print(json.dumps(replay, indent=2), flush=True)
        return
    output = {"source SHA-256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                                for path in (source, results_source, summary_source)},
              "record recount": record_counts, "independent growth replay": replay,
              "restoration sensitivity after the freeze": restoration_totals(replay),
              "coverage": {name: sum(name in row for row in replay) for name in ARMS},
              "wall seconds": round(time.monotonic() - start, 2),
              "peak resident KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    (HERE / "growth_replay.json").write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
