"""Read first short bonds at three and four steps from the knots alone.

Enumerate distinction sets in size and lexicographic order. A complete
allowed state is only a witness of extension. Satisfiability decides any
projection pattern without a witness, with one representative taken from
each pair of complementary patterns. K2 holds exactly when every immediate
subset is free. Retain all constrained sets through size four so K2 at
size five can use even the sets that never qualify as shortcuts themselves.
"""

from argparse import ArgumentParser
from collections import Counter, deque
from functools import lru_cache
from gzip import open as gzip_open
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from random import Random
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

import numpy as np
from knotlab.knots import check_knot
from knotlab.relations import Relation
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
KINDS = ("kept ruler", "free growth")
STEPS = (3, 4)
WITNESS_STATES = 512
SOLVER = "maplechrono"
BITS = {width: tuple(product((0, 1), repeat=width)) for width in range(1, 6)}


class MeetingPattern:
    def __init__(self, knots):
        ordered = sorted(tuple(sorted(knot)) for knot in knots)
        self.names = sorted({v for knot in ordered for v in knot})
        self.n = len(self.names)
        indices = {v: i for i, v in enumerate(self.names)}
        self.knots = {tuple(indices[v] for v in knot) for knot in ordered}
        assert len(ordered) == len(self.knots) and all(len(set(t)) == 3 for t in self.knots)
        self.clauses = [tuple(sign * (v + 1) for v in knot)
                        for knot in sorted(self.knots) for sign in (1, -1)]
        self.adjacent = [set() for _ in self.names]
        for knot in self.knots:
            for a, b in combinations(knot, 2):
                self.adjacent[a].add(b)
                self.adjacent[b].add(a)
        self.distance = np.full((self.n, self.n), -1, dtype=np.int16)
        self.by_steps = {d: [] for d in STEPS}
        for start in range(self.n):
            self.distance[start, start] = 0
            pending = deque([start])
            while pending:
                current = pending.popleft()
                for v in self.adjacent[current]:
                    if self.distance[start, v] >= 0:
                        continue
                    d = int(self.distance[start, current]) + 1
                    self.distance[start, v] = d
                    pending.append(v)
                    if v > start and d in self.by_steps:
                        self.by_steps[d].append((start, v))

    def labels(self, members):
        return tuple(self.names[i] for i in members)

    def indices(self, members):
        return tuple(self.names.index(v) for v in members)


def projected_rows(solver, members):
    """All the rows of a projection, by explicit assumptions and complementation."""
    width = len(members)
    rows = set()
    for bits in BITS[width][: 1 << (width - 1)]:
        assumptions = [(v + 1) if bit else -(v + 1) for v, bit in zip(members, bits)]
        if solver.solve(assumptions=assumptions):
            rows.add(bits)
            rows.add(tuple(1 - b for b in bits))
    return rows


