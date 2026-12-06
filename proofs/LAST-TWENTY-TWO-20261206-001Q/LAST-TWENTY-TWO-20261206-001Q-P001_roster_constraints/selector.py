"""Seek finite contradictions on retained lower rows, without traversing removal histories."""

from argparse import ArgumentParser
from collections import defaultdict
from dataclasses import dataclass
from gzip import compress, decompress
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
from subprocess import check_output
import sys
from time import perf_counter, process_time

from pysat.solvers import Cadical195, Glucose4, Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = "LAST-TWENTY-TWO-20261206-001Q"
OLD = "ALTERNATE-THINNINGS-20261206-001"
SIXTEEN = "SIXTEEN-CAUSES-20261206-001A"
OLD_CODE = ROOT / "experiments" / (OLD + "A") / (OLD + "A-E001_different_orders")
PROJECTION_CODE = ROOT / "experiments" / SIXTEEN / (SIXTEEN + "-E001_sixteen_roles")
ARCHIVE = ROOT / "research" / OLD / "next"
COVERAGE = ARCHIVE / "coverage.json"
COVERAGE_SHA256 = "ebe4cdc87ce2b22736522701ff98aab11ac82cd9eb74c5132d80a6ae983a0761"
ITERATIONS = 384
SOFT_SECONDS = 120
MASTER_CONFLICTS = 50_000
CHECK_WORDS = 1 << 12
FIXED_HASH_WORDS = 16


sys.path.insert(0, str(OLD_CODE))
sys.path.insert(0, str(PROJECTION_CODE))
try:
    from frames import prior_frame
    from thinner import input_upper
    from original_projection import Limits, OriginalScreen
finally:
    sys.path.remove(str(PROJECTION_CODE))
    sys.path.remove(str(OLD_CODE))


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def digest(data):
    return sha256(json.dumps(data, separators=(",", ":"), allow_nan=False).encode("ascii")).hexdigest()


def read(path):
    blob = Path(path).read_bytes()
    return json.loads(decompress(blob) if Path(path).suffix == ".gz" else blob)


def write(path, data):
    blob = (json.dumps(data, indent=2, allow_nan=False) + "\n").encode("ascii")
    if path.suffix == ".gz":
        blob = compress(blob, mtime=0)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as output:
        output.write(blob)
    return sha256(blob).hexdigest()


def literal(v, bit):
    return v if bit else -v


@dataclass(frozen=True)
class System:
    n: int
    raw: tuple
    upper: tuple
    rank: int | str
    axes: tuple
    protected: tuple
    sources: tuple
    historical_word: tuple = ()

    @classmethod
    def from_case(cls, frame, upper, case):
        sources = sorted({(tuple(sorted((*leaf.signed_public, (f.measured, 1), (f.hidden, 0)))), f.payer)
                          for role in (case.left, case.right) for parent in role.past_parents
                          for leaf in parent.leaves for f in leaf.feeds})
        assert len(case.required_raw_positions) == 16 and all(len(pins) == len(dict(pins)) == 4 for pins, _ in sources)
        return cls(81, frame.raw, upper, case.structural_rank, tuple(case.physical_axes),
                   tuple(sorted(case.required_raw_positions)), tuple(sources),
                   tuple((frame.original_index_to_physical[v], bit)
                         for v, bit in case.old_lower_certificate.get("forbidden_pins", ())))

    @property
    def row_masks(self):
        return [sum(1 << v for v in row) for row in self.raw]

    @property
    def direct(self):
        visible = set(self.axes)
        return {i for i, row in enumerate(self.raw, 1) if visible.issuperset(row)}

    @property
    def conflicts(self):
        visible = set(self.axes)
        partial = defaultdict(list)
        for i, row in enumerate(self.raw, 1):
            outside = set(row) - visible
            if len(outside) == 1:
                hidden, = outside
                partial[hidden].append((i, set(row) & visible))
        conflicts = []
        for hidden, group in partial.items():
            for (i, x), (j, y) in combinations(group, 2):
                if not x.isdisjoint(y):
                    continue
                pins = {**dict.fromkeys(x, 0), **dict.fromkeys(y, 1)}
                assert all(len({(pins | {hidden: value})[v] for v in self.raw[i-1]}) == 1
                           or len({(pins | {hidden: value})[v] for v in self.raw[j-1]}) == 1 for value in (0, 1))
                conflicts.append((i, j))
        return tuple(sorted(conflicts))


