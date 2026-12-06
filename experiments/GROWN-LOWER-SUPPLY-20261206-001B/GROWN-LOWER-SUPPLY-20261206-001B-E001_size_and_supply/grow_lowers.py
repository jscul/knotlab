"""Record early retained rosters of the registered height-three PAIR-GROW law."""

import argparse
from contextlib import redirect_stdout
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import io
import json
from pathlib import Path
import random
import subprocess
import sys
from time import monotonic

import numpy as np


ROOT = Path(__file__).resolve().parents[3]
PG = ROOT / "research/PAIR-GROW-20261203-001"
STUDY = "GROWN-LOWER-SUPPLY-20261206-001"
OLD = "DEEPER-GROWN-JOINS-20261206-001"
ART = ROOT / "artifacts" / (STUDY + "B") / (STUDY + "B-E001_size_and_supply")
DESIGN = ROOT / "research" / (STUDY + "B") / "preregistration.md"
HISTORICAL = "h3_h2_P6_r0_pair_s_k0_R20_11_r0_pair_s_k0_R20_30.json"
sys.path.insert(0, str(PG))
import pairgrow as pg
sys.path.insert(0, str(ROOT / "research" / OLD / "supply"))
from supply import load_j


def local_module(name, filename):
    spec = spec_from_file_location(name, filename)
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


checker = local_module("pairgrow_exact_tripartite_replay", PG / "referee-R1/replay.py")


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


def signature(path):
    return sha256(path.read_bytes()).hexdigest()


def label(v):
    phrase = f"{STUDY}/height-three/{v}".encode("ascii")
    return int.from_bytes(sha256(phrase).digest()[:8], "big")


def archive(path, doc):
    if path:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x") as out:
            json.dump(doc, out, indent=2, allow_nan=False)
            out.write("\n")


def roster(rows, targets, state):
    names = sorted({name for row in rows for name in row})
    rename = {v: i for i, v in enumerate(names)}
    compact = [tuple(rename[v] for v in row) for row in rows]
    return {"target_sizes": list(targets), "state": state, "original_n": len(names),
            "physical_name_for_original_index": names, "birth_count": len(rows), "roster": compact,
            "roster_sha256": digest(compact), "physical_roster_sha256": digest(rows)}


class StopAtCheckedPrefix(Exception):
    pass


