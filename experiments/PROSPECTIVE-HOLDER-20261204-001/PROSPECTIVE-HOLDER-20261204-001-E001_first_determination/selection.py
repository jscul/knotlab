"""Select the first functional grown distinction online, in the frozen history order."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import cache
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import random
import sys
from tempfile import NamedTemporaryFile
from time import perf_counter

from pysat.solvers import Glucose4, Minisat22

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "selection"
ORIGIN = "FOUR-FROM-A-GROWN-LAYER-20261204-001"
ORIGIN_DIR = ROOT / "experiments" / ORIGIN / (ORIGIN + "-E001_independent_start")
sys.path.insert(0, str(ORIGIN_DIR))
import grow as origin

N_ORIGINAL = 27
SEED = 202612040600000
HORIZON = 600
COUNT = 1000
FIXTURE = ROOT / "artifacts/READ-WHILE-FOUR-20261204-001/READ-WHILE-FOUR-20261204-001-E001_free_overlap/growth/histories/h0000.json"


def encode(obj):
    return json.dumps(obj, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def digest(obj):
    return sha256(encode(obj)).hexdigest()


def file_hash(path):
    return sha256(path.read_bytes()).hexdigest()


def immutable(path, obj, *, compress=False):
    raw = encode(obj) + b"\n"
    if compress:
        raw = gzip.compress(raw, compresslevel=6, mtime=0)
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, prefix=".selection-", delete=False) as handle:
        tmp = Path(handle.name)
        handle.write(raw)
        handle.flush()
        os.fsync(handle.fileno())
    try:
        try:
            os.link(tmp, path)
        except FileExistsError:
            if path.read_bytes() != raw:
                raise ValueError(f"Conflicting immutable result at {path}")
    finally:
        tmp.unlink()
    return sha256(raw).hexdigest()


@cache
def layer():
    record = origin.start()
    base = tuple(map(tuple, record["base"]))
    assert len(base) == 32 and digest(base) == origin.LAYER_SHA
    return base


def left(v):
    return v + 1 if v < N_ORIGINAL else N_ORIGINAL + 1 + 2 * (v - N_ORIGINAL)


def right(v):
    return left(v) if v < N_ORIGINAL else left(v) + 1


def knot_clauses(knot):
    for side in (left, right):
        row = [side(v) for v in knot]
        yield row
        yield [-lit for lit in row]
        if max(knot) < N_ORIGINAL:
            break


def obeys(state, knot):
    a, b, c = knot
    return bool(((state >> a) ^ (state >> b) | (state >> a) ^ (state >> c)) & 1)


def extend(state, a, b, fresh, preferred):
    pa, pb = (state >> a) & 1, (state >> b) & 1
    bit = (1 - pa) if pa == pb else preferred
    return state | (bit << fresh)


class FirstEvent(Exception):
    """The gate accepted this birth and the selector has already classified its prefix."""


class OnlineSelector:
    def __init__(self, base):
        self.base = base
        self.sat = Glucose4(bootstrap_with=[row for t in base for row in knot_clauses(t)])
        self.n = N_ORIGINAL
        self.births = []
        self.first_seen = {}
        self.pairs = []
        self.previous_pairs = None
        self.fixed = []
        self.rng = random.Random(19127)
        self.query_count = 0

    def raw_states(self, model):
        positive = set(model)
        return tuple(sum(1 << v for v in range(self.n) if side(v) in positive) for side in (left, right))

    def observe(self, batch, accepted, reason):
        if not accepted:
            return
        assert len(batch) == 1
        knot, = batch
        a, b, c = knot
        assert a < b < c <= self.n
        for clause in knot_clauses(knot):
            self.sat.add_clause(clause)
        self.births.append(knot)
        old_pairs = self.pairs
        if c == self.n:
            self.first_seen[c] = len(self.births)
            self.n += 1
            sign = self.rng.choice((-1, 1))
            self.sat.set_phases([sign * left(c), -sign * right(c)])
            pool = ((extend(u, a, b, c, 0), extend(v, a, b, c, 1)) for u, v in old_pairs)
        else:
            pool = ((u, v) for u, v in old_pairs if obeys(u, knot) and obeys(v, knot))
        # Retain directly checked full states covering as many alternative names as possible.
        new_pairs = []
        covered = 0
        for u, v in pool:
            diff = u ^ v
            if diff & ~covered:
                new_pairs.append((u, v))
                covered |= diff
        missing = ((1 << self.n) - (1 << N_ORIGINAL)) & ~covered
        fixed = []
        while missing:
            bit = missing & -missing
            v = bit.bit_length() - 1
            self.query_count += 1
            if self.sat.solve(assumptions=[-left(v), right(v)]):
                u, w = self.raw_states(self.sat.get_model())
                diff = u ^ w
                assert diff & bit and not diff & ((1 << N_ORIGINAL) - 1)
                new_pairs.append((u, w))
                missing &= ~diff
            else:
                fixed.append(v)
                missing ^= bit
        self.pairs = new_pairs
        if fixed:
            self.fixed = fixed
            self.previous_pairs = old_pairs
            raise FirstEvent

    def finish(self):
        return {"births": self.births, "holder_first_seen": self.first_seen,
                "fixed": self.fixed, "selected_stage_pairs": self.pairs,
                "previous_stage_pairs": self.previous_pairs, "online_twin_calls": self.query_count}


def generate(seed):
    base = layer()
    selector = OnlineSelector(base)
    try:
        try:
            births, stats = origin.generate(base, "pair", 1, 0.9, seed, HORIZON, trace=selector.observe)
        except FirstEvent:
            assert selector.fixed and selector.births
        else:
            assert len(births) == stats["accepted_batches"] == HORIZON and not stats["failed_intermediate_prefixes"]
            assert list(births) == selector.births and not selector.fixed
        return selector.finish()
    finally:
        selector.sat.delete()


def pair_certificate(stage, pairs, fixed):
    width = max(map(max, stage)) + 1
    changed = 0
    rows = []
    for u, v in pairs:
        assert max(u.bit_length(), v.bit_length()) <= width and not (u ^ v) & ((1 << N_ORIGINAL) - 1)
        assert all(obeys(x, t) for x in (u, v) for t in stage)
        changed |= u ^ v
        rows.append([hex(u), hex(v)])
    assert [v for v in range(N_ORIGINAL, width) if not changed & (1 << v)] == list(fixed)
    return {"names": width, "opposing_states_hex": rows, "possible_single_valued_names": list(fixed)}


def rerun_unsat(stage, holder):
    clauses = [row for knot in stage for row in knot_clauses(knot)]
    clauses.extend([[-left(holder)], [right(holder)]])
    with Glucose4(bootstrap_with=clauses, with_proof=True) as solver:
        assert not solver.solve()
        proof = solver.get_proof()
    if "0" not in proof:
        proof.append("0")
    additions = 0
    with Minisat22(bootstrap_with=clauses) as checker:
        for line in proof:
            if line.startswith("d "):
                continue
            clause = list(map(int, line.split()))
            assert clause.pop() == 0
            assert not checker.propagate(assumptions=[-lit for lit in clause])[0]
            checker.add_clause(clause)
            additions += 1
    return {"holder": holder, "cnf_sha256_compact_json": digest(clauses), "drup": proof, "rup_additions": additions}


def nonempty(stage):
    rows = []
    for knot in stage:
        k = [v + 1 for v in knot]
        rows.extend([k, [-v for v in k]])
    with Minisat22(bootstrap_with=rows) as sat:
        assert sat.solve()
        a = sum(1 << (v-1) for v in sat.get_model() if v > 0)
    n = max(map(max, stage)) + 1
    b = a ^ ((1 << n) - 1)
    assert all(obeys(x, t) for x in (a, b) for t in stage)
    return [hex(a), hex(b)]


def rank_record(index, seed, state):
    base = layer()
    births = tuple(map(tuple, state["births"]))
    stage = base + births
    fixed = state["fixed"]
    entry = {"case": f"h{index:04d}", "history_index": index, "seed": seed,
             "base_sha256": origin.LAYER_SHA, "accepted_births": len(births), "births": births,
             "births_sha256": digest(births), "stage_sha256": digest(stage),
             "online_twin_queries": state["online_twin_calls"], "tied_holders": fixed,
             "terminal_exclusions": pair_certificate(stage, state["selected_stage_pairs"], fixed)}
    if fixed:
        entry.update({"just_before": pair_certificate(stage[:-1], state["previous_stage_pairs"], []),
                      "function_proofs": [rerun_unsat(stage, v) for v in fixed],
                      "nonempty_complementary_states_hex": nonempty(stage),
                      "holder_introduced": [[v, state["holder_first_seen"][v]] for v in fixed]})
    else:
        assert len(births) == HORIZON
    return entry


def verify_rank(row):
    base = layer()
    births = tuple(map(tuple, row["births"]))
    stage = base + births
    assert row["base_sha256"] == origin.LAYER_SHA and row["stage_sha256"] == digest(stage)
    assert row["births_sha256"] == digest(births) and row["accepted_births"] == len(births)
    fixed = row["tied_holders"]
    assert fixed == sorted(set(fixed))
    for laws, name, targets in [(stage, "terminal_exclusions", fixed)] + ([(stage[:-1], "just_before", [])] if fixed else []):
        cert = row[name]
        pairs = [tuple(int(w, 16) for w in r) for r in cert["opposing_states_hex"]]
        assert pair_certificate(laws, pairs, targets) == cert
    if not fixed:
        assert len(births) == HORIZON
        return
    assert row["holder_introduced"] == [[v, next(i for i,t in enumerate(births, 1) if v in t)] for v in fixed]
    assert [p["holder"] for p in row["function_proofs"]] == fixed
    for claim in row["function_proofs"]:
        assert rerun_unsat(stage, claim["holder"]) == claim
    n = row["terminal_exclusions"]["names"]
    states = [int(x, 16) for x in row["nonempty_complementary_states_hex"]]
    assert states[0] ^ states[1] == (1 << n) - 1 and all(obeys(x, k) for x in states for k in stage)


def sources():
    prev = origin.PREVIOUS
    paths = [HERE / "selection.py", HERE / "contract.json", ROOT / "research" / HERE.parent.name / "preregistration.md",
             ORIGIN_DIR / "grow.py", origin.SOURCE, origin.ISO,
             prev / "growth.py", prev / "gate_words.cpp"]
    return {str(p.relative_to(ROOT)): file_hash(p) for p in paths}


def receipt(index):
    return OUT / "rank" / f"h{index:04d}.json.gz"


def compute_rank(i):
    path = receipt(i)
    if path.is_file():
        row = json.loads(gzip.decompress(path.read_bytes()))
    else:
        row = rank_record(i, SEED + i, generate(SEED + i))
    verify_rank(row)
    return row


def run(workers):
    assert json.loads((HERE / "contract.json").read_bytes())["status"] == "Frozen"
    manifest = []
    clock = perf_counter()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for batch in range(0, COUNT, workers):
            # Only the parent writes artifacts. Read workers' returns strictly in seed order.
            futures = [pool.submit(compute_rank, i) for i in range(batch, min(COUNT, batch + workers))]
            for j, future in enumerate(futures):
                row = future.result()
                i = batch + j
                seed = SEED + i
                path = receipt(i)
                assert row["history_index"] == i and row["seed"] == seed
                receipt_sha = immutable(path, row, compress=True)
                manifest.append({"history_index": i, "seed": seed, "accepted_births": row["accepted_births"],
                                 "tied_holders": row["tied_holders"], "receipt": str(path.relative_to(ROOT)), "sha256": receipt_sha})
                if row["tied_holders"]:
                    for later in futures[j+1:]:
                        later.cancel()
                    break
            print(f"Classified {len(manifest)} ranked histories in {perf_counter()-clock:.2f}s", flush=True)
            if row["tied_holders"]:
                break
    # Higher-ranked speculative jobs, if any, have drained; their results never enter the record.
    rule = ("Order by history index, then first individual birth with an eligible present grown name, then lowest tied name. "
            "Opposite pairs at an endpoint restrict to opposite pairs, on every earlier prefix where that name existed. "
            "Eligibility uses equal complete 27-place original words within each pair. Growth stops before the next offer on the selected history.")
    roster = {"ordering_and_exclusion": rule, "seed_base": SEED, "maximum_histories": COUNT,
              "max_accepted_births_per_history": HORIZON, "original_names": list(range(N_ORIGINAL)), "histories": manifest}
    rank_path = OUT / "ranked_exclusions.json"
    rank_sha = immutable(rank_path, roster)
    winner = manifest[-1]["tied_holders"]
    common = {"protocol": "W_pair, p(old third)=0.9, individual accepted births", "base": layer(),
              "base_sha256": origin.LAYER_SHA, "ranked_receipt": str(rank_path.relative_to(ROOT)),
              "ranked_receipt_sha256": rank_sha, "source_hashes": sources()}
    if winner:
        holding = dict(row["holder_introduced"])
        selected = dict(common, history_index=i, seed=seed, births=row["births"], births_sha256=row["births_sha256"],
                        prefix_stage_sha256=row["stage_sha256"], holder=winner[0], holder_birth=holding[winner[0]],
                        determining_birth=row["accepted_births"], determining_knot=row["births"][-1],
                        tied_holders=winner, exclusion_certificate=manifest[-1]["receipt"],
                        exclusion_certificate_sha256=manifest[-1]["sha256"])
        out = OUT / "selected.json"
    else:
        selected = dict(common, selection=None, exhausted_histories=COUNT)
        out = OUT / "no_selection.json"
    immutable(out, selected)
    verify_archive()
    print(json.dumps({"sealed": str(out.relative_to(ROOT)), "sha256": file_hash(out), "history_index": i,
                      "holder": winner[0] if winner else None, "through_birth": row["accepted_births"],
                      "elapsed_s": round(perf_counter()-clock, 3)}), flush=True)


def calibrate():
    old = json.loads(FIXTURE.read_bytes())
    assert old["seed"] == 202612040500000 and not old["determination"]["determined"]
    assert not SEED <= old["seed"] < SEED + COUNT
    start = perf_counter()
    record = rank_record(0, old["seed"], generate(old["seed"]))
    verify_rank(record)
    assert not record["tied_holders"] and record["births_sha256"] == old["births_sha256"]
    return {"old_noneligible_seed": old["seed"], "births": record["accepted_births"],
            "births_sha256": record["births_sha256"], "grown_names": record["terminal_exclusions"]["names"]-N_ORIGINAL,
            "retained_opposite_pairs": len(record["terminal_exclusions"]["opposing_states_hex"]),
            "online_twin_calls": record["online_twin_queries"], "seconds": round(perf_counter()-start, 4)}


def verify_archive():
    path = OUT / "ranked_exclusions.json"
    ranked = json.loads(path.read_bytes())
    rows = ranked["histories"]
    assert 1 <= len(rows) <= COUNT
    for i, item in enumerate(rows):
        p = receipt(i)
        assert str(p.relative_to(ROOT)) == item["receipt"] and file_hash(p) == item["sha256"]
        row = json.loads(gzip.decompress(p.read_bytes()))
        assert row["history_index"] == item["history_index"] == i and row["seed"] == item["seed"] == SEED + i
        assert row["tied_holders"] == item["tied_holders"] and row["accepted_births"] == item["accepted_births"]
        assert i == len(rows) - 1 or not row["tied_holders"]
        verify_rank(row)
    fixed = row["tied_holders"]
    result = json.loads((OUT / ("selected.json" if fixed else "no_selection.json")).read_bytes())
    assert result["source_hashes"] == sources() and result["base_sha256"] == digest(layer())
    assert tuple(map(tuple, result["base"])) == layer() and result["ranked_receipt_sha256"] == file_hash(path)
    assert result["ranked_receipt"] == str(path.relative_to(ROOT))
    if fixed:
        assert result["holder"] == min(fixed) and result["tied_holders"] == fixed
        assert result["seed"] == row["seed"] and result["history_index"] == i
        assert result["holder_birth"] == dict(row["holder_introduced"])[min(fixed)]
        assert result["births"] == row["births"] and result["births_sha256"] == row["births_sha256"]
        assert result["determining_birth"] == row["accepted_births"] and result["determining_knot"] == row["births"][-1]
        assert result["prefix_stage_sha256"] == row["stage_sha256"]
        assert result["exclusion_certificate"] == item["receipt"] and result["exclusion_certificate_sha256"] == item["sha256"]
    else:
        assert result["selection"] is None and len(rows) == result["exhausted_histories"] == COUNT
    return len(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("calibrate", "run", "verify"))
    parser.add_argument("--workers", type=int, choices=range(1, 13), default=8)
    args = parser.parse_args()
    if args.mode == "calibrate":
        print(json.dumps(calibrate()))
    elif args.mode == "verify":
        print("Ranked receipts verified", verify_archive())
    else:
        run(args.workers)