def basis(system):
    clauses = [(c,) for c in system.protected]
    clauses.extend((-r,) for r in sorted(system.direct))
    clauses.extend((-i, -j) for i, j in system.conflicts)
    for name in system.axes:
        clauses.append(tuple(i for i, row in enumerate(system.raw, 1) if name in row))
    for payer in sorted({tuple(pair) for _, pair in system.sources}):
        donors = tuple(i for i, row in enumerate(system.raw, 1) if all(v in row for v in payer))
        clauses.append(donors)
        for cut in system.protected:
            if cut in donors:
                clauses.append(tuple(i for i in donors if i != cut))
    return list(dict.fromkeys(clauses))


def seed_words(system):
    count = len(system.axes)
    initial = [0, *(1 << i for i in range(1, count))]
    mask = (1 << count) - 1
    if system.historical_word and set(v for v, _ in system.historical_word) <= set(system.axes):
        old = dict(system.historical_word)
        initial.append(sum(old.get(v, 0) << i for i, v in enumerate(system.axes)))
    for j in range(FIXED_HASH_WORDS):
        label = f"{TICKET}|sampled-original-word|{j}".encode("ascii")
        initial.append(int.from_bytes(sha256(label).digest(), "big") & mask)
    return tuple(dict.fromkeys(word ^ mask if word & 1 else word for word in initial))


def nae(variables):
    v = tuple(variables)
    return v, tuple(-p for p in v)


def word_clauses(system, word, offset):
    """A full E word must have a completion obeying the retained lower and all its required implications."""
    for index, row in enumerate(system.raw, 1):
        for lits in nae(offset + v + 1 for v in row):
            yield -index, *lits
    for coarse in sorted(set(v for knot in system.upper for v in knot)):
        flag = offset + system.n + coarse + 1
        for a, b in combinations((offset + 3 * coarse + j + 1 for j in range(3)), 2):
            yield -a, -b, flag
            yield a, b, -flag
    for knot in system.upper:
        yield from nae(offset + system.n + v + 1 for v in knot)
    for pins, _ in system.sources:
        for flip in (0, 1):
            yield tuple(-literal(offset + v + 1, b ^ flip) for v, b in pins)
    for i, v in enumerate(system.axes):
        yield (literal(offset + v + 1, (word >> i) & 1),)


def bad_patterns(system):
    return [("coarse", row) for row in system.upper] + [("source", pins) for pins in sorted({p for p, _ in system.sources})]


def misses(state, kind, requirement):
    if kind == "source":
        return all(((state >> v) & 1) == b for v, b in requirement)
    assert kind == "coarse"
    return all(((state >> (3 * n)) & 7).bit_count() <= 1 for n in requirement)


def violators(state, row_masks):
    return {i for i, row in enumerate(row_masks, 1) if (state & row) in (0, row)}


class Counterexample:
    def __init__(self, system):
        self.system = system
        self.row_masks = system.row_masks
        self.patterns = bad_patterns(system)
        n = system.n
        encoded = [(-n-i, *lits) for i, row in enumerate(system.raw, 1) for lits in nae(v+1 for v in row)]
        first = n + len(system.raw) + 1
        for flag, (kind, values) in enumerate(self.patterns, first):
            if kind == "source":
                encoded.extend((-flag, literal(v+1, b)) for v, b in values)
            else:
                encoded.extend((-flag, -a, -b) for coarse in values
                               for a, b in combinations(range(3*coarse+1, 3*coarse+4), 2))
        if self.patterns:
            encoded.append(tuple(range(first, first+len(self.patterns))))
        self.oracle = Cadical195(bootstrap_with=encoded)
        self.queries = 0

    def query(self, kept):
        if not self.patterns:
            return None
        self.queries += 1
        if not self.oracle.solve(assumptions=[self.system.n+i for i in sorted(kept)]):
            return None
        return sum(1 << (lit-1) for lit in self.oracle.get_model() if 1 <= lit <= self.system.n)

    def check(self, kept):
        kept = set(kept)
        state = self.query(kept)
        if state is None:
            return None
        rejected = set()
        while (untested := violators(state, self.row_masks) - rejected):
            row = min(untested)
            revised = self.query(kept | {row})
            if revised is None:
                rejected.add(row)
            else:
                kept.add(row)
                state = revised
        constrained = violators(state, self.row_masks)
        assert constrained == rejected
        kind, values = next((kind, req) for kind, req in self.patterns if misses(state, kind, req))
        return {"kind": kind, "violation": values, "state_hex": hex(state), "retain_one": sorted(constrained)}

    def close(self):
        self.oracle.delete()