def grow(parent, seed, thresholds, complete, historical=None):
    started = monotonic()
    upper = list(map(tuple, parent))
    # With k0 the registered static test uses coarse SAT, or its equivalent complete state table.
    units = pg.components(upper)
    pools = [pg.unit_pool(unit, 3, "pair") for unit in units]
    layer = pg.Layer(3, upper, units, pools, "k0", S=None)
    assert {row for pool in layer.pools for row in pool} == {
        (a, b, c) for x, y, z in upper
        for a in pg.members(x) for b in pg.members(y) for c in pg.members(z)}
    rng = random.Random(seed)
    nrng = np.random.default_rng(seed)
    gate_before = pg.G.gate_fast
    base_bound = layer.bound
    records, committed, segments, offers = [], [], [], []
    remaining = list(thresholds)

    def exact_gate(rows):
        q = checker.gate(rows, 27)
        ok = q["faithful"]
        offers.append((len(rows), rows[-1], ok))
        return ok

    def observe(rows, crossing):
        done = base_bound(rows, crossing)
        if not done:
            return False
        assert list(rows[:len(committed)]) == committed
        start = len(committed)
        committed.extend(rows[start:])
        segments.append([start, len(committed), units.index(crossing)])
        known = set(v for row in rows[:start] for v in row)
        for i in range(start, len(rows)):
            known.update(rows[i])
            targets = []
            while remaining and len(known) >= remaining[0]:
                targets.append(remaining.pop(0))
            if targets:
                records.append(roster(rows[:i+1], targets, "retained chronological prefix"))
        if not remaining and not complete:
            raise StopAtCheckedPrefix
        return True

    pg.G.gate_fast = exact_gate
    layer.bound = observe
    finished = False
    status = "largest planned retained prefix obtained"
    thin = None
    try:
        with redirect_stdout(io.StringIO()):
            try:
                full, _, finished, _ = pg.grow_layer(layer, rng, nrng, "s", 20)
                assert list(full) == committed
                status = "complete" if finished else "registered 20-attempt unit stop"
            except StopAtCheckedPrefix:
                pass
        layer.bound = base_bound
        if finished and complete:
            before_thin = set(committed)
            # The optimized birth gate logs proposals. Thinning uses the identical gate without logging births.
            pg.G.gate_fast = lambda k: bool(checker.gate(k, 27)["faithful"])
            reduced = pg.thin(layer, committed, rng, upper)
            assert set(reduced) <= before_thin and layer.bound(reduced, upper)
            thin = roster(reduced, ["thinned"], "completed and thinned")
            records.append(thin)
    finally:
        pg.G.gate_fast = gate_before
    if historical is not None:
        saved = list(map(tuple, historical["knots list"]))
        assert committed == saved[:len(committed)]
        if complete:
            assert bool(historical["finished"]) == finished
            if finished:
                assert thin["physical_roster_sha256"] == digest(historical["thinned list"])
    return {"seed": seed, "coarse_sha256": digest(upper), "coarse_knots": len(upper),
            "registered_settings": ["height 3", "pair", "s", "k0", 20],
            "unit_sizes": [len(v) for v in units], "outcome": status,
            "successfully_retained_units": segments, "all_retained_raw_knots": committed,
            "retained_count": len(committed), "total_proposals": len(offers),
            "proposals_sha256": digest(offers), "unreached_thresholds": remaining,
            "snapshots": records, "seconds": round(monotonic()-started, 6),
            "matched_published_history": historical is not None}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--calibration", action="store_true")
    p.add_argument("--thresholds", type=int, nargs="+", required=True)
    p.add_argument("--stream", type=int, default=0)
    p.add_argument("--complete", action="store_true")
    p.add_argument("--release")
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    if args.thresholds != sorted(set(args.thresholds)):
        p.error("thresholds must be strictly increasing")
    historic = None
    if args.calibration:
        doc = json.loads((PG / "out" / HISTORICAL).read_bytes())
        parent, historic, seed = doc["layers"]["2"], doc["rows"][0], int(doc["argv"][-1])
    else:
        if not args.release:
            p.error("a committed prospective registration is required")
        seal = subprocess.check_output(["git", "show", args.release + ":" + str(DESIGN.relative_to(ROOT))], cwd=ROOT)
        assert seal == DESIGN.read_bytes()
        design = ART.parent.parent.parent / "experiments" / (STUDY+"B") / (STUDY+"B-E001_size_and_supply") / "series.json"
        registered_series = json.loads(subprocess.check_output(["git","show",args.release+":"+str(design.relative_to(ROOT))],cwd=ROOT))
        assert design.read_bytes() == subprocess.check_output(["git","show",args.release+":"+str(design.relative_to(ROOT))],cwd=ROOT)
        spec = next(row for row in registered_series["streams"] if row["stream"] == args.stream)
        assert args.thresholds == spec["thresholds"] and args.complete == spec["through_final"]
        seed = label(args.stream)
        assert spec["seed"] == seed
        parent = load_j()[0]
    out = grow(parent, seed, args.thresholds, args.complete, historical=historic)
    out.update(stream=args.stream, release=args.release, source_code_sha256=signature(Path(__file__)),
               original_pairgrow_sha256=signature(PG/"pairgrow.py"),
               exact_gate_sha256=signature(PG/"referee-R1/replay.py"))
    archive(args.output, out)
    print({k:out[k] for k in ("seed","outcome","seconds","matched_published_history","total_proposals")})
    print([(s["target_sizes"],s["original_n"],s["birth_count"]) for s in out["snapshots"]])


if __name__ == "__main__":
    main()
