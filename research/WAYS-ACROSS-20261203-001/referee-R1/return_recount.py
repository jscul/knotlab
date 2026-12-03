"""Recount the Part B returns from incidence records and independently drawn controls."""

import argparse
from collections import Counter, deque
from hashlib import sha256
from itertools import accumulate, combinations
import json
from math import comb, fsum, isclose, lcm, log
from pathlib import Path
import resource
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
REACH = ROOT / "experiments/KNOTS-WITHIN-REACH-20261125-001A"
RAW_CENSUS = ROOT / "research/KNOTS-WITHIN-REACH-20261125-001A/census_starts.json"
EXACT = "D_exact (1 + slope of the count at exactly k)"
WEIGHTINGS = ("step-by-step", "every row once")


def peak_kib():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss


def add_pair(adj, a, b):
    adj[a].add(b)
    adj[b].add(a)


def witnessed_steps(state, roster):
    assert not state.removed
    live = set(roster)
    adj = {u: set() for u in sorted(live)}
    for witness, distinctions in enumerate(state.places):
        met = {
            u
            for distinction in distinctions
            for u in state.holders[distinction]
            if u in live and u != witness
        }
        for a, b in combinations(met, 2):
            add_pair(adj, a, b)
    return adj


def breadth_first(adj, source):
    steps = {source: 0}
    pending = deque([source])
    while pending:
        u = pending.popleft()
        n = steps[u] + 1
        for v in adj[u]:
            if v not in steps:
                steps[v] = n
                pending.append(v)
    return steps


def roster_sources(adj):
    extras = [u for u in adj if len(adj[u]) == 1]
    from_extra = [breadth_first(adj, u) for u in extras]
    low_bound = {u: max(steps[u] for steps in from_extra) for u in adj}
    lowest = min(low_bound.values())
    candidates = [u for u in adj if low_bound[u] == lowest]
    centres = [u for u in candidates if max(breadth_first(adj, u).values()) == lowest]
    assert centres, "The extra-member lower bound did not locate a centre"
    (pure,) = adj[extras[0]]
    return {"balanced": centres[0], "extra member": extras[0], "pure sum": pure}, {
        "all minimax sources": centres,
        "extra members": extras,
        "minimum greatest steps": lowest,
    }


def drawn_chain(n):
    adj = {u: set() for u in range(n)}
    for u in range(1, n):
        add_pair(adj, u - 1, u)
    return adj


def drawn_comb(spine, tooth):
    adj = drawn_chain(spine)
    for base in range(spine):
        previous = base
        for u in range(spine + base * tooth, spine + (base + 1) * tooth):
            adj[u] = set()
            add_pair(adj, previous, u)
            previous = u
    return adj


def drawn_gasket(level):
    # Join three copies of the lower level by identifying coincident named members.
    corners = [(0, 0), (1, 0), (0, 1)]
    adj = {u: set(corners) - {u} for u in corners}
    for height in range(level):
        offset = 2**height
        expanded = {}
        for dx, dy in [(0, 0), (offset, 0), (0, offset)]:
            for (x, y), neighbours in adj.items():
                named = (x + dx, y + dy)
                expanded.setdefault(named, set()).update((u + dx, v + dy) for u, v in neighbours)
        adj = expanded
    return adj


def all_centres(adj):
    least = len(adj)
    diameter = 0
    centres = []
    for u in adj:
        farthest = max(breadth_first(adj, u).values())
        diameter = max(diameter, farthest)
        if farthest < least:
            centres = []
            least = farthest
        if farthest == least:
            centres.append(u)
    return centres, least, diameter


def local_names(adj, source):
    ids = {u: i for i, u in enumerate(adj)}
    return [[ids[v] for v in sorted(adj[u])] for u in adj], ids[source]