class Master:
    def __init__(self, system):
        self.system = system
        self.clauses = basis(system)
        self.master = Glucose4(bootstrap_with=self.clauses)
        self.word_offsets = {}
        self.word_stride = system.n + 1 + max((v for knot in system.upper for v in knot), default=-1)
        self.events = []
        self.masks = system.row_masks
        self.direct = system.direct
        self.conflicts = defaultdict(set)
        for i, j in system.conflicts:
            self.conflicts[i].add(j)
            self.conflicts[j].add(i)

    def add(self, clause):
        self.clauses.append(clause)
        self.master.add_clause(clause)

    def add_word(self, word):
        assert word not in self.word_offsets and word & 1 == 0
        offset = len(self.system.raw) + self.word_stride * len(self.word_offsets)
        self.word_offsets[word] = offset
        for clause in word_clauses(self.system, word, offset):
            self.add(clause)
        self.events.append({"word": word})

    def solve(self):
        ids = range(1, 1+len(self.masks))
        self.master.set_phases(list(ids))
        self.master.conf_budget(MASTER_CONFLICTS)
        answer = self.master.solve_limited()
        if answer is not True:
            return answer, None
        positive = {v for v in self.master.get_model() if v > 0}
        kept = {i for i in ids if i in positive}
        forbidden = self.direct.copy()
        for offset in self.word_offsets.values():
            state = sum(1 << i for i in range(self.system.n) if offset+i+1 in positive)
            forbidden.update(violators(state, self.masks))
        assert not (kept & forbidden)
        for i in ids:
            if i not in kept and i not in forbidden and not (self.conflicts[i] & kept):
                kept.add(i)
        return True, tuple(sorted(kept))

    def add_counterexample(self, counterexample):
        self.add(tuple(counterexample["retain_one"]))
        self.events.append({"counterexample": counterexample})

    def close(self):
        self.master.delete()


def projection(system, selected):
    rows = tuple(system.raw[i-1] for i in selected)
    with OriginalScreen(rows, Limits(exact_words=CHECK_WORDS)) as check:
        return check.check(sum(1 << v for v in system.axes))


def projection_word(system, result):
    word = sum(int(b) << i for i, b in enumerate(result["full_missing_word"]))
    return word ^ ((1 << len(system.axes)) - 1) if word & 1 else word


def proof_sequence(clauses):
    """Get a deletion-free RUP sequence from an unassumed static contradiction."""
    with Glucose4(bootstrap_with=clauses, with_proof=True) as p:
        p.conf_budget(MASTER_CONFLICTS * 4)
        if p.solve_limited() is not False:
            return None
        lines = p.get_proof() or []
    additions = []
    for line in lines:
        if line.startswith("d"):
            continue
        items = tuple(map(int, line.split()))
        assert items and items[-1] == 0
        additions.append(items[:-1])
    if not additions or additions[-1]:
        additions.append(())
    return additions


def search(system, max_seconds=SOFT_SECONDS, iteration_limit=ITERATIONS):
    started, cpu = perf_counter(), process_time()
    master, universal = Master(system), Counterexample(system)
    status = "master_iteration_ceiling"
    steps = []
    last_projection = last_kept = proof = None
    try:
        for word in seed_words(system):
            master.add_word(word)
        for step in range(iteration_limit):
            if step and perf_counter() - started > max_seconds:
                status = "priced_time_ceiling"
                break
            answer, kept = master.solve()
            if answer is False:
                proof = proof_sequence(master.clauses)
                status = "selector_unsat"
                break
            if answer is None:
                status = "master_conflict_ceiling"
                break
            last_kept = kept
            bad = universal.check(kept)
            if bad is not None:
                assert not (set(kept) & set(bad["retain_one"]))
                master.add_counterexample(bad)
                steps.append({"retained": len(kept), "learned_from": bad["kind"], "clause_size": len(bad["retain_one"])})
                continue
            last_projection = projection(system, kept)
            if last_projection["status"] == "missing":
                word = projection_word(system, last_projection)
                assert word not in master.word_offsets
                master.add_word(word)
                steps.append({"retained": len(kept), "learned_from": "original_word", "saved_word": word})
                continue
            status = "optimistic_full_subset" if last_projection["status"] == "full" else "projection_check_ceiling"
            break
        return {"rank": system.rank, "status": status, "axes": system.axes, "protected": system.protected,
                "physical_rows_sha256": digest(system.raw), "clause_count": len(master.clauses),
                "clause_sha256": digest(master.clauses), "basis_clause_count": len(basis(system)),
                "events": master.events, "iterations": steps, "last_retained_ids": last_kept,
                "literal_original_projection": last_projection, "RUP_additions": proof,
                "counterexample_queries": universal.queries, "seconds": perf_counter()-started,
                "CPU_seconds": process_time()-cpu}
    finally:
        master.close()
        universal.close()


