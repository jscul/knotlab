"""Rebuild the joined towers from words, compare projections and press the identification claims."""
import argparse
import itertools as it
import json
import random
import resource
import time
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
RAW = HERE.parent / "out"
BASE = {"P6": ((0, 1), (1, 2), (2, 0)), "S6": ((0, 1), (0, 1), (0, 2))}
ROLE = "roles (A group, B group)"


@cache
def tower(pattern, h):
    addresses = list(it.product(range(3), repeat=h))
    names = {address: n for n, address in enumerate(addresses)}
    side = len(addresses)
    return tuple((p, side + p, 2 * side + names[q])
                 for p, word in enumerate(addresses)
                 for q in it.product(*(BASE[pattern][digit] for digit in word)))


def place_map(h, kind, seed):
    n = 3**h
    rng = random.Random(seed)
    if kind == "identity":
        return tuple(range(n))
    if kind == "random":
        return tuple(rng.sample(range(n), n))
    if kind == "transpose":
        assert h == 2
        return tuple(3 * (i % 3) + i // 3 for i in range(9))
    assert kind == "tree"
    # The recorded seeds visit each branch's children before choosing its renaming.
    def read_tree(depth):
        if depth == h:
            return (0,)
        subs = [read_tree(depth + 1) for _ in range(3)]
        blocks = rng.sample(range(3), 3)
        return tuple(block * len(sub) + leaf for block, sub in zip(blocks, subs) for leaf in sub)
    return read_tree(0)


def identify(h, roles, maps):
    n = 3**h
    ids = tuple(range(1, 3 * n + 1))
    next_var = 3 * n + 1
    mapped = {}
    for (left, right), phi in zip(roles, maps):
        for j, i in enumerate(phi):
            mapped[right * n + j] = ids[left * n + i]
    right_leaves = []
    for i in range(3 * n):
        if i not in mapped:
            mapped[i] = next_var
            next_var += 1
        right_leaves.append(mapped[i])
    colour_match = {b: a for a, b in roles}
    free_left = (g for g in range(3) if g not in colour_match.values())
    for b in range(3):
        if b not in colour_match:
            colour_match[b] = next(free_left)
    colours = {v: i // n for i, v in enumerate(ids)}
    colours.update({v: colour_match[i // n] for i, v in enumerate(right_leaves)})
    return (ids, tuple(right_leaves)), colours


def nae(law):
    return [list(law), [-v for v in law]]


def tripartite_extras(laws, colours, solver):
    """A missing pair cooccurrence has an all-zero witness by group constants (Take-up, Lemma 3a)."""
    held = {tuple(sorted(law, key=colours.__getitem__)) for law in laws}
    right_of_left, right_of_middle = defaultdict(set), defaultdict(set)
    pairs = set()
    for a, b, c in held:
        pairs.add((a, b))
        right_of_left[a].add(c)
        right_of_middle[b].add(c)
    return [(a, b, c) for a, b in sorted(pairs)
            for c in sorted(right_of_left[a] & right_of_middle[b])
            if (a, b, c) not in held and not solver.solve([-a, -b, -c])]


def signed(word, variables):
    return [(v if bit else -v) for bit, v in zip(word, variables)]


@cache
def words(pattern, level):
    # Take every assignment on the measured tower of height zero or one.
    if level == 0:
        return tuple(w for w in it.product((0, 1), repeat=3) if len(set(w)) > 1)
    assert level == 1
    return tuple(w for w in it.product((0, 1), repeat=9)
                 if all(len({w[a], w[b], w[c]}) > 1 for a, b, c in tower(pattern, 1)))


def projected_clauses(laws, visible):
    """Eliminate the third group. Two all-equal visible pairs of opposite values at one hidden slot conflict."""
    at = defaultdict(list)
    for law in laws:
        one = [v for v in law if v not in visible]
        assert len(one) == 1
        at[one[0]].append(tuple(v for v in law if v in visible))
    clauses = set()
    for pairs in at.values():
        for neg, pos in it.product(pairs, repeat=2):
            if set(neg).isdisjoint(pos):
                clauses.add(tuple(sorted((-neg[0], -neg[1], pos[0], pos[1]))))
    return clauses


def restricts(first, second):
    """Is some word satisfying second forbidden by first? Clauses concern only the shared distinctions."""
    with Solver(bootstrap_with=second) as solver:
        for clause in sorted(first - second):
            if solver.solve([-literal for literal in clause]):
                return True
    return False


@cache
def base_projection(pat, roles, maps):
    leaves = [3 * role + phi.index(i) for role, phi in zip(roles, maps) for i in range(3)]
    return {tuple(w[i] for i in leaves) for w in words(pat, 1)}


def all_base_identifications(pattern_pairs):
    """Independent truth tables for each role matching with arbitrary bijections on each shared group."""
    identity = (0, 1, 2)
    pattern_pairs = tuple(pattern_pairs)
    permutations = tuple(it.permutations(identity))
    directions = defaultdict(Counter)
    for count in (1, 2):
        for pa, pb in pattern_pairs:
            for left, right in it.product(it.combinations(identity, count), it.permutations(identity, count)):
                left_words = base_projection(pa, left, (identity,) * count)
                for maps in it.product(permutations, repeat=count):
                    right_words = base_projection(pb, right, maps)
                    observed = (bool(right_words - left_words), bool(left_words - right_words))
                    if count == 1:
                        assert observed == (False, False)
                    else:
                        left_paired = set(left) == {0, 1}
                        right_paired = set(right) == {0, 1}
                        different_matching = left_paired and right_paired and maps[0] != maps[1]
                        assert observed == ((left_paired and not right_paired) or different_matching,
                                            (right_paired and not left_paired) or different_matching)
                    directions[str(count)]["".join(str(int(b)) for b in observed)] += 1
    return dict(directions)


class Joined:
    def __init__(self, h, patterns, roles, maps):
        self.h = h
        self.patterns = patterns
        self.roles = roles
        self.leaves, self.colours = identify(h, roles, maps)
        self.by_tower = [[tuple(ids[v] for v in law) for law in tower(pat, h)]
                         for pat, ids in zip(patterns, self.leaves)]
        self.laws = self.by_tower[0] + self.by_tower[1]
        assert all(len({self.colours[v] for v in law}) == 3 for law in self.laws)
        last = max(self.colours)
        circuits = []
        self.readings = []
        for leaves in self.leaves:
            layers = [leaves]
            while len(layers[-1]) > 3:
                prev = layers[-1]
                current = []
                for i in range(0, len(prev), 3):
                    last += 1
                    current.append(last)
                    for bits in it.product((0, 1), repeat=3):
                        clause = [-v for v in signed(bits, prev[i:i + 3])]
                        clause.append(last if sum(bits) >= 2 else -last)
                        circuits.append(clause)
                layers.append(tuple(current))
            self.readings.append(layers[::-1])
        self.no_laws = Solver(bootstrap_with=circuits)
        self.joint = Solver(bootstrap_with=circuits + [c for law in self.laws for c in nae(law)])
        switches = list(range(last + 1, last + 1 + len(self.laws)))
        by_name = [c + [-switch] for law, switch in zip(self.laws, switches) for c in nae(law)]
        self.deletions = Solver(bootstrap_with=circuits + by_name)
        self.switches = switches

    def close(self):
        for solver in (self.deletions, self.joint, self.no_laws):
            solver.delete()

    def individual_checks(self):
        tops = [layers[0] for layers in self.readings]
        half = len(self.laws) // 2
        lone_bounds = [not self.deletions.solve(self.switches[i*half:(i+1)*half] + [-v for v in top])
                       for i, top in enumerate(tops)]
        need = [0, 0]
        for j in range(len(self.laws)):
            i = int(j >= half)
            if self.deletions.solve(self.switches[:j] + self.switches[j+1:] + [-v for v in tops[i]]):
                need[i] += 1
        if min(need) == half:
            # Each top witness also breaks the missing law since the full tower bounds its top.
            assert all(lone_bounds)
            implied = 0
        else:
            implied = sum(not self.deletions.solve(self.switches[:j] + self.switches[j+1:] +
                                                   [-v for v in law]) for j, law in enumerate(self.laws))
        if len(self.roles) == 2:
            shared = set(self.leaves[0]).intersection(self.leaves[1])
            p, q = [projected_clauses(laws, shared) for laws in self.by_tower]
            restrictions = (restricts(p, q), restricts(q, p))
        else:
            # For any shared word, opposite constants on the private groups complete either tower.
            restrictions = (False, False)
        return {"distinctions": len(self.colours), "knots": len(self.laws),
                "joint stage faithful": not tripartite_extras(self.laws, self.colours, self.joint),
                "laws implied by the others": implied,
                "A restricts B": restrictions[0], "B restricts A": restrictions[1],
                "A laws needed at A top": need[0], "B laws needed at B top": need[1],
                "B laws needed at A top": 0 if lone_bounds[0] else None,
                "A laws needed at B top": 0 if lone_bounds[1] else None}

    def layer(self, level):
        groups = [[role[i] for role in self.roles] for i in range(2)]
        read = [layers[level] for layers in self.readings]
        width = 3**level
        pos = [[k for g in roles for k in range(g * width, (g + 1) * width)] for roles in groups]
        shared_reads = [read[i][p] for i in range(2) for p in pos[i]]
        allowed_pairs = {bits for bits in it.product((0, 1), repeat=len(shared_reads))
                         if self.no_laws.solve(signed(bits, shared_reads))}
        wa, wb = (words(pat, level) for pat in self.patterns)
        classes = []
        for i, ws in enumerate((wa, wb)):
            by_shared = defaultdict(list)
            for w in ws:
                by_shared[tuple(w[j] for j in pos[i])].append(signed(w, read[i]))
            classes.append(by_shared)
        l = len(pos[0])
        F = sum(len(classes[0][bits[:l]]) * len(classes[1][bits[l:]]) for bits in allowed_pairs)
        # Whole complement preserves all readings. Check exactly one word of each complementary pair.
        count = 2 * sum(self.joint.solve(a + b) for bits in allowed_pairs
                        for a in classes[0][bits[:l]] if a[0] < 0
                        for b in classes[1][bits[l:]])
        return {"readings": list(map(len, read)), "W_A": len(wa), "W_B": len(wb), "W_AB": count, "F": F,
                "product W_A x W_B": len(wa)*len(wb), "shared readings words J": len(allowed_pairs),
                "only the shared readings cross (W_AB = F)": count == F}


def key(row):
    return (row["h"], tuple(row.get("patterns", ["P6", "P6"])), tuple(map(tuple, row[ROLE])),
            row["phi"], row["seed"])


def run_row(row):
    h, pats, roles, kind, seed = key(row)
    maps = tuple(place_map(h, kind, seed) for _ in roles)
    J = Joined(h, pats, roles, maps)
    try:
        results = J.individual_checks()
        results["top"] = J.layer(0)
        results["below the top"] = J.layer(1)
        return results
    finally:
        J.close()


def checks_off_grid():
    J = Joined(2, ("P6", "P6"), ((2, 2),), (place_map(2, "transpose", 0),))
    try:
        top = J.layer(0)
        below = J.layer(1)
        c = (1, 1, 0, 1, 0, 1, 0, 0, 0)
        shared = J.leaves[0][-9:]
        left_read, right_read = [layers[0][2] for layers in J.readings]
        assert J.joint.solve(signed(c, shared) + [left_read, -right_read])
        assert not J.joint.solve([-v for v in J.readings[0][0][:2]] + [-right_read])
        assert (top["W_AB"], top["F"]) == (26, 36)
    finally:
        J.close()
    # AB on AB with the B positions transposed between 0 and 1.
    J = Joined(1, ("P6", "P6"), ((0, 0), (1, 1)), ((0, 1, 2), (1, 0, 2)))
    try:
        shared = set(J.leaves[0]).intersection(J.leaves[1])
        p, q = [projected_clauses(laws, shared) for laws in J.by_tower]
        directions = [restricts(p, q), restricts(q, p)]
        witness = (0, 1, 0, 1, 0, 1)
        lits = signed(witness, J.leaves[0][:6])
        assert J.deletions.solve(J.switches[:6] + lits) and not J.deletions.solve(J.switches[6:] + lits)
        assert directions == [True, True]
    finally:
        J.close()
    # The partly nonconstant C blocks satisfy every law while their upper A,B readings agree.
    a = (0, 0, 1, 0, 0, 0, 0, 0, 0)
    b = (0, 1, 0, 1, 1, 1, 1, 1, 1)
    c_partial = (1, 1, 0, 1, 1, 0, 1, 1, 1)
    w = a + b + c_partial
    assert all(len({w[j] for j in law}) > 1 for law in tower("P6", 2))
    assert sum(a[:3]) < 2 and sum(b[:3]) < 2
    # Neither constant private A word admits the following visible B,C words.
    b_c = (0, 1, 0, 0, 1, 0)
    constant_completions = [v for v in (0, 1) if (v, v, v) + b_c in words("P6", 1)]
    assert not constant_completions and (1, 0, 1) + b_c in words("P6", 1)
    held = [(1, 4, 7), (2, 4, 8), (2, 5, 7), (1, 5, 8)]
    colours = {v: (v - 1) // 3 for law in held for v in law}
    with Solver(bootstrap_with=[cl for law in held for cl in nae(law)]) as test:
        extras = tripartite_extras(held, colours, test)
    assert (2, 4, 7) in extras
    return {"different_blocks_at_top": {"height": 2, "shared_role_both": "C", "map": "reverse the two letters",
                                         "shared_word": c, "shared_top_readings": [1, 0], "top": top, "below": below},
            "two_distinct_position_maps": {"roles": "AB on AB, A fixed, first two B positions exchanged",
                                          "both_directions_restrict": directions, "left_AB_only": witness},
            "minority_member_allowed": {"height": 2, "A": a, "B": b, "C": c_partial},
            "constant_completion_fails": {"height": 1, "visible_BC": b_c, "completing_A": [1, 0, 1]},
            "gate_control": {"held": held, "extra_constrained_triples": extras}}


def run(pilot):
    rows = [json.loads(s) for f in ("b_grid.jsonl", "b_patterns.jsonl") for s in (RAW/f).read_text().splitlines()]
    keys = [key(r) for r in rows]
    assert len(set(keys)) == len(keys)
    if pilot:
        # Same algorithms, caps and process configuration as the census.
        probes = {(3, ("P6", "P6"), ((2, 2),), "random", 0),
                  (3, ("P6", "P6"), ((2, 2),), "identity", 0),
                  (2, ("P6", "P6"), ((2, 2),), "random", 0),
                  (2, ("S6", "S6"), ((2, 2),), "identity", 0),
                  (2, ("P6", "S6"), ((0, 0), (1, 1)), "identity", 0),
                  (1, ("S6", "P6"), ((0, 1), (1, 2)), "identity", 0),
                  (1, ("S6", "P6"), ((0, 1),), "identity", 0)}
        rows = [r for r in rows if key(r) in probes]
    summary = Counter()
    samples, mismatches, restrict_rows = [], [], defaultdict(Counter)
    same_counts = defaultdict(set)
    per_height = defaultdict(Counter)
    direct, per_seconds = Counter(), Counter()
    overall_start = time.perf_counter()
    for row in rows:
        start = time.perf_counter()
        h, pats, roles, kind, seed = key(row)
        got = run_row(row)
        cat = "two groups" if len(roles) == 2 else ("different blocks" if kind == "random" else "same blocks")
        for field, value in got.items():
            if h == 1 and field == "below the top":
                assert field not in row
                continue
            if value != row[field]:
                mismatches.append([key(row), field, row[field], value])
        if "joint stage faithful (registered reader)" in row:
            if row["joint stage faithful (registered reader)"] != got["joint stage faithful"]:
                mismatches.append([key(row), "registered gate", row["joint stage faithful (registered reader)"],
                                   got["joint stage faithful"]])
            summary["with archived registered-gate result"] += 1
        summary[cat] += 1
        per_height[h][cat] += 1
        phase = " / ".join((str(h), cat))
        per_seconds[phase] += time.perf_counter() - start
        direct["joint laws at top"] += 1
        direct["compared one layer below" if h >= 2 else "additional leaf readings at height one"] += 1
        if h == 1:
            summary["height one, equality at leaf readings"] += got["below the top"]["W_AB"] == got["below the top"]["F"]
        if len(roles) == 2:
            restrict_rows["/".join(pats) + " h" + str(h)][str(int(got["A restricts B"])) +
                                                            str(int(got["B restricts A"]))] += 1
        if cat == "different blocks":
            lo = got["below the top"]
            summary["different blocks, top equals full product"] += got["top"]["W_AB"] == 36
            summary["different blocks, equality below top"] += lo["W_AB"] == lo["F"]
            if lo["W_AB"] < lo["F"]:
                summary["different blocks, deficit below top with C shared"] += any(2 in pair for pair in roles)
        if len(roles) == 1 and h >= 2 and kind == "identity":
            role = "".join("ABC"[r] for r in roles[0])
            same_counts["/".join(pats) + " " + role].add(got["below the top"]["W_AB"])
        if pilot or (cat == "different blocks" or (h >= 2 and kind == "identity" and
                                                    roles[0] in ((0, 0), (0, 2), (2, 2)))):
            samples.append({"h": h, "patterns": pats, "roles": roles, "identification": kind, "seed": seed,
                            "top": [got["top"]["W_AB"], got["top"]["F"]],
                            "below": [got["below the top"]["W_AB"], got["below the top"]["F"]]})
    fibres = {}
    for pat in BASE:
        fibres[pat] = {role: {"".join(map(str, w)): n for w, n in sorted(Counter(
            s[3 * i:3 * i + 3] for s in words(pat, 1)).items())} for i, role in enumerate("ABC")}
    before_truth_tables = time.perf_counter()
    all_base = all_base_identifications([("P6", "P6")] if pilot else it.product(BASE, repeat=2))
    base_seconds = time.perf_counter() - before_truth_tables
    return {"rows": len(rows), "counts": summary, "mismatches": mismatches, "projections": direct,
            "by_height": per_height, "two_shared_restriction": restrict_rows, "height_one_fibres": fibres,
            "exhaustive_base_bijections": {"directions_by_number_shared": all_base, "seconds": base_seconds},
            "matching_block_counts": {k: sorted(v) for k, v in same_counts.items()},
            "selected_projections": samples, "off_grid": checks_off_grid(),
            "method": "The joined laws and recursive majority are rebuilt from letters. Every measured projection "
                      "uses the complete joined laws. Complement symmetry pairs the queries. For matching "
                      "blocks there is also a constant lift for every compatible pair. Held-pair incidence rules out "
                      "extra triples missing a pair. All remaining candidates are decided on the joined laws. "
                      "For two shared groups, elimination of the private group gives exact projections; the "
                      "two directions of containment are checked separately.",
            "seconds_by_height_and_identification": per_seconds, "seconds": time.perf_counter()-overall_start,
            "peak_resident_KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    result = run(True)
    if args.pilot:
        print(json.dumps({k: result[k] for k in ("rows", "mismatches", "seconds_by_height_and_identification",
                                                  "seconds", "peak_resident_KiB")}, indent=2))
    else:
        pilot = result
        result = run(False)
        pilot_times = pilot["seconds_by_height_and_identification"]
        result["pilot"] = {"rows": pilot["rows"], "seconds": pilot["seconds"], "timed_parts": pilot_times,
                           "projected_seconds_by_part": {
                               f"{h} / {kind}": n * pilot_times[f"{h} / {kind}"]
                               for h, entries in result["by_height"].items() for kind, n in entries.items()}}
        (HERE / "shared_counts.json").write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({k: result[k] for k in ("rows", "counts", "mismatches", "projections",
                                                  "seconds", "peak_resident_KiB")}, indent=2))
