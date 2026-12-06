"""Independently verify the fixed height-four PAIR trace and screen accounting."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
import gzip
import json
from math import comb
from pathlib import Path
from random import Random
from time import process_time

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PAIR = ROOT / "research/PAIR-GROW-20261203-001/out"
HISTORICAL = PAIR / "h4_h3_h2_P6_r0_pair_s_k0_R20_11_r0_pair_s_k0_R20_21_r0_pair_s_k0_R20_61.json"
BASE = ROOT / "artifacts/GROWN-LOWER-SUPPLY-20261206-001B/GROWN-LOWER-SUPPLY-20261206-001B-E001_size_and_supply/growth-2.json"
BASE_SHA = "0360fec0a8966d7670780b22b4aa8315705e39c4c339524c7753f4329df44092"
SEED_DOMAIN = "ALTERNATE-THINNINGS-20261206-001|native4"


def digest(data):
    return sha256(json.dumps(data, separators=(",", ":")).encode()).hexdigest()


def read(path):
    blob = path.read_bytes()
    return json.loads(gzip.decompress(blob) if path.suffix == ".gz" else blob)


def names(rows):
    return {v for row in rows for v in row}


def rows_of(rows):
    return tuple(map(tuple, rows))


def grouped_by_pair(rows):
    parents = list(range(len(rows)))
    def root(i):
        while parents[i] != i:
            i = parents[i]
        return i
    pair_first = {}
    for i, row in enumerate(rows):
        for pair in combinations(row, 2):
            earlier = pair_first.setdefault(pair, i)
            parents[root(i)] = root(earlier)
    groups = defaultdict(list)
    for i, row in enumerate(rows):
        groups[root(i)].append(row)
    return tuple(sorted(tuple(sorted(rows)) for rows in groups.values()))


def coarse_pools(units):
    return tuple(tuple(sorted(tuple(3*v+i for v, i in zip(row, offsets, strict=True))
                              for row in unit for offsets in product(range(3), repeat=3))) for unit in units)


def physical(archived):
    labels = archived["physical_name_for_original_index"]
    return tuple(tuple(labels[v] for v in row) for row in archived.get("base", archived.get("roster")))


def cnf(rows):
    return [tuple((v+1)*s for v in row) for row in rows for s in (1, -1)]


def faithful(rows, width, counter, missing=None):
    """All mixed words in a tripartite roster follow by opposed group constants."""
    actual = set(rows)
    assert all(tuple(v//width for v in row) == (0, 1, 2) for row in rows)
    if missing is not None:
        assert missing not in actual and set(missing) <= names(rows)
        assert tuple(v//width for v in missing) == (0, 1, 2)
        with Minisat22(bootstrap_with=cnf(rows)) as board:
            assert not board.solve(assumptions=[-v-1 for v in missing])
        counter["refusal_words_direct"] += 1
        return
    adjoining = defaultdict(set)
    for a,b,c in rows:
        adjoining[a,b].add(c)
        adjoining[a].add(c)
        adjoining[b].add(c)
    with Minisat22(bootstrap_with=cnf(rows)) as board:
        for pair in sorted(k for k in adjoining if isinstance(k, tuple)):
            a,b = pair
            for c in (adjoining[a] & adjoining[b]) - adjoining[pair]:
                assert board.solve(assumptions=(-a-1,-b-1,-c-1)), ((a,b,c),len(rows))
                counter["unwritten_typed_equal_words_direct"] += 1
    counter["accepted_or_retained_whole_stages"] += 1


class Majorities:
    def __init__(self, pools, height):
        limit = 3 ** (height+1)
        self.lits = {height: tuple(range(1, limit+1))}
        clauses = []
        for level in range(height-1, -1, -1):
            children = self.lits[level+1]
            nxt = tuple(range(limit+1, limit+1+len(children)//3))
            for i, out in enumerate(nxt):
                for a,b in combinations(children[3*i:3*i+3],2):
                    clauses.extend(((-a,-b,out),(a,b,-out)))
            self.lits[level] = nxt
            limit += len(nxt)
        self.mark = {}
        for i, row in enumerate((r for pool in pools for r in pool), limit+1):
            self.mark[row] = i
            clauses.extend((-i,*clause) for clause in cnf((row,)))
        self.board = Minisat22(bootstrap_with=clauses)

    def count_bound(self, stage, group, height):
        active = tuple(self.mark[r] for r in stage)
        names = self.lits[height]
        return sum(not self.board.solve(assumptions=active+tuple(-names[v] for v in row)) for row in group)


def donor():
    assert sha256(BASE.read_bytes()).hexdigest() == BASE_SHA
    archived = read(BASE)
    end, = (r for r in archived["snapshots"] if r["target_sizes"] == ["thinned"])
    source = physical(end)
    assert len(source) == 165 and set(range(81))-names(source) == {18}
    assert digest(source) == end["physical_roster_sha256"] == "3cb98e997690e329aa3227c4fb1142af302a20d2b758e912a1619367421ad481"
    return source


def history_report(path, *, audit_limit=None):
    started = process_time()
    receipt = read(path)
    source = donor()
    derived_seed = int.from_bytes(sha256(SEED_DOMAIN.encode()).digest()[:8], "big")
    assert receipt["height"] == 4 and receipt["seed"] == derived_seed == 8123099874493478159
    assert receipt["ambient_names"] == 243 and receipt["unused_coarse_positions"] == [18]
    assert receipt["coarse_sha256"] == digest(source) and receipt["offer_cap"] == 80_000
    trace = receipt["offer_trace"]
    assert len(trace) == receipt["raw_offers"] and digest(trace) == receipt["offer_trace_sha256"]
    units = grouped_by_pair(source)
    pools = coarse_pools(units)
    assert list(map(len,units)) == receipt["unit_sizes"] and len(units) == receipt["unit_count"]
    assert sum(map(len,pools)) == 27*165 == receipt["pool_size"]
    tally = Counter()
    faithful(source, 27, tally)
    board = Majorities(pools, 4)
    rng, committed, offsets, earned = Random(derived_seed), (), 0, []
    covered_sizes = set()
    try:
        for unit in receipt["unit_history"]:
            i = unit["unit"]
            assert i == len(earned) and len(units[i]) == unit["crossings"] and len(pools[i]) == unit["pool_size"]
            start_unit = offsets
            assert len(unit["attempts"]) <= 20
            for attempt in unit["attempts"]:
                local, rejected = (), set()
                assert offsets == attempt["first_raw_index_exclusive"]
                already_bound = board.count_bound(committed, units[i], 3) == len(units[i])
                for offered, accepted, missing in trace[offsets:attempt["last_raw_index_inclusive"]]:
                    assert not already_bound
                    possible = [r for r in pools[i] if r not in local and r not in rejected]
                    row = tuple(offered)
                    assert rng.choice(possible) == row
                    assert not {54,55,56}.intersection(row)
                    assert (missing is None) == accepted
                    stage = committed+local+(row,)
                    if audit_limit is None or offsets < audit_limit:
                        faithful(stage, 81, tally, None if accepted else tuple(missing))
                    offsets += 1
                    tally["raw_offers_reconstructed"] += 1
                    if accepted:
                        local += (row,)
                        rejected.clear()
                        already_bound = board.count_bound(committed+local, units[i], 3) == len(units[i])
                        tally["accepted_local"] += 1
                    else:
                        rejected.add(row)
                        tally["refused"] += 1
                assert len(local) == attempt["accepted_count"] and already_bound == attempt["committed"]
                if already_bound:
                    committed += local
                    got = len(names(committed))
                    earned.append((offsets, got, len(committed), digest(committed)))
                    covered_sizes.update(size for size in (80,120) if size <= got)
                elif not attempt["capped"]:
                    assert all(row in rejected or row in local for row in pools[i])
                else:
                    assert offsets == receipt["offer_cap"]
            assert unit["raw_offers"] == offsets-start_unit
            if not unit["done"]:
                assert len(unit["attempts"]) == 20 or offsets == receipt["offer_cap"]
                break
        assert offsets == len(trace)
        assert tally["accepted_local"] == receipt["accepted_local_including_discarded"] and tally["refused"] == receipt["refused"]
        assert len(earned) == receipt["committed_units"]
        assert receipt["unreached_checkpoints"] == [s for s in (80,120) if s not in covered_sizes]
        out = []
        for row in receipt["snapshots"]:
            lower = physical(row)
            row_names = len(names(lower))
            assert lower == committed[:len(lower)] == rows_of(row["physical_roster"])
            assert digest(lower) == row["physical_roster_sha256"] and row_names == row["n"]
            assert (row["committed_after_raw_offer"], row_names,len(lower),digest(lower)) == earned[row["completed_units"]-1]
            for size in (s for s in row["targets"] if type(s) is int):
                assert next(t for t in earned if t[1] >= size)[0] == row["committed_after_raw_offer"]
            assert board.count_bound(lower,source,3) == row["coarse_bindings"]["3"]["bound_knots"]
            assert bool(board.count_bound(lower,((0,1,2),),0)) == row["top_bound"]
            out.append({"targets":row["targets"],"n":row_names,"knots":len(lower),"committed_at":row["committed_after_raw_offer"],
                        "roster_sha256":digest(lower),"coarse_bound":row["coarse_bindings"]["3"]["bound_knots"]})
        assert len(committed) == len(receipt["snapshots"][-1]["physical_roster"])
    finally:
        board.board.delete()
    return {"trace_sha256":receipt["offer_trace_sha256"], "outcome":receipt["outcome"], "snapshots":out, "counters":tally,
            "retained_units":len(earned),"tested_units":len(receipt["unit_history"]),"available_units":len(units),
            "discarded_local_acceptances":tally["accepted_local"]-len(committed),"cpu_seconds":round(process_time()-started,3),
            "direct_gate_coverage_all_raw_offers":audit_limit is None,"direct_raw_offer_limit":audit_limit}


def component_pair_counts(pairs):
    component = {v: {v} for v in names(pairs)}
    for a,b in pairs:
        tribe = component[a] | component[b]
        for n in tribe:
            component[n] = tribe
    return sorted(Counter(min(component[a]) for a,b in pairs).values())


def screen_report(path):
    screen = read(path)
    raw = physical(screen)
    assert digest(raw) == screen["physical_roster_sha256"]
    pairs = sorted({p for row in raw for p in combinations(row,2)})
    h = len(pairs)
    source = screen["source_search"]
    assert source["held_public_pairs"] == h
    cost = 8*sum(n*n for n in component_pair_counts(pairs))
    assert source["upper_bound_force_probes_if_full"] == cost
    all_ranks = h <= 64 or "terminal" in screen["targets"] and cost <= 5_000_000
    assert source["all_opened"] == all_ranks
    ranks = list(range(h)) if all_ranks else [(2*i+1)*h//128 for i in range(64)]
    assert source["rank_ids_zero_based"] == ranks and source["unopened"] == h-len(ranks)
    eight = screen["eight_role_search"]
    e = Counter(eight["counts"])
    assert e["wrong_measured_overlap"]+e["repeated_lower_cut"]+e["eight_different_cuts"] == eight["nominal_draws"]
    assert e["no_intact_original"]+e["some_cut_failed"]+e["signed_eight"] == e["eight_different_cuts"]
    assert e["original_missing"]+e["original_unresolved"]+e["original_full"] == e["signed_eight"]
    sixteen = screen["sixteen_role_search"]
    s = Counter(sixteen["counts"])
    assert len(screen["retained_eight_roles"]) == eight["retained"]
    assert s["wrong_measured_overlap"]+s["reused_lower_knots"]+s["one_measured_shared_and_sixteen_distinct"] == sixteen["comparisons"] == comb(eight["retained"],2)
    assert s["projection_full"]+s["projection_missing"]+s["projection_unresolved"] == s["one_measured_shared_and_sixteen_distinct"]
    if "role_seed_domain" in eight:
        seed = sha256(eight["role_seed_domain"].encode()).hexdigest()
        assert seed == eight["role_seed_sha256"]
        rng = Random(int(seed,16))
        packed = sha256()
        frame = eight["nominal_population"]
        for _ in range(eight["nominal_draws"]):
            packed.update(rng.randrange(frame).to_bytes(eight["rank_encoding_little_endian_bytes"],"little"))
        assert packed.hexdigest() == eight["rank_sequence_sha256"]
    return {"source":path.name,"physical_roster_sha256":digest(raw),"n":len(names(raw)),"knots":len(raw),
            "component_held_pair_counts":component_pair_counts(pairs),"source_search":source,"parent_index":screen.get("parent_index"),
            "four_cause_parents":screen["four_cause_parents"],"eight_role_search":eight,"sixteen_counts":s,
            "sixteen_bank_comparisons":sixteen["comparisons"],"published_sample_seed_replayed":True}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("kind",choices=("growth","screen","historical-gate"))
    parser.add_argument("--input",type=Path)
    parser.add_argument("--output",type=Path)
    parser.add_argument("--audit-limit",type=int)
    args = parser.parse_args()
    if args.kind == "growth":
        result = history_report(args.input,audit_limit=args.audit_limit)
    elif args.kind == "screen":
        result = screen_report(args.input)
    else:
        started = process_time()
        saved = read(HISTORICAL)
        rows = rows_of(saved["rows"][0]["knots list"])
        tally = Counter()
        for i in range(1,len(rows)+1):
            faithful(rows[:i],81,tally)
        result = {"sha256":sha256(HISTORICAL.read_bytes()).hexdigest(),"retained_knots":len(rows),"retained_names":len(names(rows)),
                  "prefix_checks":tally,"cpu_seconds":round(process_time()-started,3)}
    if args.output:
        args.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,sort_keys=True))


if __name__ == "__main__":
    main()