class Projector:
    def __init__(self, base, solver):
        self.base = base
        self.solver = solver
        self.calls = 0
        self.canonical_calls = 0
        if not solver.solve():
            raise ValueError("The meeting pattern has no allowed state")
        rng = Random(5839)
        states = []
        for _ in range(WITNESS_STATES // 2):
            phases = [(v + 1) if rng.getrandbits(1) else -(v + 1) for v in range(base.n)]
            solver.set_phases(phases)
            if not solver.solve():
                raise ValueError("The meeting pattern has no allowed state")
            state = tuple(int(lit > 0) for lit in solver.get_model())
            assert len(state) == base.n and all(len({state[v] for v in t}) == 2 for t in base.knots)
            states.extend((state, tuple(1 - b for b in state)))
        self.unique_states = len(set(states))
        packed = np.ascontiguousarray(np.packbits(np.asarray(states, dtype=np.uint8).T, axis=1))
        ones = packed.view(np.uint64)
        self.literal_masks = np.stack((~ones, ones), axis=1)

    def extends(self, members, bits):
        self.calls += 1
        assumptions = [(v + 1) if bit else -(v + 1) for v, bit in zip(members, bits)]
        return self.solver.solve(assumptions=assumptions)

    def is_constrained(self, members):
        width = len(members)
        return not all(self.extends(members, p) for p in BITS[width][: 1 << (width - 1)])

    def witnessed(self, suffixes, width):
        masks = self.literal_masks[suffixes[:, 0]]
        for col in suffixes.T[1:]:
            masks = (masks[:, :, None] & self.literal_masks[col, None]).reshape(len(suffixes), -1, masks.shape[-1])
        return masks.reshape(len(suffixes), 1 << width, -1)

    def constrained_suffixes(self, a, b, suffixes, masks, selected):
        width = suffixes.shape[1] + 2
        prefix_mask = self.literal_masks[a, 0] & self.literal_masks[b]
        split = min(4, prefix_mask.shape[1])
        early = masks[selected, :, :split]
        supported = (prefix_mask[None, :, None, :split] & early[:, None]).any(axis=-1)
        if split < prefix_mask.shape[1]:
            row, prefix_bits, suffix_bits = np.nonzero(~supported)
            later = masks[selected[row], suffix_bits, split:]
            supported[row, prefix_bits, suffix_bits] = (prefix_mask[prefix_bits, split:] & later).any(axis=-1)
        missing = ~supported.reshape(len(suffixes), 1 << (width - 1))
        for row in np.nonzero(missing.any(axis=1))[0]:
            members = (a, b, *map(int, suffixes[row]))
            if any(not self.extends(members, BITS[width][pat]) for pat in np.nonzero(missing[row])[0]):
                yield members

    def first_exclusion(self, members):
        """Check the full projection directly, in the saved bond's order."""
        width = len(members)
        allowed = projected_rows(self.solver, members)
        self.calls += 1 << (width - 1)
        names = tuple(map(str, self.base.labels(members)))
        relation = Relation(names, frozenset(allowed))
        self.canonical_calls += 1
        assert check_knot(relation, names[:-1], names[-1]).is_knot
        return next(bits for bits in BITS[width] if bits not in allowed)

    def read(self):
        n = self.base.n
        pairs = list(combinations(range(n), 2))
        target = (self.base.distance == 3) | (self.base.distance == 4)
        first = {}
        considered_fives = 0

        def remember_bond(members):
            for pair in combinations(members, 2):
                if target[pair]:
                    first[pair] = pair + tuple(v for v in members if v not in pair)
                    target[pair] = False

        # Global complementation of an allowed state frees every singleton.
        constrained = np.zeros((n, n), dtype=bool)
        for pair in pairs:
            if self.is_constrained(pair):
                constrained[pair] = True
                remember_bond(pair)
        tied = int(constrained.sum())
        extra_triples = 0
        for width in (3, 4, 5):
            if width == 5:
                target &= self.base.distance == 4
            if width >= 4 and not target.any():
                break
            next_constrained = np.zeros((n,) * width, dtype=bool) if width < 5 else None
            suffix_width = width - 2
            suffixes = np.asarray(list(combinations(range(n), suffix_width)), dtype=np.int16)
            if len(suffixes) == 0:
                break
            starts = suffixes[:, 0].searchsorted(np.arange(n + 1))
            masks = self.witnessed(suffixes, suffix_width)
            for a, b in pairs:
                start = starts[b + 1]
                tails = suffixes[start:]
                if not len(tails):
                    continue
                members = (a, b, *tails.T)
                k2 = np.ones(len(tails), dtype=bool)
                for subset in combinations(members, width - 1):
                    k2 &= ~constrained[subset]
                if width == 5:
                    relevant = np.zeros(len(tails), dtype=bool)
                    for pair in combinations(members, 2):
                        relevant |= target[pair]
                    k2 &= relevant
                    considered_fives += int(k2.sum())
                else:
                    next_constrained[(a, b, *tails[~k2].T)] = True
                selected = np.nonzero(k2)[0]
                if not len(selected):
                    continue
                for bond in self.constrained_suffixes(a, b, tails[selected], masks, start + selected):
                    if next_constrained is not None:
                        next_constrained[bond] = True
                    remember_bond(bond)
            constrained = next_constrained
            if width == 3:
                extra_triples = int(constrained.sum()) - len(self.base.knots)
                assert all(constrained[t] for t in self.base.knots)

        readings = {}
        for pair, bond in sorted(first.items()):
            d = int(self.base.distance[pair])
            assert len(bond) <= d + 1
            if len(bond) == 2:
                # A constrained pair on an allowed complement-closed system has both singletons free.
                bits = next(p for p in BITS[2][:2] if not self.extends(bond, p))
            else:
                bits = self.first_exclusion(bond)
            readings[self.base.labels(pair)] = (self.base.labels(bond), bits)
        faithful = tied == 0 and extra_triples == 0
        return readings, faithful, tied, extra_triples, considered_fives


@lru_cache(maxsize=None)
def read_base(knots):
    base = MeetingPattern(knots)
    with Solver(name=SOLVER, bootstrap_with=base.clauses) as solver:
        reader = Projector(base, solver)
        readings, faithful, tied, extra_triples, fives = reader.read()
    diagnostics = {"faithful": faithful, "tied pairs": tied, "extra constrained triples": extra_triples,
                   "sets of five screened": fives, "distinct allowed witnesses": reader.unique_states,
                   "projection SAT calls": reader.calls, "canonical checks of first bonds": reader.canonical_calls}
    return base, readings, diagnostics


def stable_digest(items):
    return sha256(json.dumps(items, separators=(",", ":")).encode()).hexdigest()


def stored_comparison(row, kind):
    knots = tuple(sorted(tuple(sorted(t)) for t in row[kind]["T"]))
    previous_hits = read_base.cache_info().hits
    base, readings, diagnostics = read_base(knots)
    reused = read_base.cache_info().hits > previous_hits
    archived_reading = row[f"{kind} read"]
    base_result = {"closing bias": row["bias"], "seed": row["seed"], "kind": kind,
                   "knots": len(base.knots), "distinctions": base.n, **diagnostics,
                   "reused identical meeting pattern": reused,
                   "archived faithful at end": row[kind]["faithful at end"], "by steps": {}}
    for d in STEPS:
        archived = archived_reading["by steps"][str(d)] if archived_reading is not None else None
        positives = [] if archived is None else archived["shortcuts"]
        archived_bonds = {(q["x"], q["y"]): tuple(q["bond"]) for q in positives}
        target = [base.labels(p) for p in base.by_steps[d]]
        actual = {p: readings[p] for p in target if p in readings}
        overlapping = actual.keys() & archived_bonds.keys()
        base_result["by steps"][str(d)] = {
            "pair count recovered": len(target), "pair count stored": None if archived is None else archived["pairs"],
            "shortcuts recovered": len(actual), "shortcuts stored": None if archived is None else len(positives),
            "shortcuts by first bond size": dict(sorted(Counter(len(bond) for bond, _ in actual.values()).items())),
            "shortcut list digest": stable_digest(sorted(actual)),
            "first bond and excluded pattern digest": stable_digest(sorted(actual.items())),
            "shortcuts only in replay": sorted(actual.keys() - archived_bonds.keys()),
            "shortcuts only in archive": sorted(archived_bonds.keys() - actual.keys()),
            "first bond disagreements": [{"pair": p, "recovered": actual[p][0], "stored": archived_bonds[p]}
                                         for p in sorted(overlapping) if actual[p][0] != archived_bonds[p]],
        }
        if d == 4 and archived is not None:
            rng = Random(row["seed"] + 4)
            short = list(archived_bonds)
            other = [p for p in target if p not in archived_bonds]
            sampled = rng.sample(short, min(2, len(short))) + rng.sample(other, min(2, len(other)))
            gate_name = f"{kind}: four-step verdicts equal the short-cause reader's on {len(sampled)} pairs"
            cores = {(q["x"], q["y"]): q for q in row[f"{kind} four-step cores"]}
            base_result["gate (iii)"] = {
                "seed": row["seed"] + 4, "stored aggregate verdict at replayed count": row["gates"].get(gate_name),
                "reconstructed sample": [{"pair": p, "stored shortcut": p in archived_bonds,
                                          "recovered shortcut": p in actual} for p in sampled],
            }
            base_result["by steps"]["4"]["first excluded patterns compared"] = len(overlapping & cores.keys())
            base_result["by steps"]["4"]["stored core rows without matching shortcut"] = sorted(cores.keys() - overlapping)
            base_result["by steps"]["4"]["matched shortcuts without a stored core row"] = sorted(overlapping - cores.keys())
            base_result["by steps"]["4"]["core bond disagreements"] = [
                p for p in sorted(overlapping & cores.keys()) if actual[p][0] != tuple(cores[p]["bond"])
            ]
            base_result["by steps"]["4"]["first exclusion disagreements"] = [
                {"pair": p, "recovered": actual[p][1], "stored": cores[p]["excluded"]}
                for p in sorted(overlapping & cores.keys()) if actual[p][1] != tuple(cores[p]["excluded"])
            ]
    return base_result


def hand_checks():
    def cycle(k):
        return [(0, v, 1 + v % k) for v in range(1, k + 1)]

    fixtures = {
        "ten-knot patch with one cycle of seven": [
            (3, 4, 5), (4, 5, 8), (4, 8, 12), (5, 8, 10), (8, 10, 13), (8, 12, 18),
            (8, 13, 14), (8, 14, 18), (12, 18, 25), (13, 14, 15),
        ],
        "seven knots with a cycle of five from the short-cause referee": cycle(5) + [(1, 2, 6), (1, 6, 7)],
        "a cycle of five with two knots on disjoint co-knotted pairs": cycle(5) + [(1, 2, 6), (4, 5, 9)],
        "fifteen knots with all co-knotted distinctions closed at a cycle of four": [
            (0, 1, 2), (0, 1, 4), (0, 2, 3), (0, 3, 4), (1, 2, 5), (1, 4, 8), (1, 5, 6),
            (1, 6, 8), (2, 3, 15), (3, 4, 8), (3, 8, 18), (3, 15, 18), (6, 8, 10),
            (8, 10, 24), (8, 18, 24),
        ],
        "a cycle of eight with four knots sharing selvage pairs": cycle(8) + [
            (1, 2, 9), (3, 4, 10), (5, 6, 11), (7, 8, 12),
        ],
    }
    with (HERE.parent / "summary.json").open() as source:
        hand_gate = list(json.load(source)["gate (vi) patterns"].values())
    results = []
    for (name, knots), stored in zip(fixtures.items(), hand_gate, strict=True):
        base, recovered, diagnostics = read_base(tuple(sorted(tuple(sorted(t)) for t in knots)))
        truth, relations, state_count, tried = truth_table(base)
        result = {"meeting pattern": name, "knots": len(knots), "distinctions": base.n,
                  "allowed states": state_count, "faithful": diagnostics["faithful"],
                  "reader and truth table agree on pairs, first bonds and first exclusions": recovered == truth,
                  "reader and truth table agree with stored pairs": all(
                      sorted([list(p) for p in truth if p in tried[d]]) == reported[0] == reported[1]
                      for d, reported in [(3, stored["three-step shortcuts (reader, truth table)"]),
                                          (4, stored["four-step shortcuts (reader, truth table)"])]),
                  "by steps": {str(d): {"pairs": len(tried[d]), "shortcuts": [p for p in truth if p in tried[d]]}
                               for d in STEPS}}
        if name.startswith("ten-knot"):
            bond, bits = truth[(3, 15)]
            result["pair 3 and 15"] = {"steps apart": next(d for d in STEPS if (3, 15) in tried[d]),
                                       "first short bond": bond, "first excluded pattern": bits,
                                       "allowed rows on its bond": len(relations[base.indices(bond)])}
        results.append(result)
    return results


def truth_table(base):
    states = {bits for bits in product((0, 1), repeat=base.n)
              if all(0 < sum(bits[v] for v in knot) < 3 for knot in base.knots)}
    distances = np.full((base.n, base.n), base.n + 1, dtype=int)
    np.fill_diagonal(distances, 0)
    for knot in base.knots:
        for a, b in combinations(knot, 2):
            distances[a, b] = distances[b, a] = 1
    for mid in range(base.n):
        distances = np.minimum(distances, distances[:, mid, None] + distances[None, mid, :])

    relations = {}

    def shadow(members):
        if members not in relations:
            relations[members] = {tuple(bits[v] for v in members) for bits in states}
        return relations[members]

    def bond(members):
        width = len(members)
        return 0 < len(shadow(members)) < (1 << width) and all(
            len(shadow(subset)) == (1 << (width - 1)) for subset in combinations(members, width - 1)
        )

    tried = {d: set() for d in STEPS}
    first = {}
    for pair in combinations(range(base.n), 2):
        d = int(distances[pair])
        if d not in tried:
            continue
        label = base.labels(pair)
        tried[d].add(label)
        other = [v for v in range(base.n) if v not in pair]
        next_bond = next((pair + extra for width in range(d) for extra in combinations(other, width)
                          if bond(pair + extra)), None)
        if next_bond is not None:
            exclusion = next(bits for bits in BITS[len(next_bond)] if bits not in shadow(next_bond))
            first[label] = (base.labels(next_bond), exclusion)
    return first, relations, len(states), tried


def first_refusal_pairs(archive):
    transitions = Counter()
    shortened = []
    for row in archive:
        refusals = row[KINDS[0]]["ruler refusals"]
        for refusal, core in zip(refusals, row["refusal cores"], strict=True):
            added = refusal["knot"]
            bond = refusal["shortcut"]
            assert bond == core["bond"]
            pair = bond[:2]
            after = MeetingPattern(refusal["candidate"])
            d_new = int(after.distance[after.indices(pair)])
            before = MeetingPattern([t for t in refusal["candidate"] if t != added])
            d_old = int(before.distance[before.indices(pair)]) if set(pair) <= set(before.names) else "fresh endpoint"
            transitions[f"{d_old} to {d_new}"] += 1
            if (d_old, d_new) == (4, 3):
                assert set(bond) <= set(before.names)
                with Solver(name=SOLVER, bootstrap_with=before.clauses) as solver:
                    old_projection = projected_rows(solver, before.indices(bond))
                shortened.append({"closing bias": row["bias"], "seed": row["seed"],
                                  "knots in candidate": len(after.knots), "added knot": added, "recorded bond": bond,
                                  "rows allowed on this set before proposal": len(old_projection),
                                  "recorded excluded row already excluded": tuple(core["excluded"]) not in old_projection,
                                  "recorded core includes added knot": added in core["core"]})
    return {"step transitions for the stored first shortcut pair": dict(sorted(transitions.items())),
            "full prior projections for pairs shortened from four to three": shortened}


def aggregate(results):
    output = {}
    for kind in KINDS:
        group = [r for r in results if r["kind"] == kind]
        samples = [r["gate (iii)"] for r in group if "gate (iii)" in r]
        sampled_pairs = [p for s in samples for p in s["reconstructed sample"]]
        output[kind] = {
            "bases": len(group), "bases grown past four knots": sum(r["knots"] > 4 for r in group),
            "faithful bases recovered": sum(r["faithful"] for r in group),
            "faithfulness disagreements": sum(r["faithful"] != r["archived faithful at end"] for r in group),
            "distinct meeting patterns computed": sum(not r["reused identical meeting pattern"] for r in group),
            "gate (iii)": {"bases with a stored aggregate verdict": len(samples),
                            "stored passing aggregate verdicts": sum(s["stored aggregate verdict at replayed count"] is True
                                                                    for s in samples),
                            "sampled shortcut pairs": sum(p["stored shortcut"] for p in sampled_pairs),
                            "sampled other pairs": sum(not p["stored shortcut"] for p in sampled_pairs),
                            "sampled verdict disagreements": sum(p["stored shortcut"] != p["recovered shortcut"]
                                                                 for p in sampled_pairs)},
            "by steps": {},
        }
        for d in STEPS:
            readings = [(r, r["by steps"][str(d)]) for r in group]
            top = max((rd["shortcuts recovered"] for _, rd in readings), default=0)
            output[kind]["by steps"][str(d)] = {
                "pairs recovered": sum(rd["pair count recovered"] for _, rd in readings),
                "pairs stored": sum(rd["pair count stored"] or 0 for _, rd in readings),
                "shortcuts recovered": sum(rd["shortcuts recovered"] for _, rd in readings),
                "shortcuts stored": sum(rd["shortcuts stored"] or 0 for _, rd in readings),
                "bases with a pair count disagreement": sum(rd["pair count stored"] is not None and
                                                            rd["pair count stored"] != rd["pair count recovered"] for _, rd in readings),
                "bases without a stored reading with any recovered target pair": sum(
                    rd["pair count stored"] is None and rd["pair count recovered"] > 0 for _, rd in readings),
                "shortcut pair disagreements": sum(len(rd["shortcuts only in replay"]) + len(rd["shortcuts only in archive"])
                                                   for _, rd in readings),
                "first bond disagreements": sum(len(rd["first bond disagreements"]) for _, rd in readings),
                "first exclusions compared": sum(rd.get("first excluded patterns compared", 0) for _, rd in readings),
                "first exclusion disagreements": sum(len(rd.get("first exclusion disagreements", [])) for _, rd in readings),
                "core bond disagreements": sum(len(rd.get("core bond disagreements", [])) for _, rd in readings),
                "most shortcuts on one base": top,
                "bases at the maximum when positive": [[r["closing bias"], r["seed"]] for r, rd in readings
                                                        if top and rd["shortcuts recovered"] == top],
            }
    return output


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--case", action="append", metavar="BIAS,SEED,KIND",
                        help="read only this case (kept or free), repeatable")
    parser.add_argument("--write", action="store_true", help="write the replay results")
    args = parser.parse_args()
    started = perf_counter()
    selected = None
    if args.case:
        selected = set()
        for case in args.case:
            bias, seed, kind = case.split(",")
            selected.add((float(bias), int(seed), dict(kept=KINDS[0], free=KINDS[1])[kind]))
    with gzip_open(HERE.parent / "results.json.gz", "rt") as source:
        archive = json.load(source)
    results = []
    for row in sorted(archive, key=lambda r: (r["bias"], r["seed"])):
        for kind in KINDS:
            if selected is not None and (row["bias"], row["seed"], kind) not in selected:
                continue
            start = perf_counter()
            result = stored_comparison(row, kind)
            results.append(result)
            print(row["bias"], row["seed"], kind, result["faithful"],
                  [(d, v["shortcuts recovered"]) for d, v in result["by steps"].items()],
                  result["projection SAT calls"], f"{perf_counter() - start:.2f}s", flush=True)
    totals = aggregate(results)
    print(json.dumps(totals, indent=2))
    if args.write:
        assert selected is None
        output = {
            "archive": "../results.json.gz",
            "method": "Enumerate sets of distinctions in increasing size and then lexicographic order. A complete allowed state witnesses extension. Every potentially missing row is decided by satisfiability up to global complementation. K2 uses the exact results at the preceding size. Each first bond is checked against its exact projection.",
            "weighting": "One vote per unordered pair per base. Reuse an exact reading when the archived knots are identical, with a vote for each archived base.",
            "gate (iii) limit": "The archive stores the aggregate verdict and sample size, without the original sampled pair identities or the short-cause reader's per-pair values. Reconstruct the ordered strata and seed from the gate algorithm and check the regenerated sample against the exact replay.",
            "totals": totals,
            "truth table controls": hand_checks(),
            "hand item 3": first_refusal_pairs(archive),
            "bases": results,
            "measured runtime seconds": round(perf_counter() - started, 2),
            "measured peak resident KiB": getrusage(RUSAGE_SELF).ru_maxrss,
        }
        (HERE / "shortcut_replay.json").write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    main()