def exact_returns(neighbours, source, limit):
    """Use integer numerators with a common denominator for each step."""
    n = len(neighbours)
    common = lcm(*{len(near) for near in neighbours})
    factors = [common // len(near) for near in neighbours]
    walk = [0] * n
    walk[source] = 1
    rows = walk.copy()
    denominator = 1
    shares = [(1.0, 1.0)]
    checkpoints = {}
    for k in range(1, limit + 1):
        weighted = [x * f for x, f in zip(walk, factors)]
        walk = [sum(weighted[v] for v in near) for near in neighbours]
        rows = [sum(rows[v] for v in near) for near in neighbours]
        denominator *= common
        paths = sum(rows)
        assert sum(walk) == denominator
        shares.append((walk[source] / denominator, rows[source] / paths))
        if k in {2, 4, 8, 16, limit - limit % 2}:
            checkpoints[k] = {
                "step-by-step numerator and denominator": [walk[source], denominator],
                "closed and total rows": [rows[source], paths],
            }
    return shares, checkpoints


def control_returns(neighbours, source, limit):
    import numpy as np

    n = len(neighbours)
    degrees = np.array([len(near) for near in neighbours])
    origin = np.repeat(np.arange(n), degrees)
    arrival = np.array([v for near in neighbours for v in near])
    walk = np.zeros(n)
    walk[source] = 1
    killed = walk.copy()
    max_degree = degrees.max()
    shares = [(1.0, 1.0)]
    mass_error = 0.0
    for _ in range(limit):
        walk = np.bincount(arrival, weights=(walk / degrees)[origin], minlength=n)
        killed = np.bincount(arrival, weights=(killed / max_degree)[origin], minlength=n)
        # A uniform max-degree choice gives each possible row the same mass.
        # Conditioning on survival to k therefore weights each valid row once.
        surviving = killed.sum()
        mass_error = max(mass_error, abs(float(walk.sum()) - 1.0))
        assert surviving > 0
        shares.append((float(walk[source]), float(killed[source] / surviving)))
    prefix, checkpoints = exact_returns(neighbours, source, min(limit, 16))
    error = max(abs(a - b) for p, q in zip(shares, prefix) for a, b in zip(p, q))
    assert mass_error < 1e-10 and error < 1e-12
    return shares, checkpoints, {"walk mass error": mass_error, "exact prefix error": error}


def log_slope(xs, ys):
    lx, ly = [log(x) for x in xs], [log(y) for y in ys]
    if len(lx) < 2:
        return None
    mx, my = fsum(lx) / len(lx), fsum(ly) / len(ly)
    covariance = fsum((x - mx) * (y - my) for x, y in zip(lx, ly))
    return covariance / fsum((x - mx)**2 for x in lx)


def return_fit(shares, upper):
    fit = {}
    used = list(range(4, upper + 1, 2))
    for col, name in enumerate(WEIGHTINGS):
        ks = [k for k in used if shares[k][col] > 0]
        key = f"D_return, {name}"
        fit[key] = -2 * log_slope(ks, [shares[k][col] for k in ks])
        split = len(ks) // 2
        if split >= 3:
            fit[f"{key}, halves"] = [
                -2 * log_slope(part, [shares[k][col] for k in part])
                for part in (ks[:split], ks[split:])
            ]
    return fit


def ball_fit(profile, radius):
    cumulative = list(accumulate(profile))
    rs = list(range(2, min(radius + 1, len(profile))))
    return {
        "D_ball": log_slope(rs, [cumulative[r] for r in rs]),
        EXACT: 1 + log_slope(rs, [profile[r] for r in rs]) if len(rs) > 1 else None,
    }


def source_window(adj, dist, max_degree):
    return min((n for u, n in dist.items() if len(adj[u]) < max_degree), default=max(dist.values()))


def read_structure(name, adj, sources, metadata, *, prescribed_r=None, pilot=False):
    started = perf_counter()
    max_degree = max(map(len, adj.values()))
    distances = {role: breadth_first(adj, u) for role, u in sources.items()}
    assert all(len(dist) == len(adj) for dist in distances.values())
    radii = {role: source_window(adj, dist, max_degree) for role, dist in distances.items()}
    radius = next(iter(radii.values())) if prescribed_r is None else prescribed_r
    upper = 16 if pilot else max(16, radius**2 // 4)
    fits, evidence = {}, {}
    for role, source in sources.items():
        counts = Counter(distances[role].values())
        profile = [counts[k] for k in range(max(counts) + 1)]
        near, loc = local_names(adj, source)
        if "round reached" in metadata:
            shares, checkpoints = exact_returns(near, loc, upper)
            guards = {}
        else:
            shares, checkpoints, guards = control_returns(near, loc, upper)
        fits[role] = ball_fit(profile, radius) | return_fit(shares, upper)
        variants = {"common even k from 4 to 16": return_fit(shares, 16)}
        own_r = radii[role]
        own_upper = max(16, own_r**2 // 4)
        if own_r != radius and own_upper <= upper:
            variants["source's own rim window"] = ball_fit(profile, own_r) | return_fit(shares, own_upper)
        if prescribed_r is not None and not pilot:
            smaller = prescribed_r // 2
            variants[f"prescribed R halved to {smaller}"] = (
                ball_fit(profile, smaller) | return_fit(shares, max(16, smaller**2 // 4))
            )
        if name == "drawn chain of 801":
            # A return before 800 witnessed steps cannot leave an end and return.
            ks = range(4, min(upper, 400) + 1, 2)
            assert all(
                isclose(p, comb(k, k // 2) / 2**k, abs_tol=1e-14)
                for k in ks for p in shares[k]
            )
        evidence[role] = {
            "member": source,
            "degree": len(adj[source]),
            "own rim R": own_r,
            "exact witnessed-step counts from zero": profile,
            "exact return checkpoints": checkpoints,
            "variants": variants,
            **guards,
        }
    record = {
        "structure": name,
        "members": len(adj),
        "R": radius,
        "k window": [4, upper],
        "sources": fits,
        "largest fitted even k": upper - upper % 2,
        "even k fitted per source": (upper - 4) // 2 + 1,
        "degree counts": dict(Counter(map(len, adj.values()))),
        "source evidence": evidence,
        "reading seconds": perf_counter() - started,
        **metadata,
    }
    print(name, len(adj), radius, upper, round(record["reading seconds"], 3), peak_kib(), file=sys.stderr)
    return record


def growth(kwr, starts, index, requested, bound, *, keep_span=False):
    started = perf_counter()

    def after_round(grown, _record):
        # The not-all-equal rule does not consult the parity implication basis.
        if not keep_span:
            grown.S.span.clear()

    initial = kwr.pm.from_stars(starts[index]["stars"])
    run = kwr.Grown(
        f"census:{index}", kwr.make_law("L0", "nae"), requested, S=initial,
        knot_bound=bound, on_round=after_round, parts_every_round=False,
    )
    return run, perf_counter() - started


def incidence_digest(run):
    state = run.S
    data = (state.places, state.holders, state.parents, state.made, state.kind, run.members)
    return sha256(json.dumps(data, separators=(",", ":")).encode()).hexdigest()


def read_roster(kwr, starts, index, requested, reached, bound, *, pilot=False):
    run, elapsed = growth(kwr, starts, index, requested, bound)
    assert run.rounds_done == reached
    m = starts[index]["n"]
    assert len(run.members[-1]) == comb(reached + m - 2, m - 1) + m
    metadata = {
        "history knots": run.S.n_knots,
        "growth knot bound": bound,
        "round requested": requested,
        "round reached": reached,
        "growth stop": run.stop,
        "growth seconds": elapsed,
        "growth high-water KiB": peak_kib(),
    }
    print(f"census {index} round {reached} growth", run.S.n_knots, round(elapsed, 3), peak_kib(), file=sys.stderr)
    adj = witnessed_steps(run.S, run.members[-1])
    del run
    sources, source_metadata = roster_sources(adj)
    assert len(source_metadata["extra members"]) == m
    return read_structure(
        f"roster of census:{index}, round {reached}", adj, sources,
        metadata | source_metadata, pilot=pilot,
    )


def read_controls(pilot=False):
    chain = drawn_chain(801)
    comb_control = drawn_comb(101, 100)
    gasket = drawn_gasket(7)
    centres, greatest, diameter = all_centres(gasket)
    return [
        read_structure("drawn chain of 801", chain, {"middle": 400}, {}, pilot=pilot),
        read_structure(
            "drawn comb, spine 101, teeth 100", comb_control, {"spine middle": 50}, {},
            prescribed_r=50, pilot=pilot,
        ),
        read_structure(
            "Sierpinski gasket, level 7", gasket, {"centre": centres[0]}, {
                "all minimax sources": centres,
                "minimum greatest steps": greatest,
                "diameter": diameter,
                "outer pair steps": breadth_first(gasket, (0, 0))[(128, 0)],
            }, pilot=pilot,
        ),
    ]


def compare_raw(raw_file, rebuilt, *, round32=False):
    saved = json.loads((STUDY / raw_file).read_text())
    assert len(saved) == len(rebuilt)
    differences = []
    deltas = []
    for measured, expected in zip(rebuilt, saved):
        structure = expected["structure"]
        if round32 and structure == "roster of census:177, round 41":
            structure = "roster of census:177, round 32"
        for key in ("structure", "members", "R", "k window"):
            value = structure if key == "structure" else expected[key]
            if measured[key] != value:
                differences.append([structure, key, value, measured[key]])
        if measured["sources"].keys() != expected["sources"].keys():
            differences.append([structure, "source roles", list(expected["sources"]), list(measured["sources"])])
        for role, entries in expected["sources"].items():
            for metric, value in entries.items():
                other = measured["sources"][role][metric]
                pairs = zip(value, other, strict=True) if isinstance(value, list) else [(value, other)]
                for x, y in pairs:
                    delta = abs(x - y)
                    deltas.append(delta)
                    if delta > 1e-10:
                        differences.append([structure, role, metric, x, y])
    return {
        "file": raw_file,
        "recorded round label corrected from 41 to 32 for census:177": round32,
        "numeric fit values compared": len(deltas),
        "maximum absolute fit difference": max(deltas),
        "remaining differences": differences,
    }


def checks(readings):
    check = {}
    for record in readings:
        src = next(iter(record["sources"].values()))
        walk = "D_return, step-by-step"
        once = "D_return, every row once"
        item = {
            "cumulative ball versus step-by-step gap": abs(src["D_ball"] - src[walk]),
            "exact steps versus step-by-step gap": abs(src[EXACT] - src[walk]),
        }
        if "round reached" in record:
            corners = record["sources"]["extra member"]
            pure = record["sources"]["pure sum"]
            dimension = len(record["extra members"]) - 1
            item.update({
                "balanced step-by-step error from degree": abs(src[walk] - dimension),
                "pure sum step-by-step error from degree": abs(pure[walk] - dimension),
                "balanced within 0.15": abs(src[walk] - dimension) <= 0.15,
                "pure sum within 0.15": abs(pure[walk] - dimension) <= 0.15,
                "extra member versus balanced step-by-step gap": abs(corners[walk] - src[walk]),
                "extra member versus balanced every row once gap": abs(corners[once] - src[once]),
            })
        check[record["structure"]] = item
    return check


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="Time growth prefixes and short control readouts")
    args = parser.parse_args()
    limit = int(3.5 * 1024**3)
    resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
    started = perf_counter()
    engine, = REACH.glob("*/kwr.py")
    sys.path.insert(0, str(engine.parent))
    import kwr

    starts = json.loads(RAW_CENSUS.read_text())
    preserved, baseline_time = growth(kwr, starts, 177, 28, 400_000, keep_span=True)
    digest = incidence_digest(preserved)
    baseline_peak = peak_kib()
    del preserved
    dropped, trimmed_time = growth(kwr, starts, 177, 28, 400_000)
    assert digest == incidence_digest(dropped)
    del dropped
    prefix = {
        "ordinary not-all-equal four-chain roster": "census:177",
        "rounds compared": 28,
        "same incidence and roster digest": digest,
        "unmodified seconds": baseline_time,
        "after clearing unused parity basis seconds": trimmed_time,
        "unmodified high-water KiB": baseline_peak,
    }
    print("matching incidence prefix", prefix, file=sys.stderr, flush=True)
    if args.pilot:
        read_roster(kwr, starts, 177, 28, 28, 400_000, pilot=True)
        read_controls(pilot=True)
        print(f"pilot: {perf_counter() - started:.3f}s {peak_kib()}KiB", file=sys.stderr)
        return
    three = read_roster(kwr, starts, 19, 66, 66, 400_000)
    first_four = read_roster(kwr, starts, 177, 41, 32, 50_000)
    final_four = read_roster(kwr, starts, 177, 41, 41, 400_000)
    controls = read_controls()
    final = [three, final_four, *controls]
    earlier = [three, first_four, *controls]
    data = {
        "provenance SHA256": {
            str(path.relative_to(ROOT)): sha256(path.read_bytes()).hexdigest()
            for path in [RAW_CENSUS, engine, STUDY / "b.json", STUDY / "b_round32.json"]
        },
        "validation of clearing the unused parity basis": prefix,
        "final": final,
        "first run differing roster": first_four,
        "raw comparisons": [compare_raw("b.json", final), compare_raw("b_round32.json", earlier, round32=True)],
        "prediction comparisons": checks(final) | checks([first_four]),
        "limits": {"process address space bytes": limit, "processes": 1, "threads per math library": 1},
        "elapsed seconds": perf_counter() - started,
        "peak KiB": peak_kib(),
    }
    (HERE / "return_counts.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