def inputs():
    blob = COVERAGE.read_bytes()
    require(sha256(blob).hexdigest() == COVERAGE_SHA256, "The frozen difficult list changed")
    enrolled = json.loads(blob)["unresolved_fixed_source_ranks"]
    require(len(enrolled) == 22 and enrolled == sorted(set(enrolled)), "Unexpected difficult population")
    frame = prior_frame()
    upper = input_upper(frame)
    return frame, upper, enrolled


def calibration_cases(frame, upper, enrolled):
    old = read(ARCHIVE / "all.json.gz")["rows"]
    splits = read(ARCHIVE / "two_knots.json.gz")["rows"]
    bind = [row["eligible_rank"] for row in old if row["coarse"]][:3]
    force = [row["eligible_rank"] for row in old if not row["coarse"] and row["source_force"]][:3]
    earlier = [row["eligible_rank"] for row in splits if row["same_sources"] and row["same_sources"]["proved"]][:3]
    chosen = bind + force + earlier
    assert len(set(chosen)) == 9 and not set(chosen).intersection(enrolled)
    by_rank = {case.structural_rank: case for case in frame.residual}
    return [System.from_case(frame, upper, by_rank[rank]) for rank in chosen]


def toys():
    impossible = System(5, ((0, 1, 4), (2, 3, 4)), (), "two-retained-knot-negative", (0, 1, 2, 3), (1, 2), ())
    possible = System(3, ((0, 1, 2),), (), "proper-projection-positive", (0, 1), (1,), ())
    return impossible, possible


def authorize(release):
    commit = check_output(["git", "rev-parse", "--verify", f"{release}^{{commit}}"], cwd=ROOT).decode().strip()
    for path in (HERE / "manifest.json", ROOT / "research" / TICKET / "preregistration.md"):
        stored = check_output(["git", "show", f"{commit}:{path.relative_to(ROOT)}"], cwd=ROOT)
        require(stored == path.read_bytes(), f"Unbound file in production: {path}")
    return commit


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("calibration", "enrolled"))
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--release")
    args = parser.parse_args()
    release = None
    if args.mode == "enrolled":
        require(args.release, "Freeze is required before opening the enrolled 22 outcomes")
        release = authorize(args.release)
    frame, upper, enrolled = inputs()
    if args.mode == "calibration":
        cases = [*toys(), *calibration_cases(frame, upper, enrolled)]
    else:
        by_rank = {case.structural_rank: case for case in frame.residual}
        cases = [System.from_case(frame, upper, by_rank[rank]) for rank in enrolled]
    batch_start = perf_counter()
    rows = []
    for system in cases:
        row = search(system)
        rows.append(row)
        print(json.dumps({k: row[k] for k in ("rank", "status", "seconds", "clause_count", "counterexample_queries")}), flush=True)
        if args.mode == "enrolled" and row["status"] == "optimistic_full_subset":
            break
    receipt = {"release": release, "mode": args.mode, "inherited_scope_sha256": COVERAGE_SHA256,
               "implementation_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
               "full_population": [s.rank for s in cases], "results": rows, "elapsed_seconds": perf_counter()-batch_start,
               "peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss, "max_seconds_per_case": SOFT_SECONDS,
               "iteration_cap": ITERATIONS, "per_master_call_conflict_cap": MASTER_CONFLICTS,
               "projection_literal_fallback_words": CHECK_WORDS, "new_growth_draws": 0}
    print(json.dumps({"result_sha256": write(args.output, receipt), "rows": len(rows), "seconds": receipt["elapsed_seconds"]}), flush=True)


if __name__ == "__main__":
    main()
